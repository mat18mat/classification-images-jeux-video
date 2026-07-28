#include <lancer_taches.hpp>

#include <classification_lineaire.hpp>
#include <gameplay_cycle_tuning.hpp>
#include <msv.hpp>
#include <regression_lineaire.hpp>
#include <rbf.hpp>
#include <algorithme_personnalise.hpp>
#include <utilitaires_csv.hpp>

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

namespace {

constexpr std::size_t kMaxPas = 8000u;
constexpr std::size_t kPatience = 80u;

/// Limite le nombre d'epochs sur les gros jeux (ex. 899 ex.) pour rester raisonnable en CPU.
std::size_t max_pas_adaptatif(std::size_t nb_ex)
{
    if (nb_ex > 800u) {
        return 300u;
    }
    if (nb_ex > 200u) {
        return 1200u;
    }
    return kMaxPas;
}
constexpr double kEpsPerte = 1e-6;
constexpr double kEpsPoids = 1e-7;

double norme_deplacement(
    const std::vector<double>& avant,
    const std::vector<double>& apres)
{
    if (avant.size() != apres.size()) {
        return std::numeric_limits<double>::infinity();
    }
    double s = 0.0;
    for (std::size_t i = 0; i < avant.size(); ++i) {
        const double d = apres[i] - avant[i];
        s += d * d;
    }
    return std::sqrt(s);
}

std::vector<double> colonne_unique(const JeuCsv& jeu)
{
    std::vector<double> y;
    y.reserve(jeu.cibles.size());
    for (const std::vector<double>& ligne : jeu.cibles) {
        y.push_back(ligne[0]);
    }
    return y;
}

double mediane(std::vector<double> valeurs)
{
    if (valeurs.empty()) {
        return 0.0;
    }
    std::sort(valeurs.begin(), valeurs.end());
    const std::size_t milieu = valeurs.size() / 2u;
    if (valeurs.size() % 2u == 0u) {
        return 0.5 * (valeurs[milieu - 1u] + valeurs[milieu]);
    }
    return valeurs[milieu];
}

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

std::size_t classe_predite_rbf(
    const std::vector<double>& sortie,
    std::size_t nb_sorties)
{
    if (nb_sorties <= 1u) {
        return sortie.empty() ? 0u : (sortie[0] >= 0.0 ? 0u : 1u);
    }
    return classe_depuis_one_hot(sortie);
}

std::vector<double> labels_pour_classif(
    const std::vector<std::vector<double>>& mat,
    const JeuCsv& jeu)
{
    std::vector<double> labels;
    labels.reserve(jeu.cibles.size());
    if (est_jeu_regression(mat)) {
        const std::vector<double> y = colonne_unique(jeu);
        const double med = mediane(y);
        for (double valeur : y) {
            labels.push_back(valeur >= med ? 1.0 : -1.0);
        }
        return labels;
    }
    for (const std::vector<double>& cible : jeu.cibles) {
        if (jeu.nb_sorties <= 1u) {
            labels.push_back(cible[0]);
        } else {
            const std::size_t indice = classe_depuis_one_hot(cible);
            labels.push_back(indice == 0u ? 1.0 : -1.0);
        }
    }
    return labels;
}

std::vector<double> cibles_regression(
    const std::vector<std::vector<double>>& mat,
    const JeuCsv& jeu)
{
    std::vector<double> y;
    y.reserve(jeu.cibles.size());
    if (est_jeu_regression(mat)) {
        return colonne_unique(jeu);
    }
    for (const std::vector<double>& cible : jeu.cibles) {
        if (jeu.nb_sorties <= 1u) {
            y.push_back(cible[0]);
        } else {
            y.push_back(static_cast<double>(classe_depuis_one_hot(cible)));
        }
    }
    return y;
}

std::vector<std::vector<double>> cibles_comme_matrice(const JeuCsv& jeu)
{
    return jeu.cibles;
}

double apprentissage_adaptatif(std::size_t dim)
{
    return 0.1 / std::max(1.0, std::sqrt(static_cast<double>(dim)));
}

/// Jeu gameplay vectorisé petit (ex. 32×32 → 3072 features, ~40 ex.) — opt_001–021.
bool est_gameplay_hd_petit(std::size_t nb_features, std::size_t nb_ex)
{
    return nb_features >= 512u && nb_ex <= 200u;
}

/// Partition 80 % (~719 ex.) ou pilote : les facteurs tuning doivent s'appliquer.
bool est_gameplay_hd_tuning(std::size_t nb_features, std::size_t nb_ex)
{
    return nb_features >= 512u && (nb_ex <= 200u || nb_ex >= 400u);
}

std::vector<double> normaliser_l2_features(std::vector<double> v)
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

void normaliser_jeu_si_requis(JeuCsv& jeu)
{
    const GameplayCycleTuning tuning = tuning_gameplay_cycle();
    if (!tuning.linear_normalisation_l2
        || !est_gameplay_hd_tuning(jeu.nb_features, jeu.features.size())) {
        return;
    }
    for (std::vector<double>& f : jeu.features) {
        f = normaliser_l2_features(std::move(f));
    }
}

void normaliser_features_rbf_si_requis(std::vector<std::vector<double>>& features)
{
    const GameplayCycleTuning tuning = tuning_gameplay_cycle();
    if (features.empty()) {
        return;
    }
    if (!tuning.rbf_normalisation_l2
        || !est_gameplay_hd_tuning(features[0].size(), features.size())) {
        return;
    }
    for (std::vector<double>& f : features) {
        f = normaliser_l2_features(std::move(f));
    }
}

/// Régularisation L2 pour limiter le sur-apprentissage linéaire (opt_015–016 : train 100 %, test 25 %).
double lambda_l2_adaptatif(std::size_t dim, std::size_t nb_ex)
{
    const GameplayCycleTuning tuning = tuning_gameplay_cycle();
    if (est_gameplay_hd_tuning(dim, nb_ex)) {
        return tuning.facteur_lambda_l2
            * 0.1 / std::max(1.0, std::sqrt(static_cast<double>(dim)));
    }
    return 0.0;
}

/// σ RBF adapté à la dimension (opt_010–011 : test 0 % avec σ=1 fixe en 3072-D).
double sigma_rbf_adaptatif(std::size_t nb_features, std::size_t nb_ex)
{
    const GameplayCycleTuning tuning = tuning_gameplay_cycle();
    if (est_gameplay_hd_tuning(nb_features, nb_ex)) {
        return tuning.facteur_sigma_rbf
            * std::max(1.0, std::sqrt(static_cast<double>(nb_features)));
    }
    return 1.0;
}

/// λ MSV scalé par √d (sur-apprentissage MSV genre en haute dimension).
double lambda_msv_adaptatif(std::size_t nb_features, std::size_t nb_ex)
{
    const GameplayCycleTuning tuning = tuning_gameplay_cycle();
    const double base = 0.01;
    if (est_gameplay_hd_tuning(nb_features, nb_ex)) {
        return tuning.facteur_lambda_msv
            * base / std::max(1.0, std::sqrt(static_cast<double>(nb_features)));
    }
    return base;
}

constexpr std::size_t kMinPasCourbe = 120u;
constexpr double kSeuilArretStagnation = 0.08;

std::size_t iterations_internes_classif(std::size_t nb_exemples)
{
    if (nb_exemples <= 8u) {
        return std::max<std::size_t>(50u, nb_exemples * 50u);
    }
    if (nb_exemples > 800u) {
        return 15u;
    }
    return std::min<std::size_t>(nb_exemples, 100u);
}

bool peut_arreter_stagnation(
    std::size_t step,
    std::size_t stagnation,
    double meilleure_perte,
    double seuil_perte = kSeuilArretStagnation)
{
    if (step < kMinPasCourbe) {
        return false;
    }
    return stagnation >= kPatience && meilleure_perte <= seuil_perte;
}

std::vector<double> ligne_avec_biais(const std::vector<double>& ligne)
{
    std::vector<double> xk;
    xk.reserve(ligne.size() + 1u);
    xk.push_back(1.0);
    xk.insert(xk.end(), ligne.begin(), ligne.end());
    return xk;
}

double score_lineaire(
    const std::vector<double>& poids,
    const std::vector<double>& x_avec_biais)
{
    double s = 0.0;
    for (std::size_t j = 0; j < poids.size(); ++j) {
        s += poids[j] * x_avec_biais[j];
    }
    return s;
}

double precision_ovr(
    const JeuCsv& jeu,
    const std::vector<std::vector<double>>& poids_ovr)
{
    std::size_t correct = 0;
    for (std::size_t i = 0; i < jeu.features.size(); ++i) {
        const std::vector<double> xb = ligne_avec_biais(jeu.features[i]);
        std::size_t pred = 0;
        double meilleur = -std::numeric_limits<double>::infinity();
        for (std::size_t k = 0; k < poids_ovr.size(); ++k) {
            const double s = score_lineaire(poids_ovr[k], xb);
            if (s > meilleur) {
                meilleur = s;
                pred = k;
            }
        }
        const std::size_t attendue = jeu.nb_sorties <= 1u
            ? (jeu.cibles[i][0] >= 0.0 ? 0u : 1u)
            : classe_depuis_one_hot(jeu.cibles[i]);
        if (pred == attendue) {
            ++correct;
        }
    }
    return static_cast<double>(correct)
        / static_cast<double>(std::max<std::size_t>(1u, jeu.features.size()));
}

void entrainer_classif_ovr(
    const JeuCsv& jeu,
    double lr,
    std::size_t iter_interne,
    std::vector<std::vector<double>>& poids_ovr,
    std::vector<std::size_t>& etapes,
    std::vector<double>& pertes,
    std::vector<double>& deplacements,
    double lambda_l2 = 0.0)
{
    const std::size_t K = poids_ovr.size();
    etapes.clear();
    pertes.clear();
    deplacements.clear();

    std::vector<std::vector<double>> labels_ovr(K);
    for (std::size_t k = 0; k < K; ++k) {
        labels_ovr[k].reserve(jeu.features.size());
        for (const std::vector<double>& cible : jeu.cibles) {
            const std::size_t indice = jeu.nb_sorties <= 1u
                ? (cible[0] >= 0.0 ? 0u : 1u)
                : classe_depuis_one_hot(cible);
            labels_ovr[k].push_back(indice == k ? 1.0 : -1.0);
        }
    }

    std::vector<std::vector<double>> poids_prec(K);
    std::size_t stagnation = 0;
    double meilleure_perte = std::numeric_limits<double>::infinity();

    const std::size_t lim_pas = max_pas_adaptatif(jeu.features.size());
    for (std::size_t step = 1; step <= lim_pas; ++step) {
        poids_prec = poids_ovr;
        for (std::size_t k = 0; k < K; ++k) {
            poids_ovr[k] = entrainer_classification_lineaire(
                jeu.features,
                labels_ovr[k],
                lr,
                iter_interne,
                true,
                poids_ovr[k],
                step * 100u + k,
                lambda_l2);
        }

        const double precision = precision_ovr(jeu, poids_ovr);
        const double erreur = 1.0 - precision;
        meilleure_perte = std::min(meilleure_perte, erreur);

        double deplacement = 0.0;
        for (std::size_t k = 0; k < K; ++k) {
            if (!poids_prec[k].empty()) {
                deplacement = std::max(
                    deplacement,
                    norme_deplacement(poids_prec[k], poids_ovr[k]));
            }
        }

        etapes.push_back(step);
        pertes.push_back(meilleure_perte);
        deplacements.push_back(deplacement);

        if (step > 1u
            && erreur <= kEpsPerte
            && deplacement <= kEpsPoids
            && step >= kMinPasCourbe) {
            break;
        }
        if (step > 1u && deplacement <= kEpsPoids) {
            ++stagnation;
        } else {
            stagnation = 0;
        }
        if (peut_arreter_stagnation(step, stagnation, meilleure_perte)) {
            break;
        }
    }
}

} // namespace

