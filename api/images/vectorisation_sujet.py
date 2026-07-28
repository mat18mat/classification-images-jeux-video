"""Pipeline images gameplay : arborescence genre/mode → vecteur."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from api.images.chargement_script_sujet import module_script_sujet

GENRE_MAP: dict[str, int] = {
    "FPS": 0,
    "MOBA": 1,
    "RTS": 2,
    "TPS": 2,
}
MODE_MAP: dict[str, int] = {
    "Solo": 0,
    "Multijoueur": 1,
}
ID_VERS_GENRE: dict[int, str] = {0: "FPS", 1: "MOBA", 2: "RTS"}
ID_VERS_MODE: dict[int, str] = {0: "Solo", 1: "Multijoueur"}


def _extraire_genre_mode(chemin: Path, racine: Path) -> tuple[str, str]:
    relatif = chemin.resolve().relative_to(racine.resolve())
    parties = relatif.parts
    if len(parties) >= 2:
        return parties[0], parties[1]
    return "FPS", "Solo"


def redimensionner_image_sujet(chemin: Path, *, resolution: int = 64) -> Image.Image:
    module = module_script_sujet()
    taille = module.taille_cible(resolution)
    image = Image.open(chemin).convert("RGB")
    return module.redimensionner_avec_padding(image, taille)


def image_vers_vecteur_sujet(chemin: Path, *, resolution: int = 64) -> np.ndarray:
    image = redimensionner_image_sujet(chemin, resolution=resolution)
    tableau = np.asarray(image, dtype=np.float64) / 255.0
    return tableau.reshape(-1)


def etiquettes_depuis_chemin(chemin: Path, racine: Path) -> tuple[int, int]:
    genre, mode = _extraire_genre_mode(chemin, racine)
    return GENRE_MAP.get(genre, 0), MODE_MAP.get(mode, 0)
