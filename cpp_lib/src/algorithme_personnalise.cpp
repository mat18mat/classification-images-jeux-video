#include <algorithme_personnalise.hpp>

#include <gameplay_cycle_tuning.hpp>
#include <utilitaires_csv.hpp>

#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>

namespace {

std::size_t classe_depuis_one_hot(const std::vector<double>& y)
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

std::size_t classe_predite(
    const std::vector<double>& sortie,
    std::size_t nb_sorties)
{
    if (nb_sorties <= 1u) {
        return sortie.empty() ? 0u : (sortie[0] >= 0.0 ? 0u : 1u);
    }
    return classe_depuis_one_hot(sortie);
}

bool utiliser_normalisation_l2(std::size_t nb_features)
{
    return nb_features >= 256u;
}

std::vector<double> normaliser_l2(std::vector<double> v)
{
    double s = 0.0;
    for (double x : v) {
        s += x * x;
    }
    if (s <= 1e-24) {
        return v;
    }
    const double inv = 1.0 / std::sqrt(s);
    for (double& x : v) {
        x *= inv;
    }
    return v;
}

void normaliser_features_jeu(JeuCsv& jeu)
{
    if (tuning_gameplay_cycle().desactiver_norm_knn) {
        return;
    }
    if (!utiliser_normalisation_l2(jeu.nb_features)) {
        return;
    }
    for (std::vector<double>& f : jeu.features) {
        f = normaliser_l2(std::move(f));
    }
}

ModeleKnn construire_modele(
    const JeuCsv& jeu,
    std::size_t k)
{
    ModeleKnn modele;
    modele.k = std::max<std::size_t>(1u, k);
    modele.classification = jeu.classification;
    modele.nb_features = jeu.nb_features;
    modele.nb_sorties = jeu.nb_sorties;
    modele.features = jeu.features;
    modele.cibles = jeu.cibles;
    return modele;
}

double score_loo(
    const std::vector<std::vector<double>>& features,
    const std::vector<std::vector<double>>& cibles,
    bool classification,
    std::size_t nb_sorties,
    std::size_t k)
{
    const std::size_t n = features.size();
    if (n <= 1u) {
        return 0.0;
    }
    const std::size_t k_eff = std::min(k, n - 1u);
    double somme = 0.0;
    for (std::size_t i = 0; i < n; ++i) {
        std::vector<std::pair<double, std::size_t>> distances;
        distances.reserve(n - 1u);
        for (std::size_t j = 0; j < n; ++j) {
            if (i == j) {
                continue;
            }
            distances.emplace_back(
                distance_euclidienne_carree(features[i], features[j]),
                j);
        }
        std::partial_sort(
            distances.begin(),
            distances.begin() + static_cast<std::ptrdiff_t>(k_eff),
            distances.end());
        if (classification) {
            std::vector<double> votes(nb_sorties, 0.0);
            for (std::size_t v = 0; v < k_eff; ++v) {
                const std::size_t ind = distances[v].second;
                if (nb_sorties <= 1u) {
                    const double label = cibles[ind][0] >= 0.0 ? 1.0 : 0.0;
                    votes[0] += label;
                } else {
                    const std::size_t classe = classe_depuis_one_hot(cibles[ind]);
                    if (classe < votes.size()) {
                        votes[classe] += 1.0;
                    }
                }
            }
            const std::size_t attendue = nb_sorties <= 1u
                ? (cibles[i][0] >= 0.0 ? 0u : 1u)
                : classe_depuis_one_hot(cibles[i]);
            const std::size_t predite = classe_predite(votes, nb_sorties);
            if (attendue == predite) {
                somme += 1.0;
            }
        } else {
            double moyenne = 0.0;
            for (std::size_t v = 0; v < k_eff; ++v) {
                moyenne += cibles[distances[v].second][0];
            }
            moyenne /= static_cast<double>(k_eff);
            const double ecart = moyenne - cibles[i][0];
            somme += ecart * ecart;
        }
    }
    if (classification) {
        return 1.0 - somme / static_cast<double>(n);
    }
    return somme / static_cast<double>(n);
}

void ecrire_modele_knn_csv(
    const std::filesystem::path& chemin,
    const ModeleKnn& modele)
{
    std::ofstream sortie(chemin);
    if (!sortie) {
        throw std::runtime_error(
            "ecrire_modele_knn_csv : impossible d'écrire " + chemin.string());
    }
    sortie << "cle,valeur\n";
    sortie << "type,knn\n";
    sortie << "k," << modele.k << '\n';
    sortie << "nb_features," << modele.nb_features << '\n';
    sortie << "nb_sorties," << modele.nb_sorties << '\n';
    sortie << "classification," << (modele.classification ? 1 : 0) << '\n';
    sortie << "normalisation_l2,"
           << (utiliser_normalisation_l2(modele.nb_features) ? 1 : 0) << '\n';
    for (std::size_t i = 0; i < modele.features.size(); ++i) {
        sortie << "point," << i;
        for (double v : modele.features[i]) {
            sortie << ',' << v;
        }
        for (double v : modele.cibles[i]) {
            sortie << ',' << v;
        }
        sortie << '\n';
    }
}

} // namespace

