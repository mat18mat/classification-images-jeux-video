"""Lance les 12 cas de tests synthétiques (ml_runner + archivage)."""

from __future__ import annotations

import json
from dataclasses import dataclass

from api.config import racine_projet
from api.donnees.chemins_jeux import ecrire_chemins_jeux

DOSSIER_CAS = racine_projet() / "datasets" / "cas de tests"


@dataclass(frozen=True)
class CasDeTest:
    numero: int
    identifiant: str
    csv: str
    description: str = ""


CAS_DE_TESTS: list[CasDeTest] = [
    CasDeTest(1, "cl_synth_simple", "cl_synth_simple_cpp.csv"),
    CasDeTest(2, "cl_synth_multi", "cl_synth_multi_cpp.csv"),
    CasDeTest(3, "cl_synth_xor_classif", "cl_synth_xor_cpp.csv"),
    CasDeTest(4, "pmc_xor", "pmc_xor_cpp.csv"),
    CasDeTest(5, "cl_synth_cross", "cl_synth_cross_cpp.csv"),
    CasDeTest(6, "mc_lineaire", "mc_lineaire_cpp.csv"),
    CasDeTest(7, "mc_cross", "mc_cross_cpp.csv"),
    CasDeTest(8, "reg_synth_lin1d", "reg_synth_lin1d_cpp.csv"),
    CasDeTest(9, "reg_synth_nonlin2d", "reg_synth_nonlin2d_cpp.csv"),
    CasDeTest(10, "reg_synth_3dlin", "reg_synth_3dlin_cpp.csv"),
    CasDeTest(11, "reg_synth_3dtricky", "reg_synth_3dtricky_cpp.csv"),
    CasDeTest(12, "reg_synth_3dnonlin", "reg_synth_3dnonlin_cpp.csv"),
]

TOUS_LES_ALGOS: tuple[str, ...] = (
    "classification_lineaire",
    "msv",
    "regression_lineaire",
    "pmc_tanh",
    "rbf",
    "algorithme_personnalise",
)

ALGOS_PAR_NUMERO: dict[int, tuple[str, ...]] = {
    n: TOUS_LES_ALGOS for n in range(1, 13)
}


def chemins_pour_cas(cas: CasDeTest) -> dict[str, str]:
    """Tous les algorithmes pointent vers le CSV du cas courant."""
    csv = cas.csv
    return {
        "classification_binaire": csv,
        "regression_diabetes": csv,
        "rbf_regression": csv,
        "pmc_tanh_iris_2d": csv,
        "algorithme_personnalise": csv,
    }


def main() -> int:
    erreurs: list[str] = []
    resultats: list[dict] = []

    for cas in CAS_DE_TESTS:
        csv = DOSSIER_CAS / cas.csv
        if not csv.is_file():
            erreurs.append(f"CSV absent : {cas.csv}")
            continue
        ecrire_chemins_jeux(DOSSIER_CAS, chemins_pour_cas(cas))
        from api.cpp.lanceur_binaires import executer_binaire

        execution = executer_binaire("ml_runner", DOSSIER_CAS)
        entree = {
            "numero": cas.numero,
            "identifiant": cas.identifiant,
            "csv": cas.csv,
            "code_retour": execution.code_retour,
        }
        if execution.code_retour != 0:
            erreurs.append(f"Cas {cas.numero} : code {execution.code_retour}")
        resultats.append(entree)

    index = DOSSIER_CAS / "index_cas_de_tests.json"
    index.write_text(json.dumps({"cas": resultats, "erreurs": erreurs}, indent=2), encoding="utf-8")
    print(f"Synthèse : {index} ({len(resultats)} cas)")
    return 0 if not erreurs else 1


if __name__ == "__main__":
    raise SystemExit(main())
