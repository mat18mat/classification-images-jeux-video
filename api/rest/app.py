"""API REST FastAPI (rendu 3 — client/serveur)."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from api.config import DOSSIER_SUJET_BRUTE, racine_projet
from api.cpp.pont_cpp import etat_pont_cpp
from api.cpp.lanceur_binaires import binaires_disponibles
from api.images.vectorisation import image_vers_vecteur_ml
from api.registre_algorithmes import depuis_libelle_client, lister_algorithmes
from api.rest.etat_serveur import lire_etat_serveur, mettre_a_jour_etat, reinitialiser_etat_serveur
from api.services.chargement import charger_dataset_depuis_chemin
from api.services.dataset import synchroniser_dataset_cible
from api.services.entrainement import entrainer_modele, entrainer_tous
from api.services.inference import classifier_fichier_image
from api.services.rapport_entrainement import serialiser_rapport
from api.services.resolution_gameplay import lire_resolution_active

app = FastAPI(title="API ML Gameplay", version="0.1.0")


class RequeteChargerDataset(BaseModel):
    chemin: str
    type_dataset: str = "Brut (sujet/brute)"
    libelle_cible: str = "Genre de jeu"
    resolution: int | None = None


class RequeteEntrainer(BaseModel):
    libelle_modele: str


@app.get("/health")
def health():
    return {"message": "ok"}


@app.get("/modeles")
def liste_modeles():
    return [
        {
            "identifiant": algo.identifiant,
            "libelle_client": algo.libelle_client,
            "executable_cpp": algo.executable_cpp,
        }
        for algo in lister_algorithmes()
    ]


@app.get("/systeme/binaires")
def systeme_binaires():
    return binaires_disponibles()


@app.get("/systeme/pont-cpp")
def systeme_pont_cpp():
    return etat_pont_cpp().vers_dict()


@app.get("/dataset/etat")
def dataset_etat():
    etat = lire_etat_serveur()
    return {
        "charge": etat.charge,
        "dossier_jeu": str(etat.dossier_jeu) if etat.dossier_jeu else None,
        "cible": etat.cible,
        "resolution": etat.resolution,
        "chemin_brute": str(DOSSIER_SUJET_BRUTE),
    }


@app.post("/dataset/charger")
def dataset_charger(requete: RequeteChargerDataset):
    chemin = Path(requete.chemin)
    if requete.resolution is not None:
        from api.services.resolution_gameplay import ecrire_resolution_active

        ecrire_resolution_active(requete.resolution)

    def preparer_brut(dossier: Path, *, cible: str = "genre"):
        return synchroniser_dataset_cible(dossier, cible=cible)

    preparer_traite = preparer_brut
    charger_npy = preparer_brut

    def pointer_dossier(dossier: Path) -> Path:
        return dossier.resolve()

    resultat = charger_dataset_depuis_chemin(
        chemin,
        type_dataset=requete.type_dataset,
        libelle_cible=requete.libelle_cible,
        preparer_brut=preparer_brut,
        preparer_traite=preparer_traite,
        charger_npy=charger_npy,
        pointer_dossier=pointer_dossier,
    )
    if not resultat.ok:
        raise HTTPException(status_code=400, detail=resultat.message)

    mettre_a_jour_etat(
        dossier_jeu=resultat.dossier_jeu,
        dataset=resultat.dataset,
        cible=resultat.cible or "genre",
        resolution=lire_resolution_active(),
        charge=True,
    )
    return {"message": resultat.message, "dossier_jeu": str(resultat.dossier_jeu)}


@app.post("/entrainer")
def entrainer(requete: RequeteEntrainer):
    etat = lire_etat_serveur()
    if etat.dossier_jeu is None:
        raise HTTPException(status_code=400, detail="Aucun dataset chargé.")
    algorithme = depuis_libelle_client(requete.libelle_modele)
    resultat = entrainer_modele(algorithme, etat.dossier_jeu, cible=etat.cible)
    return {
        "message": f"Entraînement {algorithme.libelle_client} terminé.",
        "code_retour": resultat.execution.code_retour,
        "rapports": [serialiser_rapport(r) for r in resultat.rapports],
    }


@app.post("/entrainer/tous")
def entrainer_tous_endpoint():
    etat = lire_etat_serveur()
    if etat.dossier_jeu is None:
        raise HTTPException(status_code=400, detail="Aucun dataset chargé.")
    resultat = entrainer_tous(etat.dossier_jeu, cible=etat.cible)
    return {
        "message": "Entraînement de tous les modèles terminé.",
        "code_retour": resultat.execution.code_retour,
        "rapports": [serialiser_rapport(r) for r in resultat.rapports],
    }


@app.post("/cas-de-tests/executer")
def cas_de_tests_executer():
    from api.services.cas_de_tests import executer_tous_cas_de_tests

    return executer_tous_cas_de_tests()


@app.post("/images/vectoriser")
async def images_vectoriser(
    fichier: UploadFile = File(...),
    resolution: int | None = Form(None),
):
    import tempfile

    suffixe = Path(fichier.filename or "image.jpg").suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffixe) as temporaire:
        temporaire.write(await fichier.read())
        chemin = Path(temporaire.name)
    try:
        res = resolution if resolution is not None else lire_resolution_active()
        vecteur = image_vers_vecteur_ml(chemin, resolution=res)
        return {"dimension": len(vecteur), "resolution": res}
    finally:
        chemin.unlink(missing_ok=True)


@app.post("/predire")
async def predire(
    fichier: UploadFile = File(...),
    libelle_modele: str = Form(...),
    libelle_cible: str = Form("Genre de jeu"),
    resolution: int = Form(64),
):
    import tempfile

    cible = "mode" if libelle_cible.strip().lower().startswith("mode") else "genre"
    suffixe = Path(fichier.filename or "image.jpg").suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffixe) as temporaire:
        temporaire.write(await fichier.read())
        chemin = Path(temporaire.name)
    try:
        prediction = classifier_fichier_image(
            chemin,
            libelle_modele,
            cible=cible,
            resolution=resolution,
        )
        return {
            "cible": prediction.cible,
            "classe_id": prediction.classe_id,
            "classe_nom": prediction.classe_nom,
            "scores": prediction.scores,
            "dimension_entree": prediction.dimension_entree,
        }
    except FileNotFoundError as erreur:
        raise HTTPException(status_code=404, detail=str(erreur)) from erreur
    finally:
        chemin.unlink(missing_ok=True)


@app.get("/rapports/fichier")
def rapports_fichier(chemin: str):
    racine = racine_projet()
    cible = (racine / chemin).resolve()
    try:
        cible.relative_to(racine)
    except ValueError as erreur:
        raise HTTPException(status_code=400, detail="Chemin hors projet.") from erreur
    if not cible.is_file():
        raise HTTPException(status_code=404, detail="Fichier introuvable.")
    return FileResponse(cible)


@app.on_event("startup")
def _demarrage():
    reinitialiser_etat_serveur()