double distance_euclidienne_carree(
    const std::vector<double>& a,
    const std::vector<double>& b)
{
    if (a.size() != b.size()) {
        throw std::invalid_argument("distance_euclidienne_carree : tailles incohérentes");
    }
    double s = 0.0;
    for (std::size_t j = 0; j < a.size(); ++j) {
        const double d = a[j] - b[j];
        s += d * d;
    }
    return s;
}

std::vector<std::size_t> indices_k_plus_proches(
    const std::vector<double>& x,
    const std::vector<std::vector<double>>& banque,
    std::size_t k)
{
    std::vector<std::pair<double, std::size_t>> distances;
    distances.reserve(banque.size());
    for (std::size_t i = 0; i < banque.size(); ++i) {
        distances.emplace_back(distance_euclidienne_carree(x, banque[i]), i);
    }
    const std::size_t k_eff = std::min(k, distances.size());
    std::partial_sort(
        distances.begin(),
        distances.begin() + static_cast<std::ptrdiff_t>(k_eff),
        distances.end());
    std::vector<std::size_t> indices;
    indices.reserve(k_eff);
    for (std::size_t i = 0; i < k_eff; ++i) {
        indices.push_back(distances[i].second);
    }
    return indices;
}

std::vector<double> predire_knn(
    const std::vector<double>& x,
    const ModeleKnn& modele)
{
    const auto voisins = indices_k_plus_proches(x, modele.features, modele.k);
    if (voisins.empty()) {
        return std::vector<double>(modele.nb_sorties, 0.0);
    }
    if (modele.classification) {
        if (modele.nb_sorties <= 1u) {
            double votes_pos = 0.0;
            for (std::size_t ind : voisins) {
                if (modele.cibles[ind][0] >= 0.0) {
                    votes_pos += 1.0;
                }
            }
            const double ratio = votes_pos / static_cast<double>(voisins.size());
            return {ratio >= 0.5 ? 1.0 : -1.0};
        }
        std::vector<double> votes(modele.nb_sorties, 0.0);
        for (std::size_t ind : voisins) {
            const std::size_t classe = classe_depuis_one_hot(modele.cibles[ind]);
            if (classe < votes.size()) {
                votes[classe] += 1.0;
            }
        }
        const std::size_t gagnante = classe_depuis_one_hot(votes);
        std::vector<double> one_hot(modele.nb_sorties, -1.0);
        if (gagnante < one_hot.size()) {
            one_hot[gagnante] = 1.0;
        }
        return one_hot;
    }
    double moyenne = 0.0;
    for (std::size_t ind : voisins) {
        moyenne += modele.cibles[ind][0];
    }
    moyenne /= static_cast<double>(voisins.size());
    return {moyenne};
}