int demo_classification_lineaire(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv)
{
    try {
        const std::vector<std::vector<double>> mat = lire_matrice_csv(chemin_csv);
        const std::size_t nb_sorties = deviner_nb_sorties(mat, true);
        JeuCsv jeu = separer_features_cibles(mat, nb_sorties, true);
        normaliser_jeu_si_requis(jeu);

        const double lr = apprentissage_adaptatif(jeu.nb_features);
        const double lambda_l2 = lambda_l2_adaptatif(jeu.nb_features, jeu.features.size());
        const std::size_t iter_interne = iterations_internes_classif(jeu.features.size());
        std::vector<std::size_t> etapes;
        std::vector<double> pertes;
        std::vector<double> deplacements;
        double precision = 0.0;

        if (jeu.nb_sorties > 2u) {
            std::vector<std::vector<double>> poids_ovr(jeu.nb_sorties);
            entrainer_classif_ovr(
                jeu,
                lr,
                iter_interne,
                poids_ovr,
                etapes,
                pertes,
                deplacements,
                lambda_l2);
            precision = precision_ovr(jeu, poids_ovr);
            ecrire_poids_csv(
                repertoire_resultats / "classification_lineaire_poids.csv",
                poids_ovr[0]);
            ecrire_poids_ovr_csv(
                repertoire_resultats / "classification_lineaire_ovr_poids.csv",
                poids_ovr);
        } else {
            const std::vector<double> labels = labels_pour_classif(mat, jeu);
            std::vector<double> poids;
            std::vector<double> poids_prec;
            std::size_t stagnation = 0;
            double meilleure_perte = std::numeric_limits<double>::infinity();

            const std::size_t lim_pas = max_pas_adaptatif(jeu.features.size());
            for (std::size_t step = 1; step <= lim_pas; ++step) {
                poids_prec = poids;
                poids = entrainer_classification_lineaire(
                    jeu.features,
                    labels,
                    lr,
                    iter_interne,
                    true,
                    poids,
                    step,
                    lambda_l2);
                const double erreur = evaluer_taux_erreur(
                    jeu.features,
                    labels,
                    poids,
                    true);
                meilleure_perte = std::min(meilleure_perte, erreur);
                const double deplacement = poids_prec.empty()
                    ? 0.0
                    : norme_deplacement(poids_prec, poids);

                etapes.push_back(step);
                pertes.push_back(meilleure_perte);
                deplacements.push_back(deplacement);

                if (step > 1u
                    && erreur <= kEpsPerte
                    && deplacement <= kEpsPoids
                    && step >= kMinPasCourbe) {
                    break;
                }
                if (step > 1u && deplacement <= kEpsPoids) {
                    ++stagnation;
                } else {
                    stagnation = 0;
                }
                if (peut_arreter_stagnation(step, stagnation, meilleure_perte)) {
                    break;
                }
            }

            precision = 1.0 - evaluer_taux_erreur(
                jeu.features,
                labels,
                poids,
                true);
            ecrire_poids_csv(
                repertoire_resultats / "classification_lineaire_poids.csv",
                poids);
        }

        const double taux_erreur = 1.0 - precision;
        ecrire_courbe_csv(
            repertoire_resultats / "classification_lineaire_courbe.csv",
            etapes,
            pertes,
            deplacements);
        ecrire_metrics_csv(
            repertoire_resultats / "classification_lineaire_metrics.csv",
            {
                {"taux_erreur", taux_erreur},
                {"precision", precision},
                {"nb_exemples", static_cast<double>(jeu.features.size())},
            });
        ecrire_parametres_csv(
            repertoire_resultats / "classification_lineaire_parametres.csv",
            {
                {"apprentissage", lr},
                {"lambda_l2", lambda_l2},
                {"nb_pas", static_cast<double>(etapes.back())},
                {"normalisation_l2",
                    tuning_gameplay_cycle().linear_normalisation_l2 ? 1.0 : 0.0},
            });
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "demo_classification_lineaire : " << ex.what() << '\n';
        return 1;
    }
}

