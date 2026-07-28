"""État du pont C++ ↔ Python.

Mode normal : subprocess + fichiers CSV (canonique pour le syllabus).
Mode optionnel : module ml_core.pyd si présent et compatible.
"""
from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from api.config import racine_projet
from api.cpp.lanceur_binaires import binaires_disponibles

MODE_CANONIQUE = "subprocess"
MODE_PYD = "ml_core_pyd"

SYMBOLES_ML_CORE_ATTENDUS: tuple[str, ...] = (
    "py_entrainer_classification_lineaire",
    "py_entrainer_msv_sgd",
    "py_entrainer_rbf",
    "py_entrainer_regression_lineaire",
    "py_evaluer_classification_lineaire",
    "PyNaiveMLPTanh",
)

_CHEMIN_ML_CORE = racine_projet() / "cpp-python"


def _chemin_pyd() -> Path | None:
    for motif in ("ml_core*.pyd", "ml_core*.so"):
        for chemin in _CHEMIN_ML_CORE.glob(motif):
            if "cpython" not in chemin.name or chemin.suffix in (".pyd", ".so"):
                return chemin
    racine_build = racine_projet() / "cpp-python" / "build"
    for motif in ("ml_core*.pyd", "ml_core*.so"):
        for chemin in racine_build.glob(f"lib.*/{motif}"):
            return chemin
        for chemin in racine_build.glob(motif):
            return chemin
    return None


def charger_ml_core() -> Any | None:
    chemin = _chemin_pyd()
    if chemin is not None:
        nom = chemin.stem.split(".")[0]
        try:
            spec = importlib.util.spec_from_file_location(nom, chemin)
            if spec is not None and spec.loader is not None:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                return module
        except Exception:
            pass

    from api.cpp.ml_core_ctypes import _module_ctypes

    return _module_ctypes()


def ml_core_disponible() -> bool:
    return charger_ml_core() is not None


def symboles_ml_core_exposes() -> list[str]:
    module = charger_ml_core()
    if module is None:
        return []
    return [nom for nom in dir(module) if not nom.startswith("_")]


@dataclass(frozen=True)
class EtatPontCpp:
    mode_entrainement: str
    mode_inference_image: str
    binaires: dict[str, bool]
    ml_core_pyd: bool
    symboles_pyd: tuple[str, ...] = ()

    def vers_dict(self) -> dict[str, object]:
        return {
            "mode_entrainement": self.mode_entrainement,
            "mode_inference_image": self.mode_inference_image,
            "binaires": self.binaires,
            "ml_core_pyd": self.ml_core_pyd,
            "symboles_pyd": list(self.symboles_pyd),
        }


def etat_pont_cpp() -> EtatPontCpp:
    pyd = ml_core_disponible()
    symboles = tuple(symboles_ml_core_exposes()) if pyd else ()
    mode = MODE_PYD if pyd else MODE_CANONIQUE
    return EtatPontCpp(
        mode_entrainement=mode,
        mode_inference_image=MODE_CANONIQUE,
        binaires=binaires_disponibles(),
        ml_core_pyd=pyd,
        symboles_pyd=symboles,
    )


def verifier_pont_pret(*, exiger_binaires: bool = True) -> list[str]:
    """Liste les éléments manquants (vide si prêt pour le mode subprocess)."""
    manques: list[str] = []
    etat = etat_pont_cpp()
    if exiger_binaires:
        for nom, present in etat.binaires.items():
            if not present:
                manques.append(f"binaire:{nom}")
    return manques
