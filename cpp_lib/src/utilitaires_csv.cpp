#include <utilitaires_csv.hpp>

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <stdexcept>

namespace {

std::string trim(const std::string& s)
{
    const auto debut = s.find_first_not_of(" \t\r\n");
    if (debut == std::string::npos) {
        return {};
    }
    const auto fin = s.find_last_not_of(" \t\r\n");
    return s.substr(debut, fin - debut + 1u);
}

bool ligne_vide_ou_commentaire(const std::string& ligne)
{
    return ligne.empty() || ligne[0] == '#';
}

std::vector<double> decouper_ligne_csv(const std::string& ligne)
{
    std::vector<double> valeurs;
    std::stringstream flux(ligne);
    std::string morceau;
    while (std::getline(flux, morceau, ',')) {
        morceau = trim(morceau);
        if (morceau.empty()) {
            continue;
        }
        valeurs.push_back(std::stod(morceau));
    }
    return valeurs;
}

bool est_one_hot(const std::vector<std::vector<double>>& mat, std::size_t k)
{
    if (mat.empty() || k == 0 || k >= mat[0].size()) {
        return false;
    }
    const std::size_t debut = mat[0].size() - k;
    for (const std::vector<double>& ligne : mat) {
        if (ligne.size() != mat[0].size()) {
            return false;
        }
        double somme = 0.0;
        for (std::size_t j = debut; j < ligne.size(); ++j) {
            const double v = ligne[j];
            if (std::abs(std::abs(v) - 1.0) > 1e-6) {
                return false;
            }
            somme += std::abs(v);
        }
        if (somme < 1e-6) {
            return false;
        }
    }
    return true;
}

} // namespace

std::filesystem::path racine_projet()
{
    std::vector<std::filesystem::path> candidats;
    candidats.push_back(std::filesystem::current_path());

    const char* env = std::getenv("ML_PROJECT_ROOT");
    if (env != nullptr && env[0] != '\0') {
        candidats.push_back(std::filesystem::path(env));
    }

    for (const std::filesystem::path& base : candidats) {
        for (std::filesystem::path p = base; !p.empty(); p = p.parent_path()) {
            if (std::filesystem::is_directory(p / "cpp_lib")
                && std::filesystem::is_directory(p / "cpp-python")) {
                return std::filesystem::absolute(p);
            }
        }
    }

    const std::filesystem::path relatif = std::filesystem::path("..") / "..";
    if (std::filesystem::is_directory(relatif / "cpp_lib")) {
        return std::filesystem::absolute(relatif);
    }
    return std::filesystem::current_path();
}

std::filesystem::path repertoire_resultats()
{
    const std::filesystem::path rep = racine_projet() / "cpp-python" / "resultats";
    std::filesystem::create_directories(rep);
    return rep;
}

std::vector<std::vector<double>> lire_matrice_csv(const std::filesystem::path& chemin)
{
    std::ifstream entree(chemin);
    if (!entree) {
        throw std::runtime_error(
            "lire_matrice_csv : impossible d'ouvrir " + chemin.string());
    }

    std::vector<std::vector<double>> mat;
    std::string ligne;
    while (std::getline(entree, ligne)) {
        ligne = trim(ligne);
        if (ligne_vide_ou_commentaire(ligne)) {
            continue;
        }
        std::vector<double> valeurs = decouper_ligne_csv(ligne);
        if (!valeurs.empty()) {
            mat.push_back(std::move(valeurs));
        }
    }
    if (mat.empty()) {
        throw std::runtime_error(
            "lire_matrice_csv : fichier vide ou illisible : " + chemin.string());
    }
    const std::size_t largeur = mat[0].size();
    for (std::size_t i = 1; i < mat.size(); ++i) {
        if (mat[i].size() != largeur) {
            throw std::runtime_error(
                "lire_matrice_csv : largeurs de lignes incohérentes");
        }
    }
    return mat;
}

std::map<std::string, std::string> chemins_jeux_par_defaut()
{
    return {
        {"classification_binaire", "cl_synth_simple_cpp.csv"},
        {"regression_diabetes", "reg_synth_lin1d_cpp.csv"},
        {"rbf_regression", "reg_synth_lin1d_cpp.csv"},
        {"pmc_tanh_iris_2d", "cl_synth_simple_cpp.csv"},
        {"algorithme_personnalise", "cl_synth_simple_cpp.csv"},
    };
}

std::map<std::string, std::string> lire_chemins_jeux(
    const std::filesystem::path& dossier_jeu)
{
    std::map<std::string, std::string> cartes = chemins_jeux_par_defaut();
    const std::filesystem::path fichier = dossier_jeu / "chemins_jeux.txt";
    if (!std::filesystem::is_regular_file(fichier)) {
        return cartes;
    }

    std::ifstream entree(fichier);
    std::string ligne;
    while (std::getline(entree, ligne)) {
        ligne = trim(ligne);
        if (ligne_vide_ou_commentaire(ligne)) {
            continue;
        }
        const std::size_t egal = ligne.find('=');
        if (egal == std::string::npos) {
            continue;
        }
        const std::string cle = trim(ligne.substr(0, egal));
        const std::string valeur = trim(ligne.substr(egal + 1u));
        if (!cle.empty() && !valeur.empty()) {
            cartes[cle] = valeur;
        }
    }
    return cartes;
}

