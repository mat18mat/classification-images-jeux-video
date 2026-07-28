#pragma once

#include <cstddef>
#include <vector>

/// Perceptron multicouche naïf (rétropropagation, tirage stochastique).
/// Variantes : pmc_tanh.cpp, pmc_sigm.cpp, pmc_relu.cpp (une seule à lier à la fois).
class NaiveMLP {
public:
    explicit NaiveMLP(
        const std::vector<std::size_t>& npl,
        unsigned graine_init = 42u);

    void propager(const std::vector<double>& entree, bool classification);

    std::vector<double> predire(const std::vector<double>& entree, bool classification);

    void entrainer(
        const std::vector<std::vector<double>>& entrees,
        const std::vector<std::vector<double>>& sorties_attendues,
        std::size_t pas_entrainement,
        double taux_apprentissage,
        bool classification);

    const std::vector<std::size_t>& tailles_couches() const { return d_; }

    const std::vector<std::vector<std::vector<double>>>& poids() const
    {
        return W_;
    }

private:
    std::vector<std::size_t> d_;
    std::size_t L_;
    std::vector<std::vector<std::vector<double>>> W_;
    /// Activations après la non-linéarité (ou sortie linéaire). Indice 0 = entrée fictive à 1.
    std::vector<std::vector<double>> X_;
    /// Pré-activations z (somme pondérée avant f) pour les couches l >= 1 et neurones j >= 1.
    /// Utilisé surtout par ReLU (ReLU'(z) dépend du signe de z). Rempli aussi par tanh/sigmoïde pour homogénéité.
    std::vector<std::vector<double>> Z_;
    std::vector<std::vector<double>> deltas_;
};
