"""Graphiques Matplotlib : sous-apprentissage, sur-apprentissage, écart train/test."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from api.cpp.resultats import lire_metrics_csv
from api.registre_algorithmes import AlgorithmeMl, lister_algorithmes
from api.services.evaluation_jeu import evaluer_modele_sur_test, evaluer_modele_sur_train, modele_entraine
from api.services.modeles_cible import dossier_resultats_pour_cible
from api.services.rapport_entrainement import lire_courbe_csv
from api.services.partition_jeu import libelle_jeu_test

CibleClassification = str

_DPI = 120
_SEUILS = {
    "sous_apprentissage": 0.55,
    "bon_equilibre_bas": 0.55,
    "bon_equilibre_haut": 0.85,
}


def _score_train(metriques: dict[str, float]) -> float | None:
    if "precision" in metriques:
        return float(metriques["precision"])
    if "precision_pmc" in metriques:
        return float(metriques["precision_pmc"])
    if "taux_erreur" in metriques:
        return 1.0 - float(metriques["taux_erreur"])
    return None


def _diagnostic(train: float | None, test: float | None) -> str:
    if train is None or test is None:
        return "données insuffisantes"
    ecart = train - test
    if train < _SEUILS["sous_apprentissage"] and test < _SEUILS["sous_apprentissage"]:
        return "sous-apprentissage (biais élevé — modèle trop simple ou données insuffisantes)"
    if ecart > 0.15 and train >= _SEUILS["bon_equilibre_haut"]:
        return "sur-apprentissage probable (train >> test)"
    if abs(ecart) <= 0.10:
        return "bon équilibre biais/variance"
    if train > test:
        return "léger sur-apprentissage (écart train-test modéré)"
    return "généralisation correcte (test ≥ train)"


def collecter_scores_train_test(
    dossier_jeu: Path,
    *,
    cible: CibleClassification = "genre",
) -> list[dict]:
    """Scores train (métriques C++) et test (évaluation Python) par algorithme."""
    dossier_resultats = dossier_resultats_pour_cible(cible)
    lignes: list[dict] = []

    for algorithme in lister_algorithmes():
        if algorithme.type_inférence not in ("lineaire", "msv", "pmc", "rbf", "knn"):
            continue
        if not modele_entraine(algorithme, cible=cible):
            continue

        metriques = lire_metrics_csv(
            dossier_resultats / f"{algorithme.prefixe_resultats}_metrics.csv"
        )
        train = _score_train(metriques)
        try:
            eval_train = evaluer_modele_sur_train(dossier_jeu, algorithme, cible=cible)
            eval_test = evaluer_modele_sur_test(dossier_jeu, algorithme, cible=cible)
            train = train if train is not None else eval_train["precision_globale"]
            test = eval_test["precision_globale"]
        except (FileNotFoundError, ValueError):
            test = None

        lignes.append(
            {
                "algorithme": algorithme,
                "libelle": algorithme.libelle_client,
                "train": train,
                "test": test,
                "diagnostic": _diagnostic(train, test),
            }
        )
    return lignes


def tracer_train_vs_test(
    scores: list[dict],
    destination: Path,
    *,
    titre: str,
) -> Path | None:
    if not scores:
        return None
    destination.parent.mkdir(parents=True, exist_ok=True)

    libelles = [ligne["libelle"] for ligne in scores]
    train_vals = [ligne["train"] if ligne["train"] is not None else 0.0 for ligne in scores]
    test_vals = [ligne["test"] if ligne["test"] is not None else 0.0 for ligne in scores]

    x = np.arange(len(libelles))
    largeur = 0.35
    fig, ax = plt.subplots(figsize=(max(8, len(libelles) * 1.2), 5))
    ax.bar(x - largeur / 2, train_vals, largeur, label="Train (80 %)", color="#2563eb")
    ax.bar(x + largeur / 2, test_vals, largeur, label="Test (20 %)", color="#ea580c")
    ax.set_xticks(x, libelles, rotation=25, ha="right")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("précision")
    ax.set_title(titre)
    ax.axhline(0.5, color="gray", linestyle="--", linewidth=0.8, alpha=0.6)
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(destination, dpi=_DPI)
    plt.close(fig)
    return destination


def tracer_ecart_generalisation(
    scores: list[dict],
    destination: Path,
    *,
    titre: str = "Écart train − test (généralisation)",
) -> Path | None:
    if not scores:
        return None
    destination.parent.mkdir(parents=True, exist_ok=True)

    libelles = [ligne["libelle"] for ligne in scores]
    ecarts = [
        (ligne["train"] or 0.0) - (ligne["test"] or 0.0)
        for ligne in scores
    ]
    couleurs = ["#dc2626" if e > 0.15 else "#16a34a" if abs(e) <= 0.10 else "#ca8a04" for e in ecarts]

    fig, ax = plt.subplots(figsize=(max(7, len(libelles)), 4))
    ax.barh(libelles, ecarts, color=couleurs)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.axvline(0.15, color="red", linestyle=":", alpha=0.5, label="seuil sur-apprentissage")
    ax.set_xlabel("train − test")
    ax.set_title(titre)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(destination, dpi=_DPI)
    plt.close(fig)
    return destination


def tracer_convergence_avec_test(
    algorithme: AlgorithmeMl,
    dossier_resultats: Path,
    precision_test: float | None,
    destination: Path,
) -> Path | None:
    """Courbe de perte C++ + ligne horizontale précision test."""
    courbe = dossier_resultats / f"{algorithme.prefixe_resultats}_courbe.csv"
    etapes, pertes, _, _ = lire_courbe_csv(courbe)
    if not etapes:
        return None

    destination.parent.mkdir(parents=True, exist_ok=True)
    fig, ax1 = plt.subplots(figsize=(7, 4))
    ax1.plot(etapes, pertes, color="#2563eb", label="perte (train)")
    ax1.set_xlabel("itération")
    ax1.set_ylabel("perte", color="#2563eb")
    ax1.tick_params(axis="y", labelcolor="#2563eb")

    if precision_test is not None:
        ax2 = ax1.twinx()
        ax2.axhline(precision_test, color="#ea580c", linestyle="--", linewidth=2, label="précision test")
        ax2.set_ylim(0, 1)
        ax2.set_ylabel("précision test", color="#ea580c")
        ax2.tick_params(axis="y", labelcolor="#ea580c")
        lignes1, labels1 = ax1.get_legend_handles_labels()
        lignes2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lignes1 + lignes2, labels1 + labels2, loc="upper right")
    else:
        ax1.legend(loc="upper right")

    ax1.set_title(f"Convergence — {algorithme.libelle_client}")
    fig.tight_layout()
    fig.savefig(destination, dpi=_DPI)
    plt.close(fig)
    return destination


def tracer_diagnostic_texte(
    scores: list[dict],
    destination: Path,
    *,
    titre: str,
    sous_titre: str = "",
) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(9, max(3, len(scores) * 0.55 + 1.5)))
    ax.axis("off")
    ax.set_title(titre, fontsize=13, pad=12)
    if sous_titre:
        ax.text(0.5, 0.97, sous_titre, transform=ax.transAxes, ha="center", va="top", fontsize=10, color="#475569")

    lignes_texte = []
    for ligne in scores:
        train_pct = f"{100 * ligne['train']:.1f} %" if ligne["train"] is not None else "n/a"
        test_pct = f"{100 * ligne['test']:.1f} %" if ligne["test"] is not None else "n/a"
        lignes_texte.append(
            f"• {ligne['libelle']} — train {train_pct}, test {test_pct}\n"
            f"  → {ligne['diagnostic']}"
        )

    ax.text(
        0.02,
        0.88,
        "\n\n".join(lignes_texte) if lignes_texte else "Aucun modèle entraîné.",
        transform=ax.transAxes,
        va="top",
        ha="left",
        fontsize=10,
        family="monospace",
        wrap=True,
    )
    fig.tight_layout()
    fig.savefig(destination, dpi=_DPI)
    plt.close(fig)
    return destination


def generer_graphiques_biasing(
    dossier_jeu: Path,
    *,
    cible: CibleClassification = "genre",
    dossier_sortie: Path | None = None,
) -> list[Path]:
    """Produit train_vs_test, ecart, convergence+test et diagnostic pour une cible."""
    from api.config import DOSSIER_DATASETS

    sortie = dossier_sortie or (DOSSIER_DATASETS / "sujet" / "graphiques" / cible / "biasing")
    sortie.mkdir(parents=True, exist_ok=True)
    scores = collecter_scores_train_test(dossier_jeu, cible=cible)
    produits: list[Path] = []

    jeu = libelle_jeu_test(dossier_jeu)
    png = tracer_train_vs_test(
        scores,
        sortie / "train_vs_test.png",
        titre=f"Train vs test — {cible} ({jeu})",
    )
    if png:
        produits.append(png)

    png = tracer_ecart_generalisation(scores, sortie / "ecart_generalisation.png")
    if png:
        produits.append(png)

    png = tracer_diagnostic_texte(
        scores,
        sortie / "diagnostic_sous_sur_apprentissage.png",
        titre="Diagnostic biais / variance",
        sous_titre="Interprétation syllabus : comparer courbes train et généralisation test",
    )
    produits.append(png)

    dossier_resultats = dossier_resultats_pour_cible(cible)
    for ligne in scores:
        algo: AlgorithmeMl = ligne["algorithme"]
        png = tracer_convergence_avec_test(
            algo,
            dossier_resultats,
            ligne["test"],
            sortie / f"convergence_{algo.prefixe_resultats}_train_test.png",
        )
        if png:
            produits.append(png)

    return produits
