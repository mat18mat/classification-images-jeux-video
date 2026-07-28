"""Évaluation des modèles sur le jeu de test (partition 80/20)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import confusion_matrix

from api.cpp.inference import classifier_vecteur
from api.cpp.resultats import chemin_modele_pmc_rbf, chemin_poids
from api.registre_algorithmes import AlgorithmeMl, lister_algorithmes
from api.services.modeles_cible import dossier_resultats_pour_cible
from api.services.partition_jeu import assurer_partition, libelle_jeu_test, mode_pilot_actif
from api.services.resolution_gameplay import charger_matrices_resolution, lire_resolution_active

CibleClassification = str


def modele_entraine(algorithme: AlgorithmeMl, *, cible: CibleClassification = "genre") -> bool:
    dossier = dossier_resultats_pour_cible(cible)
    if algorithme.type_inférence in ("lineaire", "msv"):
        if chemin_poids(algorithme, dossier) is not None:
            return True
        from api.config import DOSSIER_RESULTATS

        return chemin_poids(algorithme, DOSSIER_RESULTATS) is not None
    if algorithme.type_inférence in ("pmc", "rbf", "knn"):
        if chemin_modele_pmc_rbf(algorithme, dossier) is not None:
            return True
        from api.config import DOSSIER_RESULTATS

        return chemin_modele_pmc_rbf(algorithme, DOSSIER_RESULTATS) is not None
    return False


def _etiquettes_cible(cible: str, y_genre: np.ndarray, y_mode: np.ndarray) -> np.ndarray:
    return y_genre if cible == "genre" else y_mode


def evaluer_modele_sur_test(
    dossier_jeu: Path,
    algorithme: AlgorithmeMl,
    *,
    cible: CibleClassification = "genre",
) -> dict:
    return _evaluer_modele_sur_indices(
        dossier_jeu,
        algorithme,
        cible=cible,
        jeu="test",
    )


def evaluer_modele_sur_train(
    dossier_jeu: Path,
    algorithme: AlgorithmeMl,
    *,
    cible: CibleClassification = "genre",
) -> dict:
    return _evaluer_modele_sur_indices(
        dossier_jeu,
        algorithme,
        cible=cible,
        jeu="train",
    )


def _evaluer_modele_sur_indices(
    dossier_jeu: Path,
    algorithme: AlgorithmeMl,
    *,
    cible: CibleClassification,
    jeu: str,
) -> dict:
    resolution = lire_resolution_active()
    x, y_genre, y_mode = charger_matrices_resolution(dossier_jeu, resolution)
    indices_train, indices_test = assurer_partition(dossier_jeu, y_genre)
    indices = indices_train if jeu == "train" else indices_test
    y = _etiquettes_cible(cible, y_genre, y_mode)

    corrects = 0
    predictions: list[int] = []
    attendus: list[int] = []
    for indice in indices:
        vecteur = np.asarray(x[indice], dtype=np.float64)
        try:
            prediction = classifier_vecteur(vecteur, algorithme.libelle_client, cible=cible)
            predictions.append(prediction.classe_id)
            attendus.append(int(y[indice]))
            if prediction.classe_id == int(y[indice]):
                corrects += 1
        except (FileNotFoundError, ValueError):
            predictions.append(-1)
            attendus.append(int(y[indice]))

    nb = len(indices)
    precision = corrects / nb if nb else 0.0
    libelle_jeu = (
        "pilote (sans jeu test)"
        if mode_pilot_actif() and jeu == "test"
        else ("train (80 %)" if jeu == "train" else "test (20 %)")
    )
    return {
        "nb_echantillons": nb,
        "nb_corrects": corrects,
        "precision_globale": precision,
        "taux_erreur": 1.0 - precision,
        "par_classe": {},
        "cible": cible,
        "jeu_evaluation": libelle_jeu,
        "predictions": predictions,
        "attendus": attendus,
    }


def _tracer_confusion(attendus: list[int], predictions: list[int], destination: Path, titre: str) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    labels = sorted(set(attendus) | set(predictions))
    matrice = confusion_matrix(attendus, predictions, labels=labels)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.imshow(matrice, cmap="Blues")
    ax.set_title(titre)
    ax.set_xlabel("prédit")
    ax.set_ylabel("réel")
    fig.tight_layout()
    fig.savefig(destination, dpi=100)
    plt.close(fig)
    return destination


def evaluer_avec_matrice_confusion(
    dossier_jeu: Path,
    algorithme: AlgorithmeMl,
    *,
    cible: CibleClassification = "genre",
    dossier_graphiques: Path | None = None,
) -> tuple[dict, Path | None]:
    evaluation = evaluer_modele_sur_test(dossier_jeu, algorithme, cible=cible)
    png = None
    if dossier_graphiques is not None:
        chemin = dossier_graphiques / f"confusion_{algorithme.prefixe_resultats}.png"
        png = _tracer_confusion(
            evaluation["attendus"],
            evaluation["predictions"],
            chemin,
            algorithme.libelle_client,
        )
    return evaluation, png


def formater_rapport_evaluation(
    algorithme: AlgorithmeMl,
    evaluation: dict,
    *,
    dossier_jeu: Path | None = None,
) -> str:
    precision_pct = evaluation["precision_globale"] * 100
    lignes = [
        f"Évaluation — {algorithme.libelle_client}",
        f"  Échantillons : {evaluation['nb_echantillons']}",
        f"  Corrects : {evaluation['nb_corrects']}",
        f"  Précision globale : {precision_pct:.2f} %",
        f"  Taux d'erreur : {evaluation['taux_erreur'] * 100:.2f} %",
        f"  Jeu : {evaluation.get('jeu_evaluation', 'test')}",
    ]
    if dossier_jeu is not None:
        lignes.insert(1, f"  Dossier : {dossier_jeu}")
    return "\n".join(lignes)


def formater_rapport_comparatif(
    resultats: list[tuple[AlgorithmeMl, dict]],
    *,
    dossier_jeu: Path | None = None,
    ignores: list[str] | None = None,
) -> str:
    if not resultats:
        lignes = ["Aucun modèle évalué."]
        if ignores:
            lignes.append("Modèles ignorés : " + ", ".join(ignores))
        return "\n".join(lignes)

    lignes = ["Comparaison des modèles", ""]
    if dossier_jeu is not None:
        lignes.append(f"Jeu : {libelle_jeu_test(dossier_jeu)}")
    for algorithme, evaluation in sorted(
        resultats,
        key=lambda paire: paire[1]["precision_globale"],
        reverse=True,
    ):
        lignes.append(
            f"  {algorithme.libelle_client} : "
            f"{evaluation['precision_globale'] * 100:.2f} % "
            f"({evaluation['nb_corrects']}/{evaluation['nb_echantillons']})"
        )
    if ignores:
        lignes.append("")
        lignes.append("Ignorés : " + ", ".join(ignores))
    return "\n".join(lignes)


def evaluer_tous_les_modeles_entraines(
    dossier_jeu: Path,
    *,
    cible: CibleClassification = "genre",
    dossier_graphiques: Path | None = None,
) -> tuple[list[tuple[AlgorithmeMl, dict]], list[str], Path | None, Path | None]:
    resultats: list[tuple[AlgorithmeMl, dict]] = []
    ignores: list[str] = []
    for algorithme in lister_algorithmes():
        if algorithme.type_inférence not in ("lineaire", "msv", "pmc", "rbf", "knn"):
            ignores.append(algorithme.libelle_client)
            continue
        if not modele_entraine(algorithme, cible=cible):
            ignores.append(algorithme.libelle_client)
            continue
        evaluation = evaluer_modele_sur_test(dossier_jeu, algorithme, cible=cible)
        resultats.append((algorithme, evaluation))

    comparaison = None
    confusion = None
    if dossier_graphiques is not None and resultats:
        dossier_graphiques.mkdir(parents=True, exist_ok=True)
        fig, ax = plt.subplots(figsize=(8, 4))
        noms = [a.libelle_client for a, _ in resultats]
        scores = [e["precision_globale"] for _, e in resultats]
        ax.barh(noms, scores)
        ax.set_xlim(0, 1)
        ax.set_xlabel("précision")
        ax.set_title("Comparaison des modèles")
        fig.tight_layout()
        comparaison = dossier_graphiques / "comparaison_modeles.png"
        fig.savefig(comparaison, dpi=100)
        plt.close(fig)

        meilleur_algo, meilleur_eval = max(resultats, key=lambda paire: paire[1]["precision_globale"])
        confusion = _tracer_confusion(
            meilleur_eval["attendus"],
            meilleur_eval["predictions"],
            dossier_graphiques / f"confusion_{meilleur_algo.prefixe_resultats}.png",
            meilleur_algo.libelle_client,
        )

    return resultats, ignores, comparaison, confusion
