#include <lancer_taches.hpp>
#include <outil_main.hpp>

int main(int argc, char** argv)
{
    if (const int err = code_depuis_args(argc, argv)) {
        return err;
    }
    return executer_toutes_les_taches(dossier_jeu_depuis_args(argc, argv));
}
