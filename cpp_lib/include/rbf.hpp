#pragma once

#include <cstddef>
#include <vector>

double distance_carree(
    const std::vector<double>& a,
    const std::vector<double>& b);

/// Gaussienne : exp(−dist2 / (2 σ²)).
double phi_rbf(double distance_carree, double sigma);

std::vector<std::vector<double>> construire_matrice_phi(
    const std::vector<std::vector<double>>& mat,
    const std::vector<std::vector<double>>& centres,
    double sigma);

/// k-means sur les lignes de mat pour obtenir K centres (vides réinitialisés aléatoirement).
std::vector<std::vector<double>> choisir_centres_k_moyennes(
    const std::vector<std::vector<double>>& mat,
    std::size_t K,
    std::size_t max_iterations = 100u);

/// Résultat de l’entraînement : centres RBF + poids de la couche linéaire.
/// `poids_sortie[c][j]` : sortie c, feature j (j parcourt K ou K+1 si biais).
struct EntrainementRBF {
    std::vector<std::vector<double>> centres;
    std::vector<std::vector<double>> poids_sortie;
};

/// TrainRBF du pseudo-code : centres (k-means), Φ, option biais, régression (descente MSE comme regression_lineaire).
EntrainementRBF entrainer_rbf(
    const std::vector<std::vector<double>>& mat,
    const std::vector<std::vector<double>>& cibles,
    std::size_t K,
    double sigma,
    bool utiliser_biais,
    double apprentissage,
    std::size_t iterations,
    const EntrainementRBF* modele_initial = nullptr);

/// Prédit un vecteur de sortie de taille m (une ligne de cibles).
std::vector<double> prediction_rbf(
    const std::vector<double>& x,
    const std::vector<std::vector<double>>& centres,
    const std::vector<std::vector<double>>& poids_sortie,
    double sigma,
    bool utiliser_biais);
