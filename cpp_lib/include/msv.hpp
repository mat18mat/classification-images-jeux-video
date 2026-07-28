#pragma once

#include <cstddef>
#include <vector>

/// Prédiction signe du score : +1.0 si w·x ≥ 0, sinon −1.0.
double prediction_msv(
    const std::vector<double>& poids,
    const std::vector<double>& x);

/// SVM linéaire primal, hinge + SGD (voir msv.psu). w initialisé à zéro.
std::vector<double> entrainer_msv_sgd(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& labels,
    double taux,
    std::size_t epochs,
    double C,
    double lambda,
    bool utiliser_biais,
    std::vector<double> etat_initial = {});

/// Proportion de prédictions correctes (entre 0 et 1), même convention de biais que l’entraînement.
double evaluer_precision_msv(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& labels,
    const std::vector<double>& poids,
    bool utiliser_biais);