std::filesystem::path resoudre_chemin_csv(
    const std::filesystem::path& dossier_jeu,
    const std::string& cle)
{
    const std::map<std::string, std::string> cartes = lire_chemins_jeux(dossier_jeu);
    const auto it = cartes.find(cle);
    if (it == cartes.end()) {
        throw std::runtime_error(
            "resoudre_chemin_csv : clé introuvable : " + cle);
    }
    const std::filesystem::path chemin = dossier_jeu / it->second;
    if (!std::filesystem::is_regular_file(chemin)) {
        throw std::runtime_error(
            "resoudre_chemin_csv : fichier absent : " + chemin.string());
    }
    return chemin;
}

std::size_t deviner_nb_sorties(
    const std::vector<std::vector<double>>& mat,
    bool classification)
{
    if (mat.empty()) {
        return 1u;
    }
    const std::size_t d = mat[0].size();
    if (d < 2u) {
        return 1u;
    }
    if (!classification) {
        return 1u;
    }
    for (std::size_t k = std::min<std::size_t>(6u, d - 1u); k >= 1u; --k) {
        if (est_one_hot(mat, k)) {
            return k;
        }
    }
    return 1u;
}

bool est_jeu_regression(const std::vector<std::vector<double>>& mat)
{
    if (mat.empty() || mat[0].size() < 2u) {
        return false;
    }
    const std::size_t d = mat[0].size();
    for (std::size_t k = std::min<std::size_t>(6u, d - 1u); k >= 2u; --k) {
        if (est_one_hot(mat, k)) {
            return false;
        }
    }
    const std::size_t idx_y = d - 1u;
    for (const std::vector<double>& ligne : mat) {
        if (ligne.size() != d) {
            return false;
        }
        const double y = ligne[idx_y];
        if (y != 1.0 && y != -1.0) {
            return true;
        }
    }
    return false;
}

JeuCsv separer_features_cibles(
    const std::vector<std::vector<double>>& mat,
    std::size_t nb_sorties,
    bool classification)
{
    if (mat.empty()) {
        throw std::invalid_argument("separer_features_cibles : mat vide");
    }
    const std::size_t d = mat[0].size();
    if (nb_sorties == 0 || nb_sorties >= d) {
        throw std::invalid_argument(
            "separer_features_cibles : nb_sorties incompatible avec le CSV");
    }

    JeuCsv jeu;
    jeu.nb_features = d - nb_sorties;
    jeu.nb_sorties = nb_sorties;
    jeu.classification = classification;
    jeu.features.reserve(mat.size());
    jeu.cibles.reserve(mat.size());

    for (const std::vector<double>& ligne : mat) {
        std::vector<double> x(ligne.begin(), ligne.begin() + static_cast<std::ptrdiff_t>(jeu.nb_features));
        std::vector<double> y(ligne.begin() + static_cast<std::ptrdiff_t>(jeu.nb_features), ligne.end());
        jeu.features.push_back(std::move(x));
        jeu.cibles.push_back(std::move(y));
    }
    return jeu;
}

void ecrire_metrics_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::pair<std::string, double>>& metriques)
{
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_metrics_csv : impossible d'écrire " + chemin.string());
    }
    sortie << "nom,valeur\n";
    for (const auto& [nom, valeur] : metriques) {
        sortie << nom << ',' << valeur << '\n';
    }
}

void ecrire_parametres_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::pair<std::string, double>>& parametres)
{
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_parametres_csv : impossible d'écrire " + chemin.string());
    }
    sortie << "nom,valeur\n";
    for (const auto& [nom, valeur] : parametres) {
        sortie << nom << ',' << valeur << '\n';
    }
}

void ecrire_courbe_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::size_t>& etapes,
    const std::vector<double>& pertes,
    const std::vector<double>& deplacements)
{
    if (etapes.size() != pertes.size() || etapes.size() != deplacements.size()) {
        throw std::invalid_argument("ecrire_courbe_csv : tailles incohérentes");
    }
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_courbe_csv : impossible d'écrire " + chemin.string());
    }
    sortie << "etape,perte,deplacement_poids\n";
    for (std::size_t i = 0; i < etapes.size(); ++i) {
        sortie << etapes[i] << ',' << pertes[i] << ',' << deplacements[i] << '\n';
    }
}

void ecrire_poids_csv(
    const std::filesystem::path& chemin,
    const std::vector<double>& poids)
{
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_poids_csv : impossible d'écrire " + chemin.string());
    }
    sortie << "indice,valeur\n";
    for (std::size_t i = 0; i < poids.size(); ++i) {
        sortie << i << ',' << poids[i] << '\n';
    }
}

