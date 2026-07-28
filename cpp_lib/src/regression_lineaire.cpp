#include <regression_lineaire.hpp>
#include <stdexcept>

// Régression linéaire par descente de gradient sur l'erreur quadratique moyenne.
// À chaque étape on utilise tout le jeu d'un coup.
// Implémentation calée sur le pseudo-code regression_lineaire.psu.

double prediction_regression_lineaire(
    const std::vector<double>& poids,
    const std::vector<double>& x)
{
    if (poids.size() != x.size()) {
        throw std::invalid_argument(
            "prediction_regression_lineaire : taille poids et x incohérentes");
    }
    // Une ligne de matrice à la fois côté appelant. Score linéaire, produit scalaire poids et x.
    double total = 0.0;
    for (std::size_t j = 0; j < poids.size(); ++j) {
        total += poids[j] * x[j];
    }
    return total;
}

std::vector<std::vector<double>> ajouter_biais(
    const std::vector<std::vector<double>>& mat)
{
    // On ne touche pas à la matrice passée en argument, on renvoie une copie enrichie.
    // Colonne de 1 devant chaque ligne pour que le biais soit juste un poids de plus.
    std::vector<std::vector<double>> mat_avec_biais;
    mat_avec_biais.reserve(mat.size());
    for (const std::vector<double>& ligne : mat) {
        std::vector<double> nouvelle_ligne;
        nouvelle_ligne.reserve(ligne.size() + 1u);
        nouvelle_ligne.push_back(1.0);
        nouvelle_ligne.insert(nouvelle_ligne.end(), ligne.begin(), ligne.end());
        mat_avec_biais.push_back(std::move(nouvelle_ligne));
    }
    return mat_avec_biais;
}

std::vector<double> entrainer_regression_lineaire(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& vecteur_reel,
    double apprentissage,
    std::size_t iterations,
    bool utiliser_biais,
    std::vector<double> etat_initial)
{
    // mat = exemples en lignes, descripteurs en colonnes (image aplatie, capteurs, etc.).
    // vecteur_reel = valeur cible par ligne, même ordre que mat.
    // apprentissage contrôle l'ampleur du correctif ; iterations = nombre de passes complètes sur le jeu.

    const std::size_t nombre_donnees = mat.size();

    if (nombre_donnees == 0) {
        return {};
    }
    if (vecteur_reel.size() != nombre_donnees) {
        throw std::invalid_argument(
            "entrainer_regression_lineaire : mat et vecteur_reel (taille N) incohérents");
    }

    const std::size_t parametres = mat[0].size();
    // Toutes les lignes doivent avoir la même largeur sinon les sommes du gradient n'ont pas de sens.
    for (std::size_t i = 1; i < nombre_donnees; ++i) {
        if (mat[i].size() != parametres) {
            throw std::invalid_argument(
                "entrainer_regression_lineaire : toutes les lignes de mat doivent avoir le même nombre de colonnes");
        }
    }

    std::vector<std::vector<double>> mat_entrainement = mat;
    if (utiliser_biais) {
        mat_entrainement = ajouter_biais(mat_entrainement);
    }

    const std::size_t parametres_effectifs = mat_entrainement[0].size();
    std::vector<double> poids;
    if (etat_initial.size() == parametres_effectifs) {
        poids = std::move(etat_initial);
    } else {
        poids.assign(parametres_effectifs, 0.0);
    }

    // Tampons réutilisés à chaque tour pour éviter de réallouer dans la boucle.
    std::vector<double> vecteur_prediction(nombre_donnees);
    std::vector<double> gradient(parametres_effectifs);

    // Une itération ici, c'est tout le bloc prédire puis gradient puis mise à jour des poids.
    for (std::size_t t = 0; t < iterations; ++t) {
        // Prédictions avec les poids actuels.
        for (std::size_t i = 0; i < nombre_donnees; ++i) {
            vecteur_prediction[i] =
                prediction_regression_lineaire(poids, mat_entrainement[i]);
        }

        // Gradient de la moyenne des carrés. Le facteur 2/N sort de la dérivée de la MSE.
        for (std::size_t j = 0; j < parametres_effectifs; ++j) {
            double somme = 0.0;
            for (std::size_t i = 0; i < nombre_donnees; ++i) {
                // Erreur sur l'exemple i pondérée par la j-ème entrée, puis agrégée sur i.
                somme += (vecteur_prediction[i] - vecteur_reel[i])
                    * mat_entrainement[i][j];
            }
            gradient[j] = (2.0 / static_cast<double>(nombre_donnees)) * somme;
        }

        // Descente d'un pas, taille du pas = apprentissage.
        for (std::size_t j = 0; j < parametres_effectifs; ++j) {
            poids[j] -= apprentissage * gradient[j];
        }
    }

    // Ce vecteur sert ensuite à prédire hors de cette fonction (même forme que les lignes de mat_entrainement).
    return poids;
}

double evaluer_regression_lineaire(
    const std::vector<std::vector<double>>& mat,
    const std::vector<double>& vecteur_reel,
    const std::vector<double>& poids,
    bool utiliser_biais)
{
    // En pratique on réutilise souvent le même format mat ou vecteur_reel qu'à l'entraînement.
    // La valeur retournée est une seule moyenne d'erreurs au carré sur ce jeu (MSE).

    const std::size_t nombre_donnees = mat.size();

    if (nombre_donnees == 0) {
        return 0.0;
    }
    if (vecteur_reel.size() != nombre_donnees) {
        throw std::invalid_argument(
            "evaluer_regression_lineaire : mat et vecteur_reel incohérents");
    }

    // Recopie pour ne pas modifier l'argument ; on applique le biais comme pendant l'entraînement.
    std::vector<std::vector<double>> mat_evaluation = mat;
    if (utiliser_biais) {
        mat_evaluation = ajouter_biais(mat_evaluation);
    }

    const std::size_t parametres_effectifs = mat_evaluation[0].size();
    if (poids.size() != parametres_effectifs) {
        throw std::invalid_argument(
            "evaluer_regression_lineaire : poids et nombre de colonnes (avec biais si besoin) incohérents");
    }

    // Moyenne des carrés d'erreur. Même biais qu'à l'entraînement sinon les poids ne tombent plus sur les bonnes colonnes.
    double somme = 0.0;
    for (std::size_t i = 0; i < nombre_donnees; ++i) {
        const double prediction =
            prediction_regression_lineaire(poids, mat_evaluation[i]);
        const double erreur = prediction - vecteur_reel[i];
        somme += erreur * erreur;
    }
    // Plus c'est bas, plus le modèle colle au jeu évalué (à prendre avec prudence sur des données nouvelles).
    return somme / static_cast<double>(nombre_donnees);
}
