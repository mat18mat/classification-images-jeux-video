"""Graphiques Matplotlib pour le dataset gameplay."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from api.config import DOSSIER_DATASETS, DOSSIER_SUJET_BRUTE
from api.cpp.resultats import lire_metrics_csv
from api.images.vectorisation_sujet import ID_VERS_GENRE, ID_VERS_MODE
from api.registre_algorithmes import lister_algorithmes
from api.services.modeles_cible import dossier_resultats_pour_cible
from api.services.partition_jeu import assurer_partition
from api.services.resolution_gameplay import charger_matrices_resolution, lire_resolution_active


def _lire_courbe(chemin: Path) -> tuple[list[int], list[float], list[float], str | None]:
    from api.services.rapport_entrainement import lire_courbe_csv

    return lire_courbe_csv(chemin)


def _score_depuis_metriques(metriques: dict[str, float]) -> float | None:
    if "precision" in metriques:
        return float(metriques["precision"])
    if "taux_erreur" in metriques:
        return 1.0 - float(metriques["taux_erreur"])
    if "mse" in metriques:
        return -float(metriques["mse"])
    return None


def generer_graphiques_biasing_gameplay(
    dossier_jeu: Path | None = None,
    dossier_sortie: Path | None = None,
) -> list[Path]:
    """Graphiques sous/sur-apprentissage pour genre et mode."""
    from api.services.analyse_biasing import generer_graphiques_biasing

    jeu = dossier_jeu or DOSSIER_SUJET_BRUTE
    produits: list[Path] = []
    for cible in ("genre", "mode"):
        produits.extend(
            generer_graphiques_biasing(
                jeu,
                cible=cible,
                dossier_sortie=(dossier_sortie / cible / "biasing") if dossier_sortie else None,
            )
        )
    return produits


def generer_graphiques_gameplay(dossier_sortie: Path | None = None) -> list[Path]:
    sortie = dossier_sortie or (DOSSIER_DATASETS / "sujet" / "graphiques")
    sortie.mkdir(parents=True, exist_ok=True)
    produits: list[Path] = []

    resolution = lire_resolution_active()
    x, y_genre, y_mode = charger_matrices_resolution(DOSSIER_SUJET_BRUTE, resolution)

    fig, ax = plt.subplots(figsize=(6, 4))
    unique, counts = np.unique(y_genre, return_counts=True)
    ax.bar([str(v) for v in unique], counts)
    ax.set_title("Distribution classes (genre)")
    chemin_dist = sortie / "distribution_classes.png"
    fig.tight_layout()
    fig.savefig(chemin_dist, dpi=100)
    plt.close(fig)
    produits.append(chemin_dist)

    for cible, etiquettes in (("genre", y_genre), ("mode", y_mode)):
        dossier_cible = sortie / cible
        dossier_cible.mkdir(parents=True, exist_ok=True)
        dossier_resultats = dossier_resultats_pour_cible(cible)

        scores = []
        noms = []
        for algorithme in lister_algorithmes():
            if algorithme.type_inférence not in ("lineaire", "msv", "pmc", "rbf", "knn"):
                continue
            metriques = lire_metrics_csv(dossier_resultats / f"{algorithme.prefixe_resultats}_metrics.csv")
            score = _score_depuis_metriques(metriques)
            if score is None:
                continue
            scores.append(score)
            noms.append(algorithme.libelle_client)

        if scores:
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.barh(noms, scores)
            ax.set_xlim(0, 1)
            chemin_cmp = dossier_cible / "comparaison_modeles.png"
            fig.tight_layout()
            fig.savefig(chemin_cmp, dpi=100)
            plt.close(fig)
            produits.append(chemin_cmp)

        courbe = dossier_resultats / "msv_courbe.csv"
        etapes, pertes, _, _ = _lire_courbe(courbe)
        if etapes:
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.plot(etapes, pertes)
            chemin_conv = dossier_cible / "convergence_msv.png"
            fig.tight_layout()
            fig.savefig(chemin_conv, dpi=100)
            plt.close(fig)
            produits.append(chemin_conv)

        _, indices_test = assurer_partition(DOSSIER_SUJET_BRUTE, y_genre)
        from api.services.evaluation_jeu import evaluer_modele_sur_test

        libelles = ID_VERS_GENRE if cible == "genre" else ID_VERS_MODE
        algorithme_msv = next(
            (a for a in lister_algorithmes() if a.prefixe_resultats == "msv"),
            None,
        )
        if algorithme_msv is not None:
            try:
                evaluation = evaluer_modele_sur_test(
                    DOSSIER_SUJET_BRUTE,
                    algorithme_msv,
                    cible=cible,
                )
                from sklearn.metrics import confusion_matrix

                labels = sorted(set(evaluation["attendus"]) | set(evaluation["predictions"]) - {-1})
                matrice = confusion_matrix(
                    evaluation["attendus"],
                    evaluation["predictions"],
                    labels=labels,
                )
                noms = [libelles.get(v, str(v)) for v in labels]
                fig, ax = plt.subplots(figsize=(4.5, 4))
                ax.imshow(matrice, cmap="Blues")
                ax.set_xticks(range(len(labels)), noms, rotation=30, ha="right")
                ax.set_yticks(range(len(labels)), noms)
                ax.set_title("MSV — jeu de test 20 %")
                chemin_conf = dossier_cible / "confusion_msv.png"
                fig.tight_layout()
                fig.savefig(chemin_conf, dpi=100)
                plt.close(fig)
                produits.append(chemin_conf)
            except (FileNotFoundError, ValueError):
                pass

    produits.extend(generer_graphiques_biasing_gameplay(DOSSIER_SUJET_BRUTE, dossier_sortie=sortie))

    return produits


def main() -> int:
    chemins = generer_graphiques_gameplay()
    print(f"{len(chemins)} graphique(s) généré(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
