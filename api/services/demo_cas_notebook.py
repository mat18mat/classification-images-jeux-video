"""Visualisation des 12 cas de tests pour le notebook Démonstration."""

from __future__ import annotations

import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from api.config import DOSSIER_GRAPHIQUES, DOSSIER_RESULTATS, racine_projet
from api.cpp.lanceur_binaires import executer_binaire
from api.donnees.chemins_jeux import ecrire_chemins_jeux
from api.donnees.cas_tests_reference import tableau_csv
from api.services.graphiques_cas_de_tests import (
    GRAPHIQUES_PAR_CAS,
    LIBELLES,
    afficher_graphiques_cas,
    dossier_graphiques_cas,
)
from api.services.rapport_entrainement import generer_graphiques

DOSSIER_CAS = racine_projet() / "datasets" / "cas de tests"


def _chemins_pour_cas(numero: int, nom_csv: str) -> dict[str, str]:
    """Tous les algorithmes pointent vers le CSV du cas courant."""
    return {
        "classification_binaire": nom_csv,
        "regression_diabetes": nom_csv,
        "rbf_regression": nom_csv,
        "pmc_tanh_iris_2d": nom_csv,
        "algorithme_personnalise": nom_csv,
    }


def _charger_module_cas():
    from api.services.cas_de_tests import _charger_module_lancer

    return _charger_module_lancer()


def dossier_resultats_archives(numero: int) -> Path:
    return DOSSIER_CAS / str(numero) / "resultats_cpp"


def _archiver_resultats_cas(numero: int) -> None:
    """Copie les CSV C++ globaux vers le dossier du cas (réutilisable sans relancer)."""
    dest = dossier_resultats_archives(numero)
    dest.mkdir(parents=True, exist_ok=True)
    for fichier in DOSSIER_RESULTATS.iterdir():
        if fichier.is_file():
            shutil.copy2(fichier, dest / fichier.name)


def resultats_archives_disponibles(numero: int) -> bool:
    dossier = dossier_resultats_archives(numero)
    return any(dossier.glob("*_metrics.csv"))


def archiver_courbes_reference_cas2() -> list[Path]:
    """Archive les CSV du cas 2 pour régénérer les courbes de convergence de référence."""
    from api.donnees.cas_tests_reference import cas_02_cl_synth_multi, tableau_csv

    jeu = cas_02_cl_synth_multi()
    np.savetxt(DOSSIER_CAS / jeu.fichier_csv, tableau_csv(jeu), delimiter=",", fmt="%g")
    ecrire_chemins_jeux(
        DOSSIER_CAS,
        {k: jeu.fichier_csv for k in _chemins_pour_cas(2, jeu.fichier_csv)},
    )
    lancer_ml_runner(timeout=600, regenerer_png=True)
    _archiver_resultats_cas(2)
    return generer_graphiques()


def restaurer_courbes_convergence_reference() -> list[Path]:
    """Restaure les courbes du cas 2 (jeu linéaire) dans les PNG globaux."""
    archive = dossier_resultats_archives(2)
    if not resultats_archives_disponibles(2):
        archiver_courbes_reference_cas2()
        return generer_graphiques()
    DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)
    for fichier in archive.iterdir():
        if fichier.is_file() and fichier.name.endswith("_courbe.csv"):
            shutil.copy2(fichier, DOSSIER_RESULTATS / fichier.name)
    for prefixe in (
        "classification_lineaire",
        "msv",
        "regression_lineaire",
        "pmc_tanh",
        "pmc_relu",
        "pmc_sigm",
        "rbf",
        "algorithme_personnalise",
    ):
        for suffixe in ("_courbe.csv", "_metrics.csv", "_parametres.csv"):
            source = archive / f"{prefixe}{suffixe}"
            if source.is_file():
                shutil.copy2(source, DOSSIER_RESULTATS / source.name)
    return generer_graphiques()


def lancer_ml_runner(*, timeout: float = 900, regenerer_png: bool = True) -> Path:
    """Lance ml_runner puis régénère les PNG de convergence."""
    from api.cpp.resultats import vider_dossier_resultats

    vider_dossier_resultats()
    resultat = executer_binaire("ml_runner", DOSSIER_CAS, timeout=timeout)
    if resultat.code_retour != 0:
        raise RuntimeError(
            f"Échec ml_runner (code {resultat.code_retour}). "
            f"stderr : {(resultat.stderr or '')[:400]}"
        )
    if regenerer_png:
        generer_graphiques()
    return racine_projet()


