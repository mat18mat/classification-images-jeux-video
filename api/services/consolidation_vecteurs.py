"""Assemble X.npy / y_*.npy à partir de vecteurs individuels dans vecteurs/{32,64}/."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from api.config import dossier_brute_gameplay
from api.donnees.csv_fusion import synchroniser_fusions
from api.images.vectorisation_sujet import etiquettes_depuis_chemin
from api.services.partition_jeu import partitionner_et_sauvegarder
from api.services.resolution_gameplay import dimension_vecteur, dossier_vecteurs

FICHIERS_AGREGES = frozenset({
    "X.npy", "y_genre.npy", "y_mode.npy",
    "X_32.npy", "X_64.npy",
    "y_genre_32.npy", "y_genre_64.npy",
    "y_mode_32.npy", "y_mode_64.npy",
})
EXTENSIONS_VECTEUR = {".npy", ".txt", ".csv"}


@dataclass(frozen=True)
class ResumeConsolidation:
    resolution: int
    dossier: Path
    nb_fichiers: int
    nb_echantillons: int
    dimension: int
    distribution_genre: dict[int, int]
    distribution_mode: dict[int, int]


def _charger_vecteur_fichier(chemin: Path, *, dimension: int) -> np.ndarray:
    suffixe = chemin.suffix.lower()
    if suffixe == ".npy":
        vecteur = np.asarray(np.load(chemin), dtype=np.float64).ravel()
    elif suffixe == ".txt":
        vecteur = np.loadtxt(chemin, delimiter=",", dtype=np.float64).ravel()
    elif suffixe == ".csv":
        ligne = np.loadtxt(chemin, delimiter=",", dtype=np.float64)
        vecteur = np.atleast_1d(ligne).ravel()
    else:
        raise ValueError(f"Extension non supportée : {chemin.suffix}")

    if vecteur.size != dimension:
        raise ValueError(
            f"{chemin.name} : dimension {vecteur.size}, attendue {dimension} "
            f"pour cette résolution."
        )
    return vecteur


def lister_vecteurs_individuels(dossier_resolution: Path) -> list[Path]:
    """Fichiers vecteur dans les sous-dossiers (hors X.npy / y_*.npy à la racine)."""
    if not dossier_resolution.is_dir():
        return []
    produits: list[Path] = []
    for chemin in sorted(dossier_resolution.rglob("*")):
        if not chemin.is_file():
            continue
        if chemin.name in FICHIERS_AGREGES:
            continue
        if chemin.parent.resolve() == dossier_resolution.resolve():
            continue
        if chemin.suffix.lower() not in EXTENSIONS_VECTEUR:
            continue
        produits.append(chemin)
    return produits


def compter_vecteurs_individuels(dossier_brut: Path | None = None, resolution: int = 32) -> int:
    dossier = dossier_brut or dossier_brute_gameplay()
    return len(lister_vecteurs_individuels(dossier_vecteurs(dossier, resolution)))


def consolider_resolution(
    dossier_brut: Path | None = None,
    *,
    resolution: int,
    forcer: bool = False,
) -> ResumeConsolidation | None:
    """
    Parcourt vecteurs/{resolution}/<genre>/<mode>/*.npy (ou .txt/.csv)
    et écrit X.npy, y_genre.npy, y_mode.npy à la racine de ce dossier.
    """
    dossier = dossier_brut or dossier_brute_gameplay()
    dossier_res = dossier_vecteurs(dossier, resolution)
    fichiers = lister_vecteurs_individuels(dossier_res)
    if not fichiers:
        return None

    chemin_x = dossier_res / "X.npy"
    if chemin_x.is_file() and not forcer:
        x_existant = np.load(chemin_x)
        if len(x_existant) >= len(fichiers):
            yg = np.load(dossier_res / "y_genre.npy")
            ym = np.load(dossier_res / "y_mode.npy")
            return ResumeConsolidation(
                resolution=resolution,
                dossier=dossier_res,
                nb_fichiers=len(fichiers),
                nb_echantillons=len(x_existant),
                dimension=x_existant.shape[1],
                distribution_genre=dict(zip(*np.unique(yg, return_counts=True))),
                distribution_mode=dict(zip(*np.unique(ym, return_counts=True))),
            )

    dimension = dimension_vecteur(resolution)
    descripteurs: list[np.ndarray] = []
    genres: list[int] = []
    modes: list[int] = []

    for chemin in fichiers:
        descripteurs.append(_charger_vecteur_fichier(chemin, dimension=dimension))
        genre, mode = etiquettes_depuis_chemin(chemin, dossier_res)
        genres.append(genre)
        modes.append(mode)

    x = np.vstack(descripteurs)
    y_genre = np.asarray(genres, dtype=int)
    y_mode = np.asarray(modes, dtype=int)

    dossier_res.mkdir(parents=True, exist_ok=True)
    np.save(dossier_res / "X.npy", x)
    np.save(dossier_res / "y_genre.npy", y_genre)
    np.save(dossier_res / "y_mode.npy", y_mode)

    return ResumeConsolidation(
        resolution=resolution,
        dossier=dossier_res,
        nb_fichiers=len(fichiers),
        nb_echantillons=len(x),
        dimension=dimension,
        distribution_genre={
            int(k): int(v) for k, v in zip(*np.unique(y_genre, return_counts=True))
        },
        distribution_mode={
            int(k): int(v) for k, v in zip(*np.unique(y_mode, return_counts=True))
        },
    )


def consolider_toutes_resolutions(
    dossier_brut: Path | None = None,
    *,
    resolutions: tuple[int, ...] = (32, 64),
    forcer: bool = False,
    synchroniser_csv: bool = True,
) -> list[ResumeConsolidation]:
    dossier = dossier_brut or dossier_brute_gameplay()
    resumes: list[ResumeConsolidation] = []
    for resolution in resolutions:
        resume = consolider_resolution(dossier, resolution=resolution, forcer=forcer)
        if resume is not None:
            resumes.append(resume)

    if synchroniser_csv and resumes:
        y_genre = np.load(dossier_vecteurs(dossier, resumes[0].resolution) / "y_genre.npy")
        for nom in ("indices_train.npy", "indices_test.npy", "indices_pilot_train.npy", "indices_pilot_test.npy"):
            chemin = dossier / nom
            if chemin.is_file():
                chemin.unlink()
        partitionner_et_sauvegarder(dossier, y_genre)
        synchroniser_fusions(dossier, cible="genre")
        synchroniser_fusions(dossier, cible="mode")

    return resumes


def assurer_jeu_consolide(
    dossier_brut: Path | None = None,
    *,
    resolution: int | None = None,
) -> ResumeConsolidation | None:
    """Consolide si des vecteurs individuels sont présents dans les sous-dossiers."""
    from api.services.resolution_gameplay import lire_resolution_active

    dossier = dossier_brut or dossier_brute_gameplay()
    res = resolution if resolution is not None else lire_resolution_active()
    nb_individuels = compter_vecteurs_individuels(dossier, res)

    chemin_x = dossier_vecteurs(dossier, res) / "X.npy"
    if nb_individuels == 0:
        return None

    x_existe = chemin_x.is_file()
    nb_agrege = int(len(np.load(chemin_x))) if x_existe else 0
    if nb_individuels > nb_agrege:
        return consolider_resolution(dossier, resolution=res, forcer=True)
    return consolider_resolution(dossier, resolution=res, forcer=False)
