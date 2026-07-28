#pragma once

#include <cstddef>
#include <filesystem>
#include <map>
#include <string>
#include <utility>
#include <vector>

/// Jeu de données lu depuis un CSV (features + cibles en fin de ligne).
struct JeuCsv {
    std::vector<std::vector<double>> features;
    /// Une ligne par exemple ; une ou plusieurs colonnes de cible.
    std::vector<std::vector<double>> cibles;
    std::size_t nb_features{0};
    std::size_t nb_sorties{0};
    bool classification{false};
};

/// Racine du dépôt (contient `cpp_lib/` et `cpp-python/`).
std::filesystem::path racine_projet();

/// Dossier de sortie canonique : `cpp-python/resultats/`.
std::filesystem::path repertoire_resultats();

/// Lit un CSV numérique sans en-tête (séparateur virgule).
std::vector<std::vector<double>> lire_matrice_csv(const std::filesystem::path& chemin);

/// Parse `chemins_jeux.txt` (clé=valeur, lignes # ignorées).
std::map<std::string, std::string> lire_chemins_jeux(
    const std::filesystem::path& dossier_jeu);

/// Valeurs par défaut si `chemins_jeux.txt` est absent ou incomplet.
std::map<std::string, std::string> chemins_jeux_par_defaut();

/// Résout le chemin absolu du CSV pour une clé `chemins_jeux`.
std::filesystem::path resoudre_chemin_csv(
    const std::filesystem::path& dossier_jeu,
    const std::string& cle);

/// Découpe la matrice : dernière(s) colonne(s) = cibles.
JeuCsv separer_features_cibles(
    const std::vector<std::vector<double>>& mat,
    std::size_t nb_sorties,
    bool classification);

/// Infère le nombre de sorties (1 label ou K one-hot ±1 en fin de ligne).
std::size_t deviner_nb_sorties(
    const std::vector<std::vector<double>>& mat,
    bool classification);

/// Vrai si la dernière colonne est une cible continue (régression), pas du ±1 / one-hot.
bool est_jeu_regression(const std::vector<std::vector<double>>& mat);

void ecrire_metrics_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::pair<std::string, double>>& metriques);

void ecrire_parametres_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::pair<std::string, double>>& parametres);

void ecrire_courbe_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::size_t>& etapes,
    const std::vector<double>& pertes,
    const std::vector<double>& deplacements);

void ecrire_poids_csv(
    const std::filesystem::path& chemin,
    const std::vector<double>& poids);

void ecrire_poids_ovr_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::vector<double>>& poids_par_classe);

void ecrire_modele_pmc_csv(
    const std::filesystem::path& chemin,
    const std::string& activation,
    const std::vector<std::size_t>& npl,
    const std::vector<std::vector<std::vector<double>>>& poids);

void ecrire_modele_rbf_csv(
    const std::filesystem::path& chemin,
    double sigma,
    bool utiliser_biais,
    const std::vector<std::vector<double>>& centres,
    const std::vector<std::vector<double>>& poids_sortie);

void ecrire_points_regression_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::vector<double>>& features,
    const std::vector<double>& y_pred);

void ecrire_points_pmc_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::vector<double>>& features,
    const std::vector<std::size_t>& classes_attendues,
    const std::vector<std::size_t>& classes_predites);
