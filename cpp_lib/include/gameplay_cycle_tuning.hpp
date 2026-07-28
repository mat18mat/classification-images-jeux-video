#pragma once
/// Généré par api/services/meilleurs_hyperparametres.py — cycle 84
struct GameplayCycleTuning {
    int cycle;
    double facteur_lambda_l2;
    double facteur_lambda_msv;
    double facteur_sigma_rbf;
    double facteur_k_rbf;
    bool rbf_normalisation_l2;
    bool linear_normalisation_l2;
    bool pmc_essais_binaires;
    int k_knn_force;
    bool desactiver_norm_knn;
    double facteur_lr_pmc;
    double facteur_neurones_pmc;
    double facteur_nb_essais_pmc;
    double facteur_kmax_pmc;
};

inline GameplayCycleTuning tuning_gameplay_cycle()
{
    return {
        84,
        1.0,
        1.0,
        1.0,
        1.0,
        false,
        false,
        true,
        0,
        false,
        1.0,
        1.0,
        1.2,
        2.0,
    };
}
