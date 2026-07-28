#pragma once

#include <filesystem>
#include <iostream>
#include <string>

inline int code_depuis_args(int argc, char** argv)
{
    if (argc < 2) {
        std::cerr << "Usage : " << (argc > 0 ? argv[0] : "ml_*")
                  << " <dossier_jeu>\n";
        return 1;
    }
    return 0;
}

inline std::filesystem::path dossier_jeu_depuis_args(int argc, char** argv)
{
    return std::filesystem::path(argv[1]);
}
