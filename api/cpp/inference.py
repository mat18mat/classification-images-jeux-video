"""Prédiction image/vecteur depuis les modèles CSV exportés par le C++."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from api.cpp.uno_contre_tous import charger_poids_multi_classes, predire_un_contre_tous
from api.cpp.pmc_inference import predire_pmc_simple
from api.cpp.knn_inference import predire_knn_simple
from api.cpp.rbf_inference import predire_rbf_simple
from api.cpp.resultats import chemin_modele_pmc_rbf, chemin_poids, lire_parametres_csv, lire_poids_csv
from api.donnees.csv_fusion import NOMBRE_CLASSES_GENRE
from api.images.vectorisation_sujet import ID_VERS_GENRE, ID_VERS_MODE
from api.registre_algorithmes import AlgorithmeMl, depuis_libelle_client
from api.services.modeles_cible import dossier_resultats_pour_cible

CibleClassification = str


@dataclass
class PredictionImage:
    modele: AlgorithmeMl
    cible: str
    classe_id: int
    classe_nom: str
    scores: dict[str, float]
    dimension_entree: int


def _noms_classes(cible: str) -> list[str]:
    if cible == "mode":
        return [ID_VERS_MODE[i] for i in sorted(ID_VERS_MODE)]
    return [ID_VERS_GENRE[i] for i in range(NOMBRE_CLASSES_GENRE)]


def _normaliser_l2(vecteur: np.ndarray) -> np.ndarray:
    norme = float(np.linalg.norm(vecteur))
    if norme <= 1e-12:
        return vecteur
    return vecteur / norme


def _lire_normalisation_l2(algorithme: AlgorithmeMl, dossier: Path) -> bool:
    chemin = dossier / f"{algorithme.prefixe_resultats}_parametres.csv"
    params = lire_parametres_csv(chemin)
    if "normalisation_l2" in params:
        return params["normalisation_l2"] >= 0.5
    profil_path = dossier / f"{algorithme.prefixe_resultats}_profil.json"
    if profil_path.is_file():
        import json

        profil = json.loads(profil_path.read_text(encoding="utf-8"))
        if algorithme.type_inférence == "rbf":
            return bool(profil.get("rbf_normalisation_l2", False))
        if algorithme.type_inférence == "knn":
            return not bool(profil.get("desactiver_norm_knn", False))
        return bool(profil.get("linear_normalisation_l2", False))
    return False


def _predire_binaire_avec_biais(
    vecteur: np.ndarray,
    poids_avec_biais: np.ndarray,
    noms: list[str],
) -> tuple[int, str, dict[str, float]]:
    """SVM / linéaire binaire (±1) : score = w·[1, x], classe 0 si score >= 0."""
    x_aug = np.concatenate(([1.0], vecteur))
    if len(poids_avec_biais) != len(x_aug):
        raise ValueError(
            f"Poids binaire incompatibles : {len(poids_avec_biais)} vs {len(x_aug)}"
        )
    score = float(np.dot(poids_avec_biais, x_aug))
    # Mode gameplay : +1 = classe 0 (Solo), -1 = classe 1 (Multijoueur).
    classe_id = 0 if score >= 0.0 else 1
    nom = noms[classe_id] if classe_id < len(noms) else str(classe_id)
    scores = {noms[i] if i < len(noms) else str(i): (score if i == classe_id else -score)
              for i in range(len(noms))}
    return classe_id, nom, scores


def classifier_vecteur(
    vecteur: np.ndarray,
    libelle_modele: str,
    *,
    cible: CibleClassification = "genre",
) -> PredictionImage:
    algorithme = depuis_libelle_client(libelle_modele)
    vecteur = np.asarray(vecteur, dtype=np.float64).ravel()
    dossier = dossier_resultats_pour_cible(cible)
    noms = _noms_classes(cible)
    nb_classes = len(noms)

    if algorithme.type_inférence in ("lineaire", "msv"):
        chemin = chemin_poids(algorithme, dossier)
        if chemin is None:
            raise FileNotFoundError(
                f"Modèle non entraîné : {dossier / (algorithme.fichier_modele_persistant or '')}"
            )
        if _lire_normalisation_l2(algorithme, dossier):
            vecteur = _normaliser_l2(vecteur)

        poids_plats = np.asarray(lire_poids_csv(chemin), dtype=np.float64)
        dim_attendue = len(vecteur)
        chemin_ovr = dossier / f"{algorithme.prefixe_resultats}_ovr_poids.csv"
        if chemin_ovr.is_file():
            poids = charger_poids_multi_classes(str(chemin_ovr), nb_classes, dim_attendue)
            if poids:
                classe_id, classe_nom, scores = predire_un_contre_tous(vecteur, poids, noms)
            else:
                raise FileNotFoundError(f"Poids OVR illisibles : {chemin_ovr}")
        elif len(poids_plats) == dim_attendue + 1:
            classe_id, classe_nom, scores = _predire_binaire_avec_biais(
                vecteur, poids_plats, noms
            )
        else:
            poids = charger_poids_multi_classes(str(chemin), nb_classes, dim_attendue)
            if poids:
                classe_id, classe_nom, scores = predire_un_contre_tous(vecteur, poids, noms)
            elif len(poids_plats) >= dim_attendue + 1:
                classe_id, classe_nom, scores = _predire_binaire_avec_biais(
                    vecteur, poids_plats[: dim_attendue + 1], noms
                )
            else:
                raise FileNotFoundError(f"Poids illisibles : {chemin}")
    elif algorithme.type_inférence == "pmc":
        chemin = chemin_modele_pmc_rbf(algorithme, dossier)
        if chemin is None:
            raise FileNotFoundError(f"Modèle PMC absent pour {algorithme.libelle_client}")
        classe_id, classe_nom, scores = predire_pmc_simple(vecteur, chemin, noms)
    elif algorithme.type_inférence == "rbf":
        chemin = chemin_modele_pmc_rbf(algorithme, dossier)
        if chemin is None:
            raise FileNotFoundError(f"Modèle RBF absent pour {algorithme.libelle_client}")
        if _lire_normalisation_l2(algorithme, dossier):
            vecteur = _normaliser_l2(vecteur)
        classe_id, classe_nom, scores = predire_rbf_simple(vecteur, chemin, noms)
    elif algorithme.type_inférence == "knn":
        chemin = chemin_modele_pmc_rbf(algorithme, dossier)
        if chemin is None:
            raise FileNotFoundError(f"Modèle k-NN absent pour {algorithme.libelle_client}")
        classe_id, classe_nom, scores = predire_knn_simple(vecteur, chemin, noms)
    else:
        raise ValueError(f"Inférence non supportée pour {algorithme.libelle_client}")

    return PredictionImage(
        modele=algorithme,
        cible=cible,
        classe_id=classe_id,
        classe_nom=classe_nom,
        scores=scores,
        dimension_entree=len(vecteur),
    )


def classifier_fichier_image(
    chemin: Path,
    libelle_modele: str,
    *,
    cible: CibleClassification = "genre",
    resolution: int | None = None,
) -> PredictionImage:
    from api.images.vectorisation import image_vers_vecteur_ml
    from api.services.resolution_gameplay import lire_resolution_active

    res = resolution if resolution is not None else lire_resolution_active()
    vecteur = image_vers_vecteur_ml(chemin, resolution=res)
    return classifier_vecteur(vecteur, libelle_modele, cible=cible)
