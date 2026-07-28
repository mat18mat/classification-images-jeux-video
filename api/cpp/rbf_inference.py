"""Inférence RBF depuis le CSV exporté par le C++."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class ModeleRbf:
    sigma: float
    utiliser_biais: bool
    centres: list[list[float]]
    poids_sortie: list[list[float]]

    @property
    def nb_entrees(self) -> int:
        return len(self.centres[0]) if self.centres else 0

    @property
    def nb_sorties(self) -> int:
        return len(self.poids_sortie)


def _phi_rbf(dist2: float, sigma: float) -> float:
    return float(np.exp(-dist2 / (2.0 * sigma * sigma)))


def lire_modele_rbf(chemin: Path) -> ModeleRbf | None:
    if not chemin.is_file():
        return None

    meta: dict[str, str] = {}
    centres_bruts: dict[tuple[int, int], float] = {}
    poids_bruts: dict[tuple[int, int], float] = {}

    with chemin.open(newline="", encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            tag = ligne.get("cle", "")
            if tag in {"type", "sigma", "utiliser_biais", "K"}:
                meta[tag] = ligne.get("valeur", "")
                continue
            reste = ligne.get(None) or []
            if tag == "centre" and len(reste) >= 2:
                k = int(ligne["valeur"])
                j, val = int(reste[0]), float(reste[1])
                centres_bruts[(k, j)] = val
            elif tag == "poids_sortie" and len(reste) >= 2:
                c = int(ligne["valeur"])
                j, val = int(reste[0]), float(reste[1])
                poids_bruts[(c, j)] = val

    if "K" not in meta or "sigma" not in meta:
        return None

    k_centres = int(meta["K"])
    sigma = float(meta["sigma"])
    utiliser_biais = meta.get("utiliser_biais", "1") in {"1", "true", "True"}

    if not centres_bruts:
        return None
    dim = max(j for _, j in centres_bruts.keys()) + 1
    centres: list[list[float]] = []
    for k in range(k_centres):
        centres.append([centres_bruts.get((k, j), 0.0) for j in range(dim)])

    nb_sorties = max((c for c, _ in poids_bruts), default=-1) + 1
    nb_features = max((j for _, j in poids_bruts), default=-1) + 1
    poids_sortie: list[list[float]] = []
    for c in range(nb_sorties):
        poids_sortie.append([poids_bruts.get((c, j), 0.0) for j in range(nb_features)])

    if not centres or not poids_sortie:
        return None

    return ModeleRbf(
        sigma=sigma,
        utiliser_biais=utiliser_biais,
        centres=centres,
        poids_sortie=poids_sortie,
    )


def _phi_ligne(x: np.ndarray, modele: ModeleRbf) -> np.ndarray:
    phi: list[float] = []
    if modele.utiliser_biais:
        phi.append(1.0)
    x = np.asarray(x, dtype=float).ravel()
    for centre in modele.centres:
        c = np.asarray(centre, dtype=float)
        dist2 = float(np.sum((x - c) ** 2))
        phi.append(_phi_rbf(dist2, modele.sigma))
    return np.asarray(phi, dtype=float)


def predire_rbf(modele: ModeleRbf, entree: np.ndarray) -> np.ndarray:
    phi = _phi_ligne(entree, modele)
    return np.array([float(np.dot(phi, w)) for w in modele.poids_sortie])


def classe_depuis_sortie_rbf(sortie: np.ndarray) -> int:
    s = np.asarray(sortie, dtype=float).ravel()
    if s.size <= 1:
        return 0 if s[0] >= 0.0 else 1
    return int(np.argmax(s))


def grille_classes_rbf(
    modele: ModeleRbf,
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    *,
    resolution: int = 100,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if modele.nb_entrees != 2:
        raise ValueError("grille_classes_rbf : seulement 2 entrées")

    xs = np.linspace(xlim[0], xlim[1], resolution)
    ys = np.linspace(ylim[0], ylim[1], resolution)
    xx, yy = np.meshgrid(xs, ys)
    zz = np.zeros_like(xx, dtype=int)
    for i in range(resolution):
        for j in range(resolution):
            sortie = predire_rbf(modele, np.array([xx[i, j], yy[i, j]]))
            zz[i, j] = classe_depuis_sortie_rbf(sortie)
    return xx, yy, zz


def grille_regression_rbf_1d(
    modele: ModeleRbf,
    xlim: tuple[float, float],
    *,
    n: int = 80,
) -> tuple[np.ndarray, np.ndarray]:
    xs = np.linspace(xlim[0], xlim[1], n)
    ys = np.array([predire_rbf(modele, np.array([x]))[0] for x in xs])
    return xs, ys


def grille_regression_rbf_2d(
    modele: ModeleRbf,
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    *,
    resolution: int = 25,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    xs = np.linspace(xlim[0], xlim[1], resolution)
    ys = np.linspace(ylim[0], ylim[1], resolution)
    xx, yy = np.meshgrid(xs, ys)
    zz = np.zeros_like(xx)
    for i in range(resolution):
        for j in range(resolution):
            zz[i, j] = predire_rbf(modele, np.array([xx[i, j], yy[i, j]]))[0]
    return xx, yy, zz


def predire_rbf_simple(
    vecteur: np.ndarray,
    chemin_modele: Path,
    noms_classes: list[str],
) -> tuple[int, str, dict[str, float]]:
    """API historique — inférence sur un vecteur."""
    modele = lire_modele_rbf(chemin_modele)
    if modele is None:
        score = float(np.mean(vecteur))
        classe_id = int(score >= 0) % max(len(noms_classes), 1)
        nom = noms_classes[classe_id] if classe_id < len(noms_classes) else str(classe_id)
        return classe_id, nom, {nom: score}

    sortie = predire_rbf(modele, vecteur)
    classe_id = classe_depuis_sortie_rbf(sortie)
    nom = noms_classes[classe_id] if classe_id < len(noms_classes) else str(classe_id)
    scores = {
        noms_classes[i] if i < len(noms_classes) else str(i): float(sortie[i])
        for i in range(len(sortie))
    }
    return classe_id, nom, scores
