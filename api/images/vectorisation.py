"""Vectorisation image gameplay (script sujet + aplatissement RGB)."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from api.images.vectorisation_sujet import image_vers_vecteur_sujet


def dimension_vecteur_image(resolution: int) -> int:
    return resolution * resolution * 3


def image_vers_vecteur_ml(chemin: Path, *, resolution: int = 64) -> np.ndarray:
    return image_vers_vecteur_sujet(chemin, resolution=resolution)
