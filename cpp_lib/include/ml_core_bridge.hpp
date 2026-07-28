#pragma once

#include <stddef.h>

#if defined(_WIN32) && defined(ML_CORE_BUILD_SHARED)
#define ML_CORE_API __declspec(dllexport)
#elif defined(_WIN32)
#define ML_CORE_API __declspec(dllimport)
#elif defined(__GNUC__)
#define ML_CORE_API __attribute__((visibility("default")))
#else
#define ML_CORE_API
#endif

#ifdef __cplusplus
extern "C" {
#endif

/// Entraîne une classification linéaire (labels ±1). Retourne la longueur des poids ou code négatif.
ML_CORE_API int ml_entrainer_classification_lineaire(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* labels,
    double lr,
    int iterations,
    int use_bias,
    double* weights_out,
    int max_weights);

/// Précision sur le jeu (0..1).
ML_CORE_API double ml_evaluer_classification_lineaire(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* labels,
    const double* weights,
    int weights_len,
    int use_bias);

/// SVM linéaire (MSV) — retourne longueur des poids ou code négatif.
ML_CORE_API int ml_entrainer_msv_sgd(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* labels,
    double lr,
    int epochs,
    double C,
    double lambda,
    int use_bias,
    double* weights_out,
    int max_weights);

ML_CORE_API double ml_evaluer_msv(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* labels,
    const double* weights,
    int weights_len,
    int use_bias);

/// Régression linéaire (MSE).
ML_CORE_API int ml_entrainer_regression_lineaire(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* cibles,
    double lr,
    int iterations,
    int use_bias,
    double* weights_out,
    int max_weights);

ML_CORE_API double ml_evaluer_regression_lineaire(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* cibles,
    const double* weights,
    int weights_len,
    int use_bias);

#ifdef __cplusplus
}
#endif
