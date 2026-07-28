"""
Jeux de données des 12 cas de tests — copie canonique de
`[Notebook] Cas de tests.ipynb` et `notebooks/Rapport Cas de tests.ipynb`.

Toute régénération CSV (`cpp-python/outils/generer_donnees_syllabus.py`) et tout notebook
doit s'appuyer sur ce module pour garantir les mêmes X/Y que le rapport.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

# Graine fixe pour les cas aléatoires (reproductibilité rapport / validation).
_GRaine_ALEATOIRE = 42


@dataclass(frozen=True)
class JeuCasTests:
    numero: int
    identifiant: str
    fichier_csv: str
    X: np.ndarray
    Y: np.ndarray
  # Y : (n,) binaire/régression, ou (n, K) one-hot ±1 pour PMC multi-classe


def _one_hot_xor_binaire(etiquettes: np.ndarray) -> np.ndarray:
    lignes = []
    for etiquette in etiquettes.astype(int):
        if etiquette >= 0:
            lignes.append([1.0, -1.0])
        else:
            lignes.append([-1.0, 1.0])
    return np.asarray(lignes, dtype=float)


def cas_01_cl_synth_simple() -> JeuCasTests:
    """Linear Simple — 3 points, 2 classes."""
    X = np.array([[1, 1], [2, 3], [3, 3]], dtype=float)
    Y = np.array([1, -1, -1], dtype=float)
    return JeuCasTests(1, "cl_synth_simple", "cl_synth_simple_cpp.csv", X, Y)


def cas_02_cl_synth_multi() -> JeuCasTests:
    """Linear Multiple — 100 points, 2 classes."""
    np.random.seed(_GRaine_ALEATOIRE)
    X = np.concatenate(
        [
            np.random.random((50, 2)) * 0.9 + np.array([1, 1]),
            np.random.random((50, 2)) * 0.9 + np.array([2, 2]),
        ]
    )
    Y = np.concatenate([np.ones((50, 1)), np.ones((50, 1)) * -1.0]).ravel()
    return JeuCasTests(2, "cl_synth_multi", "cl_synth_multi_cpp.csv", X, Y)


def cas_03_cl_synth_xor_classif() -> JeuCasTests:
    """XOR — 4 points, étiquettes ±1 (classif linéaire / MSV)."""
    X = np.array([[1, 0], [0, 1], [0, 0], [1, 1]], dtype=float)
    Y = np.array([1, 1, -1, -1], dtype=float)
    return JeuCasTests(3, "cl_synth_xor_classif", "cl_synth_xor_cpp.csv", X, Y)


def cas_04_pmc_xor() -> JeuCasTests:
    """XOR — même jeu, cibles one-hot ±1 pour PMC multi-sorties."""
    base = cas_03_cl_synth_xor_classif()
    Y_oh = _one_hot_xor_binaire(base.Y)
    return JeuCasTests(4, "pmc_xor", "pmc_xor_cpp.csv", base.X, Y_oh)


def cas_05_cl_synth_cross() -> JeuCasTests:
    """Cross — 500 points binaires, motif +."""
    np.random.seed(_GRaine_ALEATOIRE + 1)
    X = np.random.random((500, 2)) * 2.0 - 1.0
    Y = np.array([1 if abs(p[0]) <= 0.3 or abs(p[1]) <= 0.3 else -1 for p in X], dtype=float)
    return JeuCasTests(5, "cl_synth_cross", "cl_synth_cross_cpp.csv", X, Y)


def cas_06_mc_lineaire() -> JeuCasTests:
    """Multi Linear 3 classes — ~401 points, one-hot ±1 en fin de ligne."""
    np.random.seed(_GRaine_ALEATOIRE + 2)
    X = np.random.random((500, 2)) * 2.0 - 1.0
    Y = np.array(
        [
            [1, -1, -1]
            if -p[0] - p[1] - 0.5 > 0 and p[1] < 0 and p[0] - p[1] - 0.5 < 0
            else [-1, 1, -1]
            if -p[0] - p[1] - 0.5 < 0 and p[1] > 0 and p[0] - p[1] - 0.5 < 0
            else [-1, -1, 1]
            if -p[0] - p[1] - 0.5 < 0 and p[1] < 0 and p[0] - p[1] - 0.5 > 0
            else [-1, -1, -1]
            for p in X
        ],
        dtype=float,
    )
    masque = np.array([not np.all(arr == [-1, -1, -1]) for arr in Y])
    return JeuCasTests(
        6, "mc_lineaire", "mc_lineaire_cpp.csv", X[masque], Y[masque]
    )


def cas_07_mc_cross() -> JeuCasTests:
    """Multi Cross — 1000 points, 3 classes, motif croix."""
    np.random.seed(_GRaine_ALEATOIRE + 3)
    X = np.random.random((1000, 2)) * 2.0 - 1.0
    Y = np.array(
        [
            [1, -1, -1]
            if abs(p[0] % 0.5) <= 0.25 and abs(p[1] % 0.5) > 0.25
            else [-1, 1, -1]
            if abs(p[0] % 0.5) > 0.25 and abs(p[1] % 0.5) <= 0.25
            else [-1, -1, 1]
            for p in X
        ],
        dtype=float,
    )
    return JeuCasTests(7, "mc_cross", "mc_cross_cpp.csv", X, Y)


def cas_08_reg_synth_lin1d() -> JeuCasTests:
    """Linear Simple 2D — régression 1D (2 points)."""
    X = np.array([[1], [2]], dtype=float)
    Y = np.array([2, 3], dtype=float)
    return JeuCasTests(8, "reg_synth_lin1d", "reg_synth_lin1d_cpp.csv", X, Y)


def cas_09_reg_synth_nonlin2d() -> JeuCasTests:
    """Non Linear Simple 2D — 3 points."""
    X = np.array([[1], [2], [3]], dtype=float)
    Y = np.array([2, 3, 2.5], dtype=float)
    return JeuCasTests(9, "reg_synth_nonlin2d", "reg_synth_nonlin2d_cpp.csv", X, Y)


def cas_10_reg_synth_3dlin() -> JeuCasTests:
    """Linear Simple 3D — plan (3 points, 2 features)."""
    X = np.array([[1, 1], [2, 2], [3, 1]], dtype=float)
    Y = np.array([2, 3, 2.5], dtype=float)
    return JeuCasTests(10, "reg_synth_3dlin", "reg_synth_3dlin_cpp.csv", X, Y)


def cas_11_reg_synth_3dtricky() -> JeuCasTests:
    """Linear Tricky 3D — 3 points alignés."""
    X = np.array([[1, 1], [2, 2], [3, 3]], dtype=float)
    Y = np.array([1, 2, 3], dtype=float)
    return JeuCasTests(11, "reg_synth_3dtricky", "reg_synth_3dtricky_cpp.csv", X, Y)


def cas_12_reg_synth_3dnonlin() -> JeuCasTests:
    """Non Linear Simple 3D — 4 points, surface non linéaire."""
    X = np.array([[1, 0], [0, 1], [1, 1], [0, 0]], dtype=float)
    Y = np.array([2, 1, -2, -1], dtype=float)
    return JeuCasTests(12, "reg_synth_3dnonlin", "reg_synth_3dnonlin_cpp.csv", X, Y)


TOUS_LES_CAS: tuple[JeuCasTests, ...] = (
    cas_01_cl_synth_simple(),
    cas_02_cl_synth_multi(),
    cas_03_cl_synth_xor_classif(),
    cas_04_pmc_xor(),
    cas_05_cl_synth_cross(),
    cas_06_mc_lineaire(),
    cas_07_mc_cross(),
    cas_08_reg_synth_lin1d(),
    cas_09_reg_synth_nonlin2d(),
    cas_10_reg_synth_3dlin(),
    cas_11_reg_synth_3dtricky(),
    cas_12_reg_synth_3dnonlin(),
)


def tableau_csv(jeu: JeuCasTests) -> np.ndarray:
    """Matrice prête pour np.savetxt (features + cibles)."""
    X = np.asarray(jeu.X, dtype=float)
    Y = np.asarray(jeu.Y, dtype=float)
    if Y.ndim == 1:
        return np.column_stack([X, Y])
    return np.hstack([X, Y])
