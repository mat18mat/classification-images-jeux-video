#include <lancer_pmc_commun.hpp>
#include <outil_main.hpp>
#include <utilitaires_csv.hpp>

int main(int argc, char** argv)
{
    if (const int err = code_depuis_args(argc, argv)) {
        return err;
    }
    const std::filesystem::path dossier = dossier_jeu_depuis_args(argc, argv);
    const std::filesystem::path csv = resoudre_chemin_csv(
        dossier,
        "pmc_tanh_iris_2d");
    return demo_pmc_sigm(repertoire_resultats(), csv, "pmc_sigm");
}
