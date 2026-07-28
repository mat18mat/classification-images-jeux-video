#include <pmc.hpp>

#include <cmath>
#include <random>
#include <stdexcept>

namespace {

/// Sigmoïde σ(z) = 1 / (1 + exp(−z)), calcul stable pour z positif ou négatif
/// (évite exp d’un très grand nombre positif).
double sigmoide_avant(const double z)
{
    if (z >= 0.0) {
        const double t = std::exp(-z);
        return 1.0 / (1.0 + t);
    }
    const double t = std::exp(z);
    return t / (1.0 + t);
}

/// Dérivée par rapport à z lorsque la couche utilise la sigmoïde : σ'(z) = σ(z)(1 − σ(z)).
/// On note a = σ(z) stocké dans X après propagation : on peut écrire a': a * (1 - a).
double derivee_sigmoide_par_activation(const double activation)
{
    return activation * (1.0 - activation);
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
    std::uniform_real_distribution<double> u(-1.0, 1.0);

    W_.resize(L_ + 1u);
    for (std::size_t l = 1; l <= L_; ++l) {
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
        for (std::size_t j = 1; j <= d_[l]; ++j) {
            double somme_ponderee = 0.0;
            for (std::size_t i = 0; i <= d_[l - 1]; ++i) {
                somme_ponderee += W_[l][i][j] * X_[l - 1][i];
            }
            Z_[l][j] = somme_ponderee;

            if (l < L_) {
                X_[l][j] = sigmoide_avant(somme_ponderee);
            } else {
                // Sortie linéaire (régression ou classification ±1 / one-hot).
                X_[l][j] = somme_ponderee;
            }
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

    std::mt19937 gen{ std::random_device{}() };
    std::uniform_int_distribution<std::size_t> dist_k(0, n - 1u);

    for (std::size_t pas = 0; pas < pas_entrainement; ++pas) {
        const std::size_t k = dist_k(gen);
        const std::vector<double>& entree_k = entrees[k];
        const std::vector<double>& y_k = sorties_attendues[k];

        propager(entree_k, classification);

        for (std::size_t j = 1; j <= d_[L_]; ++j) {
            deltas_[L_][j] = X_[L_][j] - y_k[j - 1];
        }

        // Couches cachées : combinaison linéaire des δ suivants, puis × σ'(z) sur ce niveau.
        for (std::size_t l = L_; l >= 2u; --l) {
            for (std::size_t i = 1; i <= d_[l - 1]; ++i) {
                double somme_descendante = 0.0;
                for (std::size_t j = 1; j <= d_[l]; ++j) {
                    somme_descendante += W_[l][i][j] * deltas_[l][j];
                }
                somme_descendante
                    *= derivee_sigmoide_par_activation(X_[l - 1][i]);
                deltas_[l - 1][i] = somme_descendante;
            }
        }

        for (std::size_t l = 1; l <= L_; ++l) {
            for (std::size_t i = 0; i <= d_[l - 1]; ++i) {
                for (std::size_t j = 1; j <= d_[l]; ++j) {
                    W_[l][i][j] -= taux_apprentissage * X_[l - 1][i] * deltas_[l][j];
                }
            }
        }
    }
}
