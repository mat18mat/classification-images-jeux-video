# cython: language_level=3
"""Module Python (Cython) — bibliothèque dynamique C++ (libml) pour le syllabus."""

from libc.stdlib cimport malloc, free
cimport cython
cimport numpy as np
import numpy as np

np.import_array()

cdef extern from "ml_core_bridge.hpp":
    int ml_entrainer_classification_lineaire(
        const double* mat, int n_rows, int n_cols,
        const double* labels, double lr, int iterations, int use_bias,
        double* weights_out, int max_weights) nogil

    double ml_evaluer_classification_lineaire(
        const double* mat, int n_rows, int n_cols,
        const double* labels, const double* weights, int weights_len,
        int use_bias) nogil

    int ml_entrainer_msv_sgd(
        const double* mat, int n_rows, int n_cols,
        const double* labels, double lr, int epochs,
        double C, double lambda, int use_bias,
        double* weights_out, int max_weights) nogil

    double ml_evaluer_msv(
        const double* mat, int n_rows, int n_cols,
        const double* labels, const double* weights, int weights_len,
        int use_bias) nogil

    int ml_entrainer_regression_lineaire(
        const double* mat, int n_rows, int n_cols,
        const double* cibles, double lr, int iterations, int use_bias,
        double* weights_out, int max_weights) nogil

    double ml_evaluer_regression_lineaire(
        const double* mat, int n_rows, int n_cols,
        const double* cibles, const double* weights, int weights_len,
        int use_bias) nogil


def py_entrainer_classification_lineaire(
    np.ndarray[double, ndim=2] mat not None,
    np.ndarray[double, ndim=1] labels not None,
    double lr=0.01,
    int iterations=500,
    bint use_bias=True,
):
    cdef int n_rows = mat.shape[0]
    cdef int n_cols = mat.shape[1]
    cdef int max_w = n_cols + (1 if use_bias else 0)
    cdef double* buffer = <double*>malloc(max_w * sizeof(double))
    if buffer == NULL:
        raise MemoryError()
    try:
        cdef int taille = ml_entrainer_classification_lineaire(
            &mat[0, 0], n_rows, n_cols,
            &labels[0], lr, iterations, 1 if use_bias else 0,
            buffer, max_w,
        )
        if taille < 0:
            raise RuntimeError(f"ml_entrainer_classification_lineaire a échoué ({taille})")
        return np.array([buffer[i] for i in range(taille)], dtype=np.float64)
    finally:
        free(buffer)


def py_evaluer_classification_lineaire(
    np.ndarray[double, ndim=2] mat not None,
    np.ndarray[double, ndim=1] labels not None,
    np.ndarray[double, ndim=1] weights not None,
    bint use_bias=True,
):
    return ml_evaluer_classification_lineaire(
        &mat[0, 0], mat.shape[0], mat.shape[1],
        &labels[0], &weights[0], weights.shape[0],
        1 if use_bias else 0,
    )


def py_entrainer_msv_sgd(
    np.ndarray[double, ndim=2] mat not None,
    np.ndarray[double, ndim=1] labels not None,
    double lr=0.01,
    int epochs=100,
    double C=1.0,
    double lambda=0.01,
    bint use_bias=True,
):
    cdef int max_w = mat.shape[1] + (1 if use_bias else 0)
    cdef double* buffer = <double*>malloc(max_w * sizeof(double))
    if buffer == NULL:
        raise MemoryError()
    try:
        cdef int taille = ml_entrainer_msv_sgd(
            &mat[0, 0], mat.shape[0], mat.shape[1],
            &labels[0], lr, epochs, C, lambda, 1 if use_bias else 0,
            buffer, max_w,
        )
        if taille < 0:
            raise RuntimeError(f"ml_entrainer_msv_sgd a échoué ({taille})")
        return np.array([buffer[i] for i in range(taille)], dtype=np.float64)
    finally:
        free(buffer)


def py_entrainer_regression_lineaire(
    np.ndarray[double, ndim=2] mat not None,
    np.ndarray[double, ndim=1] cibles not None,
    double lr=0.01,
    int iterations=500,
    bint use_bias=True,
):
    cdef int max_w = mat.shape[1] + (1 if use_bias else 0)
    cdef double* buffer = <double*>malloc(max_w * sizeof(double))
    if buffer == NULL:
        raise MemoryError()
    try:
        cdef int taille = ml_entrainer_regression_lineaire(
            &mat[0, 0], mat.shape[0], mat.shape[1],
            &cibles[0], lr, iterations, 1 if use_bias else 0,
            buffer, max_w,
        )
        if taille < 0:
            raise RuntimeError(f"ml_entrainer_regression_lineaire a échoué ({taille})")
        return np.array([buffer[i] for i in range(taille)], dtype=np.float64)
    finally:
        free(buffer)


def py_entrainer_rbf(*args, **kwargs):
    """RBF : entraînement via binaire ml_rbf (subprocess) — stub documenté."""
    raise NotImplementedError(
        "RBF : utilisez le binaire ml_rbf ou le mode subprocess (export CSV)."
    )


cdef class PyNaiveMLPTanh:
    """Placeholder — PMC entraîné via binaires ml_pmc (subprocess + CSV)."""

    def entrainer(self, *args, **kwargs):
        raise NotImplementedError(
            "PMC : utilisez ml_pmc / ml_pmc_relu / ml_pmc_sigm (subprocess)."
        )
