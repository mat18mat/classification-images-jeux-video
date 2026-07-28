#include "ml_core_bridge.hpp"

#include <classification_lineaire.hpp>
#include <msv.hpp>
#include <regression_lineaire.hpp>

#include <cstddef>
#include <vector>

namespace {

std::vector<std::vector<double>> matrice_depuis_buffer(
    const double* mat,
    int n_rows,
    int n_cols)
{
    std::vector<std::vector<double>> produit(static_cast<std::size_t>(n_rows));
    for (int i = 0; i < n_rows; ++i) {
        produit[static_cast<std::size_t>(i)].assign(
            mat + static_cast<std::size_t>(i) * static_cast<std::size_t>(n_cols),
            mat + static_cast<std::size_t>(i + 1) * static_cast<std::size_t>(n_cols));
    }
    return produit;
}

std::vector<double> labels_depuis_buffer(const double* labels, int n)
{
    return std::vector<double>(labels, labels + n);
}

int copier_poids(const std::vector<double>& poids, double* out, int max_len)
{
    if (static_cast<int>(poids.size()) > max_len) {
        return -2;
    }
    for (std::size_t i = 0; i < poids.size(); ++i) {
        out[i] = poids[i];
    }
    return static_cast<int>(poids.size());
}

}  // namespace

extern "C" {

ML_CORE_API int ml_entrainer_classification_lineaire(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* labels,
    double lr,
    int iterations,
    int use_bias,
    double* weights_out,
    int max_weights)
{
    if (!mat || !labels || !weights_out || n_rows <= 0 || n_cols <= 0) {
        return -1;
    }
    const auto X = matrice_depuis_buffer(mat, n_rows, n_cols);
    const auto y = labels_depuis_buffer(labels, n_rows);
    const auto poids = entrainer_classification_lineaire(
        X,
        y,
        lr,
        static_cast<std::size_t>(iterations),
        use_bias != 0);
    return copier_poids(poids, weights_out, max_weights);
}

ML_CORE_API double ml_evaluer_classification_lineaire(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* labels,
    const double* weights,
    int weights_len,
    int use_bias)
{
    if (!mat || !labels || !weights || n_rows <= 0 || weights_len <= 0) {
        return -1.0;
    }
    const auto X = matrice_depuis_buffer(mat, n_rows, n_cols);
    const auto y = labels_depuis_buffer(labels, n_rows);
    const auto w = labels_depuis_buffer(weights, weights_len);
    const double erreur = evaluer_taux_erreur(X, y, w, use_bias != 0);
    return 1.0 - erreur;
}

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
    int max_weights)
{
    if (!mat || !labels || !weights_out || n_rows <= 0 || n_cols <= 0) {
        return -1;
    }
    const auto X = matrice_depuis_buffer(mat, n_rows, n_cols);
    const auto y = labels_depuis_buffer(labels, n_rows);
    const auto poids = entrainer_msv_sgd(
        X,
        y,
        lr,
        static_cast<std::size_t>(epochs),
        C,
        lambda,
        use_bias != 0);
    return copier_poids(poids, weights_out, max_weights);
}

ML_CORE_API double ml_evaluer_msv(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* labels,
    const double* weights,
    int weights_len,
    int use_bias)
{
    if (!mat || !labels || !weights || n_rows <= 0 || weights_len <= 0) {
        return -1.0;
    }
    const auto X = matrice_depuis_buffer(mat, n_rows, n_cols);
    const auto y = labels_depuis_buffer(labels, n_rows);
    const auto w = labels_depuis_buffer(weights, weights_len);
    return evaluer_precision_msv(X, y, w, use_bias != 0);
}

ML_CORE_API int ml_entrainer_regression_lineaire(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* cibles,
    double lr,
    int iterations,
    int use_bias,
    double* weights_out,
    int max_weights)
{
    if (!mat || !cibles || !weights_out || n_rows <= 0 || n_cols <= 0) {
        return -1;
    }
    const auto X = matrice_depuis_buffer(mat, n_rows, n_cols);
    const auto y = labels_depuis_buffer(cibles, n_rows);
    const auto poids = entrainer_regression_lineaire(
        X,
        y,
        lr,
        static_cast<std::size_t>(iterations),
        use_bias != 0);
    return copier_poids(poids, weights_out, max_weights);
}

ML_CORE_API double ml_evaluer_regression_lineaire(
    const double* mat,
    int n_rows,
    int n_cols,
    const double* cibles,
    const double* weights,
    int weights_len,
    int use_bias)
{
    if (!mat || !cibles || !weights || n_rows <= 0 || weights_len <= 0) {
        return -1.0;
    }
    const auto X = matrice_depuis_buffer(mat, n_rows, n_cols);
    const auto y = labels_depuis_buffer(cibles, n_rows);
    const auto w = labels_depuis_buffer(weights, weights_len);
    return evaluer_regression_lineaire(X, y, w, use_bias != 0);
}

}  // extern "C"
