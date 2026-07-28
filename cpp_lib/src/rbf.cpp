#include <rbf.hpp>

#include <algorithm>
#include <cmath>
#include <limits>
#include <numeric>
#include <random>
#include <stdexcept>

double distance_carree(
    const std::vector<double>& a,
    const std::vector<double>& b)
{
    if (a.size() != b.size()) {
        throw std::invalid_argument(
            "distance_carree : tailles des vecteurs incohérentes");
    }
    double s = 0.0;
    for (std::size_t j = 0; j < a.size(); ++j) {
        const double d = a[j] - b[j];
        s += d * d;
    }
    return s;
}

double phi_rbf(double dist2, double sigma)
{
    if (sigma <= 0.0) {
        throw std::invalid_argument("phi_rbf : sigma doit être strictement positif");
    }
    return std::exp(-dist2 / (2.0 * sigma * sigma));
}

std::vector<std::vector<double>> construire_matrice_phi(
    const std::vector<std::vector<double>>& mat,
    const std::vector<std::vector<double>>& centres,
    double sigma)
{
    if (centres.empty()) {
        throw std::invalid_argument(
            "construire_matrice_phi : centres ne doit pas être vide");
    }
    const std::size_t n = mat.size();
    const std::size_t K = centres.size();
    const std::size_t d = centres[0].size();
    if (n == 0) {
        throw std::invalid_argument(
            "construire_matrice_phi : mat ne doit pas être vide");
    }
    for (const std::vector<double>& c : centres) {
        if (c.size() != d) {
            throw std::invalid_argument(
                "construire_matrice_phi : tous les centres doivent avoir la même dimension");
        }
    }
    for (const std::vector<double>& ligne : mat) {
        if (ligne.size() != d) {
            throw std::invalid_argument(
                "construire_matrice_phi : chaque ligne de mat doit avoir la dimension des centres");
        }
    }

    std::vector<std::vector<double>> phi(
        n, std::vector<double>(K));
    for (std::size_t i = 0; i < n; ++i) {
        for (std::size_t k = 0; k < K; ++k) {
            const double r2 = distance_carree(mat[i], centres[k]);
            phi[i][k] = phi_rbf(r2, sigma);
        }
    }
    return phi;
}

std::vector<std::vector<double>> choisir_centres_k_moyennes(
    const std::vector<std::vector<double>>& mat,
    std::size_t K,
    std::size_t max_iterations)
{
    const std::size_t n = mat.size();
    if (n == 0 || K == 0) {
        throw std::invalid_argument(
            "choisir_centres_k_moyennes : mat et K doivent être non vides / non nul");
    }
    const std::size_t d = mat[0].size();
    for (std::size_t i = 1; i < n; ++i) {
        if (mat[i].size() != d) {
            throw std::invalid_argument(
                "choisir_centres_k_moyennes : lignes de tailles différentes");
        }
    }

    std::mt19937 gen{ std::random_device{}() };
    std::vector<std::size_t> indices(n);
    for (std::size_t i = 0; i < n; ++i) {
        indices[i] = i;
    }
    std::shuffle(indices.begin(), indices.end(), gen);

    std::vector<std::vector<double>> centres;
    centres.reserve(K);
    for (std::size_t k = 0; k < K; ++k) {
        centres.push_back(mat[indices[k % n]]);
    }

    std::vector<std::size_t> assignation(n, 0);

    for (std::size_t iter = 0; iter < max_iterations; ++iter) {
        bool change = false;
        for (std::size_t i = 0; i < n; ++i) {
            double meilleur = std::numeric_limits<double>::infinity();
            std::size_t meilleur_k = 0;
            for (std::size_t k = 0; k < K; ++k) {
                const double r2 = distance_carree(mat[i], centres[k]);
                if (r2 < meilleur) {
                    meilleur = r2;
                    meilleur_k = k;
                }
            }
            if (assignation[i] != meilleur_k) {
                change = true;
            }
            assignation[i] = meilleur_k;
        }

        std::vector<std::vector<double>> sommes(K, std::vector<double>(d, 0.0));
        std::vector<std::size_t> comptes(K, 0);

        for (std::size_t i = 0; i < n; ++i) {
            const std::size_t k = assignation[i];
            for (std::size_t j = 0; j < d; ++j) {
                sommes[k][j] += mat[i][j];
            }
            ++comptes[k];
        }

        for (std::size_t k = 0; k < K; ++k) {
            if (comptes[k] == 0) {
                std::uniform_int_distribution<std::size_t> pick(0, n - 1);
                centres[k] = mat[pick(gen)];
                change = true;
                continue;
            }
            for (std::size_t j = 0; j < d; ++j) {
                centres[k][j] = sommes[k][j] / static_cast<double>(comptes[k]);
            }
        }

        if (!change) {
            break;
        }
    }

    return centres;
}

