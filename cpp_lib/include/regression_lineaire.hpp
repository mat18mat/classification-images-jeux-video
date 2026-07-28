#pragma once

#include <cstddef>
#include <vector>

/// Produit scalaire poids · x (une ligne de données, déjà au bon format).
double prediction_regression_lineaire(
    const std::vector<double>& poids,
    const std::vector<double>& x);

/// Ajoute une première colonne de 1.0 (biais) à chaque ligne de la matrice X.
std::vector<std::vector<double>> ajouter_biais(
    const std::vector<std::vector<double>>& mat);

/// Entraîne w par descente de gradient sur la MSE (voir regression_lineaire.psu).
/// mat : N lignes (exemples), d colonnes (features) — ex. vecteurs d’image aplatis.
/// vecteur_reel : y de taille N.
std::vector<double> entrainer_regression_lineaire(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& vecteur_reel,
    double apprentissage,
    std::size_t iterations,
    bool utiliser_biais,
    std::vector<double> etat_initial = {});

/// MSE moyenne (1/N Σ (ŷ_i - y_i)²) avec les poids appris.
double evaluer_regression_lineaire(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& vecteur_reel,
    const std::vector<double>& poids,
    bool utiliser_biais);
