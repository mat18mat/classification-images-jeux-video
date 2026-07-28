#include <classification_lineaire.hpp>

#include <cmath>
#include <numeric>
#include <random>
#include <stdexcept>

namespace {

std::vector<double> ligne_avec_biais(const std::vector<double>& ligne)
{
    std::vector<double> xk;
    xk.reserve(ligne.size() + 1u);
    xk.push_back(1.0);
    xk.insert(xk.end(), ligne.begin(), ligne.end());
    return xk;
}

double produit_scalaire(
    const std::vector<double>& a,
    const std::vector<double>& b)
{
    return std::inner_product(a.begin(), a.end(), b.begin(), 0.0);
}

void valider_mat_et_labels(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& labels)
{
    const std::size_t n = mat.size();
    if (n == 0) {
        throw std::invalid_argument(
            "classification_lineaire : mat ne doit pas être vide");
    }
    if (labels.size() != n) {
        throw std::invalid_argument(
            "classification_lineaire : mat et labels (taille N) incohérents");
    }
    const std::size_t d = mat[0].size();
    for (std::size_t i = 1; i < n; ++i) {
        if (mat[i].size() != d) {
            throw std::invalid_argument(
                "classification_lineaire : toutes les lignes de mat doivent avoir le même nombre de colonnes");
        }
    }
}

unsigned graine_depuis_poids(const std::vector<double>& poids)
{
    std::size_t h = 2166136261u;
    for (double w : poids) {
        const auto bits = static_cast<std::size_t>(std::llround(w * 1'000'000.0));
        h ^= bits;
        h *= 16777619u;
    }
    return static_cast<unsigned>(h);
}

} // namespace

double prediction_classification_lineaire(
    const std::vector<double>& poids,
    const std::vector<double>& x)
{
    if (poids.size() != x.size()) {
        throw std::invalid_argument(
            "prediction_classification_lineaire : taille poids et x incohérentes");
    }
    const double score = produit_scalaire(poids, x);
    return score >= 0.0 ? 1.0 : -1.0;
}

std::vector<double> entrainer_classification_lineaire(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& labels,
    double apprentissage,
    std::size_t iterations,
    bool utiliser_biais,
    std::vector<double> etat_initial,
    std::size_t pas_externe,
    double lambda_l2)
{
    valider_mat_et_labels(mat, labels);

    const std::size_t d = mat[0].size();
    const std::size_t taille_w = utiliser_biais ? d + 1u : d;
    const bool continuation = etat_initial.size() == taille_w;
    std::vector<double> W;
    if (continuation) {
        W = std::move(etat_initial);
    } else {
        W.assign(taille_w, 0.0);
        std::mt19937 gen_init{42u};
        std::uniform_real_distribution<double> unif_11(-1.0, 1.0);
        for (double& w : W) {
            w = unif_11(gen_init);
        }
    }

    std::mt19937 gen;
    if (continuation) {
        gen.seed(graine_depuis_poids(W) ^ static_cast<unsigned>(pas_externe));
    } else {
        gen.seed(42u);
    }
    std::uniform_int_distribution<std::size_t> k_dist(0, mat.size() - 1u);

    for (std::size_t step = 0; step < iterations; ++step) {
        const std::size_t k = k_dist(gen);
        const std::vector<double> Xk =
            utiliser_biais ? ligne_avec_biais(mat[k]) : mat[k];
        const double Yk = labels[k];
        const double gXk = prediction_classification_lineaire(W, Xk);
        const double facteur = apprentissage * (Yk - gXk);
        for (std::size_t j = 0; j < W.size(); ++j) {
            const bool appliquer_l2 = lambda_l2 > 0.0 && !(utiliser_biais && j == 0u);
            const double reg = appliquer_l2 ? (1.0 - apprentissage * lambda_l2) : 1.0;
            W[j] = reg * W[j] + facteur * Xk[j];
        }
    }

    return W;
}

double evaluer_taux_erreur(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& labels,
    const std::vector<double>& poids,
    bool utiliser_biais)
{
    valider_mat_et_labels(mat, labels);

    const std::size_t n = mat.size();
    const std::size_t d = mat[0].size();
    const std::size_t attendu = utiliser_biais ? d + 1u : d;
    if (poids.size() != attendu) {
        throw std::invalid_argument(
            "evaluer_taux_erreur : taille de poids incompatible avec mat et utiliser_biais");
    }

    std::size_t erreurs = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const std::vector<double> xi =
            utiliser_biais ? ligne_avec_biais(mat[i]) : mat[i];
        const double pred = prediction_classification_lineaire(poids, xi);
        if (std::abs(pred - labels[i]) > 1e-9) {
            ++erreurs;
        }
    }
    return static_cast<double>(erreurs) / static_cast<double>(n);
}