int demo_msv(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv)
{
    try {
        const std::vector<std::vector<double>> mat = lire_matrice_csv(chemin_csv);
        const std::size_t nb_sorties = deviner_nb_sorties(mat, true);
        JeuCsv jeu = separer_features_cibles(mat, nb_sorties, true);
        normaliser_jeu_si_requis(jeu);
        const std::vector<double> labels = labels_pour_classif(mat, jeu);

        const double taux = 0.01;
        const double C = 1.0;
        const double lambda = lambda_msv_adaptatif(jeu.nb_features, jeu.features.size());
        std::vector<std::size_t> etapes;
        std::vector<double> pertes;
        std::vector<double> deplacements;

        std::vector<double> poids;
        std::vector<double> poids_prec;
        std::size_t stagnation = 0;
        double meilleure_perte = std::numeric_limits<double>::infinity();

        const std::size_t lim_pas = max_pas_adaptatif(jeu.features.size());
        for (std::size_t epoch = 1; epoch <= lim_pas; ++epoch) {
            poids_prec = poids;
            poids = entrainer_msv_sgd(
                jeu.features,
                labels,
                taux,
                1u,
                C,
                lambda,
                true,
                poids);
            const double precision = evaluer_precision_msv(
                jeu.features,
                labels,
                poids,
                true);
            const double erreur = 1.0 - precision;
            meilleure_perte = std::min(meilleure_perte, erreur);
            const double deplacement = poids_prec.empty()
                ? 0.0
                : norme_deplacement(poids_prec, poids);

            etapes.push_back(epoch);
            pertes.push_back(meilleure_perte);
            deplacements.push_back(deplacement);

            if (erreur <= kEpsPerte && deplacement <= kEpsPoids) {
                break;
            }
            if (epoch > 1u && deplacement <= kEpsPoids) {
                ++stagnation;
            } else {
                stagnation = 0;
            }
            if (peut_arreter_stagnation(epoch, stagnation, meilleure_perte)) {
                break;
            }
        }

        const double precision = evaluer_precision_msv(
            jeu.features,
            labels,
            poids,
            true);
        const double taux_erreur = 1.0 - precision;

        ecrire_poids_csv(repertoire_resultats / "msv_poids.csv", poids);
        ecrire_courbe_csv(
            repertoire_resultats / "msv_courbe.csv",
            etapes,
            pertes,
            deplacements);
        ecrire_metrics_csv(
            repertoire_resultats / "msv_metrics.csv",
            {
                {"precision", precision},
                {"taux_erreur", taux_erreur},
                {"nb_exemples", static_cast<double>(jeu.features.size())},
            });
        ecrire_parametres_csv(
            repertoire_resultats / "msv_parametres.csv",
            {
                {"taux", taux},
                {"C", C},
                {"lambda", lambda},
                {"nb_epochs", static_cast<double>(etapes.back())},
                {"normalisation_l2",
                    tuning_gameplay_cycle().linear_normalisation_l2 ? 1.0 : 0.0},
            });
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "demo_msv : " << ex.what() << '\n';
        return 1;
    }
}

