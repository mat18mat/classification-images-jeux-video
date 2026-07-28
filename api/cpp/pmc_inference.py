"""Inférence PMC depuis le CSV exporté par le C++ (NaiveMLP)."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class ModelePmc:
    npl: list[int]
    activation: str
  # poids[l][i][j] : couche l (1..L), neurone source i (0=biais), cible j
    poids: list[list[list[float]]]

    @property
    def nb_entrees(self) -> int:
        return self.npl[0] if self.npl else 0

    @property
    def nb_sorties(self) -> int:
        return self.npl[-1] if self.npl else 0

    @property
    def nb_couches(self) -> int:
        return len(self.npl) - 1 if len(self.npl) >= 2 else 0


def _activation(x: np.ndarray, nom: str) -> np.ndarray:
    if nom == "relu":
        return np.maximum(0.0, x)
    if nom in {"sigmoid", "sigm"}:
        return 1.0 / (1.0 + np.exp(-np.clip(x, -500.0, 500.0)))
    return np.tanh(x)


def lire_modele_pmc(chemin: Path) -> ModelePmc | None:
    """Lit un fichier *_modele.csv produit par ecrire_modele_pmc_csv."""
    if not chemin.is_file():
        return None

    meta: dict[str, str] = {}
    poids_bruts: dict[tuple[int, int, int], float] = {}

    with chemin.open(newline="", encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            tag = ligne.get("cle", "")
            if tag in {"type", "activation", "npl", "nb_couches"}:
                meta[tag] = ligne.get("valeur", "")
                continue
            if tag != "poids":
                continue
            reste = ligne.get(None)
            if not reste or len(reste) < 3:
                continue
            l = int(ligne["valeur"])
            i, j, val = int(reste[0]), int(reste[1]), float(reste[2])
            poids_bruts[(l, i, j)] = val

    if "npl" not in meta:
        return None

    npl = [int(x) for x in meta["npl"].split(";") if x]
    if len(npl) < 2:
        return None

    activation = meta.get("activation", "tanh")
    L = len(npl) - 1
    poids: list[list[list[float]]] = []
    for l in range(1, L + 1):
        couche: list[list[float]] = []
        for i in range(npl[l - 1] + 1):
            ligne_w = [0.0] * (npl[l] + 1)
            for j in range(1, npl[l] + 1):
                ligne_w[j] = poids_bruts.get((l, i, j), 0.0)
            couche.append(ligne_w)
        poids.append(couche)

    return ModelePmc(npl=npl, activation=activation, poids=poids)


def predire_pmc(modele: ModelePmc, entree: np.ndarray, *, classification: bool = True) -> np.ndarray:
    """Propagation avant (même logique que NaiveMLP::predire en C++)."""
    x = np.asarray(entree, dtype=float).ravel()
    if x.size != modele.nb_entrees:
        raise ValueError(f"entree de taille {x.size}, attendu {modele.nb_entrees}")

    activations: list[np.ndarray] = []
    couche0 = np.zeros(modele.npl[0] + 1, dtype=float)
    couche0[0] = 1.0
    couche0[1:] = x
    activations.append(couche0)

    for idx, couche_w in enumerate(modele.poids, start=1):
        dim_out = modele.npl[idx]
        suivant = np.zeros(dim_out + 1, dtype=float)
        suivant[0] = 1.0
        precedent = activations[-1]
        for j in range(1, dim_out + 1):
            total = sum(couche_w[i][j] * precedent[i] for i in range(len(precedent)))
            if idx < len(modele.poids):
                total = float(_activation(np.array([total]), modele.activation)[0])
            suivant[j] = total
        activations.append(suivant)

    derniere = activations[-1]
    return derniere[1:].copy()


def classe_depuis_sortie(sortie: np.ndarray) -> int:
    s = np.asarray(sortie, dtype=float).ravel()
    if s.size <= 1:
        return 0 if s[0] >= 0.0 else 1
    return int(np.argmax(s))


def grille_classes_pmc(
    modele: ModelePmc,
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    *,
    resolution: int = 100,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Grille de classes prédites (2D uniquement)."""
    if modele.nb_entrees != 2:
        raise ValueError("grille_classes_pmc : seulement 2 entrées")

    xs = np.linspace(xlim[0], xlim[1], resolution)
    ys = np.linspace(ylim[0], ylim[1], resolution)
    xx, yy = np.meshgrid(xs, ys)
    zz = np.zeros_like(xx, dtype=int)
    for i in range(resolution):
        for j in range(resolution):
            sortie = predire_pmc(modele, np.array([xx[i, j], yy[i, j]]), classification=True)
            zz[i, j] = classe_depuis_sortie(sortie)
    return xx, yy, zz


def grille_regression_pmc_1d(
    modele: ModelePmc,
    xlim: tuple[float, float],
    *,
    n: int = 80,
) -> tuple[np.ndarray, np.ndarray]:
    xs = np.linspace(xlim[0], xlim[1], n)
    ys = np.array([predire_pmc(modele, np.array([x]), classification=False)[0] for x in xs])
    return xs, ys


def grille_regression_pmc_2d(
    modele: ModelePmc,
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
            zz[i, j] = predire_pmc(
                modele, np.array([xx[i, j], yy[i, j]]), classification=False
            )[0]
    return xx, yy, zz


def predire_pmc_simple(
    vecteur: np.ndarray,
    chemin_modele: Path,
    noms_classes: list[str],
    *,
    activation: str = "tanh",
) -> tuple[int, str, dict[str, float]]:
    """API historique — inférence sur un vecteur."""
    modele = lire_modele_pmc(chemin_modele)
    if modele is None:
        score = float(np.mean(vecteur))
        classe_id = int(score >= 0) % max(len(noms_classes), 1)
        nom = noms_classes[classe_id] if classe_id < len(noms_classes) else str(classe_id)
        return classe_id, nom, {nom: score}

    sortie = predire_pmc(modele, vecteur, classification=True)
    classe_id = classe_depuis_sortie(sortie)
    nom = noms_classes[classe_id] if classe_id < len(noms_classes) else str(classe_id)
    scores = {noms_classes[i] if i < len(noms_classes) else str(i): float(sortie[i]) for i in range(len(sortie))}
    return classe_id, nom, scores
