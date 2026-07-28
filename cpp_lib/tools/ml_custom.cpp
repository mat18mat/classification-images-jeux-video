#include <algorithme_personnalise.hpp>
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
        "algorithme_personnalise");
    return demo_algorithme_personnalise(repertoire_resultats(), csv);
}