int demo_regression_lineaire(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv)
{
    try {
        const std::vector<std::vector<double>> mat = lire_matrice_csv(chemin_csv);
        const bool regression = est_jeu_regression(mat);
        const std::size_t nb_sorties = regression
            ? 1u
            : deviner_nb_sorties(mat, true);
        const JeuCsv jeu = separer_features_cibles(mat, nb_sorties, !regression);
        const std::vector<double> y = cibles_regression(mat, jeu);
        const double lr = apprentissage_adaptatif(jeu.nb_features);

        std::vector<std::size_t> etapes;
        std::vector<double> pertes;
        std::vector<double> deplacements;
        std::vector<double> poids;
        std::vector<double> poids_prec;
        std::size_t stagnation = 0;
        double meilleure_mse = std::numeric_limits<double>::infinity();

        for (std::size_t step = 1; step <= kMaxPas; ++step) {
            poids_prec = poids;
            poids = entrainer_regression_lineaire(
                jeu.features,
                y,
                lr,
                1u,
                true,
                poids);
            const double mse = evaluer_regression_lineaire(
                jeu.features,
                y,
                poids,
                true);
            meilleure_mse = std::min(meilleure_mse, mse);
            const double deplacement = poids_prec.empty()
                ? 0.0
                : norme_deplacement(poids_prec, poids);

            etapes.push_back(step);
            pertes.push_back(meilleure_mse);
            deplacements.push_back(deplacement);

            if (mse <= kEpsPerte && deplacement <= kEpsPoids) {
                break;
            }
            if (step > 1u && deplacement <= kEpsPoids) {
                ++stagnation;
            } else {
                stagnation = 0;
            }
            if (peut_arreter_stagnation(step, stagnation, meilleure_mse, 0.2)) {
                break;
            }
        }

        const double mse = evaluer_regression_lineaire(
            jeu.features,
            y,
            poids,
            true);

        std::vector<double> y_pred;
        y_pred.reserve(jeu.features.size());
        for (const std::vector<double>& ligne : jeu.features) {
            std::vector<double> xb = ligne;
            xb.insert(xb.begin(), 1.0);
            y_pred.push_back(prediction_regression_lineaire(poids, xb));
        }

        ecrire_poids_csv(
            repertoire_resultats / "regression_lineaire_poids.csv",
            poids);
        ecrire_points_regression_csv(
            repertoire_resultats / "regression_lineaire_points.csv",
            jeu.features,
            y_pred);
        ecrire_courbe_csv(
            repertoire_resultats / "regression_lineaire_courbe.csv",
            etapes,
            pertes,
            deplacements);
        ecrire_metrics_csv(
            repertoire_resultats / "regression_lineaire_metrics.csv",
            {
                {"mse", mse},
                {"nb_exemples", static_cast<double>(jeu.features.size())},
            });
        ecrire_parametres_csv(
            repertoire_resultats / "regression_lineaire_parametres.csv",
            {
                {"apprentissage", lr},
                {"nb_pas", static_cast<double>(etapes.back())},
            });
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "demo_regression_lineaire : " << ex.what() << '\n';
        return 1;
    }
}