def _preparer_cas(
    jeu,
    *,
    regenerer_png: bool,
    relancer_cpp: bool,
    timeout: float,
) -> Path:
    """Prépare le CSV du cas, lance ml_runner si demandé, retourne le dossier de résultats."""
    np.savetxt(DOSSIER_CAS / jeu.fichier_csv, tableau_csv(jeu), delimiter=",", fmt="%g")
    ecrire_chemins_jeux(DOSSIER_CAS, _chemins_pour_cas(jeu.numero, jeu.fichier_csv))
    if relancer_cpp:
        lancer_ml_runner(timeout=timeout, regenerer_png=regenerer_png)
        _archiver_resultats_cas(jeu.numero)
        return DOSSIER_RESULTATS
    archive = dossier_resultats_archives(jeu.numero)
    if resultats_archives_disponibles(jeu.numero):
        return archive
    lancer_ml_runner(timeout=timeout, regenerer_png=regenerer_png)
    _archiver_resultats_cas(jeu.numero)
    return DOSSIER_RESULTATS


def afficher_graphiques_convergence() -> list[Path]:
    """Affiche les courbes de convergence (7 modèles intégrés)."""
    try:
        from IPython import get_ipython

        ip = get_ipython()
        if ip is not None:
            ip.run_line_magic("matplotlib", "inline")
    except Exception:
        pass

    chemins = sorted(DOSSIER_GRAPHIQUES.glob("*.png"))
    if not chemins:
        generer_graphiques()
        chemins = sorted(DOSSIER_GRAPHIQUES.glob("*.png"))
    if not chemins:
        print("Aucun graphique dans", DOSSIER_GRAPHIQUES)
        return []

    cols = 4
    lignes = int(np.ceil(len(chemins) / cols))
    fig, axes = plt.subplots(lignes, cols, figsize=(4 * cols, 3.2 * lignes))
    axes_list = np.atleast_1d(axes).ravel()
    for i, chemin in enumerate(chemins):
        axes_list[i].imshow(plt.imread(chemin))
        axes_list[i].set_title(chemin.stem, fontsize=9)
        axes_list[i].axis("off")
    for j in range(len(chemins), len(axes_list)):
        axes_list[j].axis("off")
    fig.suptitle("Courbes de convergence — modèles C++", fontsize=12)
    plt.tight_layout()
    plt.show()
    return chemins


def _timeout_pour_cas(numero: int) -> float:
    """Cas 7 (1000 points, PMC 2 couches) : entraînement plus long."""
    return 1800.0 if numero == 7 else 900.0


def afficher_cas(
    numero: int,
    *,
    regenerer_png: bool = True,
    relancer_cpp: bool = True,
    timeout: float | None = None,
) -> int:
    """
    Affiche un cas (1–12) : un graphique Matplotlib par algorithme.
    """
    from api.donnees.cas_tests_reference import TOUS_LES_CAS

    jeu = next(j for j in TOUS_LES_CAS if j.numero == numero)
    algos = GRAPHIQUES_PAR_CAS.get(numero, ())
    libelles = ", ".join(LIBELLES.get(a, a) for a in algos)
    delai = timeout if timeout is not None else _timeout_pour_cas(numero)
    print(f"\n=== Cas {jeu.numero} — {jeu.identifiant} ({jeu.fichier_csv}) ===")
    print(f"Algorithmes : {libelles}")
    if numero == 7:
        print(f"Timeout C++ : {int(delai)} s (jeu dense)")

    dossier_res = _preparer_cas(
        jeu,
        regenerer_png=regenerer_png,
        relancer_cpp=relancer_cpp,
        timeout=delai,
    )
    nb = afficher_graphiques_cas(jeu, dossier_resultats=dossier_res, sauvegarder=True)
    print(f"-> {nb} graphique(s) — archivés dans {dossier_graphiques_cas(numero)}")
    return nb


def afficher_tous_les_cas(
    *,
    numeros: range | None = None,
    relancer_cpp: bool = True,
    timeout_cas: float = 900,
) -> None:
    """
    Enchaîne les 12 cas ; chaque algorithme produit sa propre figure.

  relancer_cpp=False réutilise les résultats archivés par cas (beaucoup plus rapide).
    """
    module = _charger_module_cas()
    liste = list(numeros or range(1, len(module.CAS_DE_TESTS) + 1))
    for numero in liste:
        afficher_cas(
            numero,
            regenerer_png=False,
            relancer_cpp=relancer_cpp,
            timeout=timeout_cas if numero != 7 else max(timeout_cas, 1800.0),
        )
    print(
        f"\n{len(liste)} cas traités. "
        f"Relancez la cellule « convergence » (cas 2) pour mettre à jour {DOSSIER_GRAPHIQUES}"
    )