double evaluer_precision_knn(const ModeleKnn& modele)
{
    std::size_t correct = 0;
    for (std::size_t i = 0; i < modele.features.size(); ++i) {
        const std::size_t attendue = modele.nb_sorties <= 1u
            ? (modele.cibles[i][0] >= 0.0 ? 0u : 1u)
            : classe_depuis_one_hot(modele.cibles[i]);
        const auto pred = predire_knn(modele.features[i], modele);
        if (attendue == classe_predite(pred, modele.nb_sorties)) {
            ++correct;
        }
    }
    return static_cast<double>(correct)
        / static_cast<double>(std::max<std::size_t>(1u, modele.features.size()));
}

double evaluer_mse_knn(const ModeleKnn& modele)
{
    double mse = 0.0;
    for (std::size_t i = 0; i < modele.features.size(); ++i) {
        const auto pred = predire_knn(modele.features[i], modele);
        const double ecart = pred.empty() ? 0.0 : (pred[0] - modele.cibles[i][0]);
        mse += ecart * ecart;
    }
    return mse / static_cast<double>(std::max<std::size_t>(1u, modele.features.size()));
}

std::size_t choisir_k_optimal(
    const std::vector<std::vector<double>>& features,
    const std::vector<std::vector<double>>& cibles,
    bool classification,
    std::size_t nb_sorties,
    std::vector<std::size_t>& k_testes,
    std::vector<double>& erreurs_loo)
{
    k_testes.clear();
    erreurs_loo.clear();
    const std::size_t n = features.size();
    if (n <= 1u) {
        k_testes.push_back(1u);
        erreurs_loo.push_back(0.0);
        return 1u;
    }
    const std::size_t k_max = std::min<std::size_t>(9u, n - 1u);
    for (std::size_t k = 1u; k <= k_max; k += 2u) {
        k_testes.push_back(k);
        erreurs_loo.push_back(
            score_loo(features, cibles, classification, nb_sorties, k));
    }
    std::size_t meilleur_k = k_testes.front();
    double meilleur_score = erreurs_loo.front();
    for (std::size_t i = 1; i < k_testes.size(); ++i) {
        const bool meilleur = classification
            ? (erreurs_loo[i] < meilleur_score)
            : (erreurs_loo[i] < meilleur_score);
        if (meilleur) {
            meilleur_score = erreurs_loo[i];
            meilleur_k = k_testes[i];
        }
    }
    return meilleur_k;
}

