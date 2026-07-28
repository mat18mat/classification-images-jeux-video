"""Chargement dynamique du script sujet (`redimensionner_image.py`)."""

from __future__ import annotations

import importlib.util
import sys
from types import ModuleType

from api.config import FICHIER_REDIMENSIONNEMENT_IMAGE

CHEMIN_SCRIPT_PY = FICHIER_REDIMENSIONNEMENT_IMAGE

_module_cache: ModuleType | None = None


def module_script_sujet() -> ModuleType:
    global _module_cache
    if _module_cache is not None:
        return _module_cache
    if not CHEMIN_SCRIPT_PY.is_file():
        raise FileNotFoundError(f"Script sujet absent : {CHEMIN_SCRIPT_PY}")
    spec = importlib.util.spec_from_file_location("script_sujet", CHEMIN_SCRIPT_PY)
    if spec is None or spec.loader is None:
        raise ImportError(f"Impossible de charger {CHEMIN_SCRIPT_PY}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["script_sujet"] = module
    spec.loader.exec_module(module)
    _module_cache = module
    return module