void ecrire_poids_ovr_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::vector<double>>& poids_par_classe)
{
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_poids_ovr_csv : impossible d'écrire " + chemin.string());
    }
    sortie << "classe,indice,valeur\n";
    for (std::size_t k = 0; k < poids_par_classe.size(); ++k) {
        for (std::size_t i = 0; i < poids_par_classe[k].size(); ++i) {
            sortie << k << ',' << i << ',' << poids_par_classe[k][i] << '\n';
        }
    }
}

void ecrire_modele_pmc_csv(
    const std::filesystem::path& chemin,
    const std::string& activation,
    const std::vector<std::size_t>& npl,
    const std::vector<std::vector<std::vector<double>>>& poids)
{
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_modele_pmc_csv : impossible d'écrire " + chemin.string());
    }
    sortie << "cle,valeur\n";
    sortie << "type,pmc\n";
    sortie << "activation," << activation << '\n';
    std::ostringstream oss;
    for (std::size_t i = 0; i < npl.size(); ++i) {
        if (i > 0) {
            oss << ';';
        }
        oss << npl[i];
    }
    sortie << "npl," << oss.str() << '\n';
    sortie << "nb_couches," << (npl.empty() ? 0u : npl.size() - 1u) << '\n';
    for (std::size_t l = 0; l < poids.size(); ++l) {
        for (std::size_t i = 0; i < poids[l].size(); ++i) {
            for (std::size_t j = 0; j < poids[l][i].size(); ++j) {
                sortie << "poids," << l << ',' << i << ',' << j << ','
                       << poids[l][i][j] << '\n';
            }
        }
    }
}

void ecrire_modele_rbf_csv(
    const std::filesystem::path& chemin,
    double sigma,
    bool utiliser_biais,
    const std::vector<std::vector<double>>& centres,
    const std::vector<std::vector<double>>& poids_sortie)
{
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_modele_rbf_csv : impossible d'écrire " + chemin.string());
    }
    sortie << "cle,valeur\n";
    sortie << "type,rbf\n";
    sortie << "sigma," << sigma << '\n';
    sortie << "utiliser_biais," << (utiliser_biais ? 1 : 0) << '\n';
    sortie << "K," << centres.size() << '\n';
    for (std::size_t k = 0; k < centres.size(); ++k) {
        for (std::size_t j = 0; j < centres[k].size(); ++j) {
            sortie << "centre," << k << ',' << j << ',' << centres[k][j] << '\n';
        }
    }
    for (std::size_t c = 0; c < poids_sortie.size(); ++c) {
        for (std::size_t j = 0; j < poids_sortie[c].size(); ++j) {
            sortie << "poids_sortie," << c << ',' << j << ','
                   << poids_sortie[c][j] << '\n';
        }
    }
}

void ecrire_points_regression_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::vector<double>>& features,
    const std::vector<double>& y_pred)
{
    if (features.size() != y_pred.size()) {
        throw std::invalid_argument(
            "ecrire_points_regression_csv : tailles incohérentes");
    }
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_points_regression_csv : impossible d'écrire " + chemin.string());
    }
    const std::size_t d = features.empty() ? 0u : features[0].size();
    if (d == 1u) {
        sortie << "x,y_pred\n";
        for (std::size_t i = 0; i < features.size(); ++i) {
            sortie << features[i][0] << ',' << y_pred[i] << '\n';
        }
        return;
    }
    sortie << "x0,x1,y_pred\n";
    for (std::size_t i = 0; i < features.size(); ++i) {
        sortie << features[i][0] << ',' << features[i][1] << ',' << y_pred[i] << '\n';
    }
}

void ecrire_points_pmc_csv(
    const std::filesystem::path& chemin,
    const std::vector<std::vector<double>>& features,
    const std::vector<std::size_t>& classes_attendues,
    const std::vector<std::size_t>& classes_predites)
{
    if (features.size() != classes_attendues.size()
        || features.size() != classes_predites.size()) {
        throw std::invalid_argument("ecrire_points_pmc_csv : tailles incohérentes");
    }
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_points_pmc_csv : impossible d'écrire " + chemin.string());
    }
    const std::size_t d = features.empty() ? 0u : features[0].size();
    if (d >= 2u) {
        sortie << "x1,x2,classe_attendue,classe_predite\n";
        for (std::size_t i = 0; i < features.size(); ++i) {
            sortie << features[i][0] << ',' << features[i][1] << ','
                   << classes_attendues[i] << ',' << classes_predites[i] << '\n';
        }
        return;
    }
    sortie << "x1,classe_attendue,classe_predite\n";
    for (std::size_t i = 0; i < features.size(); ++i) {
        sortie << features[i][0] << ',' << classes_attendues[i] << ','
               << classes_predites[i] << '\n';
    }
}
