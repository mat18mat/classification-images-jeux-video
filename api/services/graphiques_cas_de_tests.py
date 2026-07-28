"""Génération des graphiques par cas de test (style [Notebook] Cas de tests.ipynb)."""

from __future__ import annotations

import csv
import json
from contextlib import contextmanager
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

from api.config import DOSSIER_RESULTATS, racine_projet
from api.cpp.pmc_inference import (
    classe_depuis_sortie,
    grille_classes_pmc,
    grille_regression_pmc_1d,
    grille_regression_pmc_2d,
    lire_modele_pmc,
    predire_pmc,
)
from api.cpp.knn_inference import grille_classes_knn, lire_modele_knn, predire_knn
from api.cpp.rbf_inference import (
    classe_depuis_sortie_rbf,
    grille_classes_rbf,
    grille_regression_rbf_1d,
    grille_regression_rbf_2d,
    lire_modele_rbf,
    predire_rbf,
)
from api.donnees.cas_tests_reference import JeuCasTests

DOSSIER_CAS = racine_projet() / "datasets" / "cas de tests"

TOUS_LES_ALGOS: tuple[str, ...] = (
    "classification_lineaire",
    "msv",
    "regression_lineaire",
    "pmc_tanh",
    "rbf",
    "algorithme_personnalise",
)

GRAPHIQUES_PAR_CAS: dict[int, tuple[str, ...]] = {n: TOUS_LES_ALGOS for n in range(1, 13)}

LIBELLES: dict[str, str] = {
    "classification_lineaire": "Classification linéaire",
    "msv": "MSV (SVM)",
    "pmc_tanh": "PMC tanh",
    "rbf": "RBF",
    "algorithme_personnalise": "k-NN (groupe)",
    "regression_lineaire": "Régression linéaire",
}

# Couleurs du notebook de référence : bleu / rouge / vert (Y[:,k]==1)
COULEURS_REF = ("blue", "red", "green")
NOMS_COULEURS = ("bleu", "rouge", "vert")
MARQUEURS_REF = ("o", "s", "^")
FIGSIZE_2D = (10.0, 4.5)
FIGSIZE_MC = (14.0, 4.8)
FIGSIZE_3D = (10.0, 4.5)
ALPHA_ZONES = 0.45
RESOLUTION_ZONES = 140
COULEUR_ERREUR = "crimson"
EPAISSEUR_ERREUR = 2.2

_AFFICHAGE_ACTIF = False


@contextmanager
def mode_affichage(actif: bool = True):
    """Active l'affichage inline des figures (notebook Jupyter)."""
    global _AFFICHAGE_ACTIF
    ancien = _AFFICHAGE_ACTIF
    _AFFICHAGE_ACTIF = actif
    try:
        yield
    finally:
        _AFFICHAGE_ACTIF = ancien


def _assurer_matplotlib_inline() -> None:
    try:
        from IPython import get_ipython

        ip = get_ipython()
        if ip is not None:
            ip.run_line_magic("matplotlib", "inline")
    except Exception:
        pass


def _finaliser_figure(fig: plt.Figure, destination: Path | None) -> bool:
    fig.tight_layout()
    if destination is not None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(destination, dpi=120, bbox_inches="tight")
    if _AFFICHAGE_ACTIF:
        try:
            from IPython.display import display

            display(fig)
        except Exception:
            plt.show()
    plt.close(fig)
    return True


def _nb_classes(Y: np.ndarray) -> int:
    Y = np.asarray(Y, dtype=float)
    if Y.ndim == 1:
        return 2
    return int(Y.shape[1])


def _taille_points(n: int) -> float | None:
    """Taille proche du scatter par défaut du notebook de référence."""
    if n <= 10:
        return 80.0
    if n <= 80:
        return 45.0
    if n <= 300:
        return 28.0
    return 12.0


def _effectifs(classes: np.ndarray, k: int) -> dict[int, int]:
    classes = np.asarray(classes, dtype=int)
    return {i: int(np.sum(classes == i)) for i in range(k)}


def _masque_classe_one_hot(Y: np.ndarray, k: int) -> np.ndarray:
    """Filtre identique au notebook : Y[c][k] == 1."""
    Y = np.asarray(Y, dtype=float)
    return Y[:, k] == 1


def _classes_depuis_y(Y: np.ndarray) -> np.ndarray:
    """Indices 0=bleu, 1=rouge, 2=vert — colonne one-hot à +1."""
    Y = np.asarray(Y, dtype=float)
    if Y.ndim == 1:
        return np.where(Y >= 0, 0, 1).astype(int)
    return np.argmax(Y, axis=1)


def _est_binaire(Y: np.ndarray) -> bool:
    Y = np.asarray(Y, dtype=float)
    return Y.ndim == 1 or (Y.ndim == 2 and Y.shape[1] == 1)


def _bornes_2d(X: np.ndarray, marge_ratio: float = 0.12) -> tuple[float, float, float, float]:
    xmin, xmax = float(np.min(X[:, 0])), float(np.max(X[:, 0]))
    ymin, ymax = float(np.min(X[:, 1])), float(np.max(X[:, 1]))
    dx = max(xmax - xmin, 0.5)
    dy = max(ymax - ymin, 0.5)
    return (
        xmin - marge_ratio * dx,
        xmax + marge_ratio * dx,
        ymin - marge_ratio * dy,
        ymax + marge_ratio * dy,
    )


