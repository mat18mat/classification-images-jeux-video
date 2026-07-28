"""Fusion CSV gameplay (descripteurs + cibles encodées pour le C++)."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from api.donnees.chemins_jeux import assurer_chemins_gameplay

NOMBRE_CLASSES_GENRE = 3
NOM_FUSION_GENRE = "fusion_genre.csv"
NOM_FUSION_MODE = "fusion_mode.csv"


def encoder_cibles(etiquettes: np.ndarray, cible: str) -> np.ndarray:
    """Cibles ±1 alignées sur le C++ (one-hot genre, binaire mode)."""
    y = np.asarray(etiquettes, dtype=int).ravel()
    if cible == "genre":
        matrice = np.full((len(y), NOMBRE_CLASSES_GENRE), -1.0, dtype=np.float64)
        for indice, classe in enumerate(y):
            if 0 <= classe < NOMBRE_CLASSES_GENRE:
                matrice[indice, classe] = 1.0
        return matrice
    if cible == "mode":
        return np.where(y > 0, -1.0, 1.0).reshape(-1, 1).astype(np.float64)
    raise ValueError(f"Cible inconnue : {cible!r}")


def ecrire_fusion_csv(
    dossier: Path,
    descripteurs: np.ndarray,
    etiquettes: np.ndarray,
    cible: str,
    *,
    indices: np.ndarray | None = None,
) -> Path:
    """Écrit `fusion_{cible}.csv` : descripteurs puis colonnes cibles."""
    x = np.asarray(descripteurs, dtype=np.float64)
    if indices is not None:
        x = x[np.asarray(indices, dtype=int)]
        etiquettes = np.asarray(etiquettes)[np.asarray(indices, dtype=int)]
    cibles = encoder_cibles(etiquettes, cible)

    nom = NOM_FUSION_GENRE if cible == "genre" else NOM_FUSION_MODE
    chemin = dossier / nom
    matrice = np.column_stack([x, cibles])
    np.savetxt(chemin, matrice, delimiter=",", fmt="%.8g")
    return chemin


def synchroniser_fusions(
    dossier: Path,
    *,
    cible: str | None = None,
    indices_entrainement: np.ndarray | None = None,
) -> list[Path]:
    """Regénère fusion_genre/mode à partir des `.npy` du dossier."""
    from api.services.resolution_gameplay import charger_matrices_resolution, lire_resolution_active

    resolution = lire_resolution_active()
    x, y_genre, y_mode = charger_matrices_resolution(dossier, resolution)
    cibles = ("genre", "mode") if cible is None else (cible,)
    chemins: list[Path] = []
    for nom in cibles:
        etiquettes = y_genre if nom == "genre" else y_mode
        chemin = ecrire_fusion_csv(dossier, x, etiquettes, nom, indices=indices_entrainement)
        assurer_chemins_gameplay(dossier, nom)
        chemins.append(chemin)
    return chemins


def lire_metriques_csv(chemin: Path, nom_cle: str) -> float | None:
    if not chemin.is_file():
        return None
    with chemin.open(newline="", encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            if ligne.get("nom") == nom_cle:
                return float(ligne["valeur"])
    return None
