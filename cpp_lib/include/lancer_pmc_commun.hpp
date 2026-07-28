#pragma once

#include <lancer_pmc.hpp>
#include <gameplay_cycle_tuning.hpp>
#include <pmc.hpp>
#include <utilitaires_csv.hpp>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

#if defined(_OPENMP)
#include <omp.h>
#endif

namespace detail_pmc {

inline bool est_jeu_gameplay_dense(
    std::size_t nb_ex,
    std::size_t nb_features,
    std::size_t nb_sorties)
{
    (void)nb_sorties;
    // Gameplay 32×32 : genre (3 colonnes cibles) ou mode (1 colonne ±1), ~719 ex. train.
    return nb_features >= 512u && nb_ex >= 400u;
}

inline std::size_t classe_depuis_one_hot(const std::vector<double>& y)
{
    std::size_t meilleur = 0;
    double score_max = -std::numeric_limits<double>::infinity();
    for (std::size_t k = 0; k < y.size(); ++k) {
        if (y[k] > score_max) {
            score_max = y[k];
            meilleur = k;
        }
    }
    return meilleur;
}

inline std::size_t classe_predite(
    const std::vector<double>& sortie,
    std::size_t nb_sorties)
{
    if (nb_sorties <= 1u) {
        return sortie.empty() ? 0u : (sortie[0] >= 0.0 ? 0u : 1u);
    }
    return classe_depuis_one_hot(sortie);
}

inline double perte_moyenne(
    NaiveMLP& reseau,
    const std::vector<std::vector<double>>& entrees,
    const std::vector<std::vector<double>>& sorties,
    bool classification)
{
    double somme = 0.0;
    for (std::size_t i = 0; i < entrees.size(); ++i) {
        const std::vector<double> pred = reseau.predire(entrees[i], classification);
        for (std::size_t j = 0; j < pred.size(); ++j) {
            const double e = pred[j] - sorties[i][j];
            somme += e * e;
        }
    }
    return somme / static_cast<double>(
        entrees.size() * std::max<std::size_t>(1u, sorties.empty() ? 1u : sorties[0].size()));
}

inline double precision_classification(
    NaiveMLP& reseau,
    const JeuCsv& jeu)
{
    const std::size_t nb = jeu.features.size();
    if (nb == 0u) {
        return 0.0;
    }

#if defined(_OPENMP)
    if (nb > 64u && omp_in_parallel() == 0) {
        std::size_t correct = 0;
#pragma omp parallel
        {
            NaiveMLP local(reseau);
            std::size_t local_correct = 0;
#pragma omp for schedule(static)
            for (std::size_t i = 0; i < nb; ++i) {
                const std::size_t attendue = jeu.nb_sorties <= 1u
                    ? (jeu.cibles[i][0] >= 0.0 ? 0u : 1u)
                    : classe_depuis_one_hot(jeu.cibles[i]);
                const std::vector<double> pred = local.predire(jeu.features[i], true);
                if (attendue == classe_predite(pred, jeu.nb_sorties)) {
                    ++local_correct;
                }
            }
#pragma omp atomic
            correct += local_correct;
        }
        return static_cast<double>(correct) / static_cast<double>(nb);
    }
#endif

    std::size_t correct = 0;
    for (std::size_t i = 0; i < nb; ++i) {
        const std::size_t attendue = jeu.nb_sorties <= 1u
            ? (jeu.cibles[i][0] >= 0.0 ? 0u : 1u)
            : classe_depuis_one_hot(jeu.cibles[i]);
        const std::vector<double> pred = reseau.predire(jeu.features[i], true);
        if (attendue == classe_predite(pred, jeu.nb_sorties)) {
            ++correct;
        }
    }
    return static_cast<double>(correct) / static_cast<double>(nb);
}

inline void entrainer_jusqu_convergence(
    NaiveMLP& reseau,
    const JeuCsv& jeu,
    bool mode_classif,
    double taux,
    std::size_t pas_interne,
    std::size_t kMaxPas,
    std::vector<std::size_t>& etapes,
    std::vector<double>& pertes,
    std::vector<double>& deplacements)
{
    constexpr std::size_t kPatience = 120u;
    constexpr std::size_t kMinPasCourbe = 120u;
    constexpr double kEpsPerte = 1e-5;
    constexpr double kEpsPoids = 1e-6;
    constexpr double kSeuilArretStagnation = 0.12;

    etapes.clear();
    pertes.clear();
    deplacements.clear();
    std::size_t stagnation = 0;
    double meilleure_perte = std::numeric_limits<double>::infinity();

    for (std::size_t step = 1; step <= kMaxPas; ++step) {
        const auto poids_avant = reseau.poids();
        reseau.entrainer(
            jeu.features,
            jeu.cibles,
            pas_interne,
            taux,
            mode_classif);

        const double perte = perte_moyenne(
            reseau,
            jeu.features,
            jeu.cibles,
            mode_classif);
        meilleure_perte = std::min(meilleure_perte, perte);

        double deplacement = 0.0;
        const auto& poids_apres = reseau.poids();
        for (std::size_t l = 0; l < poids_apres.size(); ++l) {
            for (std::size_t i = 0; i < poids_apres[l].size(); ++i) {
                for (std::size_t j = 0; j < poids_apres[l][i].size(); ++j) {
                    const double d = poids_apres[l][i][j] - poids_avant[l][i][j];
                    deplacement = std::max(deplacement, std::abs(d));
                }
            }
        }

        etapes.push_back(step);
        pertes.push_back(meilleure_perte);
        deplacements.push_back(deplacement);

        if (perte <= kEpsPerte && deplacement <= kEpsPoids) {
            break;
        }
        if (step > 1u && deplacement <= kEpsPoids) {
            ++stagnation;
        } else {
            stagnation = 0;
        }
        if (stagnation >= kPatience
            && step >= kMinPasCourbe
            && meilleure_perte <= kSeuilArretStagnation) {
            break;
        }
    }
}

inline void entrainer_jusqu_precision(
    NaiveMLP& reseau,
    const JeuCsv& jeu,
    double taux,
    std::size_t pas_interne,
    std::size_t kMaxPas,
    double precision_cible,
    std::vector<std::size_t>& etapes,
    std::vector<double>& pertes,
    std::vector<double>& deplacements)
{
    // Pour les gros jeux, recalculer la precision sur tout le train a chaque 5 pas
    // devient tres couteux. On espace donc les controles.
    const std::size_t kIntervallePrecision = jeu.features.size() > 500u ? 25u : 5u;

    etapes.clear();
    pertes.clear();
    deplacements.clear();
    double meilleure_perte = std::numeric_limits<double>::infinity();
    double meilleure_precision_locale = -1.0;
    std::size_t sans_progres = 0u;

    for (std::size_t step = 1; step <= kMaxPas; ++step) {
        const auto poids_avant = reseau.poids();
        reseau.entrainer(
            jeu.features,
            jeu.cibles,
            pas_interne,
            taux,
            true);

        const double perte = perte_moyenne(
            reseau,
            jeu.features,
            jeu.cibles,
            true);
        meilleure_perte = std::min(meilleure_perte, perte);

        double deplacement = 0.0;
        const auto& poids_apres = reseau.poids();
        for (std::size_t l = 0; l < poids_apres.size(); ++l) {
            for (std::size_t i = 0; i < poids_apres[l].size(); ++i) {
                for (std::size_t j = 0; j < poids_apres[l][i].size(); ++j) {
                    const double d = poids_apres[l][i][j] - poids_avant[l][i][j];
                    deplacement = std::max(deplacement, std::abs(d));
                }
            }
        }

        etapes.push_back(step);
        pertes.push_back(meilleure_perte);
        deplacements.push_back(deplacement);

        if (step % kIntervallePrecision == 0u
            || step == kMaxPas) {
            const double precision = precision_classification(reseau, jeu);
            const std::size_t restants = kMaxPas > step ? (kMaxPas - step) : 0u;
            std::cerr << "[pmc] pas " << step << "/" << kMaxPas
                      << " precision_train=" << precision
                      << " restants~" << restants << std::endl;
            if (precision >= precision_cible) {
                break;
            }
            // Arrêt anticipé si plateau, mais seulement après un vrai démarrage
            // d'apprentissage (sinon on reste coincé sur la classe majoritaire ~44 %).
            if (precision > meilleure_precision_locale + 0.005) {
                meilleure_precision_locale = precision;
                sans_progres = 0u;
            } else if (meilleure_precision_locale >= 0.55) {
                ++sans_progres;
                if (sans_progres >= 6u && step >= 400u) {
                    std::cerr << "[pmc] arret plateau a pas " << step
                              << " (precision=" << precision << ")\n";
                    break;
                }
            }
        }
    }
}

inline int demo_pmc_generique(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv,
    const std::string& prefixe,
    const std::string& activation)
{
    try {
        const std::vector<std::vector<double>> mat = lire_matrice_csv(chemin_csv);
        const bool regression = est_jeu_regression(mat);
        const std::size_t nb_sorties = regression
            ? 1u
            : deviner_nb_sorties(mat, true);
        const JeuCsv jeu = separer_features_cibles(mat, nb_sorties, !regression);
        const bool mode_classif = !regression;
        const std::size_t nb_ex = jeu.features.size();

        std::size_t cachee;
        double taux;
        std::size_t kMaxPas;
        std::size_t pas_interne;

        if (regression) {
            cachee = std::max<std::size_t>(
                8u,
                std::min<std::size_t>(
                    64u,
                    4u * jeu.nb_features + 8u));
            taux = 0.08;
            kMaxPas = 12000u;
            pas_interne = 1u;
        } else {
            const GameplayCycleTuning tuning = tuning_gameplay_cycle();
            const bool multi_croix_dense = est_jeu_gameplay_dense(
                nb_ex, jeu.nb_features, jeu.nb_sorties);
            const bool gameplay_hd_petit =
                jeu.nb_features >= 512u && nb_ex <= 200u;
            cachee = std::max<std::size_t>(
                8u,
                std::min<std::size_t>(
                    (nb_ex > 500u ? 128u : 96u),
                    4u * jeu.nb_features
                        + 8u * std::max<std::size_t>(1u, jeu.nb_sorties)
                        + (nb_ex > 500u ? 32u : 0u)));
            if (gameplay_hd_petit) {
                cachee = std::min<std::size_t>(
                    32u,
                    std::max<std::size_t>(8u, nb_ex));
            }
            if (multi_croix_dense) {
                // Une seule couche cachée large. LR bas indispensable pour MSE ±1
                // (un LR ≥ 0.05 fait exploser les poids → classe majoritaire ~44 %).
                cachee = 256u;
                taux = 0.002;
            }
            if (!multi_croix_dense) {
                taux = 0.05;
            }
            if (gameplay_hd_petit && activation == "tanh") {
                taux = 0.01;
            }
            if (activation == "relu") {
                taux = 0.02;
            } else if (activation == "sigmoid") {
                taux = 0.03;
            }
            if (multi_croix_dense) {
                kMaxPas = 1000u;
                pas_interne = 16u;
            } else {
                kMaxPas = nb_ex > 800u ? 18000u : (nb_ex > 500u ? 20000u : 15000u);
                pas_interne = nb_ex > 800u ? 4u : 1u;
            }
            taux *= std::max(0.001, tuning.facteur_lr_pmc);
            cachee = std::max<std::size_t>(
                8u,
                static_cast<std::size_t>(std::lround(
                    static_cast<double>(cachee)
                        * std::max(0.25, tuning.facteur_neurones_pmc))));
            kMaxPas = std::max<std::size_t>(
                120u,
                static_cast<std::size_t>(std::lround(
                    static_cast<double>(kMaxPas)
                        * std::max(0.25, tuning.facteur_kmax_pmc))));
        }

        const bool multi_croix_dense = est_jeu_gameplay_dense(
            nb_ex, jeu.nb_features, jeu.nb_sorties);
        const bool gameplay_hd_petit =
            !regression && jeu.nb_features >= 512u && nb_ex <= 200u;
        const std::vector<std::size_t> npl = multi_croix_dense
            ? std::vector<std::size_t>{
                jeu.nb_features,
                cachee,
                std::max<std::size_t>(1u, jeu.nb_sorties)}
            : std::vector<std::size_t>{
                jeu.nb_features,
                cachee,
                std::max<std::size_t>(1u, jeu.nb_sorties)};

        std::vector<std::size_t> etapes;
        std::vector<double> pertes;
        std::vector<double> deplacements;
        NaiveMLP reseau(npl);

        if (regression) {
            entrainer_jusqu_convergence(
                reseau,
                jeu,
                mode_classif,
                taux,
                pas_interne,
                kMaxPas,
                etapes,
                pertes,
                deplacements);
        } else {
            const GameplayCycleTuning tuning = tuning_gameplay_cycle();
            const bool pmc_multi_essais_hd = gameplay_hd_petit
                && (jeu.nb_sorties > 1u || tuning.pmc_essais_binaires);
            const bool pmc_essais_grand_binaire = !gameplay_hd_petit
                && nb_ex > 200u
                && jeu.nb_sorties <= 1u
                && tuning.pmc_essais_binaires;
            std::size_t nb_essais = multi_croix_dense
                ? 6u
                : ((jeu.nb_sorties > 1u && (nb_ex <= 8u || nb_ex > 400u))
                    ? (nb_ex <= 8u ? 12u : (nb_ex > 800u ? 10u : 8u))
                    : (pmc_multi_essais_hd ? 8u : 1u));
            if (pmc_essais_grand_binaire) {
                nb_essais = std::max<std::size_t>(nb_essais, 8u);
            }
            nb_essais = std::max<std::size_t>(
                1u,
                static_cast<std::size_t>(std::lround(
                    static_cast<double>(nb_essais)
                        * std::max(0.15, tuning.facteur_nb_essais_pmc))));
            // Plafond : au-delà de 8 essais, le gain est faible vs le coût (surtout en dense).
            if (multi_croix_dense) {
                nb_essais = std::min<std::size_t>(nb_essais, 8u);
            }
#if defined(_OPENMP)
            omp_set_max_active_levels(1);
#endif
            std::cerr << "[pmc] demarrage : " << nb_essais << " essai(s), "
                      << jeu.nb_features << " features, " << nb_ex
                      << " exemples, threads="
#if defined(_OPENMP)
                      << omp_get_max_threads()
#else
                      << 1
#endif
                      << std::endl;
            const double seuil_arret_essais = nb_ex <= 8u
                ? 1.0
                : (multi_croix_dense ? 0.70
                    : (nb_ex > 800u ? 0.62 : 0.95));
            double meilleure_precision = -1.0;
            const auto debut_essais = std::chrono::steady_clock::now();

#pragma omp parallel for schedule(dynamic) num_threads(nb_essais > 1 ? static_cast<int>(nb_essais) : 1) if(nb_essais > 1)
            for (std::size_t essai = 0; essai < nb_essais; ++essai) {
                const unsigned graine_init = multi_croix_dense
                    ? static_cast<unsigned>(essai)
                    : (42u + static_cast<unsigned>(essai) * 19u);
                NaiveMLP candidat(
                    npl,
                    graine_init);
                std::vector<std::size_t> etapes_essai;
                std::vector<double> pertes_essai;
                std::vector<double> deplacements_essai;
                if (multi_croix_dense) {
                    entrainer_jusqu_precision(
                        candidat,
                        jeu,
                        taux,
                        pas_interne,
                        kMaxPas,
                        seuil_arret_essais,
                        etapes_essai,
                        pertes_essai,
                        deplacements_essai);
                } else {
                    entrainer_jusqu_convergence(
                        candidat,
                        jeu,
                        mode_classif,
                        taux,
                        pas_interne,
                        kMaxPas,
                        etapes_essai,
                        pertes_essai,
                        deplacements_essai);
                }
                const double precision_essai = precision_classification(candidat, jeu);
#pragma omp critical(pmc_meilleur_essai)
                {
                    if (std::isfinite(precision_essai)
                        && precision_essai > meilleure_precision) {
                        meilleure_precision = precision_essai;
                        reseau = std::move(candidat);
                        etapes = std::move(etapes_essai);
                        pertes = std::move(pertes_essai);
                        deplacements = std::move(deplacements_essai);
                    }
                }
#pragma omp critical(pmc_log_essai)
                {
                    std::cerr << "[pmc] essai " << (essai + 1u) << "/"
                              << nb_essais << " precision_train="
                              << precision_essai << std::endl;
                }
            }

            const auto fin_essais = std::chrono::steady_clock::now();
            const double duree_essais_s = std::chrono::duration<double>(
                fin_essais - debut_essais).count();
            std::cerr << "[pmc] " << nb_essais << " essai(s) en "
                      << duree_essais_s << " s"
#if defined(_OPENMP)
                      << " (threads OpenMP="
                      << omp_get_max_threads() << ")"
#endif
                      << '\n';
        }

        if (regression) {
            double mse = 0.0;
            std::vector<double> y_pred;
            y_pred.reserve(nb_ex);
            for (std::size_t i = 0; i < nb_ex; ++i) {
                const std::vector<double> pred = reseau.predire(jeu.features[i], false);
                const double y = jeu.cibles[i][0];
                const double ecart = pred.empty() ? y : (pred[0] - y);
                mse += ecart * ecart;
                y_pred.push_back(pred.empty() ? 0.0 : pred[0]);
            }
            mse /= static_cast<double>(std::max<std::size_t>(1u, nb_ex));

            ecrire_modele_pmc_csv(
                repertoire_resultats / (prefixe + "_modele.csv"),
                activation,
                reseau.tailles_couches(),
                reseau.poids());
            ecrire_points_regression_csv(
                repertoire_resultats / (prefixe + "_points.csv"),
                jeu.features,
                y_pred);
            ecrire_courbe_csv(
                repertoire_resultats / (prefixe + "_courbe.csv"),
                etapes,
                pertes,
                deplacements);
            ecrire_metrics_csv(
                repertoire_resultats / (prefixe + "_metrics.csv"),
                {
                    {"mse", mse},
                    {"nb_sorties", 1.0},
                    {"nb_exemples", static_cast<double>(nb_ex)},
                });
        } else {
            std::size_t correct = 0;
            std::vector<std::size_t> classes_attendues;
            std::vector<std::size_t> classes_predites;
            classes_attendues.reserve(nb_ex);
            classes_predites.reserve(nb_ex);

            for (std::size_t i = 0; i < nb_ex; ++i) {
                const std::size_t attendue = jeu.nb_sorties <= 1u
                    ? (jeu.cibles[i][0] >= 0.0 ? 0u : 1u)
                    : classe_depuis_one_hot(jeu.cibles[i]);
                const std::vector<double> pred = reseau.predire(jeu.features[i], true);
                const std::size_t predite = classe_predite(pred, jeu.nb_sorties);
                classes_attendues.push_back(attendue);
                classes_predites.push_back(predite);
                if (attendue == predite) {
                    ++correct;
                }
            }

            const double precision = static_cast<double>(correct)
                / static_cast<double>(nb_ex);

            ecrire_modele_pmc_csv(
                repertoire_resultats / (prefixe + "_modele.csv"),
                activation,
                reseau.tailles_couches(),
                reseau.poids());
            if (jeu.nb_sorties <= 1u) {
                std::vector<double> y_pred;
                y_pred.reserve(nb_ex);
                for (std::size_t i = 0; i < nb_ex; ++i) {
                    const std::vector<double> pred = reseau.predire(jeu.features[i], true);
                    y_pred.push_back(pred.empty() ? 0.0 : pred[0]);
                }
                ecrire_points_regression_csv(
                    repertoire_resultats / (prefixe + "_points.csv"),
                    jeu.features,
                    y_pred);
            } else {
                ecrire_points_pmc_csv(
                    repertoire_resultats / (prefixe + "_points.csv"),
                    jeu.features,
                    classes_attendues,
                    classes_predites);
            }
            ecrire_courbe_csv(
                repertoire_resultats / (prefixe + "_courbe.csv"),
                etapes,
                pertes,
                deplacements);
            ecrire_metrics_csv(
                repertoire_resultats / (prefixe + "_metrics.csv"),
                {
                    {"precision_pmc", precision},
                    {"nb_sorties", static_cast<double>(jeu.nb_sorties)},
                    {"nb_exemples", static_cast<double>(nb_ex)},
                });
        }

        const GameplayCycleTuning tuning_export = tuning_gameplay_cycle();
        const bool pmc_multi_essais_hd_export = gameplay_hd_petit
            && (jeu.nb_sorties > 1u || tuning_export.pmc_essais_binaires);
        ecrire_parametres_csv(
            repertoire_resultats / (prefixe + "_parametres.csv"),
            {
                {"taux_apprentissage", taux},
                {"nb_pas", static_cast<double>(etapes.back())},
                {"neurones_cache", static_cast<double>(cachee)},
                {"gameplay_hd_petit", gameplay_hd_petit ? 1.0 : 0.0},
                {"pmc_essais_binaires", tuning_export.pmc_essais_binaires ? 1.0 : 0.0},
                {"cycle_tuning", static_cast<double>(tuning_export.cycle)},
                {"facteur_lr_pmc", tuning_export.facteur_lr_pmc},
                {"facteur_neurones_pmc", tuning_export.facteur_neurones_pmc},
                {"facteur_nb_essais_pmc", tuning_export.facteur_nb_essais_pmc},
                {"facteur_kmax_pmc", tuning_export.facteur_kmax_pmc},
                {"nb_essais", static_cast<double>(
                    !regression && jeu.nb_sorties > 1u
                        ? (multi_croix_dense ? 10u
                            : (nb_ex <= 8u ? 12u
                                : (nb_ex > 400u ? (nb_ex > 800u ? 10u : 8u)
                                    : (pmc_multi_essais_hd_export ? 8u : 1u))))
                        : (pmc_multi_essais_hd_export ? 8u : 1u))},
            });
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "demo_pmc (" << prefixe << ") : " << ex.what() << '\n';
        return 1;
    }
}

} // namespace detail_pmc

inline int demo_pmc_tanh(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv,
    const std::string& prefixe)
{
    return detail_pmc::demo_pmc_generique(
        repertoire_resultats,
        chemin_csv,
        prefixe,
        "tanh");
}

inline int demo_pmc_relu(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv,
    const std::string& prefixe)
{
    return detail_pmc::demo_pmc_generique(
        repertoire_resultats,
        chemin_csv,
        prefixe,
        "relu");
}

inline int demo_pmc_sigm(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv,
    const std::string& prefixe)
{
    return detail_pmc::demo_pmc_generique(
        repertoire_resultats,
        chemin_csv,
        prefixe,
        "sigmoid");
}
