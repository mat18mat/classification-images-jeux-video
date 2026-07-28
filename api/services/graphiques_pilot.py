"""Graphiques de synthèse pour le rapport pilote gameplay."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DPI_GRAPHIQUE = 220
ORDRE_ALGOS = ("Classification linéaire", "SVM (MSV)", "PMC tanh", "k-NN (groupe)")
COULEURS_ALGOS = {
    "Classification linéaire": "#2563eb",
    "SVM (MSV)": "#16a34a",
    "PMC tanh": "#ea580c",
    "k-NN (groupe)": "#9333ea",
}


def _style_global() -> None:
    plt.rcParams.update(
        {
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.labelsize": 11,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.fontsize": 10,
            "figure.dpi": DPI_GRAPHIQUE,
            "savefig.dpi": DPI_GRAPHIQUE,
            "savefig.pad_inches": 0.45,
        }
    )


def sauvegarder_figure(
    fig,
    destination: Path,
    *,
    deux_panneaux: bool = False,
) -> Path:
    """Export PNG avec marges généreuses pour éviter le rognage dans Word."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    if deux_panneaux:
        fig.subplots_adjust(left=0.10, right=0.97, top=0.93, bottom=0.12, hspace=0.38)
    else:
        fig.subplots_adjust(left=0.10, right=0.97, top=0.90, bottom=0.12)
    fig.savefig(
        destination,
        dpi=DPI_GRAPHIQUE,
        pad_inches=0.5,
        bbox_inches="tight",
        facecolor="white",
    )
    plt.close(fig)
    return destination


def tracer_comparaison_pilote(
    paires: list[tuple[str, float]],
    destination: Path,
    *,
    titre: str,
    sous_titre: str = "",
) -> Path | None:
    """Barres horizontales avec couleurs par algorithme et valeurs affichées."""
    if not paires:
        return None
    _style_global()
    destination.parent.mkdir(parents=True, exist_ok=True)

    ordre = {nom: i for i, nom in enumerate(ORDRE_ALGOS)}
    paires_triees = sorted(paires, key=lambda p: ordre.get(p[0], 99))
    noms = [nom for nom, _ in paires_triees]
    scores = [score for _, score in paires_triees]
    couleurs = [COULEURS_ALGOS.get(nom, "#64748b") for nom in noms]

    hauteur = max(3.6, len(noms) * 1.15)
    fig, ax = plt.subplots(figsize=(8.5, hauteur))
    barres = ax.barh(noms, scores, color=couleurs, height=0.55, edgecolor="white", linewidth=1.2)
    ax.set_xlim(0, 1.18)
    ax.set_xlabel("Précision sur le pilote (90 vecteurs)")
    if sous_titre:
        ax.set_title(f"{titre}\n{sous_titre}", fontweight="bold", pad=14, fontsize=12)
    else:
        ax.set_title(titre, fontweight="bold", pad=12)
    ax.axvline(1.0, color="#94a3b8", linestyle="--", linewidth=0.9, alpha=0.7)
    ax.grid(True, axis="x", alpha=0.35, linewidth=0.8)

    for barre, score in zip(barres, scores):
        etiquette = f"{score * 100:.1f} %"
        y = barre.get_y() + barre.get_height() / 2
        if score >= 0.88:
            ax.text(
                max(score - 0.04, 0.04),
                y,
                etiquette,
                va="center",
                ha="right",
                fontsize=11,
                fontweight="bold",
                color="white",
            )
        else:
            ax.text(
                score + 0.03,
                y,
                etiquette,
                va="center",
                ha="left",
                fontsize=11,
                fontweight="bold",
                color="#1e293b",
            )

    sauvegarder_figure(fig, destination)
    return destination


def _precision_run(run: dict) -> float | None:
    met = run.get("metriques_train", {})
    for cle in ("precision", "precision_pmc"):
        if cle in met:
            return float(met[cle])
    if "taux_erreur" in met:
        return 1.0 - float(met["taux_erreur"])
    return None


def generer_synthese_pilot(
    comparatif: Path,
    dossier_sortie: Path | None = None,
) -> list[Path]:
    """Graphiques agrégés (4 algos × cible) pour le rapport Word."""
    if not comparatif.is_file():
        return []
    data = json.loads(comparatif.read_text(encoding="utf-8"))
    sortie = dossier_sortie or comparatif.parent / "graphiques"
    sortie.mkdir(parents=True, exist_ok=True)
    produits: list[Path] = []

    for bloc in data.get("resolutions", []):
        resolution = int(bloc["resolution"])
        part = bloc.get("partition", {})
        nb_train = part.get("nb_train", 90)
        for cible in ("genre", "mode"):
            paires: list[tuple[str, float]] = []
            for run in bloc.get("runs", []):
                if run.get("cible") != cible:
                    continue
                prec = _precision_run(run)
                if prec is None:
                    continue
                paires.append((run.get("algorithme", run.get("prefixe", "?")), prec))
            if not paires:
                continue
            chemin = sortie / f"comparatif_train_{resolution}_{cible}.png"
            png = tracer_comparaison_pilote(
                paires,
                chemin,
                titre=f"Précision entraînement — {cible} ({resolution}×{resolution})",
                sous_titre=f"Pilote baseline : {nb_train} vecteurs, 100 % entraînement",
            )
            if png:
                produits.append(png)
    return produits
