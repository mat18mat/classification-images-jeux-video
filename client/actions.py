"""Actions métier du client PyQt (dataset, inférence, entraînement, comparaison)."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np

from api.config import DOSSIER_DATASETS, DOSSIER_RAPPORTS
from api.modeles import TypeModele
from api.registre_algorithmes import AlgorithmeMl, depuis_libelle_client, lister_algorithmes
from api.services.chargement import ResultatChargement, charger_dataset_depuis_chemin
from api.services.entrainement import ResultatEntrainement
from api.services.evaluation_jeu import (
    evaluer_avec_matrice_confusion,
    evaluer_modele_sur_test,
    evaluer_modele_sur_train,
    evaluer_tous_les_modeles_entraines,
    formater_rapport_comparatif,
    formater_rapport_evaluation,
)
from api.services.partition_jeu import libelle_jeu_test
from api.services.inference import PredictionImage
from api.services.rapport_entrainement import RapportEntrainement
from api.services.resume_entrainement import (
    formater_resultats_entrainement,
    regenerer_png_convergence,
)
from client.facade_api import ClientMl

__all__ = [
    "LigneComparaison",
    "ResultatActionEntrainement",
    "ResultatChargement",
    "ResultatComparaison",
    "ResultatExport",
    "ResultatInference",
    "charger_dataset",
    "comparer_modeles_sur_image",
    "entrainer_modele_selectionne",
    "entrainer_tous_les_modeles",
    "executer_meilleur_profil",
    "afficher_meilleurs_hyperparametres",
    "lancer_tous_cas_de_tests",
    "tester_modele_selectionne",
    "tester_tous_les_modeles",
    "exporter_comparaison_csv",
    "inferer_sur_image",
    "ouvrir_et_vectoriser",
    "racine_rapports_entrainement",
    "tirer_image_aleatoire",
]

def charger_dataset(
    client: ClientMl,
    chemin: Path,
    *,
    type_dataset: str = "Traité",
    libelle_cible: str = "Genre de jeu",
) -> ResultatChargement:
    resultat = charger_dataset_depuis_chemin(
        chemin,
        type_dataset=type_dataset,
        libelle_cible=libelle_cible,
        preparer_brut=client.preparer_depuis_brut,
        preparer_traite=client.preparer_depuis_traite,
        charger_npy=client.charger_dossier_npy,
        pointer_dossier=lambda d: (client.charger_dossier_jeu(d), d.resolve())[1],
    )
    if resultat.ok and resultat.dossier_jeu is not None:
        client.etat.dossier_jeu = resultat.dossier_jeu
        client.etat.dataset = resultat.dataset
        if resultat.cible:
            client.etat.cible = resultat.cible
    return resultat

@dataclass
class ResultatInference:
    ok: bool
    message: str
    chemin_image: Path | None = None
    prediction: PredictionImage | None = None


def _formater_prediction(prediction: PredictionImage) -> str:
    libelle_cible = "Genre" if prediction.cible == "genre" else "Mode"
    parties_scores = [f"{nom}={valeur:.4g}" for nom, valeur in prediction.scores.items()]
    texte_scores = ", ".join(parties_scores)
    message = (
        f"{prediction.modele.libelle_client} | {libelle_cible} → "
        f"{prediction.classe_nom} (id={prediction.classe_id})"
    )
    if texte_scores:
        message += f" | {texte_scores}"
    return message


def tirer_image_aleatoire(client: ClientMl) -> ResultatInference:
    try:
        tirage = client.image_aleatoire()
        if tirage is None:
            return ResultatInference(
                ok=False,
                message=(
                    "Aucun échantillon disponible. "
                    "Cliquez d'abord sur « Charger le jeu »."
                ),
            )
        chemin_image, _ = tirage
        if chemin_image.suffix.lower() == ".npy":
            message = (
                f"Échantillon vecteur prêt (#{chemin_image.stem}) — "
                "utilisez « Prédire » (pas d'aperçu image)."
            )
        else:
            message = f"Image prête : {chemin_image.name}"
        return ResultatInference(
            ok=True,
            message=message,
            chemin_image=chemin_image,
        )
    except Exception as erreur:
        return ResultatInference(ok=False, message=str(erreur))


def ouvrir_et_vectoriser(client: ClientMl, chemin_image: Path) -> ResultatInference:
    try:
        client.vectoriser_image(chemin_image)
        nombre_descripteurs = client.etat.dernier_vecteur.shape[0]
        return ResultatInference(
            ok=True,
            message=(
                f"Image vectorisée (redimensionner_image.py, {nombre_descripteurs} descripteurs)."
            ),
            chemin_image=chemin_image,
        )
    except Exception as erreur:
        return ResultatInference(ok=False, message=str(erreur))


def inferer_sur_image(
    client: ClientMl,
    libelle_modele: str,
    *,
    chemin_image: Path | None = None,
    vecteur: np.ndarray | None = None,
) -> ResultatInference:
    try:
        prediction = client.classifier(
            libelle_modele,
            chemin_image=chemin_image,
            vecteur=vecteur,
        )
        chemin = chemin_image or client.etat.derniere_image
        return ResultatInference(
            ok=True,
            message=_formater_prediction(prediction),
            chemin_image=chemin,
            prediction=prediction,
        )
    except FileNotFoundError as erreur:
        return ResultatInference(
            ok=False,
            message=(
                f"{erreur}. Entraînez d'abord le modèle « {libelle_modele} » "
                f"sur un dataset (bouton entraînement)."
            ),
        )
    except Exception as erreur:
        return ResultatInference(ok=False, message=str(erreur))

@dataclass
class LigneComparaison:
    libelle_modele: str
    prediction_ok: bool
    classe_nom: str
    classe_id: int | None
    detail: str


@dataclass
class ResultatComparaison:
    ok: bool
    message: str
    chemin_image: Path | None = None
    lignes: list[LigneComparaison] | None = None


def _modeles_pour_image() -> list[str]:
    libelles = []
    for algorithme in lister_algorithmes():
        if algorithme.adapté_inférence_image:
            libelles.append(algorithme.libelle_client)
    return libelles


def comparer_modeles_sur_image(
    client: ClientMl,
    chemin_image: Path,
) -> ResultatComparaison:
    try:
        resultat_vectorisation = ouvrir_et_vectoriser(client, chemin_image)
        if not resultat_vectorisation.ok:
            return ResultatComparaison(ok=False, message=resultat_vectorisation.message)

        libelles = _modeles_pour_image()
        if not libelles:
            return ResultatComparaison(
                ok=False,
                message="Aucun modèle ne supporte l'inférence sur une image isolée.",
            )

        lignes: list[LigneComparaison] = []
        for libelle in libelles:
            resultat = inferer_sur_image(
                client,
                libelle,
                chemin_image=chemin_image,
            )
            if resultat.ok and resultat.prediction is not None:
                prediction = resultat.prediction
                lignes.append(
                    LigneComparaison(
                        libelle_modele=libelle,
                        prediction_ok=True,
                        classe_nom=prediction.classe_nom,
                        classe_id=prediction.classe_id,
                        detail=resultat.message,
                    )
                )
            else:
                lignes.append(
                    LigneComparaison(
                        libelle_modele=libelle,
                        prediction_ok=False,
                        classe_nom="—",
                        classe_id=None,
                        detail=resultat.message,
                    )
                )

        nombre_ok = sum(1 for ligne in lignes if ligne.prediction_ok)
        message = (
            f"Comparaison sur {chemin_image.name} : "
            f"{nombre_ok}/{len(lignes)} modèle(s) ont répondu."
        )
        return ResultatComparaison(
            ok=True,
            message=message,
            chemin_image=chemin_image,
            lignes=lignes,
        )
    except Exception as erreur:
        return ResultatComparaison(ok=False, message=str(erreur))

@dataclass
class ResultatExport:
    ok: bool
    message: str
    chemin_fichier: Path | None = None


def exporter_comparaison_csv(
    lignes: list[LigneComparaison],
    chemin_destination: Path,
    *,
    chemin_image: Path | None = None,
    libelle_cible: str = "Genre de jeu",
) -> ResultatExport:
    if not lignes:
        return ResultatExport(ok=False, message="Rien à exporter : lancez d'abord une comparaison.")

    chemin_destination = chemin_destination.resolve()
    chemin_destination.parent.mkdir(parents=True, exist_ok=True)

    nom_image = chemin_image.name if chemin_image else ""
    horodatage = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with chemin_destination.open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier, delimiter=";")
        ecrivain.writerow(["horodatage", horodatage])
        ecrivain.writerow(["image", nom_image])
        ecrivain.writerow(["cible", libelle_cible])
        ecrivain.writerow([])
        ecrivain.writerow(["modele", "prediction", "classe_id", "statut", "detail"])
        for ligne in lignes:
            statut = "ok" if ligne.prediction_ok else "erreur"
            id_classe = "" if ligne.classe_id is None else ligne.classe_id
            ecrivain.writerow([
                ligne.libelle_modele,
                ligne.classe_nom,
                id_classe,
                statut,
                ligne.detail,
            ])

    return ResultatExport(
        ok=True,
        message=f"Résultats exportés : {chemin_destination}",
        chemin_fichier=chemin_destination,
    )

def racine_rapports_entrainement() -> Path:
    return DOSSIER_RAPPORTS


@dataclass
class ResultatActionEntrainement:
    ok: bool
    message: str
    metriques_texte: str = ""
    graphique: Path | None = None
    graphique_modele: Path | None = None
    dossier_rapport: Path | None = None


def _formater_affichage_entrainement(
    resultat: ResultatEntrainement,
    rapports: list[RapportEntrainement],
    *,
    dossier_jeu: Path | None = None,
    algorithme: AlgorithmeMl | None = None,
) -> str:
    dossier = dossier_jeu
    if dossier is None and resultat.execution.dossier_donnees is not None:
        dossier = Path(resultat.execution.dossier_donnees)
    return formater_resultats_entrainement(
        rapports,
        dossier_jeu=dossier,
        cible=resultat.cible,
        algorithme=algorithme,
    )


def _rafraichir_graphiques_rapports(
    rapports: list[RapportEntrainement],
    algorithme: AlgorithmeMl | None,
) -> None:
    for rapport in rapports:
        if algorithme is not None and rapport.algorithme.prefixe_resultats != algorithme.prefixe_resultats:
            continue
        png = regenerer_png_convergence(
            rapport.dossier_rapport,
            prefixe=rapport.algorithme.prefixe_resultats,
            libelle_algo=rapport.algorithme.libelle_client,
            meilleur_essai=rapport.meilleur_essai,
        )
        if png is not None:
            rapport.graphique_convergence = png


def _graphique_cas_de_test(resultat: ResultatEntrainement) -> Path | None:
    if not resultat.cas_de_test:
        return None
    chemin = resultat.cas_de_test.get("graphique_principal")
    if not chemin:
        return None
    fichier = Path(chemin)
    return fichier if fichier.is_file() else None


def _enrichir_message_cas_de_test(message: str, resultat: ResultatEntrainement) -> str:
    if not resultat.cas_de_test:
        return message
    numero = resultat.cas_de_test.get("numero", "?")
    identifiant = resultat.cas_de_test.get("identifiant", "?")
    dossier = resultat.cas_de_test.get("graphiques") or resultat.cas_de_test.get("dossier_sortie", "")
    return (
        f"{message}\nGraphiques cas de test {numero} « {identifiant} » : {dossier}"
    )


def _graphiques_depuis_rapports(
    rapports: list[RapportEntrainement],
    client: ClientMl,
    modele: AlgorithmeMl | None,
) -> tuple[Path | None, Path | None]:
    if rapports:
        rapport_conv = next(
            (r for r in rapports if r.graphique_convergence is not None),
            rapports[0],
        )
        convergence = rapport_conv.graphique_convergence
        vue_modele = rapport_conv.graphique_modele
        if modele is not None:
            for rapport in rapports:
                if rapport.algorithme.prefixe_resultats == modele.prefixe_resultats:
                    if rapport.graphique_convergence is not None:
                        convergence = rapport.graphique_convergence
                    if rapport.graphique_modele is not None:
                        vue_modele = rapport.graphique_modele
                    break
        if convergence is not None or vue_modele is not None:
            return convergence, vue_modele

    try:
        client.generer_graphiques()
    except Exception:
        pass
    if modele is not None:
        chemin = client.chemin_graphique(modele)
        return chemin, chemin
    modele_defaut = AlgorithmeMl.depuis_type_modele(TypeModele.CLASSIFICATION_LINEAIRE)
    chemin = client.chemin_graphique(modele_defaut)
    return chemin, chemin


def _verifier_binaire_pour_modele(binaires: dict[str, bool], modele: AlgorithmeMl) -> None:
    nom_executable = modele.executable_cpp
    if not binaires.get(nom_executable, False):
        raise FileNotFoundError(
            f"Binaire C++ manquant : cpp_lib/build/{nom_executable}\n"
            f"Compilez avec : cd cpp_lib/build && make {nom_executable}"
        )


def entrainer_modele_selectionne(
    client: ClientMl,
    libelle_modele: str,
) -> ResultatActionEntrainement:
    try:
        binaires = client.binaires_pret()
        algorithme = depuis_libelle_client(libelle_modele)
        _verifier_binaire_pour_modele(binaires, algorithme)

        resultat = client.entrainer(algorithme)
        rapports = resultat.rapports
        _rafraichir_graphiques_rapports(rapports, algorithme)
        dossier_jeu = client.etat.dossier_jeu
        metriques_texte = _formater_affichage_entrainement(
            resultat,
            rapports,
            dossier_jeu=dossier_jeu,
            algorithme=algorithme,
        )
        graphique_conv, graphique_modele = _graphiques_depuis_rapports(rapports, client, algorithme)
        graphique_cas = _graphique_cas_de_test(resultat)
        if graphique_cas is not None:
            graphique_modele = graphique_cas

        dossier_rapport = rapports[0].dossier_rapport if rapports else None
        message = _enrichir_message_cas_de_test(
            f"Entraînement {algorithme.libelle_client} terminé (C++).",
            resultat,
        )
        if dossier_rapport is not None:
            message += f"\nRapport : {dossier_rapport}"

        return ResultatActionEntrainement(
            ok=True,
            message=message,
            metriques_texte=metriques_texte,
            graphique=graphique_conv,
            graphique_modele=graphique_modele,
            dossier_rapport=dossier_rapport,
        )
    except Exception as erreur:
        return ResultatActionEntrainement(ok=False, message=str(erreur))


def entrainer_tous_les_modeles(client: ClientMl) -> ResultatActionEntrainement:
    try:
        binaires = client.binaires_pret()
        if not binaires.get("ml_runner", False):
            raise FileNotFoundError(
                "Binaire C++ manquant : cpp_lib/build/ml_runner\n"
                "Compilez avec : cd cpp_lib/build && make ml_runner"
            )
        resultat = client.entrainer_tous_les_modeles()
        rapports = resultat.rapports
        _rafraichir_graphiques_rapports(rapports, None)
        metriques_texte = _formater_affichage_entrainement(
            resultat,
            rapports,
            dossier_jeu=client.etat.dossier_jeu,
        )
        graphique_conv, graphique_modele = _graphiques_depuis_rapports(rapports, client, None)
        graphique_cas = _graphique_cas_de_test(resultat)
        if graphique_cas is not None:
            graphique_modele = graphique_cas

        dossier_rapports = racine_rapports_entrainement()
        message = _enrichir_message_cas_de_test(
            "Entraînement de tous les modèles terminé (ml_runner / C++).",
            resultat,
        )
        message += f"\nRapports : {dossier_rapports}"

        return ResultatActionEntrainement(
            ok=True,
            message=message,
            metriques_texte=metriques_texte,
            graphique=graphique_conv,
            graphique_modele=graphique_modele,
            dossier_rapport=dossier_rapports,
        )
    except Exception as erreur:
        return ResultatActionEntrainement(ok=False, message=str(erreur))


def _dossier_graphiques_test() -> Path:
    return DOSSIER_DATASETS / "sujet" / "graphiques" / "evaluation_test"


def tester_modele_selectionne(
    client: ClientMl,
    libelle_modele: str,
    libelle_partition: str | None = None,
) -> ResultatActionEntrainement:
    try:
        from api.services.meilleurs_hyperparametres import partition_depuis_libelle
        from api.services.partition_jeu import contexte_pilot, creer_partition_pilot
        from api.services.resolution_gameplay import charger_matrices_actives

        algorithme = depuis_libelle_client(libelle_modele)
        if algorithme.type_inférence not in ("lineaire", "msv", "pmc", "rbf", "knn"):
            raise ValueError(
                f"{libelle_modele} ne s'évalue pas sur le jeu de classification gameplay."
            )

        dossier_jeu = client.etat.dossier_jeu
        if dossier_jeu is None:
            raise RuntimeError("Aucun dataset chargé.")

        cible = client.etat.cible
        partition = (
            partition_depuis_libelle(libelle_partition)
            if libelle_partition
            else "test_20"
        )
        if partition == "cas_de_tests":
            return lancer_tous_cas_de_tests(client)

        dossier_graphiques = _dossier_graphiques_test() / str(cible)
        dossier_graphiques.mkdir(parents=True, exist_ok=True)

        if partition == "pilote_10":
            _, y_genre, _ = charger_matrices_actives()
            with contexte_pilot(True):
                creer_partition_pilot(dossier_jeu, y_genre)
                evaluation = evaluer_modele_sur_train(
                    dossier_jeu, algorithme, cible=cible
                )
            jeu_libelle = "pilote 10 % (train)"
        elif partition == "train_80":
            with contexte_pilot(False):
                evaluation = evaluer_modele_sur_train(
                    dossier_jeu, algorithme, cible=cible
                )
            jeu_libelle = "train 80 %"
        else:
            with contexte_pilot(False):
                evaluation = evaluer_modele_sur_test(
                    dossier_jeu, algorithme, cible=cible
                )
            jeu_libelle = libelle_jeu_test(dossier_jeu)

        confusion = None
        if evaluation.get("attendus") is not None and evaluation.get("predictions") is not None:
            from api.services.evaluation_jeu import _tracer_confusion

            confusion = _tracer_confusion(
                evaluation["attendus"],
                evaluation["predictions"],
                dossier_graphiques / f"confusion_{algorithme.prefixe_resultats}.png",
                f"{algorithme.libelle_client} — {jeu_libelle}",
            )

        metriques_texte = formater_rapport_evaluation(
            algorithme,
            evaluation,
            dossier_jeu=dossier_jeu,
        )
        message = (
            f"Test {algorithme.libelle_client} terminé sur {jeu_libelle} "
            f"({evaluation['nb_corrects']}/{evaluation['nb_echantillons']} corrects)."
        )
        return ResultatActionEntrainement(
            ok=True,
            message=message,
            metriques_texte=metriques_texte,
            graphique_modele=confusion,
        )
    except Exception as erreur:
        return ResultatActionEntrainement(ok=False, message=str(erreur))


def tester_tous_les_modeles(client: ClientMl) -> ResultatActionEntrainement:
    try:
        dossier_jeu = client.etat.dossier_jeu
        if dossier_jeu is None:
            raise RuntimeError("Aucun dataset chargé.")

        cible = client.etat.cible
        dossier_graphiques = _dossier_graphiques_test() / cible
        resultats, ignores, comparaison, confusion = evaluer_tous_les_modeles_entraines(
            dossier_jeu,
            cible=cible,
            dossier_graphiques=dossier_graphiques,
        )
        if not resultats:
            raise FileNotFoundError(
                "Aucun modèle entraîné trouvé. Lancez d'abord « Entraîner » ou "
                "« Entraîner tous les modèles »."
            )

        metriques_texte = formater_rapport_comparatif(
            resultats,
            dossier_jeu=dossier_jeu,
            ignores=ignores,
        )
        jeu = libelle_jeu_test(dossier_jeu)
        message = f"Comparaison terminée sur le {jeu} ({len(resultats)} modèle(s) évalué(s))."
        return ResultatActionEntrainement(
            ok=True,
            message=message,
            metriques_texte=metriques_texte,
            graphique=comparaison,
            graphique_modele=confusion,
        )
    except Exception as erreur:
        return ResultatActionEntrainement(ok=False, message=str(erreur))


def lancer_tous_cas_de_tests(client: ClientMl) -> ResultatActionEntrainement:
    try:
        binaires = client.binaires_pret()
        if not binaires.get("ml_runner", False):
            raise FileNotFoundError(
                "Binaire C++ manquant : cpp_lib/build/ml_runner\n"
                "Compilez avec : cd cpp_lib/build && make ml_runner"
            )
        synthese = client.executer_cas_de_tests()
        nb_cas = synthese.get("nb_cas", 0)
        erreurs = synthese.get("erreurs", [])
        index = synthese.get("index", "")
        lignes = [f"Cas de tests : {nb_cas}/12 exécutés.", f"Synthèse : {index}"]
        if erreurs:
            lignes.append("Erreurs :")
            lignes.extend(f"  - {e}" for e in erreurs)
        cas_liste = synthese.get("cas", [])
        if cas_liste:
            lignes.append("")
            lignes.append("Métriques principales :")
            for entree in cas_liste:
                ident = entree.get("identifiant", "?")
                metriques = entree.get("metriques", {})
                parties = []
                for cle in (
                    "classification_lineaire.taux_erreur",
                    "msv.precision",
                    "regression_lineaire.mse",
                    "rbf.mse",
                    "pmc_tanh.precision_pmc",
                ):
                    if cle in metriques:
                        parties.append(f"{cle.split('.')[-1]}={metriques[cle]}")
                lignes.append(f"  {ident}: " + ", ".join(parties))
        graphique = None
        if cas_liste:
            chemin = cas_liste[0].get("graphique_principal")
            if chemin and Path(chemin).is_file():
                graphique = Path(chemin)
        return ResultatActionEntrainement(
            ok=len(erreurs) == 0,
            message=synthese.get("message", "Cas de tests terminés."),
            metriques_texte="\n".join(lignes),
            graphique=graphique,
            graphique_modele=graphique,
        )
    except Exception as erreur:
        return ResultatActionEntrainement(ok=False, message=str(erreur))


def afficher_meilleurs_hyperparametres(
    client: ClientMl,
    *,
    cible: str | None = None,
) -> ResultatActionEntrainement:
    """Charge le registre et affiche les meilleurs profils pour la cible choisie."""
    from api.services.meilleurs_hyperparametres import (
        DOSSIER_GRAPH_FINAL,
        charger_registre,
        resume_registre_texte,
    )

    try:
        charger_registre(reconstruire_si_absent=True)
        cible_eff = (cible or client.etat.cible or "genre").strip().lower()
        if cible_eff not in ("genre", "mode"):
            cible_eff = "genre"
        client.etat.cible = cible_eff  # type: ignore[assignment]
        texte = resume_registre_texte(cible_eff)  # type: ignore[arg-type]
        graph = DOSSIER_GRAPH_FINAL / (
            "comparaison_finale_genre_train_test.png"
            if cible_eff == "genre"
            else "comparaison_finale_train_test.png"
        )
        if not graph.is_file():
            alt = DOSSIER_GRAPH_FINAL / "comparaison_finale_mode_train_test.png"
            if cible_eff == "mode" and alt.is_file():
                graph = alt
        return ResultatActionEntrainement(
            ok=True,
            message=f"Meilleurs HP — {cible_eff} ({FICHIER_REGISTRE_nom()}).",
            metriques_texte=texte,
            graphique=graph if graph.is_file() else None,
            graphique_modele=graph if graph.is_file() else None,
        )
    except Exception as erreur:
        return ResultatActionEntrainement(ok=False, message=str(erreur))


def FICHIER_REGISTRE_nom() -> str:
    from api.services.meilleurs_hyperparametres import FICHIER_REGISTRE

    return str(FICHIER_REGISTRE)


def executer_meilleur_profil(
    client: ClientMl,
    libelle_modele: str,
    libelle_partition: str,
    *,
    reentrainer: bool = True,
    cible: str | None = None,
) -> ResultatActionEntrainement:
    """
    Applique le meilleur profil d'optimisation (genre ou mode), entraîne si besoin,
    puis évalue selon la partition choisie (pilote 10 %, train 80 %, test 20 %, cas de tests).
    """
    from api.services.evaluation_jeu import (
        evaluer_modele_sur_test,
        evaluer_modele_sur_train,
        formater_rapport_evaluation,
    )
    from api.services.meilleurs_hyperparametres import (
        DOSSIER_GRAPH_FINAL,
        appliquer_profil_et_compiler,
        formater_profil_lisible,
        obtenir_meilleur_depuis_libelle,
        partition_depuis_libelle,
        synchroniser_profil_apres_entrainement,
    )
    from api.services.partition_jeu import (
        contexte_pilot,
        creer_partition_pilot,
    )
    from api.services.resolution_gameplay import charger_matrices_actives

    try:
        algorithme = depuis_libelle_client(libelle_modele)
        if algorithme.identifiant not in (
            "classification_lineaire",
            "msv",
            "rbf",
            "pmc_tanh",
            "algorithme_personnalise",
        ):
            raise ValueError(
                f"Pas de meilleurs hyperparamètres enregistrés pour « {libelle_modele} » "
                "(PMC ReLU/sigmoïde et régression exclus de la campagne)."
            )

        cible_eff = (cible or client.etat.cible or "genre").strip().lower()
        if cible_eff not in ("genre", "mode"):
            cible_eff = "genre"
        client.etat.cible = cible_eff  # type: ignore[assignment]
        info = obtenir_meilleur_depuis_libelle(libelle_modele, cible_eff)  # type: ignore[arg-type]
        if info is None:
            raise FileNotFoundError(
                f"Aucun meilleur profil pour {libelle_modele} / {cible_eff}. "
                "Registre : docs/metriques/registre/meilleurs_hyperparametres.json"
            )

        partition = partition_depuis_libelle(libelle_partition)
        if partition == "cas_de_tests":
            return lancer_tous_cas_de_tests(client)

        dossier_jeu = client.etat.dossier_jeu
        if dossier_jeu is None:
            raise RuntimeError("Chargez d'abord le dataset (sujet/brute).")

        profil = info["profil"]
        lignes = [
            f"Cible : {cible_eff}",
            f"Algorithme : {info['libelle']}",
            f"Meilleure itération journal : {info['iteration']}",
            f"Référence optimisation — train {100 * float(info['train_accuracy']):.1f} % "
            f"/ test {100 * float(info['test_accuracy']):.1f} %",
            f"Hyperparamètres : {formater_profil_lisible(profil, info['identifiant'])}",
            f"Partition client : {libelle_partition}",
            "",
        ]

        if reentrainer:
            lignes.append("Injection du tuning C++ + recompilation…")
            appliquer_profil_et_compiler(algorithme, profil)

            if partition == "pilote_10":
                _, y_genre, _ = charger_matrices_actives()
                with contexte_pilot(True):
                    resume = creer_partition_pilot(dossier_jeu, y_genre)
                    lignes.append(
                        f"Pilote : {resume.nb_train} exemples pour l'entraînement "
                        f"({100 * resume.fraction_pilot_effective:.1f} % du dataset)."
                    )
                    resultat = client.entrainer(algorithme)
            else:
                with contexte_pilot(False):
                    resultat = client.entrainer(algorithme)

            synchroniser_profil_apres_entrainement(algorithme, cible_eff, profil)  # type: ignore[arg-type]
            rapports = resultat.rapports
            _rafraichir_graphiques_rapports(rapports, algorithme)
            graphique_conv, graphique_modele = _graphiques_depuis_rapports(
                rapports, client, algorithme
            )
            lignes.append(
                f"Entraînement terminé (code {resultat.execution.code_retour})."
            )
        else:
            graphique_conv = None
            graphique_modele = None
            lignes.append("Réentraînement désactivé — évaluation des poids déjà présents.")

        # Évaluation selon partition
        if partition == "pilote_10":
            with contexte_pilot(True):
                evaluation = evaluer_modele_sur_train(dossier_jeu, algorithme, cible=cible_eff)
            jeu_libelle = "pilote 10 % (train intégral)"
        elif partition == "train_80":
            with contexte_pilot(False):
                evaluation = evaluer_modele_sur_train(dossier_jeu, algorithme, cible=cible_eff)
            jeu_libelle = "train 80 %"
        else:  # test_20
            with contexte_pilot(False):
                evaluation = evaluer_modele_sur_test(dossier_jeu, algorithme, cible=cible_eff)
            jeu_libelle = "test 20 %"

        rapport_eval = formater_rapport_evaluation(
            algorithme, evaluation, dossier_jeu=dossier_jeu
        )
        lignes.extend(
            [
                "",
                f"=== Métriques sur {jeu_libelle} ===",
                f"Accuracy : {100 * float(evaluation.get('precision_globale', 0)):.1f} % "
                f"({evaluation.get('nb_corrects', 0)}/{evaluation.get('nb_echantillons', 0)})",
                "",
                rapport_eval,
            ]
        )

        # Graphique comparaison finale de la cible
        graph_cmp = DOSSIER_GRAPH_FINAL / (
            "comparaison_finale_genre_train_test.png"
            if cible_eff == "genre"
            else "comparaison_finale_train_test.png"
        )
        if cible_eff == "mode" and not graph_cmp.is_file():
            alt = DOSSIER_GRAPH_FINAL / "comparaison_finale_mode_train_test.png"
            if alt.is_file():
                graph_cmp = alt
        courbe = Path(info["courbe_csv"]) if info.get("courbe_csv") else None
        if graphique_conv is None and courbe and courbe.is_file():
            # Convertir la courbe d'optimisation CSV → PNG affichable dans le client
            import shutil

            from api.services.resume_entrainement import regenerer_png_convergence

            dossier_tmp = DOSSIER_GRAPH_FINAL / "courbes_optimisation" / cible_eff / info["identifiant"]
            dossier_tmp.mkdir(parents=True, exist_ok=True)
            shutil.copy2(courbe, dossier_tmp / "courbe.csv")
            png_opt = regenerer_png_convergence(
                dossier_tmp,
                prefixe=info["identifiant"],
                libelle_algo=info["libelle"],
            )
            graphique_conv = png_opt if png_opt is not None else courbe
        if graphique_modele is None and graph_cmp.is_file():
            graphique_modele = graph_cmp

        return ResultatActionEntrainement(
            ok=True,
            message=(
                f"Meilleur profil {info['libelle']} ({cible_eff}) appliqué — "
                f"{jeu_libelle} : {100 * float(evaluation.get('precision_globale', 0)):.1f} %"
            ),
            metriques_texte="\n".join(lignes),
            graphique=graphique_conv,
            graphique_modele=graphique_modele if graphique_modele else (graph_cmp if graph_cmp.is_file() else None),
        )
    except Exception as erreur:
        return ResultatActionEntrainement(ok=False, message=str(erreur))
