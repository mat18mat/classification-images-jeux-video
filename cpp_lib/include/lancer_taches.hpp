#pragma once

#include <filesystem>
#include <string>

/// Entraîne tous les modèles intégrés sur le dossier jeu (lit `chemins_jeux.txt`).
int executer_toutes_les_taches(const std::filesystem::path& dossier_jeu);

int demo_classification_lineaire(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv);

int demo_msv(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv);

int demo_regression_lineaire(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv);

int demo_rbf(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv);

int demo_algorithme_personnalise(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv);

/// Lance un binaire `ml_*` du même dossier que l'exécutable courant.
int executer_binaire_local(
    const std::string& nom_binaire,
    const std::filesystem::path& dossier_jeu);