int demo_algorithme_personnalise(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv)
{
    try {
        const std::vector<std::vector<double>> mat = lire_matrice_csv(chemin_csv);
        const bool regression = est_jeu_regression(mat);
        const std::size_t nb_sorties = regression
            ? 1u
            : deviner_nb_sorties(mat, true);
        JeuCsv jeu = separer_features_cibles(mat, nb_sorties, !regression);
        normaliser_features_jeu(jeu);
        const std::size_t nb_ex = jeu.features.size();

        std::vector<std::size_t> k_testes;
        std::vector<double> erreurs_loo;
        const GameplayCycleTuning tuning = tuning_gameplay_cycle();
        std::size_t k_opt;
        if (tuning.k_knn_force > 0) {
            k_opt = static_cast<std::size_t>(tuning.k_knn_force);
            k_testes.push_back(k_opt);
            erreurs_loo.push_back(
                score_loo(
                    jeu.features,
                    jeu.cibles,
                    !regression,
                    jeu.nb_sorties,
                    k_opt));
        } else {
            k_opt = choisir_k_optimal(
                jeu.features,
                jeu.cibles,
                !regression,
                jeu.nb_sorties,
                k_testes,
                erreurs_loo);
        }

        ModeleKnn modele = construire_modele(jeu, k_opt);

        std::vector<std::size_t> etapes;
        std::vector<double> pertes;
        std::vector<double> deplacements;
        for (std::size_t i = 0; i < k_testes.size(); ++i) {
            etapes.push_back(k_testes[i]);
            pertes.push_back(erreurs_loo[i]);
            deplacements.push_back(0.0);
        }

        if (regression) {
            std::vector<double> y_pred;
            y_pred.reserve(nb_ex);
            for (std::size_t i = 0; i < nb_ex; ++i) {
                const auto pred = predire_knn(jeu.features[i], modele);
                y_pred.push_back(pred.empty() ? 0.0 : pred[0]);
            }
            const double mse = evaluer_mse_knn(modele);
            ecrire_modele_knn_csv(
                repertoire_resultats / "algorithme_personnalise_modele.csv",
                modele);
            ecrire_points_regression_csv(
                repertoire_resultats / "algorithme_personnalise_points.csv",
                jeu.features,
                y_pred);
            ecrire_courbe_csv(
                repertoire_resultats / "algorithme_personnalise_courbe.csv",
                etapes,
                pertes,
                deplacements);
            ecrire_metrics_csv(
                repertoire_resultats / "algorithme_personnalise_metrics.csv",
                {
                    {"mse", mse},
                    {"k", static_cast<double>(k_opt)},
                    {"nb_exemples", static_cast<double>(nb_ex)},
                });
        } else {
            std::size_t correct = 0;
            std::vector<std::size_t> classes_attendues;
            std::vector<std::size_t> classes_predites;
            for (std::size_t i = 0; i < nb_ex; ++i) {
                const std::size_t attendue = jeu.nb_sorties <= 1u
                    ? (jeu.cibles[i][0] >= 0.0 ? 0u : 1u)
                    : classe_depuis_one_hot(jeu.cibles[i]);
                const auto pred = predire_knn(jeu.features[i], modele);
                const std::size_t predite = classe_predite(pred, jeu.nb_sorties);
                classes_attendues.push_back(attendue);
                classes_predites.push_back(predite);
                if (attendue == predite) {
                    ++correct;
                }
            }
            const double precision = static_cast<double>(correct)
                / static_cast<double>(nb_ex);

            ecrire_modele_knn_csv(
                repertoire_resultats / "algorithme_personnalise_modele.csv",
                modele);
            if (jeu.nb_sorties <= 1u && jeu.nb_features <= 2u) {
                std::vector<double> y_pred;
                for (std::size_t i = 0; i < nb_ex; ++i) {
                    const auto pred = predire_knn(jeu.features[i], modele);
                    y_pred.push_back(pred.empty() ? 0.0 : pred[0]);
                }
                ecrire_points_regression_csv(
                    repertoire_resultats / "algorithme_personnalise_points.csv",
                    jeu.features,
                    y_pred);
            } else {
                ecrire_points_pmc_csv(
                    repertoire_resultats / "algorithme_personnalise_points.csv",
                    jeu.features,
                    classes_attendues,
                    classes_predites);
            }
            ecrire_courbe_csv(
                repertoire_resultats / "algorithme_personnalise_courbe.csv",
                etapes,
                pertes,
                deplacements);
            ecrire_metrics_csv(
                repertoire_resultats / "algorithme_personnalise_metrics.csv",
                {
                    {"precision", precision},
                    {"k", static_cast<double>(k_opt)},
                    {"nb_exemples", static_cast<double>(nb_ex)},
                });
        }

        ecrire_parametres_csv(
            repertoire_resultats / "algorithme_personnalise_parametres.csv",
            {
                {"k", static_cast<double>(k_opt)},
                {"nb_voisins_testes", static_cast<double>(k_testes.size())},
                {"nb_exemples", static_cast<double>(nb_ex)},
                {"normalisation_l2",
                    utiliser_normalisation_l2(jeu.nb_features) ? 1.0 : 0.0},
            });
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "demo_algorithme_personnalise : " << ex.what() << '\n';
        return 1;
    }
}
