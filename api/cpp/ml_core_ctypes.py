"""Chargement ctypes de ml_core.dll / libml_core.so (sans Cython)."""

from __future__ import annotations

import ctypes
import sys
from pathlib import Path
from types import ModuleType

import numpy as np

from api.config import DOSSIER_BUILD


def _chemin_dll() -> Path | None:
    for nom in ("ml_core.dll", "libml_core.so", "libml_core.dylib"):
        candidat = DOSSIER_BUILD / nom
        if candidat.is_file():
            return candidat
    return None


def _charger_dll() -> ctypes.CDLL | None:
    chemin = _chemin_dll()
    if chemin is None:
        return None
    if sys.platform == "win32":
        for dossier in (
            Path(r"C:\msys64\ucrt64\bin"),
            Path(r"C:\msys64\mingw64\bin"),
        ):
            if dossier.is_dir():
                try:
                    os_add = getattr(ctypes, "windll").kernel32.AddDllDirectory  # type: ignore[attr-defined]
                except AttributeError:
                    break
                try:
                    os_add(str(dossier))
                except OSError:
                    pass
    try:
        return ctypes.CDLL(str(chemin))
    except OSError:
        return None


def _module_ctypes() -> ModuleType | None:
    lib = _charger_dll()
    if lib is None:
        return None

    lib.ml_entrainer_classification_lineaire.argtypes = [
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_double,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
    ]
    lib.ml_entrainer_classification_lineaire.restype = ctypes.c_int

    lib.ml_evaluer_classification_lineaire.argtypes = [
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_double),
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
        ctypes.c_int,
    ]
    lib.ml_evaluer_classification_lineaire.restype = ctypes.c_double

    lib.ml_entrainer_msv_sgd.argtypes = [
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_double,
        ctypes.c_int,
        ctypes.c_double,
        ctypes.c_double,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
    ]
    lib.ml_entrainer_msv_sgd.restype = ctypes.c_int

    lib.ml_entrainer_regression_lineaire.argtypes = [
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_double,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
    ]
    lib.ml_entrainer_regression_lineaire.restype = ctypes.c_int

    module = ModuleType("ml_core_ctypes")

    def py_entrainer_classification_lineaire(mat, labels, lr=0.01, iterations=500, use_bias=True):
        mat = np.ascontiguousarray(mat, dtype=np.float64)
        labels = np.ascontiguousarray(labels, dtype=np.float64).ravel()
        max_w = mat.shape[1] + (1 if use_bias else 0)
        buffer = (ctypes.c_double * max_w)()
        taille = lib.ml_entrainer_classification_lineaire(
            mat.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            mat.shape[0],
            mat.shape[1],
            labels.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            float(lr),
            int(iterations),
            1 if use_bias else 0,
            buffer,
            max_w,
        )
        if taille < 0:
            raise RuntimeError(f"ml_entrainer_classification_lineaire : code {taille}")
        return np.array([buffer[i] for i in range(taille)], dtype=np.float64)

    def py_evaluer_classification_lineaire(mat, labels, weights, use_bias=True):
        mat = np.ascontiguousarray(mat, dtype=np.float64)
        labels = np.ascontiguousarray(labels, dtype=np.float64).ravel()
        weights = np.ascontiguousarray(weights, dtype=np.float64).ravel()
        return float(
            lib.ml_evaluer_classification_lineaire(
                mat.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
                mat.shape[0],
                mat.shape[1],
                labels.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
                weights.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
                len(weights),
                1 if use_bias else 0,
            )
        )

    def py_entrainer_msv_sgd(mat, labels, lr=0.01, epochs=100, C=1.0, lambda_=0.01, use_bias=True):
        mat = np.ascontiguousarray(mat, dtype=np.float64)
        labels = np.ascontiguousarray(labels, dtype=np.float64).ravel()
        max_w = mat.shape[1] + (1 if use_bias else 0)
        buffer = (ctypes.c_double * max_w)()
        taille = lib.ml_entrainer_msv_sgd(
            mat.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            mat.shape[0],
            mat.shape[1],
            labels.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            float(lr),
            int(epochs),
            float(C),
            float(lambda_),
            1 if use_bias else 0,
            buffer,
            max_w,
        )
        if taille < 0:
            raise RuntimeError(f"ml_entrainer_msv_sgd : code {taille}")
        return np.array([buffer[i] for i in range(taille)], dtype=np.float64)

    def py_entrainer_regression_lineaire(mat, cibles, lr=0.01, iterations=500, use_bias=True):
        mat = np.ascontiguousarray(mat, dtype=np.float64)
        cibles = np.ascontiguousarray(cibles, dtype=np.float64).ravel()
        max_w = mat.shape[1] + (1 if use_bias else 0)
        buffer = (ctypes.c_double * max_w)()
        taille = lib.ml_entrainer_regression_lineaire(
            mat.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            mat.shape[0],
            mat.shape[1],
            cibles.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
            float(lr),
            int(iterations),
            1 if use_bias else 0,
            buffer,
            max_w,
        )
        if taille < 0:
            raise RuntimeError(f"ml_entrainer_regression_lineaire : code {taille}")
        return np.array([buffer[i] for i in range(taille)], dtype=np.float64)

    def py_entrainer_rbf(*args, **kwargs):
        raise NotImplementedError("RBF via ml_core.dll : utilisez ml_rbf (subprocess).")

    class PyNaiveMLPTanh:
        def entrainer(self, *args, **kwargs):
            raise NotImplementedError("PMC via subprocess (ml_pmc).")

    module.py_entrainer_classification_lineaire = py_entrainer_classification_lineaire
    module.py_evaluer_classification_lineaire = py_evaluer_classification_lineaire
    module.py_entrainer_msv_sgd = py_entrainer_msv_sgd
    module.py_entrainer_regression_lineaire = py_entrainer_regression_lineaire
    module.py_entrainer_rbf = py_entrainer_rbf
    module.PyNaiveMLPTanh = PyNaiveMLPTanh
    module.__chemin_dll__ = str(_chemin_dll())
    return module


def ml_core_dll_disponible() -> bool:
    return _chemin_dll() is not None