namespace {

std::vector<std::vector<double>> ajouter_biais_matrice(
    const std::vector<std::vector<double>>& mat)
{
    std::vector<std::vector<double>> out;
    out.reserve(mat.size());
    for (const std::vector<double>& ligne : mat) {
        std::vector<double> nouvelle_ligne;
        nouvelle_ligne.reserve(ligne.size() + 1u);
        nouvelle_ligne.push_back(1.0);
        nouvelle_ligne.insert(nouvelle_ligne.end(), ligne.begin(), ligne.end());
        out.push_back(std::move(nouvelle_ligne));
    }
    return out;
}

void valider_mat_et_cibles(
    const std::vector<std::vector<double>>& mat,
    const std::vector<std::vector<double>>& cibles)
{
    const std::size_t n = mat.size();
    if (n == 0) {
        throw std::invalid_argument("rbf : mat ne doit pas être vide");
    }
    if (cibles.size() != n) {
        throw std::invalid_argument(
            "rbf : mat et cibles (taille N) incohérents");
    }
    const std::size_t d = mat[0].size();
    for (std::size_t i = 1; i < n; ++i) {
        if (mat[i].size() != d) {
            throw std::invalid_argument(
                "rbf : toutes les lignes de mat doivent avoir le même nombre de colonnes");
        }
    }
    const std::size_t m = cibles[0].size();
    for (std::size_t i = 0; i < n; ++i) {
        if (cibles[i].size() != m) {
            throw std::invalid_argument(
                "rbf : toutes les lignes de cibles doivent avoir le même nombre de sorties");
        }
    }
}

std::vector<double> ligne_phi_pour_x(
    const std::vector<double>& x,
    const std::vector<std::vector<double>>& centres,
    double sigma,
    bool utiliser_biais)
{
    const std::size_t K = centres.size();
    std::vector<double> ligne;
    ligne.reserve(utiliser_biais ? K + 1u : K);
    if (utiliser_biais) {
        ligne.push_back(1.0);
    }
    for (std::size_t k = 0; k < K; ++k) {
        ligne.push_back(phi_rbf(distance_carree(x, centres[k]), sigma));
    }
    return ligne;
}

} // namespace

EntrainementRBF entrainer_rbf(
    const std::vector<std::vector<double>>& mat,
    const std::vector<std::vector<double>>& cibles,
    std::size_t K,
    double sigma,
    bool utiliser_biais,
    double apprentissage,
    std::size_t iterations,
    const EntrainementRBF* modele_initial)
{
    valider_mat_et_cibles(mat, cibles);

    EntrainementRBF resultat;
    if (modele_initial != nullptr && !modele_initial->centres.empty()) {
        resultat = *modele_initial;
    } else {
        resultat.centres = choisir_centres_k_moyennes(mat, K);
        const std::size_t m = cibles[0].size();
        const std::size_t F_estime = utiliser_biais ? K + 1u : K;
        resultat.poids_sortie.assign(m, std::vector<double>(F_estime, 0.0));
    }

    std::vector<std::vector<double>> phi = construire_matrice_phi(
        mat, resultat.centres, sigma);
    if (utiliser_biais) {
        phi = ajouter_biais_matrice(phi);
    }

    const std::size_t n = phi.size();
    const std::size_t F = phi[0].size();
    const std::size_t m = cibles[0].size();

    if (resultat.poids_sortie.size() != m
        || (resultat.poids_sortie.empty() ? 0u : resultat.poids_sortie[0].size()) != F) {
        resultat.poids_sortie.assign(m, std::vector<double>(F, 0.0));
    }

    for (std::size_t t = 0; t < iterations; ++t) {
        for (std::size_t c = 0; c < m; ++c) {
            std::vector<double> gradient(F, 0.0);
            for (std::size_t i = 0; i < n; ++i) {
                double pred = 0.0;
                for (std::size_t j = 0; j < F; ++j) {
                    pred += resultat.poids_sortie[c][j] * phi[i][j];
                }
                const double erreur = pred - cibles[i][c];
                for (std::size_t j = 0; j < F; ++j) {
                    gradient[j] += erreur * phi[i][j];
                }
            }
            const double echelle = 2.0 / static_cast<double>(n);
            for (std::size_t j = 0; j < F; ++j) {
                resultat.poids_sortie[c][j] -= apprentissage * echelle * gradient[j];
            }
        }
    }

    return resultat;
}

std::vector<double> prediction_rbf(
    const std::vector<double>& x,
    const std::vector<std::vector<double>>& centres,
    const std::vector<std::vector<double>>& poids_sortie,
    double sigma,
    bool utiliser_biais)
{
    if (centres.empty()) {
        throw std::invalid_argument("prediction_rbf : centres vide");
    }
    if (poids_sortie.empty()) {
        throw std::invalid_argument("prediction_rbf : poids_sortie vide");
    }
    const std::size_t d = centres[0].size();
    if (x.size() != centres[0].size()) {
        throw std::invalid_argument(
            "prediction_rbf : x incohérent avec la dimension des centres");
    }
    for (const std::vector<double>& c : centres) {
        if (c.size() != d) {
            throw std::invalid_argument(
                "prediction_rbf : centres de dimensions incohérentes");
        }
    }

    const std::vector<double> phi_ligne =
        ligne_phi_pour_x(x, centres, sigma, utiliser_biais);
    const std::size_t F = phi_ligne.size();

    std::vector<double> y_hat;
    const std::size_t m = poids_sortie.size();
    y_hat.resize(m);
    for (std::size_t c = 0; c < m; ++c) {
        if (poids_sortie[c].size() != F) {
            throw std::invalid_argument(
                "prediction_rbf : poids_sortie incompatible avec phi et utiliser_biais");
        }
        y_hat[c] = std::inner_product(
            phi_ligne.begin(),
            phi_ligne.end(),
            poids_sortie[c].begin(),
            0.0);
    }
    return y_hat;
}
