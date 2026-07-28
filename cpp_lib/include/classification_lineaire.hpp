#pragma once

#include <cstddef>
#include <vector>

/// Seuil sur le produit scalaire : +1.0 si w·x ≥ 0, sinon −1.0 (labels ±1, comme le Python).
double prediction_classification_lineaire(
    const std::vector<double>& poids,
    const std::vector<double>& x);

/// Apprentissage stochastique : à chaque pas, un indice k aléatoire, Xk = (1, features) si biais, puis
/// W ← (1−λ·η)·W + η·(Yk − g(Xk))·Xk sur les poids (pas le biais si utiliser_biais).
std::vector<double> entrainer_classification_lineaire(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& labels,
    double apprentissage,
    std::size_t iterations,
    bool utiliser_biais,
    std::vector<double> etat_initial = {},
    std::size_t pas_externe = 0u,
    double lambda_l2 = 0.0);

/// Proportion d’exemples mal classés (0.0 à 1.0), même convention biais que l’entraînement.
double evaluer_taux_erreur(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& labels,
    const std::vector<double>& poids,
    bool utiliser_biais);
