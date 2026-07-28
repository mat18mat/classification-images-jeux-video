"""Orchestration des 12 cas de tests C++."""

from __future__ import annotations

import importlib.util
import json
from dataclasses import dataclass
from pathlib import Path

from api.config import racine_projet
from api.donnees.chemins_jeux import lire_chemins_jeux

DOSSIER_CAS_TESTS = racine_projet() / "datasets" / "cas de tests"


@dataclass(frozen=True)
class CasActif:
    numero: int
    identifiant: str
    csv: str


def _charger_module_lancer():
    import sys

    chemin = racine_projet() / "cpp-python" / "outils" / "lancer_cas_de_tests.py"
    nom_module = "cpp_python.outils.lancer_cas_de_tests"
    spec = importlib.util.spec_from_file_location(nom_module, chemin)
    if spec is None or spec.loader is None:
        raise ImportError(f"Module introuvable : {chemin}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom_module] = module
    spec.loader.exec_module(module)
    return module


def dossier_est_cas_de_tests(dossier: Path) -> bool:
    if not dossier.is_dir():
        return False
    if dossier.resolve() == DOSSIER_CAS_TESTS.resolve():
        return True
    if (dossier / "index_cas_de_tests.json").is_file():
        return True
    return bool(list(dossier.glob("*_cpp.csv")))


def cas_actif_depuis_dossier(dossier: Path) -> CasActif | None:
    module = _charger_module_lancer()
    mapping = lire_chemins_jeux(dossier)
    if not mapping:
        return None
    csv_classif = mapping.get("classification_binaire", "")
    for cas in module.CAS_DE_TESTS:
        if cas.csv == csv_classif:
            return CasActif(numero=cas.numero, identifiant=cas.identifiant, csv=cas.csv)
    if module.CAS_DE_TESTS:
        premier = module.CAS_DE_TESTS[0]
        return CasActif(numero=premier.numero, identifiant=premier.identifiant, csv=premier.csv)
    return None


def executer_tous_cas_de_tests() -> dict:
    module = _charger_module_lancer()
    from api.cpp.lanceur_binaires import executer_binaire

    erreurs: list[str] = []
    cas_liste: list[dict] = []

    for cas in module.CAS_DE_TESTS:
        csv = DOSSIER_CAS_TESTS / cas.csv
        if not csv.is_file():
            erreurs.append(f"CSV absent : {cas.csv}")
            continue
        module.ecrire_chemins_jeux(DOSSIER_CAS_TESTS, module.chemins_pour_cas(cas))
        from api.cpp.resultats import vider_dossier_resultats

        vider_dossier_resultats()
        execution = executer_binaire("ml_runner", DOSSIER_CAS_TESTS)
        metriques: dict[str, float] = {}
        from api.config import DOSSIER_RESULTATS
        from api.cpp.resultats import lire_metrics_csv

        for prefixe in module.ALGOS_PAR_NUMERO.get(cas.numero, module.TOUS_LES_ALGOS):
            fichier = DOSSIER_RESULTATS / f"{prefixe}_metrics.csv"
            for cle, valeur in lire_metrics_csv(fichier).items():
                metriques[f"{prefixe}.{cle}"] = valeur

        dossier_sortie = DOSSIER_CAS_TESTS / str(cas.numero)
        if execution.code_retour == 0:
            from api.donnees.cas_tests_reference import TOUS_LES_CAS
            from api.services.graphiques_cas_de_tests import generer_graphiques_cas

            jeu = next(j for j in TOUS_LES_CAS if j.numero == cas.numero)
            generer_graphiques_cas(jeu)
        graphique = dossier_sortie / "graphiques" / f"cas_{cas.numero}_msv.png"
        cas_liste.append(
            {
                "numero": cas.numero,
                "identifiant": cas.identifiant,
                "metriques": metriques,
                "graphique_principal": str(graphique) if graphique.is_file() else None,
                "graphiques": str(dossier_sortie / "graphiques"),
                "dossier_sortie": str(dossier_sortie),
                "code_retour": execution.code_retour,
            }
        )
        if execution.code_retour != 0:
            erreurs.append(f"Cas {cas.numero} ({cas.identifiant}) : code {execution.code_retour}")

    index = DOSSIER_CAS_TESTS / "index_cas_de_tests.json"
    synthese = {
        "nb_cas": len(cas_liste),
        "erreurs": erreurs,
        "cas": cas_liste,
        "index": str(index),
        "message": "Cas de tests terminés." if not erreurs else "Cas de tests terminés avec erreurs.",
    }
    index.write_text(json.dumps(synthese, indent=2, ensure_ascii=False), encoding="utf-8")
    return synthese
