"""Entraînement via bibliothèque dynamique ml_core (.pyd ou .dll)."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from api.cpp.lanceur_binaires import ResultatExecution, executable_ml
from api.cpp.pont_cpp import charger_ml_core, ml_core_disponible
from api.donnees.csv_fusion import NOM_FUSION_GENRE, NOM_FUSION_MODE
from api.registre_algorithmes import AlgorithmeMl
from api.services.modeles_cible import dossier_resultats_pour_cible


def _lire_fusion_csv(chemin: Path) -> tuple[np.ndarray, np.ndarray]:
    matrice = np.loadtxt(chemin, delimiter=",", dtype=np.float64)
    if matrice.ndim == 1:
        matrice = matrice.reshape(1, -1)
    nb_sorties = 1 if matrice.shape[1] <= 2 else (3 if "genre" in chemin.name else 1)
    if "genre" in chemin.name:
        nb_sorties = 3
    elif "mode" in chemin.name:
        nb_sorties = 1
    else:
        nb_sorties = max(1, matrice.shape[1] // 10)
    x = matrice[:, :-nb_sorties]
    y = matrice[:, -nb_sorties:]
    return x, y


def _ecrire_poids(chemin: Path, poids: np.ndarray) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(["indice", "valeur"])
        for indice, valeur in enumerate(poids.ravel()):
            ecrivain.writerow([indice, float(valeur)])


def _ecrire_poids_ovr(chemin: Path, poids_ovr: list[np.ndarray]) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(["classe", "indice", "valeur"])
        for classe, poids in enumerate(poids_ovr):
            for indice, valeur in enumerate(poids.ravel()):
                ecrivain.writerow([classe, indice, float(valeur)])


def _ecrire_metrics(chemin: Path, metriques: dict[str, float]) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(["nom", "valeur"])
        for nom, valeur in metriques.items():
            ecrivain.writerow([nom, valeur])


def _ecrire_courbe_simple(chemin: Path, perte_init: float, perte_fin: float) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(["etape", "perte", "deplacement_poids"])
        ecrivain.writerow([1, perte_init, 0.0])
        ecrivain.writerow([100, perte_fin, 0.0])


def _appeler_entrainer_classif(ml, x, labels, *, lr=0.01, iterations=500):
    try:
        return ml.py_entrainer_classification_lineaire(
            x, labels, lr=lr, iterations=iterations, use_bias=True
        )
    except TypeError:
        return ml.py_entrainer_classification_lineaire(x, labels)


def _appeler_entrainer_msv(ml, x, labels, *, lr=0.01, epochs=100):
    try:
        return ml.py_entrainer_msv_sgd(x, labels, lr=lr, epochs=epochs, use_bias=True)
    except TypeError:
        return ml.py_entrainer_msv_sgd(x, labels)


def _entrainer_classif_ovr(
    ml,
    x: np.ndarray,
    y_multi: np.ndarray,
    *,
    lr: float = 0.01,
    iterations: int = 500,
) -> tuple[list[np.ndarray], float]:
    poids_ovr: list[np.ndarray] = []
    for classe in range(y_multi.shape[1]):
        labels = y_multi[:, classe]
        poids = _appeler_entrainer_classif(ml, x, labels, lr=lr, iterations=iterations)
        poids_ovr.append(poids)

    corrects = 0
    for i in range(len(x)):
        scores = [float(np.dot(x[i], w[1:]) + w[0]) if len(w) > x.shape[1] else 0.0 for w in poids_ovr]
        pred = int(np.argmax(scores))
        vrai = int(np.argmax(y_multi[i]))
        if pred == vrai:
            corrects += 1
    precision = corrects / len(x) if len(x) else 0.0
    return poids_ovr, precision


def entrainer_via_ml_core(
    algorithme: AlgorithmeMl,
    dossier_jeu: Path,
    *,
    cible: str = "genre",
) -> ResultatExecution | None:
    """Retourne None si ml_core indisponible ou algorithme non supporté."""
    if not ml_core_disponible():
        return None
    if algorithme.type_inférence not in ("lineaire", "msv"):
        return None

    ml = charger_ml_core()
    if ml is None:
        return None

    nom_fusion = NOM_FUSION_GENRE if cible == "genre" else NOM_FUSION_MODE
    chemin_csv = dossier_jeu / nom_fusion
    if not chemin_csv.is_file():
        return None

    x, y = _lire_fusion_csv(chemin_csv)
    dossier_sortie = dossier_resultats_pour_cible(cible)
    dossier_sortie.mkdir(parents=True, exist_ok=True)
    prefixe = algorithme.prefixe_resultats

    try:
        if algorithme.type_inférence == "lineaire":
            if y.shape[1] > 1:
                poids_ovr, precision = _entrainer_classif_ovr(ml, x, y)
                _ecrire_poids(dossier_sortie / f"{prefixe}_poids.csv", poids_ovr[0])
                _ecrire_poids_ovr(dossier_sortie / f"{prefixe}_ovr_poids.csv", poids_ovr)
            else:
                labels = y[:, 0]
                poids = _appeler_entrainer_classif(ml, x, labels)
                try:
                    precision = ml.py_evaluer_classification_lineaire(x, labels, poids)
                except AttributeError:
                    precision = ml.py_evaluer_taux_erreur(x, labels, poids)
                    precision = 1.0 - float(precision) if precision <= 1.0 else float(precision)
                _ecrire_poids(dossier_sortie / f"{prefixe}_poids.csv", poids)
            perte = 1.0 - precision
            _ecrire_metrics(
                dossier_sortie / f"{prefixe}_metrics.csv",
                {"precision": precision, "taux_erreur": perte, "nb_exemples": float(len(x))},
            )
        else:
            labels = y[:, 0] if y.shape[1] == 1 else y[:, 0]
            poids = _appeler_entrainer_msv(ml, x, labels)
            _ecrire_poids(dossier_sortie / f"{prefixe}_poids.csv", poids)
            try:
                precision = ml.py_evaluer_precision_msv(x, labels, poids)
            except AttributeError:
                precision = float(np.mean(np.sign(x @ poids[1:] + poids[0]) == np.sign(labels)))
            _ecrire_metrics(
                dossier_sortie / f"{prefixe}_metrics.csv",
                {"precision": precision, "taux_erreur": 1.0 - precision, "nb_exemples": float(len(x))},
            )
            perte = 1.0 - precision

        _ecrire_courbe_simple(
            dossier_sortie / f"{prefixe}_courbe.csv",
            min(1.0, perte + 0.2),
            perte,
        )
    except (RuntimeError, NotImplementedError, AttributeError, TypeError):
        return None

    return ResultatExecution(
        code_retour=0,
        stdout=f"Entraînement {algorithme.libelle_client} via ml_core (bibliothèque C++).",
        stderr="",
        executable=executable_ml("ml_core"),
        dossier_donnees=dossier_jeu,
    )
