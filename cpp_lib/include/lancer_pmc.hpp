#pragma once

#include <filesystem>
#include <string>

int demo_pmc_tanh(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv,
    const std::string& prefixe);

int demo_pmc_relu(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv,
    const std::string& prefixe);

int demo_pmc_sigm(
    const std::filesystem::path& repertoire_resultats,
    const std::filesystem::path& chemin_csv,
    const std::string& prefixe);