def _lire_poids(chemin: Path) -> list[float]:
    poids: list[float] = []
    with chemin.open(newline="", encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            poids.append(float(ligne["valeur"]))
    return poids


def _lire_poids_ovr(chemin: Path) -> list[list[float]] | None:
    if not chemin.is_file():
        return None
    with chemin.open(newline="", encoding="utf-8") as fichier:
        lecteur = csv.DictReader(fichier)
        if not lecteur.fieldnames or "classe" not in lecteur.fieldnames:
            return None
        par_classe: dict[int, list[tuple[int, float]]] = {}
        for ligne in lecteur:
            k = int(float(ligne["classe"]))
            indice = int(float(ligne["indice"]))
            valeur = float(ligne["valeur"])
            par_classe.setdefault(k, []).append((indice, valeur))
    if not par_classe:
        return None
    return [
        [valeur for _, valeur in sorted(par_classe[k], key=lambda t: t[0])]
        for k in sorted(par_classe)
    ]


def _predire_regression_lineaire(poids: list[float], X: np.ndarray) -> np.ndarray:
    """Prédiction linéaire avec biais : w·[1, x…]."""
    X = np.asarray(X, dtype=float)
    if X.ndim == 1:
        X = X.reshape(-1, 1)
    preds: list[float] = []
    for ligne in X:
        entree = np.insert(ligne, 0, 1.0)
        if len(entree) != len(poids):
            raise ValueError(f"poids ({len(poids)}) incompatible avec X ({ligne.size} features)")
        preds.append(float(np.dot(poids, entree)))
    return np.asarray(preds, dtype=float)


def _y_scalar_pour_regression(jeu: JeuCasTests) -> np.ndarray:
    """Cible scalaire pour tracer une régression (y réel ou indice de classe)."""
    Y = np.asarray(jeu.Y, dtype=float)
    if Y.ndim == 1:
        return Y.ravel()
    return _classes_depuis_y(Y).astype(float)


def _grille_regression_lineaire_1d(
    poids: list[float],
    xlim: tuple[float, float],
    *,
    n: int = 200,
) -> tuple[np.ndarray, np.ndarray]:
    xs = np.linspace(xlim[0], xlim[1], n)
    ys = _predire_regression_lineaire(poids, xs.reshape(-1, 1))
    return xs, ys


def _grille_regression_lineaire_2d(
    poids: list[float],
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    *,
    resolution: int = 48,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    xs = np.linspace(xlim[0], xlim[1], resolution)
    ys = np.linspace(ylim[0], ylim[1], resolution)
    xx, yy = np.meshgrid(xs, ys)
    pts = np.column_stack([xx.ravel(), yy.ravel()])
    zz = _predire_regression_lineaire(poids, pts).reshape(xx.shape)
    return xx, yy, zz


def _y_pred_depuis_poids(prefixe: str, dossier_resultats: Path, jeu: JeuCasTests) -> np.ndarray | None:
    """Prédictions continues à partir des poids exportés (tous les points du jeu)."""
    poids_f = dossier_resultats / f"{prefixe}_poids.csv"
    if not poids_f.is_file():
        return None
    try:
        poids = _lire_poids(poids_f)
        X = np.asarray(jeu.X, dtype=float)
        return _predire_regression_lineaire(poids, X)
    except (ValueError, OSError):
        return None


def _lire_metrique(chemin: Path, cle: str) -> float | None:
    if not chemin.is_file():
        return None
    with chemin.open(newline="", encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            if ligne.get("nom") == cle:
                return float(ligne["valeur"])
    return None


def _nuage_reference(ax, X: np.ndarray, Y: np.ndarray, *, titre: str) -> dict[int, int]:
    """Nuage de points comme dans [Notebook] Cas de tests.ipynb."""
    X = np.asarray(X, dtype=float)
    Y = np.asarray(Y, dtype=float)
    effectifs: dict[int, int] = {}
    if Y.ndim == 1:
        pos, neg = Y >= 0, Y < 0
        s = _taille_points(len(X))
        if X.shape[1] >= 2:
            if np.any(pos):
                ax.scatter(X[pos, 0], X[pos, 1], color=COULEURS_REF[0], s=s)
                effectifs[0] = int(np.sum(pos))
            if np.any(neg):
                ax.scatter(X[neg, 0], X[neg, 1], color=COULEURS_REF[1], s=s)
                effectifs[1] = int(np.sum(neg))
        else:
            if np.any(pos):
                ax.scatter(X[pos, 0], Y[pos], color=COULEURS_REF[0], s=s)
                effectifs[0] = int(np.sum(pos))
            if np.any(neg):
                ax.scatter(X[neg, 0], Y[neg], color=COULEURS_REF[1], s=s)
                effectifs[1] = int(np.sum(neg))
    else:
        for k in range(Y.shape[1]):
            masque = _masque_classe_one_hot(Y, k)
            if not np.any(masque):
                continue
            effectifs[k] = int(np.sum(masque))
            s = _taille_points(len(X))
            if X.shape[1] >= 2:
                ax.scatter(
                    X[masque, 0],
                    X[masque, 1],
                    color=COULEURS_REF[k % len(COULEURS_REF)],
                    marker=MARQUEURS_REF[k % len(MARQUEURS_REF)],
                    s=s,
                )
            else:
                ax.scatter(
                    X[masque, 0],
                    np.zeros(np.sum(masque)),
                    color=COULEURS_REF[k % len(COULEURS_REF)],
                    marker=MARQUEURS_REF[k % len(MARQUEURS_REF)],
                    s=s,
                )
    ax.set_title(titre, fontsize=10)
    ax.grid(True, alpha=0.2)
    return effectifs


def _nuage_par_classes(
    ax,
    xs: np.ndarray,
    ys: np.ndarray,
    classes: np.ndarray,
    *,
    k: int,
    titre: str,
    effectifs: dict[int, int] | None = None,
) -> None:
    classes = np.asarray(classes, dtype=int)
    counts = effectifs or _effectifs(classes, k)
    s = _taille_points(len(xs))
    for indice in range(k):
        masque = classes == indice
        if not np.any(masque):
            continue
        nom = NOMS_COULEURS[indice % len(NOMS_COULEURS)]
        n = counts.get(indice, int(np.sum(masque)))
        ax.scatter(
            xs[masque],
            ys[masque],
            color=COULEURS_REF[indice % len(COULEURS_REF)],
            marker=MARQUEURS_REF[indice % len(MARQUEURS_REF)],
            s=s,
            alpha=0.92,
            label=f"classe {indice} ({nom}, n={n})",
        )
    ax.set_title(titre, fontsize=10)
    ax.grid(True, alpha=0.2)
    ax.legend(fontsize=7, loc="best", framealpha=0.9)


def _annoter_effectifs(ax, effectifs: dict[int, int], *, k: int) -> None:
    if not effectifs:
        return
    parties = [
        f"{NOMS_COULEURS[i]}={effectifs[i]}"
        for i in range(k)
        if i in effectifs
    ]
    if parties:
        ax.text(
            0.02,
            0.98,
            " · ".join(parties),
            transform=ax.transAxes,
            fontsize=7,
            va="top",
            bbox={"facecolor": "white", "alpha": 0.75, "edgecolor": "0.8"},
        )


def _cmap_classes(k: int) -> ListedColormap:
    couleurs = [COULEURS_REF[i % len(COULEURS_REF)] for i in range(max(k, 1))]
    return ListedColormap(couleurs)


def _grille_hyperplan_binaire(
    w: list[float],
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    *,
    resolution: int = RESOLUTION_ZONES,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    xs = np.linspace(xlim[0], xlim[1], resolution)
    ys = np.linspace(ylim[0], ylim[1], resolution)
    xx, yy = np.meshgrid(xs, ys)
    b, wx, wy = w[0], w[1], w[2] if len(w) > 2 else 0.0
    zz = np.where(b + wx * xx + wy * yy >= 0.0, 0, 1)
    return xx, yy, zz


def _labels_msv_depuis_y(Y: np.ndarray) -> np.ndarray:
    """Convention C++ (labels_pour_classif) : classe 0 → +1, sinon −1."""
    classes = _classes_depuis_y(Y)
    return np.where(classes == 0, 1.0, -1.0)


def _score_hyperplan_grille(
    w: list[float],
    xx: np.ndarray,
    yy: np.ndarray,
) -> np.ndarray:
    b, wx, wy = w[0], w[1], w[2] if len(w) > 2 else 0.0
    return b + wx * xx + wy * yy


def _tracer_marges_msv(
    ax,
    w: list[float],
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    X: np.ndarray,
    labels_msv: np.ndarray,
    *,
    resolution: int = RESOLUTION_ZONES,
) -> None:
    """Hyperplan f=0 et marges f=±1 (SVM classique) + vecteurs de support."""
    xs = np.linspace(xlim[0], xlim[1], resolution)
    ys = np.linspace(ylim[0], ylim[1], resolution)
    xx, yy = np.meshgrid(xs, ys)
    scores = _score_hyperplan_grille(w, xx, yy)

    ax.contourf(
        xx,
        yy,
        scores,
        levels=[-1.0, 1.0],
        colors=["#fff8e6"],
        alpha=0.55,
        zorder=1.5,
    )
    ax.contour(
        xx,
        yy,
        scores,
        levels=[-1.0, 1.0],
        colors="0.45",
        linewidths=1.3,
        linestyles="--",
        zorder=4,
    )
    ax.contour(
        xx,
        yy,
        scores,
        levels=[0.0],
        colors="black",
        linewidths=2.2,
        zorder=5,
    )

    X = np.asarray(X, dtype=float)
    labels_msv = np.asarray(labels_msv, dtype=float)
    scores_pts = w[0] + w[1] * X[:, 0] + (w[2] * X[:, 1] if len(w) > 2 else 0.0)
    marges = labels_msv * scores_pts
    sv = marges <= 1.0 + 1e-5
    if np.any(sv):
        ax.scatter(
            X[sv, 0],
            X[sv, 1],
            s=160,
            facecolors="none",
            edgecolors="black",
            linewidths=2.0,
            zorder=6,
            label="vecteurs de support",
        )


def _tracer_zones_decision(
    ax,
    xx: np.ndarray,
    yy: np.ndarray,
    zz: np.ndarray,
    *,
    k: int,
    titre: str,
) -> None:
    """Zones colorées semi-transparentes + frontières (style rapport cas de tests)."""
    niveaux = np.arange(-0.5, k + 0.5, 1.0)
    ax.contourf(
        xx,
        yy,
        zz,
        levels=niveaux,
        cmap=_cmap_classes(k),
        alpha=ALPHA_ZONES,
        antialiased=True,
        zorder=0,
    )
    if k >= 2:
        ax.contour(
            xx,
            yy,
            zz,
            levels=np.arange(0, k, 1),
            colors="0.15",
            linewidths=1.1,
            alpha=0.75,
            zorder=1,
        )
    ax.set_title(titre, fontsize=10)
    ax.grid(True, alpha=0.2)


def _classes_predites_hyperplan(X: np.ndarray, w: list[float]) -> np.ndarray:
    """Convention C++ : score = w·[1,x,y] ; score ≥ 0 → classe 0."""
    X = np.asarray(X, dtype=float)
    scores = w[0] + w[1] * X[:, 0] + w[2] * X[:, 1]
    return np.where(scores >= 0.0, 0, 1).astype(int)


def _classes_predites_ovr(X: np.ndarray, poids_ovr: list[list[float]]) -> np.ndarray:
    X = np.asarray(X, dtype=float)
    Xb = np.c_[np.ones(len(X)), X]
    scores = np.vstack([Xb @ np.asarray(w, dtype=float) for w in poids_ovr])
    return scores.argmax(axis=0).astype(int)


def _grille_ovr_classes(
    poids_ovr: list[list[float]],
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    *,
    resolution: int = RESOLUTION_ZONES,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    xs = np.linspace(xlim[0], xlim[1], resolution)
    ys = np.linspace(ylim[0], ylim[1], resolution)
    xx, yy = np.meshgrid(xs, ys)
    pts = np.c_[xx.ravel(), yy.ravel()]
    zz = _classes_predites_ovr(pts, poids_ovr).reshape(xx.shape)
    return xx, yy, zz


def _predire_hyperplan_sur_jeu(
    jeu: JeuCasTests,
    w: list[float],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    X = np.asarray(jeu.X, dtype=float)
    ca = _classes_depuis_y(jeu.Y)
    cp = _classes_predites_hyperplan(X, w)
    return X[:, 0], X[:, 1], ca, cp


def _graphique_classif_complet(
    jeu: JeuCasTests,
    prefixe: str,
    destination: Path | None,
    *,
    xx: np.ndarray,
    yy: np.ndarray,
    zz: np.ndarray,
    xs: np.ndarray,
    ys: np.ndarray,
    ca: np.ndarray,
    cp: np.ndarray,
    k: int,
    libelle_zones: str,
    dossier_resultats: Path,
    cle_metrique: str | None = None,
    suffixe_metrique: str = "",
    poids_msv: list[float] | None = None,
    afficher_marges_msv: bool = False,
) -> bool:
    """3 panneaux : données | zones + prédictions | comparaison gros/petit."""
    X = np.asarray(jeu.X, dtype=float)
    Y = np.asarray(jeu.Y, dtype=float)
    xmin, xmax, ymin, ymax = _bornes_2d(X)

    fig, axes = plt.subplots(1, 3, figsize=FIGSIZE_MC, sharex=True, sharey=True)
    eff = _nuage_reference(axes[0], X, Y, titre="Données (référence)")
    _annoter_effectifs(axes[0], eff, k=k)
    _tracer_zones_decision(axes[1], xx, yy, zz, k=k, titre=libelle_zones)
    if afficher_marges_msv and poids_msv is not None:
        _tracer_marges_msv(
            axes[1],
            poids_msv,
            (xmin, xmax),
            (ymin, ymax),
            X,
            _labels_msv_depuis_y(Y),
        )
    _superposer_predictions(axes[1], xs, ys, ca, cp, k=k)
    _tracer_comparaison_attendu_predi(axes[2], xs, ys, ca, cp, k=k)

    for ax in axes:
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)

    titre = f"Cas {jeu.numero} — {LIBELLES.get(prefixe, prefixe)}"
    if cle_metrique:
        metrique = _lire_metrique(dossier_resultats / f"{prefixe}_metrics.csv", cle_metrique)
        if metrique is not None:
            lib = suffixe_metrique or cle_metrique
            if cle_metrique == "mse":
                titre += f" | {lib}={metrique:.4g}"
            else:
                titre += f" | {lib}={metrique:.3f}"
    if k >= 3:
        titre += f" | K={k}"
    fig.suptitle(titre, fontsize=11)
    return _finaliser_figure(fig, destination)


def _tailles_comparaison(n: int) -> tuple[float, float]:
    """Gros point = attendu, petit point = prédit (même position)."""
    base = _taille_points(n) or 50.0
    return base * 2.6, max(base * 0.42, 16.0)


def _obtenir_predictions_classif(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    *,
    modele_pmc=None,
    modele_rbf=None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
    """Coordonnées, classes attendues et prédites pour un jeu 2D (tous les points)."""
    X = np.asarray(jeu.X, dtype=float)
    if X.shape[1] < 2:
        return None
    ca = _classes_depuis_y(jeu.Y)
    xs_ref = X[:, 0]
    ys_ref = X[:, 1]

    pts = _lire_points_pmc(dossier_resultats, prefixe)
    if pts is not None and _resultats_coherents(jeu, len(pts[0])):
        _, _, ca_csv, cp = pts
        return xs_ref, ys_ref, ca_csv, cp

    if modele_pmc is not None:
        cp = np.array(
            [classe_depuis_sortie(predire_pmc(modele_pmc, X[i])) for i in range(len(X))],
            dtype=int,
        )
        return xs_ref, ys_ref, ca, cp

    if modele_rbf is not None:
        cp = np.array(
            [classe_depuis_sortie_rbf(predire_rbf(modele_rbf, X[i])) for i in range(len(X))],
            dtype=int,
        )
        return xs_ref, ys_ref, ca, cp

    modele_knn = lire_modele_knn(dossier_resultats / "algorithme_personnalise_modele.csv")
    if prefixe == "algorithme_personnalise" and modele_knn is not None:
        cp = np.array(
            [
                int(np.argmax(predire_knn(X[i], modele_knn)))
                if modele_knn.nb_sorties > 1
                else (0 if predire_knn(X[i], modele_knn)[0] >= 0.0 else 1)
                for i in range(len(X))
            ],
            dtype=int,
        )
        return xs_ref, ys_ref, ca, cp

    return None


def _tracer_comparaison_attendu_predi(
    ax,
    xs: np.ndarray,
    ys: np.ndarray,
    ca: np.ndarray,
    cp: np.ndarray,
    *,
    k: int,
    titre: str = "Attendu (gros) · prédit (petit)",
) -> int:
    """Gros point = attendu ; petit point = prédit. Bord cramoisi si erreur (rapport)."""
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    ca = np.asarray(ca, dtype=int)
    cp = np.asarray(cp, dtype=int)
    s_att, s_pred = _tailles_comparaison(len(xs))

    for indice in range(k):
        masque = ca == indice
        if not np.any(masque):
            continue
        ax.scatter(
            xs[masque],
            ys[masque],
            color=COULEURS_REF[indice % len(COULEURS_REF)],
            marker=MARQUEURS_REF[indice % len(MARQUEURS_REF)],
            s=s_att,
            alpha=0.5,
            linewidths=0.9,
            edgecolors="0.25",
            label=f"attendu {indice}",
            zorder=2,
        )

    couleurs_p = [COULEURS_REF[int(c) % len(COULEURS_REF)] for c in cp]
    bords = [COULEUR_ERREUR if ca[i] != cp[i] else "black" for i in range(len(xs))]
    epaisseurs = [EPAISSEUR_ERREUR if ca[i] != cp[i] else 0.7 for i in range(len(xs))]
    ax.scatter(
        xs,
        ys,
        c=couleurs_p,
        marker="o",
        s=s_pred,
        linewidths=epaisseurs,
        edgecolors=bords,
        label="prédit",
        zorder=4,
    )

    erreurs = ca != cp
    ax.set_title(titre, fontsize=10)
    ax.grid(True, alpha=0.2)
    ax.legend(fontsize=6, loc="best", framealpha=0.9, ncol=2)
    return int(np.sum(erreurs))


def _superposer_predictions(
    ax,
    xs: np.ndarray,
    ys: np.ndarray,
    ca: np.ndarray,
    cp: np.ndarray,
    *,
    k: int,
) -> None:
    """Petits points = classe prédite ; bord cramoisi épais si erreur (rapport cas 7)."""
    _, s_pred = _tailles_comparaison(len(xs))
    ca = np.asarray(ca, dtype=int)
    cp = np.asarray(cp, dtype=int)
    couleurs = [COULEURS_REF[int(c) % len(COULEURS_REF)] for c in cp]
    bords = [COULEUR_ERREUR if ca[i] != cp[i] else "black" for i in range(len(xs))]
    epaisseurs = [EPAISSEUR_ERREUR if ca[i] != cp[i] else 0.6 for i in range(len(xs))]
    ax.scatter(
        xs,
        ys,
        c=couleurs,
        marker="o",
        s=s_pred,
        linewidths=epaisseurs,
        edgecolors=bords,
        zorder=4,
    )


def _superposer_donnees(ax, X: np.ndarray, Y: np.ndarray) -> dict[int, int]:
    """Points de référence par-dessus les zones colorées."""
    X = np.asarray(X, dtype=float)
    Y = np.asarray(Y, dtype=float)
    effectifs: dict[int, int] = {}
    s = _taille_points(len(X))
    if Y.ndim == 1:
        pos, neg = Y >= 0, Y < 0
        if np.any(pos):
            ax.scatter(
                X[pos, 0], X[pos, 1], color=COULEURS_REF[0], s=s, edgecolors="k", linewidths=0.4, zorder=3
            )
            effectifs[0] = int(np.sum(pos))
        if np.any(neg):
            ax.scatter(
                X[neg, 0], X[neg, 1], color=COULEURS_REF[1], s=s, edgecolors="k", linewidths=0.4, zorder=3
            )
            effectifs[1] = int(np.sum(neg))
    else:
        for indice in range(Y.shape[1]):
            masque = _masque_classe_one_hot(Y, indice)
            if not np.any(masque):
                continue
            effectifs[indice] = int(np.sum(masque))
            ax.scatter(
                X[masque, 0],
                X[masque, 1],
                color=COULEURS_REF[indice % len(COULEURS_REF)],
                marker=MARQUEURS_REF[indice % len(MARQUEURS_REF)],
                s=s,
                edgecolors="k",
                linewidths=0.4,
                zorder=3,
            )
    return effectifs


def _tracer_frontiere(ax, w: list[float], xlim: tuple[float, float], ylim: tuple[float, float]) -> None:
    if len(w) < 3:
        return
    b, wx, wy = w[0], w[1], w[2]
    xs = np.linspace(xlim[0], xlim[1], 200)
    if abs(wy) > 1e-9:
        ys = -(b + wx * xs) / wy
        masque = (ys >= ylim[0]) & (ys <= ylim[1])
        if np.any(masque):
            ax.plot(xs[masque], ys[masque], "k--", linewidth=1.5, zorder=2)
            return
    if abs(wx) > 1e-9:
        xv = -b / wx
        if xlim[0] <= xv <= xlim[1]:
            ax.axvline(xv, linestyle="--", color="k", linewidth=1.5, zorder=2)


def _lire_points_pmc(dossier_resultats: Path, prefixe: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
    pts = dossier_resultats / f"{prefixe}_points.csv"
    if not pts.is_file():
        return None
    with pts.open(newline="", encoding="utf-8") as fichier:
        lecteur = csv.DictReader(fichier)
        if not lecteur.fieldnames or "classe_predite" not in lecteur.fieldnames:
            return None
        lignes = list(lecteur)
    if not lignes:
        return None
    xs = np.asarray([float(r["x1"]) for r in lignes])
    ys = np.asarray([float(r["x2"]) for r in lignes]) if "x2" in lignes[0] else np.zeros(len(lignes))
    ca = np.asarray([int(float(r["classe_attendue"])) for r in lignes])
    cp = np.asarray([int(float(r["classe_predite"])) for r in lignes])
    return xs, ys, ca, cp


def _lire_points_y_pred(dossier_resultats: Path, prefixe: str) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    """Lit un CSV de régression (x[,x1,x2], y_pred) produit par PMC ou RBF."""
    pts = dossier_resultats / f"{prefixe}_points.csv"
    if not pts.is_file():
        return None
    with pts.open(newline="", encoding="utf-8") as fichier:
        lecteur = csv.DictReader(fichier)
        champs = lecteur.fieldnames or []
        if "y_pred" not in champs:
            return None
        lignes = list(lecteur)
    if not lignes:
        return None
    if "x0" in champs and "x1" in champs:
        xs = np.asarray([float(r["x0"]) for r in lignes])
        ys = np.asarray([float(r["x1"]) for r in lignes])
    elif "x1" in champs and "x2" in champs:
        xs = np.asarray([float(r["x1"]) for r in lignes])
        ys = np.asarray([float(r["x2"]) for r in lignes])
    else:
        cle_x = next((c for c in ("x", "x0", "x1") if c in champs), champs[0])
        xs = np.asarray([float(r[cle_x]) for r in lignes])
        ys = np.zeros(len(lignes))
    yp = np.asarray([float(r["y_pred"]) for r in lignes])
    return xs, ys, yp


def _resultats_coherents(jeu: JeuCasTests, n_points: int) -> bool:
    return n_points == len(jeu.X)


def _graphique_multiclasse_attendues_seules(
    jeu: JeuCasTests,
    prefixe: str,
    destination: Path | None,
    *,
    message: str,
) -> bool:
    """Données + répartition attendue quand les CSV C++ ne correspondent pas au cas."""
    X = np.asarray(jeu.X, dtype=float)
    Y = np.asarray(jeu.Y, dtype=float)
    k = _nb_classes(Y)
    classes = _classes_depuis_y(Y)

    if k >= 3:
        fig, axes = plt.subplots(1, 2, figsize=FIGSIZE_MC, sharex=True, sharey=True)
    else:
        fig, axes = plt.subplots(1, 2, figsize=FIGSIZE_2D, sharex=True, sharey=True)
    eff = _nuage_reference(axes[0], X, Y, titre="Données (référence)")
    _annoter_effectifs(axes[0], eff, k=k)
    _nuage_par_classes(
        axes[1],
        X[:, 0],
        X[:, 1],
        classes,
        k=k,
        titre="Répartition des classes attendues",
        effectifs=_effectifs(classes, k),
    )
    xmin, xmax, ymin, ymax = _bornes_2d(X)
    for ax in axes:
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
    fig.suptitle(
        f"Cas {jeu.numero} — {LIBELLES.get(prefixe, prefixe)} | {message}",
        fontsize=10,
    )
    return _finaliser_figure(fig, destination)


def _graphique_msv_sur_one_hot(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
) -> bool:
    """MSV sur 1re colonne one-hot : zones + comparaison (rapport)."""
    X = np.asarray(jeu.X, dtype=float)
    if X.shape[1] < 2:
        return _graphique_donnees_seules(jeu, prefixe, destination)

    poids_f = dossier_resultats / f"{prefixe}_poids.csv"
    if not poids_f.is_file():
        return _graphique_donnees_seules(jeu, prefixe, destination)

    w = _lire_poids(poids_f)
    xmin, xmax, ymin, ymax = _bornes_2d(X)
    xlim, ylim = (xmin, xmax), (ymin, ymax)
    xx, yy, zz = _grille_hyperplan_binaire(w, xlim, ylim)
    xs, ys, ca, cp = _predire_hyperplan_sur_jeu(jeu, w)
    k = _nb_classes(jeu.Y)

    return _graphique_classif_complet(
        jeu,
        prefixe,
        destination,
        xx=xx,
        yy=yy,
        zz=zz,
        xs=xs,
        ys=ys,
        ca=ca,
        cp=cp,
        k=max(k, 2),
        libelle_zones="Zones — MSV (SVM)",
        dossier_resultats=dossier_resultats,
        cle_metrique="precision",
        poids_msv=w,
        afficher_marges_msv=True,
    )


def _graphique_donnees_seules(jeu: JeuCasTests, prefixe: str, destination: Path | None) -> bool:
    X = np.asarray(jeu.X, dtype=float)
    Y = np.asarray(jeu.Y, dtype=float)
    if X.shape[1] == 1 and Y.ndim == 1:
        fig, ax = plt.subplots(figsize=(6.0, 4.0))
        ax.scatter(X[:, 0], Y, color=COULEURS_REF[0])
        ax.set_title(f"Cas {jeu.numero} — données")
        ax.grid(True, alpha=0.2)
    elif X.shape[1] >= 2:
        fig, ax = plt.subplots(figsize=(6.0, 4.5))
        _nuage_reference(ax, X, Y, titre=f"Cas {jeu.numero} — données")
        xmin, xmax, ymin, ymax = _bornes_2d(X)
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
    else:
        fig = plt.figure(figsize=FIGSIZE_3D)
        ax = fig.add_subplot(111, projection="3d")
        ax.scatter(X[:, 0], X[:, 1], Y.ravel(), color=COULEURS_REF[0])
        ax.set_title(f"Cas {jeu.numero} — données")
    fig.suptitle(f"{LIBELLES.get(prefixe, prefixe)} (résultats C++ indisponibles)", fontsize=10)
    return _finaliser_figure(fig, destination)


def _graphique_binaire_frontiere(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
) -> bool:
    X = np.asarray(jeu.X, dtype=float)
    if X.shape[1] < 2:
        return _graphique_donnees_seules(jeu, prefixe, destination)

    poids_f = dossier_resultats / f"{prefixe}_poids.csv"
    if not poids_f.is_file():
        return _graphique_donnees_seules(jeu, prefixe, destination)

    w = _lire_poids(poids_f)
    dim_attendue = X.shape[1] + 1
    if len(w) != dim_attendue:
        return _graphique_donnees_seules(jeu, prefixe, destination)

    xmin, xmax, ymin, ymax = _bornes_2d(X)
    xlim, ylim = (xmin, xmax), (ymin, ymax)
    xx, yy, zz = _grille_hyperplan_binaire(w, xlim, ylim)
    xs, ys, ca, cp = _predire_hyperplan_sur_jeu(jeu, w)
    k = _nb_classes(jeu.Y)

    return _graphique_classif_complet(
        jeu,
        prefixe,
        destination,
        xx=xx,
        yy=yy,
        zz=zz,
        xs=xs,
        ys=ys,
        ca=ca,
        cp=cp,
        k=max(k, 2),
        libelle_zones=f"Zones — {LIBELLES.get(prefixe, prefixe)}",
        dossier_resultats=dossier_resultats,
        cle_metrique="precision",
        poids_msv=w if prefixe == "msv" else None,
        afficher_marges_msv=prefixe == "msv",
    )


def _graphique_classif_multiclasse(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
    *,
    avec_frontiere: bool = False,
) -> bool:
    X = np.asarray(jeu.X, dtype=float)
    if X.shape[1] < 2:
        return _graphique_donnees_seules(jeu, prefixe, destination)

    poids_f = dossier_resultats / f"{prefixe}_poids.csv"
    if not poids_f.is_file():
        return _graphique_donnees_seules(jeu, prefixe, destination)

    ovr_f = dossier_resultats / f"{prefixe}_ovr_poids.csv"
    poids_ovr = _lire_poids_ovr(ovr_f)
    xmin, xmax, ymin, ymax = _bornes_2d(X)
    xlim, ylim = (xmin, xmax), (ymin, ymax)
    k = _nb_classes(jeu.Y)

    dim_attendue = X.shape[1] + 1
    ovr_ok = (
        poids_ovr
        and len(poids_ovr) >= k
        and all(len(w) == dim_attendue for w in poids_ovr)
    )
    if ovr_ok:
        xx, yy, zz = _grille_ovr_classes(poids_ovr, xlim, ylim)
        xs, ys = X[:, 0], X[:, 1]
        ca = _classes_depuis_y(jeu.Y)
        cp = _classes_predites_ovr(X, poids_ovr)
    elif avec_frontiere:
        w = _lire_poids(poids_f)
        xx, yy, zz = _grille_hyperplan_binaire(w, xlim, ylim)
        xs, ys, ca, cp = _predire_hyperplan_sur_jeu(jeu, w)
    else:
        return _graphique_donnees_seules(jeu, prefixe, destination)

    return _graphique_classif_complet(
        jeu,
        prefixe,
        destination,
        xx=xx,
        yy=yy,
        zz=zz,
        xs=xs,
        ys=ys,
        ca=ca,
        cp=cp,
        k=max(k, 2),
        libelle_zones=f"Zones — {LIBELLES.get(prefixe, prefixe)}",
        dossier_resultats=dossier_resultats,
        cle_metrique="precision",
    )


def _graphique_pmc_zones(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
) -> bool:
    """PMC : données | zones | comparaison gros/petit (2 panneaux + comparaison)."""
    X = np.asarray(jeu.X, dtype=float)
    Y = np.asarray(jeu.Y, dtype=float)
    if X.shape[1] < 2:
        return _graphique_donnees_seules(jeu, prefixe, destination)

    k = _nb_classes(Y)
    xmin, xmax, ymin, ymax = _bornes_2d(X)
    xlim, ylim = (xmin, xmax), (ymin, ymax)

    modele = lire_modele_pmc(dossier_resultats / f"{prefixe}_modele.csv")
    if modele is None or modele.nb_entrees != 2:
        return _graphique_multiclasse_attendues_seules(
            jeu,
            prefixe,
            destination,
            message="modèle PMC absent — relancer ml_runner",
        )

    preds = _obtenir_predictions_classif(jeu, prefixe, dossier_resultats, modele_pmc=modele)
    if preds is None:
        return _graphique_donnees_seules(jeu, prefixe, destination)
    xs, ys, ca, cp = preds

    try:
        xx, yy, zz = grille_classes_pmc(modele, xlim, ylim, resolution=RESOLUTION_ZONES)
    except ValueError:
        return _graphique_donnees_seules(jeu, prefixe, destination)

    return _graphique_classif_complet(
        jeu,
        prefixe,
        destination,
        xx=xx,
        yy=yy,
        zz=zz,
        xs=xs,
        ys=ys,
        ca=ca,
        cp=cp,
        k=k,
        libelle_zones="Zones prédites (PMC)",
        dossier_resultats=dossier_resultats,
        cle_metrique="precision_pmc",
        suffixe_metrique="préc. PMC",
    )


def _graphique_knn_classif(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
) -> bool:
    X = np.asarray(jeu.X, dtype=float)
    Y = np.asarray(jeu.Y, dtype=float)
    if X.shape[1] < 2:
        return _graphique_donnees_seules(jeu, prefixe, destination)

    k = _nb_classes(Y)
    xmin, xmax, ymin, ymax = _bornes_2d(X)
    xlim, ylim = (xmin, xmax), (ymin, ymax)

    modele = lire_modele_knn(dossier_resultats / "algorithme_personnalise_modele.csv")
    if modele is None or modele.nb_features != 2:
        return False

    preds = _obtenir_predictions_classif(jeu, prefixe, dossier_resultats)
    if preds is None:
        return False
    xs, ys, ca, cp = preds

    try:
        xx, yy, zz = grille_classes_knn(modele, xlim, ylim, resolution=RESOLUTION_ZONES)
    except ValueError:
        return False

    return _graphique_classif_complet(
        jeu,
        prefixe,
        destination,
        xx=xx,
        yy=yy,
        zz=zz,
        xs=xs,
        ys=ys,
        ca=ca,
        cp=cp,
        k=k,
        libelle_zones="Zones prédites (k-NN)",
        dossier_resultats=dossier_resultats,
        cle_metrique="precision",
        suffixe_metrique="préc.",
    )


def _graphique_rbf_classif(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
) -> bool:
    X = np.asarray(jeu.X, dtype=float)
    Y = np.asarray(jeu.Y, dtype=float)
    if X.shape[1] < 2:
        return _graphique_donnees_seules(jeu, prefixe, destination)

    k = _nb_classes(Y)
    xmin, xmax, ymin, ymax = _bornes_2d(X)
    xlim, ylim = (xmin, xmax), (ymin, ymax)

    modele = lire_modele_rbf(dossier_resultats / "rbf_modele.csv")
    if modele is None or modele.nb_entrees != 2:
        return False

    preds = _obtenir_predictions_classif(jeu, prefixe, dossier_resultats, modele_rbf=modele)
    if preds is None:
        return False
    xs, ys, ca, cp = preds

    try:
        xx, yy, zz = grille_classes_rbf(modele, xlim, ylim, resolution=RESOLUTION_ZONES)
    except ValueError:
        return False

    return _graphique_classif_complet(
        jeu,
        prefixe,
        destination,
        xx=xx,
        yy=yy,
        zz=zz,
        xs=xs,
        ys=ys,
        ca=ca,
        cp=cp,
        k=k,
        libelle_zones="Zones prédites (RBF)",
        dossier_resultats=dossier_resultats,
        cle_metrique="precision",
        suffixe_metrique="préc.",
    )


def _tracer_comparaison_regression_1d(
    ax,
    xs: np.ndarray,
    y_reel: np.ndarray,
    y_pred: np.ndarray,
    *,
    titre: str = "y réel (gros) · y prédit (petit)",
) -> None:
    s_att, s_pred = _tailles_comparaison(len(xs))
    ax.scatter(
        xs,
        y_reel,
        color=COULEURS_REF[0],
        s=s_att,
        alpha=0.5,
        edgecolors="0.25",
        label="y réel",
        zorder=2,
    )
    errs = ~np.isclose(y_reel, y_pred, rtol=1e-4, atol=1e-6)
    bords = [COULEUR_ERREUR if e else "black" for e in errs]
    epaisseurs = [EPAISSEUR_ERREUR if e else 0.7 for e in errs]
    ax.scatter(
        xs,
        y_pred,
        color=COULEURS_REF[1],
        s=s_pred,
        edgecolors=bords,
        linewidths=epaisseurs,
        label="y prédit",
        zorder=4,
    )
    ax.set_title(titre, fontsize=10)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.grid(True, alpha=0.2)
    ax.legend(fontsize=7)


def _graphique_regression_1d(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
    *,
    variante_pmc: bool = False,
) -> bool:
    X = np.asarray(jeu.X, dtype=float).reshape(-1, 1)
    Y = np.asarray(jeu.Y, dtype=float).ravel()
    xmin, xmax = float(np.min(X)), float(np.max(X))
    marge = max((xmax - xmin) * 0.12, 0.25)
    xlim = (xmin - marge, xmax + marge)

    xs_t: np.ndarray | None = None
    yp_t: np.ndarray | None = None

    donnees = _lire_points_y_pred(dossier_resultats, prefixe)
    if donnees is not None:
        xs_pts, _, yp = donnees
        idx = np.argsort(xs_pts)
        xs_t, yp_t = xs_pts[idx], yp[idx]
    elif prefixe == "regression_lineaire":
        poids_f = dossier_resultats / f"{prefixe}_poids.csv"
        if poids_f.is_file():
            xs_t, yp_t = _grille_regression_lineaire_1d(_lire_poids(poids_f), xlim)
    elif prefixe in {"classification_lineaire", "msv"}:
        poids_f = dossier_resultats / f"{prefixe}_poids.csv"
        if poids_f.is_file():
            xs_t, yp_t = _grille_regression_lineaire_1d(_lire_poids(poids_f), xlim)
    elif variante_pmc:
        modele = lire_modele_pmc(dossier_resultats / f"{prefixe}_modele.csv")
        if modele is not None and modele.nb_entrees == 1:
            xs_t, yp_t = grille_regression_pmc_1d(modele, xlim)
    else:
        modele = lire_modele_rbf(dossier_resultats / "rbf_modele.csv")
        if modele is not None and modele.nb_entrees == 1:
            xs_t, yp_t = grille_regression_rbf_1d(modele, xlim)

    if xs_t is None or yp_t is None:
        return False

    y_pred_data = np.interp(X[:, 0], xs_t, yp_t)

    fig, axes = plt.subplots(1, 3, figsize=FIGSIZE_MC, sharey=True)
    axes[0].scatter(X[:, 0], Y, color=COULEURS_REF[0], s=_taille_points(len(X)))
    axes[0].set_title("Données (référence)", fontsize=10)
    axes[0].set_xlabel("x")
    axes[0].set_ylabel("y")
    axes[0].grid(True, alpha=0.2)

    couleur = COULEURS_REF[1] if variante_pmc else "tab:green"
    axes[1].plot(xs_t, yp_t, color=couleur, linewidth=2.0, label="courbe prédite")
    _, s_pred = _tailles_comparaison(len(X))
    axes[1].scatter(
        X[:, 0],
        y_pred_data,
        color=couleur,
        s=s_pred,
        edgecolors="black",
        linewidths=0.6,
        label="prédictions (petit)",
        zorder=4,
    )
    axes[1].set_title("Courbe + prédictions", fontsize=10)
    axes[1].set_xlabel("x")
    axes[1].grid(True, alpha=0.2)
    axes[1].legend(fontsize=7)

    _tracer_comparaison_regression_1d(axes[2], X[:, 0], Y, y_pred_data)

    cle_metrique = "precision_pmc" if variante_pmc else "mse"
    metrique = _lire_metrique(dossier_resultats / f"{prefixe}_metrics.csv", cle_metrique)
    titre = f"Cas {jeu.numero} — {LIBELLES.get(prefixe, prefixe)}"
    if metrique is not None:
        titre += f" | {cle_metrique}={metrique:.4g}"
    fig.suptitle(titre, fontsize=11)
    return _finaliser_figure(fig, destination)


def _y_pred_aux_points_regression(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    *,
    variante_pmc: bool,
) -> np.ndarray | None:
    X = np.asarray(jeu.X, dtype=float)
    donnees = _lire_points_y_pred(dossier_resultats, prefixe)
    if donnees is not None and _resultats_coherents(jeu, len(donnees[2])):
        _, _, zs = donnees
        if len(zs) == len(X):
            return zs
    if prefixe == "regression_lineaire":
        return _y_pred_depuis_poids(prefixe, dossier_resultats, jeu)
    if prefixe in {"classification_lineaire", "msv"}:
        return _y_pred_depuis_poids(prefixe, dossier_resultats, jeu)
    if variante_pmc:
        modele = lire_modele_pmc(dossier_resultats / f"{prefixe}_modele.csv")
        if modele is not None and modele.nb_entrees == 2:
            return np.array(
                [
                    predire_pmc(modele, X[i], classification=False)[0]
                    for i in range(len(X))
                ]
            )
    else:
        modele = lire_modele_rbf(dossier_resultats / "rbf_modele.csv")
        if modele is not None and modele.nb_entrees == 2:
            return np.array([predire_rbf(modele, X[i])[0] for i in range(len(X))])
    return None


def _tracer_comparaison_regression_3d(
    ax,
    X: np.ndarray,
    y_reel: np.ndarray,
    y_pred: np.ndarray,
) -> None:
    s_att, s_pred = _tailles_comparaison(len(X))
    ax.scatter(
        X[:, 0],
        X[:, 1],
        y_reel,
        color=COULEURS_REF[0],
        s=s_att,
        alpha=0.5,
        depthshade=True,
        label="y réel",
    )
    errs = ~np.isclose(y_reel, y_pred, rtol=1e-3, atol=1e-5)
    bords = [COULEUR_ERREUR if e else "black" for e in errs]
    epaisseurs = [EPAISSEUR_ERREUR if e else 0.6 for e in errs]
    ax.scatter(
        X[:, 0],
        X[:, 1],
        y_pred,
        color=COULEURS_REF[1],
        s=s_pred,
        edgecolors=bords,
        linewidths=epaisseurs,
        depthshade=True,
        label="y prédit",
    )
    ax.set_title("y réel (gros) · y prédit (petit)", fontsize=10)
    ax.set_xlabel("x0")
    ax.set_ylabel("x1")
    ax.set_zlabel("y")
    ax.legend(fontsize=7)


def _graphique_regression_3d(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
    *,
    variante_pmc: bool = False,
) -> bool:
    X = np.asarray(jeu.X, dtype=float)
    Y = np.asarray(jeu.Y, dtype=float).ravel()
    xmin, xmax, ymin, ymax = _bornes_2d(X)
    xlim, ylim = (xmin, xmax), (ymin, ymax)

    surface_ok = False
    y_pred_data: np.ndarray | None = None
    fig = plt.figure(figsize=(14.0, 4.8))
    ax0 = fig.add_subplot(1, 3, 1, projection="3d")
    ax0.scatter(X[:, 0], X[:, 1], Y, color=COULEURS_REF[0], s=_taille_points(len(X)))
    ax0.set_title("Données (référence)", fontsize=10)
    ax0.set_xlabel("x0")
    ax0.set_ylabel("x1")
    ax0.set_zlabel("y")

    ax1 = fig.add_subplot(1, 3, 2, projection="3d")
    couleur = COULEURS_REF[1] if variante_pmc else "tab:green"

    y_pred_data = _y_pred_aux_points_regression(
        jeu, prefixe, dossier_resultats, variante_pmc=variante_pmc
    )

    donnees = _lire_points_y_pred(dossier_resultats, prefixe)
    if donnees is not None and _resultats_coherents(jeu, len(donnees[2])):
        xs, ys, zs = donnees
        ax1.scatter(xs, ys, zs, color=couleur, s=35)
        surface_ok = True
    elif prefixe == "regression_lineaire":
        poids_f = dossier_resultats / f"{prefixe}_poids.csv"
        if poids_f.is_file():
            xx, yy, zz = _grille_regression_lineaire_2d(_lire_poids(poids_f), xlim, ylim)
            ax1.plot_surface(xx, yy, zz, alpha=0.55, color=couleur, edgecolor="none")
            surface_ok = True
    elif prefixe in {"classification_lineaire", "msv"}:
        poids_f = dossier_resultats / f"{prefixe}_poids.csv"
        if poids_f.is_file():
            xx, yy, zz = _grille_regression_lineaire_2d(_lire_poids(poids_f), xlim, ylim)
            ax1.plot_surface(xx, yy, zz, alpha=0.55, color=COULEURS_REF[1], edgecolor="none")
            surface_ok = True
    elif variante_pmc:
        modele = lire_modele_pmc(dossier_resultats / f"{prefixe}_modele.csv")
        if modele is not None and modele.nb_entrees == 2:
            xx, yy, zz = grille_regression_pmc_2d(modele, xlim, ylim)
            ax1.plot_surface(xx, yy, zz, alpha=0.55, color=couleur, edgecolor="none")
            surface_ok = True
    else:
        modele = lire_modele_rbf(dossier_resultats / "rbf_modele.csv")
        if modele is not None and modele.nb_entrees == 2:
            xx, yy, zz = grille_regression_rbf_2d(modele, xlim, ylim)
            ax1.plot_surface(xx, yy, zz, alpha=0.55, color=couleur, edgecolor="none")
            surface_ok = True

    if not surface_ok or y_pred_data is None:
        plt.close(fig)
        return False

    _, s_pred = _tailles_comparaison(len(X))
    ax1.scatter(
        X[:, 0],
        X[:, 1],
        y_pred_data,
        color=couleur,
        s=s_pred,
        edgecolors="black",
        linewidths=0.6,
        depthshade=True,
    )
    ax1.set_title("Surface + prédictions", fontsize=10)
    ax1.set_xlabel("x0")
    ax1.set_ylabel("x1")
    ax1.set_zlabel("y prédit")

    ax2 = fig.add_subplot(1, 3, 3, projection="3d")
    _tracer_comparaison_regression_3d(ax2, X, Y, y_pred_data)

    mse = _lire_metrique(dossier_resultats / f"{prefixe}_metrics.csv", "mse")
    titre = f"Cas {jeu.numero} — {LIBELLES.get(prefixe, prefixe)}"
    if mse is not None:
        titre += f" | MSE={mse:.4g}"
    fig.suptitle(titre, fontsize=11)
    return _finaliser_figure(fig, destination)


def _graphique_regression_lineaire(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
) -> bool:
    """Régression linéaire : 3 panneaux (données | surface/courbe | comparaison)."""
    X = np.asarray(jeu.X, dtype=float)
    y_reel = _y_scalar_pour_regression(jeu)
    y_pred = _y_pred_depuis_poids(prefixe, dossier_resultats, jeu)
    if y_pred is None:
        return False

    if X.shape[1] == 1:
        return _graphique_regression_1d(jeu, prefixe, dossier_resultats, destination)

    xmin, xmax, ymin, ymax = _bornes_2d(X)
    xlim, ylim = (xmin, xmax), (ymin, ymax)
    poids = _lire_poids(dossier_resultats / f"{prefixe}_poids.csv")

    fig = plt.figure(figsize=(14.0, 4.8))
    ax0 = fig.add_subplot(1, 3, 1, projection="3d")
    ax0.scatter(X[:, 0], X[:, 1], y_reel, color=COULEURS_REF[0], s=_taille_points(len(X)))
    ax0.set_title("Données (référence)", fontsize=10)
    ax0.set_xlabel("x0")
    ax0.set_ylabel("x1")
    ax0.set_zlabel("y")

    ax1 = fig.add_subplot(1, 3, 2, projection="3d")
    xx, yy, zz = _grille_regression_lineaire_2d(poids, xlim, ylim)
    ax1.plot_surface(xx, yy, zz, alpha=0.55, color="tab:green", edgecolor="none")
    _, s_pred = _tailles_comparaison(len(X))
    ax1.scatter(
        X[:, 0],
        X[:, 1],
        y_pred,
        color="tab:green",
        s=s_pred,
        edgecolors="black",
        linewidths=0.6,
        depthshade=True,
    )
    ax1.set_title("Plan de régression + prédictions", fontsize=10)
    ax1.set_xlabel("x0")
    ax1.set_ylabel("x1")
    ax1.set_zlabel("y prédit")

    ax2 = fig.add_subplot(1, 3, 3, projection="3d")
    _tracer_comparaison_regression_3d(ax2, X, y_reel, y_pred)

    mse = _lire_metrique(dossier_resultats / f"{prefixe}_metrics.csv", "mse")
    titre = f"Cas {jeu.numero} — {LIBELLES.get(prefixe, prefixe)}"
    if mse is not None:
        titre += f" | MSE={mse:.4g}"
    fig.suptitle(titre, fontsize=11)
    return _finaliser_figure(fig, destination)


def _graphique_classif_sur_regression_1d(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
) -> bool:
    """Classif. linéaire / MSV sur jeu de régression 1D : score linéaire vs y réel."""
    y_pred = _y_pred_depuis_poids(prefixe, dossier_resultats, jeu)
    if y_pred is None:
        return False
    X = np.asarray(jeu.X, dtype=float).reshape(-1, 1)
    Y = np.asarray(jeu.Y, dtype=float).ravel()
    xmin, xmax = float(np.min(X)), float(np.max(X))
    marge = max((xmax - xmin) * 0.12, 0.25)
    xlim = (xmin - marge, xmax + marge)
    poids = _lire_poids(dossier_resultats / f"{prefixe}_poids.csv")
    xs_t, scores_t = _grille_regression_lineaire_1d(poids, xlim)

    fig, axes = plt.subplots(1, 3, figsize=FIGSIZE_MC, sharey=True)
    axes[0].scatter(X[:, 0], Y, color=COULEURS_REF[0], s=_taille_points(len(X)))
    axes[0].set_title("Données (référence)", fontsize=10)
    axes[0].set_xlabel("x")
    axes[0].set_ylabel("y")
    axes[0].grid(True, alpha=0.2)

    axes[1].plot(xs_t, scores_t, color=COULEURS_REF[1], linewidth=2.0, label="score linéaire")
    _, s_pred = _tailles_comparaison(len(X))
    axes[1].scatter(
        X[:, 0],
        y_pred,
        color=COULEURS_REF[1],
        s=s_pred,
        edgecolors="black",
        linewidths=0.6,
        label="score (petit)",
        zorder=4,
    )
    axes[1].set_title("Score linéaire sur les points", fontsize=10)
    axes[1].set_xlabel("x")
    axes[1].grid(True, alpha=0.2)
    axes[1].legend(fontsize=7)

    _tracer_comparaison_regression_1d(axes[2], X[:, 0], Y, y_pred, titre="y réel · score prédit")

    cle = "precision" if prefixe in {"classification_lineaire", "msv"} else "mse"
    metrique = _lire_metrique(dossier_resultats / f"{prefixe}_metrics.csv", cle)
    titre = f"Cas {jeu.numero} — {LIBELLES.get(prefixe, prefixe)}"
    if metrique is not None:
        titre += f" | {cle}={metrique:.4g}"
    fig.suptitle(titre, fontsize=11)
    return _finaliser_figure(fig, destination)


def _graphique_regression_1d_donnees_seules(jeu: JeuCasTests, prefixe: str, destination: Path | None) -> bool:
    X = np.asarray(jeu.X, dtype=float).reshape(-1, 1)
    Y = np.asarray(jeu.Y, dtype=float).ravel()
    fig, ax = plt.subplots(figsize=(6.0, 4.0))
    ax.scatter(X[:, 0], Y, color=COULEURS_REF[0])
    ax.set_title(f"Cas {jeu.numero} — données (y_pred manquant)")
    ax.grid(True, alpha=0.2)
    fig.suptitle(LIBELLES.get(prefixe, prefixe), fontsize=10)
    return _finaliser_figure(fig, destination)


def _graphique_regression_3d_donnees_seules(jeu: JeuCasTests, prefixe: str, destination: Path | None) -> bool:
    X = np.asarray(jeu.X, dtype=float)
    Y = np.asarray(jeu.Y, dtype=float).ravel()
    fig = plt.figure(figsize=FIGSIZE_3D)
    ax = fig.add_subplot(111, projection="3d")
    ax.scatter(X[:, 0], X[:, 1], Y, color=COULEURS_REF[0])
    ax.set_title(f"Cas {jeu.numero} — données (y_pred manquant)")
    fig.suptitle(LIBELLES.get(prefixe, prefixe), fontsize=10)
    return _finaliser_figure(fig, destination)


def _est_regression(jeu: JeuCasTests) -> bool:
    Y = np.asarray(jeu.Y, dtype=float)
    if Y.ndim == 1:
        return not np.all(np.isin(Y, [-1.0, 1.0]))
    return False


def _generer_un_graphique(
    jeu: JeuCasTests,
    prefixe: str,
    dossier_resultats: Path,
    destination: Path | None,
) -> bool:
    n = jeu.numero
    Y = np.asarray(jeu.Y, dtype=float)
    regression = _est_regression(jeu)

    if prefixe in {"classification_lineaire", "msv"}:
        if regression:
            if jeu.X.shape[1] >= 2:
                ok = _graphique_regression_3d(jeu, prefixe, dossier_resultats, destination)
                if ok:
                    return True
            ok = _graphique_classif_sur_regression_1d(jeu, prefixe, dossier_resultats, destination)
            if ok:
                return True
            return _graphique_regression_1d(jeu, prefixe, dossier_resultats, destination)
        if n == 6:
            if prefixe == "msv":
                return _graphique_msv_sur_one_hot(
                    jeu, prefixe, dossier_resultats, destination
                )
            return _graphique_classif_multiclasse(
                jeu, prefixe, dossier_resultats, destination, avec_frontiere=True
            )
        if prefixe == "msv" and Y.ndim == 2 and Y.shape[1] > 1:
            return _graphique_msv_sur_one_hot(jeu, prefixe, dossier_resultats, destination)
        if prefixe == "classification_lineaire" and Y.ndim == 2 and Y.shape[1] > 1:
            return _graphique_classif_multiclasse(
                jeu, prefixe, dossier_resultats, destination, avec_frontiere=True
            )
        return _graphique_binaire_frontiere(jeu, prefixe, dossier_resultats, destination)

    if prefixe == "pmc_tanh" and not regression and n <= 7:
        return _graphique_pmc_zones(jeu, prefixe, dossier_resultats, destination)

    if prefixe == "rbf" and not regression and n <= 7:
        ok = _graphique_rbf_classif(jeu, prefixe, dossier_resultats, destination)
        if not ok:
            return _graphique_donnees_seules(jeu, prefixe, destination)
        return ok

    if prefixe == "algorithme_personnalise" and not regression and n <= 7:
        ok = _graphique_knn_classif(jeu, prefixe, dossier_resultats, destination)
        if not ok:
            return _graphique_donnees_seules(jeu, prefixe, destination)
        return ok

    if prefixe == "regression_lineaire":
        ok = _graphique_regression_lineaire(jeu, prefixe, dossier_resultats, destination)
        if ok:
            return True
        if regression and jeu.X.shape[1] == 1:
            return _graphique_regression_1d(jeu, prefixe, dossier_resultats, destination)
        if regression and jeu.X.shape[1] >= 2:
            ok = _graphique_regression_3d(jeu, prefixe, dossier_resultats, destination)
            if ok:
                return True
        return _graphique_donnees_seules(jeu, prefixe, destination)

    if prefixe == "rbf" and regression and jeu.X.shape[1] == 1 and n in {8, 9}:
        return _graphique_regression_1d(jeu, prefixe, dossier_resultats, destination)

    if prefixe in {"regression_lineaire", "pmc_tanh", "rbf", "algorithme_personnalise"} and regression and jeu.X.shape[1] == 1:
        ok = _graphique_regression_1d(
            jeu, prefixe, dossier_resultats, destination, variante_pmc=(prefixe == "pmc_tanh")
        )
        if not ok:
            return _graphique_regression_1d_donnees_seules(jeu, prefixe, destination)
        return ok

    if prefixe in {"regression_lineaire", "pmc_tanh", "rbf", "algorithme_personnalise"} and regression and jeu.X.shape[1] >= 2:
        ok = _graphique_regression_3d(
            jeu, prefixe, dossier_resultats, destination, variante_pmc=(prefixe == "pmc_tanh")
        )
        if not ok:
            return _graphique_regression_3d_donnees_seules(jeu, prefixe, destination)
        return ok

    return _graphique_donnees_seules(jeu, prefixe, destination)


def dossier_graphiques_cas(numero: int) -> Path:
    return DOSSIER_CAS / str(numero) / "graphiques"


def generer_graphiques_cas(
    jeu: JeuCasTests,
    *,
    dossier_resultats: Path | None = None,
    sauvegarder_metriques: bool = True,
) -> list[Path]:
    res = dossier_resultats or DOSSIER_RESULTATS
    sortie_dir = dossier_graphiques_cas(jeu.numero)
    sortie_dir.mkdir(parents=True, exist_ok=True)
    produits: list[Path] = []

    with mode_affichage(False):
        for prefixe in GRAPHIQUES_PAR_CAS.get(jeu.numero, ()):
            destination = sortie_dir / f"cas_{jeu.numero}_{prefixe}.png"
            if _generer_un_graphique(jeu, prefixe, res, destination):
                produits.append(destination)

    if sauvegarder_metriques:
        metriques: dict[str, float] = {}
        for prefixe in GRAPHIQUES_PAR_CAS.get(jeu.numero, ()):
            fichier = res / f"{prefixe}_metrics.csv"
            if not fichier.is_file():
                continue
            with fichier.open(newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    nom = row.get("nom", "")
                    if nom:
                        metriques[f"{prefixe}.{nom}"] = float(row["valeur"])
        donnees_dir = DOSSIER_CAS / str(jeu.numero) / "donnees"
        donnees_dir.mkdir(parents=True, exist_ok=True)
        (donnees_dir / "metriques.json").write_text(
            json.dumps(metriques, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    return produits


def afficher_graphiques_cas(
    jeu: JeuCasTests,
    *,
    dossier_resultats: Path | None = None,
    sauvegarder: bool = True,
) -> int:
    _assurer_matplotlib_inline()
    res = dossier_resultats or DOSSIER_RESULTATS
    sortie_dir = dossier_graphiques_cas(jeu.numero)
    nb = 0

    with mode_affichage(True):
        for prefixe in GRAPHIQUES_PAR_CAS.get(jeu.numero, ()):
            libelle = LIBELLES.get(prefixe, prefixe)
            destination = sortie_dir / f"cas_{jeu.numero}_{prefixe}.png" if sauvegarder else None
            print(f"  → {libelle}")
            if _generer_un_graphique(jeu, prefixe, res, destination):
                nb += 1
            else:
                print(f"    (graphique indisponible pour {prefixe})")

    return nb


def generer_tous_graphiques_cas(
    *,
    dossier_resultats: Path | None = None,
) -> dict[int, list[Path]]:
    from api.donnees.cas_tests_reference import TOUS_LES_CAS

    tous: dict[int, list[Path]] = {}
    for jeu in TOUS_LES_CAS:
        tous[jeu.numero] = generer_graphiques_cas(
            jeu, dossier_resultats=dossier_resultats, sauvegarder_metriques=False
        )
    return tous
