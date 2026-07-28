"""Résolution active du jeu vectorisé (32 ou 64)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from api.config import dossier_brute_gameplay

RESOLUTIONS_SUPPORTEES = (32, 64)
NOM_FICHIER_RESOLUTION = ".resolution_active"
DIM_DEFAUT = 64


@dataclass(frozen=True)
class InfosResolution:
    resolution: int
    dossier_vecteurs: Path
    fichier_x: Path
    fichier_y_genre: Path
    fichier_y_mode: Path


def _fichier_etat() -> Path:
    return dossier_brute_gameplay() / NOM_FICHIER_RESOLUTION


def normaliser_descripteurs(x: np.ndarray) -> np.ndarray:
    """Passe les pixels 0–255 vers 0–1 si nécessaire (format export externe)."""
    arr = np.asarray(x, dtype=np.float64)
    if arr.size and float(np.nanmax(arr)) > 1.5:
        arr = arr / 255.0
    return arr


def _trouver_fichiers_jeu(dossier: Path, resolution: int) -> tuple[Path, Path, Path] | None:
    """Cherche X/y_genre/y_mode (noms canoniques ou suffixés _32 / _64)."""
    # Prioriser X_32 / y_*_32 (jeu complet) avant X.npy (copie dérivée).
    candidats = (
        (
            dossier / f"X_{resolution}.npy",
            dossier / f"y_genre_{resolution}.npy",
            dossier / f"y_mode_{resolution}.npy",
        ),
        (dossier / "X.npy", dossier / "y_genre.npy", dossier / "y_mode.npy"),
    )
    for fx, fg, fm in candidats:
        if fx.is_file() and fg.is_file() and fm.is_file():
            return fx, fg, fm
    return None


def publier_fichiers_canoniques(dossier_brut: Path | None, resolution: int) -> bool:
    """Copie X_32 → X.npy (normalisé) pour compatibilité pipeline / C++."""
    racine = dossier_brut or dossier_brute_gameplay()
    dossier = dossier_vecteurs(racine, resolution)
    trouves = _trouver_fichiers_jeu(dossier, resolution)
    if trouves is None:
        return False
    fx, fg, fm = trouves
    x = normaliser_descripteurs(np.load(fx))
    yg = np.load(fg)
    ym = np.load(fm)
    np.save(dossier / "X.npy", x)
    np.save(dossier / "y_genre.npy", yg)
    np.save(dossier / "y_mode.npy", ym)
    return True


def lire_resolution_active() -> int:
    chemin = _fichier_etat()
    if chemin.is_file():
        try:
            valeur = int(chemin.read_text(encoding="utf-8").strip())
            if valeur in RESOLUTIONS_SUPPORTEES:
                return valeur
        except ValueError:
            pass
    disponibles = resolutions_disponibles()
    return disponibles[0] if disponibles else DIM_DEFAUT


def ecrire_resolution_active(resolution: int) -> None:
    if resolution not in RESOLUTIONS_SUPPORTEES:
        raise ValueError(f"Résolution {resolution} non supportée.")
    brut = dossier_brute_gameplay()
    brut.mkdir(parents=True, exist_ok=True)
    _fichier_etat().write_text(str(resolution), encoding="utf-8")


def dimension_vecteur(resolution: int) -> int:
    return resolution * resolution * 3


def dossier_vecteurs(dossier_brut: Path, resolution: int) -> Path:
    return dossier_brut / "vecteurs" / str(resolution)


def infos_resolution(resolution: int, dossier_brut: Path | None = None) -> InfosResolution:
    racine = dossier_brut or dossier_brute_gameplay()
    dossier = dossier_vecteurs(racine, resolution)
    publier_fichiers_canoniques(racine, resolution)
    trouves = _trouver_fichiers_jeu(dossier, resolution)
    if trouves is None:
        fx, fg, fm = dossier / "X.npy", dossier / "y_genre.npy", dossier / "y_mode.npy"
    else:
        fx, fg, fm = trouves
    return InfosResolution(
        resolution=resolution,
        dossier_vecteurs=dossier,
        fichier_x=dossier / "X.npy" if (dossier / "X.npy").is_file() else fx,
        fichier_y_genre=dossier / "y_genre.npy" if (dossier / "y_genre.npy").is_file() else fg,
        fichier_y_mode=dossier / "y_mode.npy" if (dossier / "y_mode.npy").is_file() else fm,
    )


def jeu_resolution_valide(resolution: int, dossier_brut: Path | None = None) -> bool:
    racine = dossier_brut or dossier_brute_gameplay()
    dossier = dossier_vecteurs(racine, resolution)
    return _trouver_fichiers_jeu(dossier, resolution) is not None


def resolutions_disponibles(dossier_brut: Path | None = None) -> list[int]:
    return [r for r in RESOLUTIONS_SUPPORTEES if jeu_resolution_valide(r, dossier_brut)]


def charger_matrices_resolution(
    dossier_brut: Path | None = None,
    resolution: int | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    racine = dossier_brut or dossier_brute_gameplay()
    res = resolution if resolution is not None else lire_resolution_active()
    infos = infos_resolution(res, racine)
    if not jeu_resolution_valide(res, racine):
        x = racine / "X.npy"
        yg = racine / "y_genre.npy"
        ym = racine / "y_mode.npy"
        if x.is_file() and yg.is_file() and ym.is_file():
            return (
                normaliser_descripteurs(np.load(x)),
                np.load(yg),
                np.load(ym),
            )
        raise FileNotFoundError(f"Jeu {res}×{res} absent dans {racine}")
    return (
        normaliser_descripteurs(np.load(infos.fichier_x)),
        np.load(infos.fichier_y_genre),
        np.load(infos.fichier_y_mode),
    )


def charger_matrices_actives(dossier_brut: Path | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    return charger_matrices_resolution(dossier_brut, lire_resolution_active())