int demo_rbf(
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
        normaliser_features_rbf_si_requis(jeu.features);
        const std::vector<std::vector<double>> cibles = cibles_comme_matrice(jeu);

        const std::size_t n = jeu.features.size();
        const GameplayCycleTuning tuning = tuning_gameplay_cycle();
        const bool multi_croix_dense =
            !regression && n > 800u && jeu.nb_sorties >= 3u;
        const std::size_t K_base = multi_croix_dense
            ? std::min<std::size_t>(48u, std::max<std::size_t>(24u, n / 20u))
            : std::min<std::size_t>(
                10u,
                std::max<std::size_t>(
                    2u,
                    n <= 8u ? n : std::max<std::size_t>(2u, n / 4u)));
        const std::size_t K = std::min(
            n,
            std::max<std::size_t>(
                2u,
                static_cast<std::size_t>(std::lround(
                    static_cast<double>(K_base) * tuning.facteur_k_rbf))));
        const double sigma = sigma_rbf_adaptatif(jeu.nb_features, n);
        const double lr = est_gameplay_hd_petit(jeu.nb_features, n) ? 0.01 : 0.05;
        const bool biais = true;

        EntrainementRBF modele;
        std::vector<std::size_t> etapes;
        std::vector<double> pertes;
        std::vector<double> deplacements;
        std::vector<std::vector<double>> poids_avant;
        std::size_t stagnation = 0;
        double meilleure_perte = std::numeric_limits<double>::infinity();

        const std::size_t lim_pas = max_pas_adaptatif(n);
        for (std::size_t step = 1; step <= lim_pas; ++step) {
            poids_avant = modele.poids_sortie;
            modele = entrainer_rbf(
                jeu.features,
                cibles,
                K,
                sigma,
                biais,
                lr,
                1u,
                modele.centres.empty() ? nullptr : &modele);

            double perte = 0.0;
            for (std::size_t i = 0; i < n; ++i) {
                const std::vector<double> pred = prediction_rbf(
                    jeu.features[i],
                    modele.centres,
                    modele.poids_sortie,
                    sigma,
                    biais);
                for (std::size_t c = 0; c < pred.size(); ++c) {
                    const double e = pred[c] - cibles[i][c];
                    perte += e * e;
                }
            }
            perte /= static_cast<double>(
                n * std::max<std::size_t>(1u, cibles.empty() ? 1u : cibles[0].size()));

            meilleure_perte = std::min(meilleure_perte, perte);

            double deplacement = 0.0;
            if (!poids_avant.empty()
                && poids_avant.size() == modele.poids_sortie.size()) {
                for (std::size_t c = 0; c < modele.poids_sortie.size(); ++c) {
                    deplacement = std::max(
                        deplacement,
                        norme_deplacement(poids_avant[c], modele.poids_sortie[c]));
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
            if (peut_arreter_stagnation(step, stagnation, meilleure_perte, 0.15)) {
                break;
            }
        }

        ecrire_modele_rbf_csv(
            repertoire_resultats / "rbf_modele.csv",
            sigma,
            biais,
            modele.centres,
            modele.poids_sortie);
        ecrire_courbe_csv(
            repertoire_resultats / "rbf_courbe.csv",
            etapes,
            pertes,
            deplacements);

        if (regression) {
            std::vector<double> y_pred;
            y_pred.reserve(n);
            for (std::size_t i = 0; i < n; ++i) {
                const std::vector<double> pred = prediction_rbf(
                    jeu.features[i],
                    modele.centres,
                    modele.poids_sortie,
                    sigma,
                    biais);
                y_pred.push_back(pred[0]);
            }
            ecrire_points_regression_csv(
                repertoire_resultats / "rbf_points.csv",
                jeu.features,
                y_pred);
            ecrire_metrics_csv(
                repertoire_resultats / "rbf_metrics.csv",
                {
                    {"mse", pertes.back()},
                    {"K", static_cast<double>(K)},
                    {"sigma", sigma},
                    {"nb_exemples", static_cast<double>(n)},
                });
        } else {
            std::size_t correct = 0;
            std::vector<std::size_t> classes_attendues;
            std::vector<std::size_t> classes_predites;
            classes_attendues.reserve(n);
            classes_predites.reserve(n);

            for (std::size_t i = 0; i < n; ++i) {
                const std::size_t attendue = jeu.nb_sorties <= 1u
                    ? (jeu.cibles[i][0] >= 0.0 ? 0u : 1u)
                    : classe_depuis_one_hot(jeu.cibles[i]);
                const std::vector<double> pred = prediction_rbf(
                    jeu.features[i],
                    modele.centres,
                    modele.poids_sortie,
                    sigma,
                    biais);
                const std::size_t predite = classe_predite_rbf(pred, jeu.nb_sorties);
                classes_attendues.push_back(attendue);
                classes_predites.push_back(predite);
                if (attendue == predite) {
                    ++correct;
                }
            }

            const double precision = static_cast<double>(correct)
                / static_cast<double>(n);

            ecrire_points_pmc_csv(
                repertoire_resultats / "rbf_points.csv",
                jeu.features,
                classes_attendues,
                classes_predites);
            ecrire_metrics_csv(
                repertoire_resultats / "rbf_metrics.csv",
                {
                    {"precision", precision},
                    {"K", static_cast<double>(K)},
                    {"sigma", sigma},
                    {"nb_exemples", static_cast<double>(n)},
                });
        }

        ecrire_parametres_csv(
            repertoire_resultats / "rbf_parametres.csv",
            {
                {"apprentissage", lr},
                {"K", static_cast<double>(K)},
                {"sigma", sigma},
                {"nb_pas", static_cast<double>(etapes.back())},
                {"normalisation_l2",
                    tuning_gameplay_cycle().rbf_normalisation_l2 ? 1.0 : 0.0},
            });
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "demo_rbf : " << ex.what() << '\n';
        return 1;
    }
}

int executer_binaire_local(
    const std::string& nom_binaire,
    const std::filesystem::path& dossier_jeu)
{
  #ifdef _WIN32
    const std::string exe = nom_binaire + ".exe";
  #else
    const std::string exe = nom_binaire;
  #endif

    std::filesystem::path chemin_exe = std::filesystem::current_path() / exe;
    if (!std::filesystem::is_regular_file(chemin_exe)) {
        chemin_exe = racine_projet() / "cpp_lib" / "build" / exe;
    }
    if (!std::filesystem::is_regular_file(chemin_exe)) {
        std::cerr << "executer_binaire_local : binaire introuvable : " << exe << '\n';
        return 1;
    }

    std::string commande;
#ifdef _WIN32
    commande = "cmd /C \"\"" + chemin_exe.string() + "\" \"" + dossier_jeu.string() + "\"\"";
#else
    commande = '"' + chemin_exe.string() + "\" \"" + dossier_jeu.string() + '"';
#endif
    const int code = std::system(commande.c_str());
    if (code != 0) {
        std::cerr << "executer_binaire_local : " << nom_binaire
                  << " a retourné " << code << '\n';
    }
    return code;
}

int executer_toutes_les_taches(const std::filesystem::path& dossier_jeu)
{
    const std::filesystem::path rep = repertoire_resultats();
    int code_total = 0;

    auto lancer = [&](const char* cle, auto&& fonction) {
        try {
            const std::filesystem::path csv = resoudre_chemin_csv(dossier_jeu, cle);
            code_total = std::max(code_total, fonction(rep, csv));
        } catch (const std::exception& ex) {
            std::cerr << "executer_toutes_les_taches [" << cle << "] : "
                      << ex.what() << '\n';
            code_total = 1;
        }
    };

    lancer("classification_binaire", demo_classification_lineaire);
    lancer("classification_binaire", demo_msv);
    lancer("regression_diabetes", demo_regression_lineaire);
    lancer("rbf_regression", demo_rbf);
    lancer("algorithme_personnalise", demo_algorithme_personnalise);

    code_total = std::max(code_total, executer_binaire_local("ml_pmc", dossier_jeu));
    code_total = std::max(code_total, executer_binaire_local("ml_pmc_relu", dossier_jeu));
    code_total = std::max(code_total, executer_binaire_local("ml_pmc_sigm", dossier_jeu));

    return code_total;
}
