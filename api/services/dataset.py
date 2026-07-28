"""Pipeline dataset gameplay (brut, traité, npy → CSV fusion)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from api.config import DOSSIER_SUJET_BRUTE, EXTENSIONS_IMAGE, dossier_brute_gameplay
from api.donnees.chemins_jeux import NOM_FICHIER, assurer_chemins_gameplay
from api.donnees.csv_fusion import NOM_FUSION_GENRE, NOM_FUSION_MODE, synchroniser_fusions
from api.images.vectorisation_sujet import etiquettes_depuis_chemin, image_vers_vecteur_sujet
from api.services.partition_jeu import assurer_partition
from api.services.resolution_gameplay import (
    charger_matrices_resolution,
    dossier_vecteurs,
    lire_resolution_active,
    publier_fichiers_canoniques,
    resolutions_disponibles,
)

CibleClassification = str


@dataclass
class JeuVectorise:
    matrice_descripteurs: np.ndarray | None = None
    etiquettes_genre: np.ndarray | None = None
    etiquettes_mode: np.ndarray | None = None
    chemins: list[Path] = field(default_factory=list)
    resolution: int = 64


@dataclass
class DatasetPrepare:
    dossier_jeu: Path
    cible: CibleClassification
    resolution: int
    jeu_vectorise: JeuVectorise
    fichier_chemins_jeux: Path
    fichier_csv_classification: Path


def jeu_brute_valide(dossier: Path | None = None) -> bool:
    from api.services.consolidation_vecteurs import assurer_jeu_consolide

    racine = dossier or dossier_brute_gameplay()
    if not racine.is_dir():
        return False
    assurer_jeu_consolide(racine, resolution=32)
    assurer_jeu_consolide(racine, resolution=64)
    publier_fichiers_canoniques(racine, 32)
    publier_fichiers_canoniques(racine, 64)
    if resolutions_disponibles(racine):
        return True
    return all((racine / nom).is_file() for nom in ("X.npy", "y_genre.npy", "y_mode.npy"))


def jeu_brute_pret() -> bool:
    return jeu_brute_valide(dossier_brute_gameplay())


def est_jeu_demo_synthetique(dossier: Path | None = None, resolution: int | None = None) -> bool:
    """Détecte le petit jeu aléatoire généré par generer_donnees_syllabus (12 échant.)."""
    from api.services.resolution_gameplay import charger_matrices_resolution, lire_resolution_active

    racine = dossier or dossier_brute_gameplay()
    res = resolution if resolution is not None else lire_resolution_active()
    try:
        x, y_genre, _ = charger_matrices_resolution(racine, res)
    except FileNotFoundError:
        return False
    if len(x) != 12:
        return False
    x = np.asarray(x, dtype=float)
    return (
        x.min() >= -1e-9
        and x.max() <= 1.0 + 1e-9
        and abs(float(x.mean()) - 0.5) < 0.05
        and len(np.unique(y_genre)) == 3
        and np.all(np.bincount(y_genre, minlength=3) == 4)
    )


def compter_echantillons(dossier: Path | None = None, resolution: int | None = None) -> int:
    from api.services.resolution_gameplay import charger_matrices_resolution, lire_resolution_active

    racine = dossier or dossier_brute_gameplay()
    res = resolution if resolution is not None else lire_resolution_active()
    x, _, _ = charger_matrices_resolution(racine, res)
    return len(x)


def _fichier_csv_pour_cible(dossier: Path, cible: str) -> Path:
    return dossier / (NOM_FUSION_GENRE if cible == "genre" else NOM_FUSION_MODE)


def preparer_depuis_npy(
    dossier: Path,
    *,
    cible: CibleClassification = "genre",
    resolution: int | None = None,
) -> DatasetPrepare:
    res = resolution if resolution is not None else lire_resolution_active()
    train, _ = assurer_partition(dossier)
    synchroniser_fusions(dossier, cible=cible, indices_entrainement=train)
    assurer_chemins_gameplay(dossier, cible)
    x, yg, ym = charger_matrices_resolution(dossier, res)
    return DatasetPrepare(
        dossier_jeu=dossier.resolve(),
        cible=cible,
        resolution=res,
        jeu_vectorise=JeuVectorise(
            matrice_descripteurs=x,
            etiquettes_genre=yg,
            etiquettes_mode=ym,
            resolution=res,
        ),
        fichier_chemins_jeux=dossier / NOM_FICHIER,
        fichier_csv_classification=_fichier_csv_pour_cible(dossier, cible),
    )


def synchroniser_dataset_cible(
    dossier: Path,
    *,
    cible: CibleClassification = "genre",
    resolution: int | None = None,
) -> DatasetPrepare:
    res = resolution if resolution is not None else lire_resolution_active()
    return preparer_depuis_npy(dossier, cible=cible, resolution=res)


def preparer_jeu_gameplay(
    *,
    cible: CibleClassification = "genre",
    resolution: int | None = None,
    dossier: Path | None = None,
) -> DatasetPrepare:
    racine = dossier or dossier_brute_gameplay()
    res = resolution if resolution is not None else lire_resolution_active()
    return synchroniser_dataset_cible(racine, cible=cible, resolution=res)


def charger_jeu_brute_par_defaut(*, cible: CibleClassification = "genre") -> DatasetPrepare | None:
    if not jeu_brute_pret():
        return None
    return synchroniser_dataset_cible(DOSSIER_SUJET_BRUTE, cible=cible)


def _vectoriser_dossier_images(dossier_images: Path, resolution: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[Path]]:
    descripteurs: list[np.ndarray] = []
    genres: list[int] = []
    modes: list[int] = []
    chemins: list[Path] = []
    for chemin in sorted(dossier_images.rglob("*")):
        if not chemin.is_file() or chemin.suffix.lower() not in EXTENSIONS_IMAGE:
            continue
        vecteur = image_vers_vecteur_sujet(chemin, resolution=resolution)
        genre, mode = etiquettes_depuis_chemin(chemin, dossier_images)
        descripteurs.append(vecteur)
        genres.append(genre)
        modes.append(mode)
        chemins.append(chemin)
    if not descripteurs:
        raise ValueError(f"Aucune image dans {dossier_images}")
    return (
        np.vstack(descripteurs),
        np.asarray(genres, dtype=int),
        np.asarray(modes, dtype=int),
        chemins,
    )


def preparer_depuis_images_traitees(
    dossier_images: Path,
    *,
    cible: CibleClassification = "genre",
    resolution: int | None = None,
    destination: Path | None = None,
) -> DatasetPrepare:
    res = resolution if resolution is not None else lire_resolution_active()
    dest = destination or DOSSIER_SUJET_BRUTE
    dossier_vect = dossier_vecteurs(dest, res)
    dossier_vect.mkdir(parents=True, exist_ok=True)
    x, yg, ym, chemins = _vectoriser_dossier_images(dossier_images, res)
    np.save(dossier_vect / "X.npy", x)
    np.save(dossier_vect / "y_genre.npy", yg)
    np.save(dossier_vect / "y_mode.npy", ym)
    return synchroniser_dataset_cible(dest, cible=cible, resolution=res)


def pipeline_brut_vers_jeu_ml(
    dossier_brut: Path,
    *,
    cible: CibleClassification = "genre",
    resolution: int | None = None,
) -> DatasetPrepare:
    return preparer_depuis_images_traitees(dossier_brut, cible=cible, resolution=resolution, destination=dossier_brut)


def est_dossier_cas_tests(dossier: Path) -> bool:
    if not dossier.is_dir():
        return False
    nom = dossier.name.lower()
    if nom == "cas de tests" or "cas" in nom and "test" in nom:
        return True
    return (dossier / "cl_synth_simple_cpp.csv").is_file() or any(
        dossier.glob("*_cpp.csv")
    )
