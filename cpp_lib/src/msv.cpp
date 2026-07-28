#include <msv.hpp>

#include <cmath>
#include <numeric>
#include <stdexcept>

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
        throw std::invalid_argument("msv : mat ne doit pas être vide");
    }
    if (labels.size() != n) {
        throw std::invalid_argument(
            "msv : mat et labels (taille N) incohérents");
    }
    const std::size_t d = mat[0].size();
    for (std::size_t i = 1; i < n; ++i) {
        if (mat[i].size() != d) {
            throw std::invalid_argument(
                "msv : toutes les lignes de mat doivent avoir le même nombre de colonnes");
        }
    }
}

} // namespace

double prediction_msv(
    const std::vector<double>& poids,
    const std::vector<double>& x)
{
    if (poids.size() != x.size()) {
        throw std::invalid_argument(
            "prediction_msv : taille poids et x incohérentes");
    }
    const double score = produit_scalaire(poids, x);
    return score >= 0.0 ? 1.0 : -1.0;
}

std::vector<double> entrainer_msv_sgd(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& labels,
    double taux,
    std::size_t epochs,
    double C,
    double lambda,
    bool utiliser_biais,
    std::vector<double> etat_initial)
{
    valider_mat_et_labels(mat, labels);

    std::vector<std::vector<double>> mat_travail = mat;
    if (utiliser_biais) {
        mat_travail = ajouter_biais_matrice(mat_travail);
    }

    const std::size_t n = mat_travail.size();
    const std::size_t d_prime = mat_travail[0].size();
    std::vector<double> poids;
    if (etat_initial.size() == d_prime) {
        poids = std::move(etat_initial);
    } else {
        poids.assign(d_prime, 0.0);
    }

    for (std::size_t e = 0; e < epochs; ++e) {
        for (std::size_t i = 0; i < n; ++i) {
            const double score = produit_scalaire(poids, mat_travail[i]);
            const double marge = labels[i] * score;

            if (marge >= 1.0) {
                for (std::size_t j = 0; j < d_prime; ++j) {
                    poids[j] -= taux * (lambda * poids[j]);
                }
            } else {
                for (std::size_t j = 0; j < d_prime; ++j) {
                    poids[j] -= taux
                        * (lambda * poids[j]
                            - C * labels[i] * mat_travail[i][j]);
                }
            }
        }
    }

    return poids;
}

double evaluer_precision_msv(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& labels,
    const std::vector<double>& poids,
    bool utiliser_biais)
{
    valider_mat_et_labels(mat, labels);

    std::vector<std::vector<double>> mat_travail = mat;
    if (utiliser_biais) {
        mat_travail = ajouter_biais_matrice(mat_travail);
    }

    const std::size_t n = mat_travail.size();
    if (poids.size() != mat_travail[0].size()) {
        throw std::invalid_argument(
            "evaluer_precision_msv : taille de poids incompatible avec mat et utiliser_biais");
    }

    std::size_t correct = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const double pred = prediction_msv(poids, mat_travail[i]);
        if (std::abs(pred - labels[i]) <= 1e-9) {
            ++correct;
        }
    }
    return static_cast<double>(correct) / static_cast<double>(n);
}
