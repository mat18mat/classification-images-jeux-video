#pragma once

#include <cstddef>
#include <filesystem>
#include <vector>

/// k plus proches voisins — algorithme personnalisé du groupe (PA3 Big Data).
struct ModeleKnn {
    std::size_t k{1};
    bool classification{true};
    std::size_t nb_features{0};
    std::size_t nb_sorties{0};
    std::vector<std::vector<double>> features;
    std::vector<std::vector<double>> cibles;
};

double distance_euclidienne_carree(
    const std::vector<double>& a,
    const std::vector<double>& b);

std::vector<std::size_t> indices_k_plus_proches(
    const std::vector<double>& x,
    const std::vector<std::vector<double>>& banque,
    std::size_t k);

std::vector<double> predire_knn(
    const std::vector<double>& x,
    const ModeleKnn& modele);

double evaluer_precision_knn(const ModeleKnn& modele);

double evaluer_mse_knn(const ModeleKnn& modele);

/// Sélectionne k (impairs) par validation leave-one-out sur le jeu d'entraînement.
std::size_t choisir_k_optimal(
    const std::vector<std::vector<double>>& features,
    const std::vector<std::vector<double>>& cibles,
    bool classification,
    std::size_t nb_sorties,
    std::vector<std::size_t>& k_testes,
    std::vector<double>& erreurs_loo);

int demo_algorithme_personnalise(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv);
