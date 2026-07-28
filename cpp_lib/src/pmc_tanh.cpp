#include <pmc.hpp>

#include <cmath>
#include <random>
#include <stdexcept>

#if defined(_OPENMP)
#include <omp.h>
#endif

namespace {
inline bool pmc_utiliser_openmp_interne()
{
#if defined(_OPENMP)
    return omp_in_parallel() == 0;
#else
    return false;
#endif
}
} // namespace

NaiveMLP::NaiveMLP(
    const std::vector<std::size_t>& npl,
    unsigned graine_init)
    : d_(npl)
    , L_(npl.size() > 0 ? npl.size() - 1u : 0u)
{
    if (npl.size() < 2u) {
        throw std::invalid_argument(
            "NaiveMLP : npl doit contenir au moins deux tailles de couches");
    }

    std::mt19937 gen{ graine_init };

    W_.resize(L_ + 1u);
    for (std::size_t l = 1; l <= L_; ++l) {
        // Xavier / Glorot (tanh) : bornes ±sqrt(6/(fan_in+fan_out)).
        // L'uniforme [-1,1] saturait tanh en entrée haute dimension (3072-D).
        const double fan_in = static_cast<double>(d_[l - 1] + 1u);
        const double fan_out = static_cast<double>(d_[l]);
        const double limite = 2.0 * std::sqrt(6.0 / (fan_in + fan_out));
        std::uniform_real_distribution<double> u(-limite, limite);

        W_[l].resize(d_[l - 1] + 1u);
        for (std::size_t i = 0; i <= d_[l - 1]; ++i) {
            W_[l][i].resize(d_[l] + 1u);
            for (std::size_t j = 0; j <= d_[l]; ++j) {
                if (j == 0) {
                    W_[l][i][j] = 0.0;
                } else {
                    W_[l][i][j] = u(gen);
                }
            }
        }
    }

    X_.resize(L_ + 1u);
    Z_.resize(L_ + 1u);
    deltas_.resize(L_ + 1u);
    for (std::size_t l = 0; l <= L_; ++l) {
        X_[l].assign(d_[l] + 1u, 0.0);
        Z_[l].assign(d_[l] + 1u, 0.0);
        deltas_[l].assign(d_[l] + 1u, 0.0);
        X_[l][0] = 1.0;
    }
}

void NaiveMLP::propager(const std::vector<double>& entree, bool classification)
{
    if (entree.size() != d_[0]) {
        throw std::invalid_argument(
            "NaiveMLP::propager : taille d'entree incohérente avec d[0]");
    }

    for (std::size_t j = 1; j <= d_[0]; ++j) {
        X_[0][j] = entree[j - 1];
    }

    for (std::size_t l = 1; l <= L_; ++l) {
#if defined(_OPENMP)
        const bool parallele = pmc_utiliser_openmp_interne() && d_[l] > 4;
#pragma omp parallel for if(parallele)
#endif
        for (std::size_t j = 1; j <= d_[l]; ++j) {
            double total = 0.0;
            for (std::size_t i = 0; i <= d_[l - 1]; ++i) {
                total += W_[l][i][j] * X_[l - 1][i];
            }
            if (l < L_) {
                total = std::tanh(total);
            }
            X_[l][j] = total;
        }
    }
}

std::vector<double> NaiveMLP::predire(
    const std::vector<double>& entree,
    bool classification)
{
    propager(entree, classification);
    std::vector<double> sortie;
    sortie.reserve(d_[L_]);
    for (std::size_t j = 1; j <= d_[L_]; ++j) {
        sortie.push_back(X_[L_][j]);
    }
    return sortie;
}

void NaiveMLP::entrainer(
    const std::vector<std::vector<double>>& entrees,
    const std::vector<std::vector<double>>& sorties_attendues,
    std::size_t pas_entrainement,
    double taux_apprentissage,
    bool classification)
{
    const std::size_t n = entrees.size();
    if (n == 0) {
        throw std::invalid_argument("NaiveMLP::entrainer : entrees vide");
    }
    if (sorties_attendues.size() != n) {
        throw std::invalid_argument(
            "NaiveMLP::entrainer : entrees et sorties_attendues de tailles différentes");
    }
    for (std::size_t k = 0; k < n; ++k) {
        if (entrees[k].size() != d_[0]) {
            throw std::invalid_argument(
                "NaiveMLP::entrainer : une entrée n'a pas la taille d[0]");
        }
        if (sorties_attendues[k].size() != d_[L_]) {
            throw std::invalid_argument(
                "NaiveMLP::entrainer : une sortie attendue n'a pas la taille d[L]");
        }
    }

    // random_device est souvent défectueux sous MinGW. Graine dérivée de l'instance
    // (poids / adresse) pour diversifier les essais parallèles.
    unsigned graine_sgd = static_cast<unsigned>(
        reinterpret_cast<std::uintptr_t>(this) ^ (pas_entrainement * 2654435761u));
    if (!W_.empty() && W_.size() > 1u && !W_[1].empty() && !W_[1][0].empty()) {
        const double w0 = W_[1][0].size() > 1u ? W_[1][0][1] : 0.0;
        graine_sgd ^= static_cast<unsigned>(std::llround(w0 * 1.0e6));
    }
    std::mt19937 gen{ graine_sgd };
    std::uniform_int_distribution<std::size_t> dist_k(0, n - 1u);

    for (std::size_t pas = 0; pas < pas_entrainement; ++pas) {
        const std::size_t k = dist_k(gen);
        const std::vector<double>& entree_k = entrees[k];
        const std::vector<double>& y_k = sorties_attendues[k];

        propager(entree_k, classification);

        for (std::size_t j = 1; j <= d_[L_]; ++j) {
            deltas_[L_][j] = X_[L_][j] - y_k[j - 1];
        }

        for (std::size_t l = L_; l >= 2u; --l) {
#if defined(_OPENMP)
#pragma omp parallel for if(pmc_utiliser_openmp_interne() && d_[l - 1] > 4)
#endif
            for (std::size_t i = 1; i <= d_[l - 1]; ++i) {
                double somme_descendante = 0.0;
                for (std::size_t j = 1; j <= d_[l]; ++j) {
                    somme_descendante += W_[l][i][j] * deltas_[l][j];
                }
                somme_descendante
                    *= (1.0 - X_[l - 1][i] * X_[l - 1][i]);
                deltas_[l - 1][i] = somme_descendante;
            }
        }

        for (std::size_t l = 1; l <= L_; ++l) {
#if defined(_OPENMP)
#pragma omp parallel for collapse(2) if(pmc_utiliser_openmp_interne() && (d_[l - 1] + 1) * d_[l] > 16)
#endif
            for (std::size_t i = 0; i <= d_[l - 1]; ++i) {
                for (std::size_t j = 1; j <= d_[l]; ++j) {
                    W_[l][i][j] -= taux_apprentissage * X_[l - 1][i] * deltas_[l][j];
                }
            }
        }
    }
}
