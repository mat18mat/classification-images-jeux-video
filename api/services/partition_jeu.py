"""Partition stratifiée 80/20 pour le gameplay."""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split

FRACTION_APPRENTISSAGE_DEFAUT = 0.8
FRACTION_PILOT_DEFAUT = 0.10
NOM_INDICES_TRAIN = "indices_train.npy"
NOM_INDICES_TEST = "indices_test.npy"
NOM_INDICES_PILOT_TRAIN = "indices_pilot_train.npy"
NOM_INDICES_PILOT_TEST = "indices_pilot_test.npy"

_mode_pilot: ContextVar[bool] = ContextVar("mode_pilot", default=False)


def mode_pilot_actif() -> bool:
    return _mode_pilot.get()


@contextmanager
def contexte_pilot(actif: bool = True):
    """Active la lecture/écriture des indices pilote (10 % du dataset)."""
    jeton = _mode_pilot.set(actif)
    try:
        yield
    finally:
        _mode_pilot.reset(jeton)


@dataclass(frozen=True)
class ResumePartition:
    nb_train: int
    nb_test: int
    fraction_train: float


def separer_indices_stratifies(
    etiquettes: np.ndarray,
    *,
    fraction: float = FRACTION_APPRENTISSAGE_DEFAUT,
    graine: int = 42,
) -> tuple[np.ndarray, np.ndarray]:
    """Retourne (indices_train, indices_test) avec stratification."""
    y = np.asarray(etiquettes).ravel()
    indices = np.arange(len(y))
    try:
        train, test = train_test_split(
            indices,
            train_size=fraction,
            random_state=graine,
            stratify=y,
        )
        return np.asarray(train, dtype=int), np.asarray(test, dtype=int)
    except ValueError:
        return _separer_indices_stratifies_manuel(y, indices, fraction=fraction, graine=graine)


def _separer_indices_stratifies_manuel(
    etiquettes: np.ndarray,
    indices: np.ndarray,
    *,
    fraction: float,
    graine: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Repli si sklearn refuse (trop peu d'échantillons par classe)."""
    generateur = np.random.default_rng(graine)
    train_list: list[int] = []
    test_list: list[int] = []
    for classe in np.unique(etiquettes):
        membres = indices[etiquettes == classe]
        generateur.shuffle(membres)
        if len(membres) <= 1:
            train_list.extend(membres.tolist())
            continue
        nb_test = max(1, int(round(len(membres) * (1.0 - fraction))))
        nb_test = min(nb_test, len(membres) - 1)
        test_list.extend(membres[:nb_test].tolist())
        train_list.extend(membres[nb_test:].tolist())
    return np.asarray(train_list, dtype=int), np.asarray(test_list, dtype=int)


def _noms_indices_pilot() -> tuple[str, str]:
    if mode_pilot_actif():
        return NOM_INDICES_PILOT_TRAIN, NOM_INDICES_PILOT_TEST
    return NOM_INDICES_TRAIN, NOM_INDICES_TEST


def assurer_partition(
    dossier: Path,
    etiquettes: np.ndarray | None = None,
    *,
    fraction: float = FRACTION_APPRENTISSAGE_DEFAUT,
    graine: int = 42,
) -> tuple[np.ndarray, np.ndarray]:
    """Crée ou recharge les indices train/test (jeu complet ou pilote 10 %)."""
    nom_train, nom_test = _noms_indices_pilot()
    chemin_train = dossier / nom_train
    chemin_test = dossier / nom_test
    if chemin_train.is_file() and chemin_test.is_file():
        return np.load(chemin_train), np.load(chemin_test)

    if etiquettes is None:
        from api.services.resolution_gameplay import charger_matrices_actives

        _, y_genre, _ = charger_matrices_actives()
        etiquettes = y_genre

    train, test = separer_indices_stratifies(etiquettes, fraction=fraction, graine=graine)
    np.save(chemin_train, train)
    np.save(chemin_test, test)
    return train, test


@dataclass(frozen=True)
class ResumePartitionPilot:
    nb_total: int
    nb_pool_pilot: int
    nb_train: int
    nb_test: int
    fraction_pilot_demandee: float
    fraction_pilot_effective: float
    pilote_integral: bool
    avertissement: str


def creer_partition_pilot(
    dossier: Path,
    etiquettes: np.ndarray,
    *,
    fraction_pilot: float = FRACTION_PILOT_DEFAUT,
    fraction_train: float = FRACTION_APPRENTISSAGE_DEFAUT,
    graine: int = 42,
    forcer_recreation: bool = True,
) -> ResumePartitionPilot:
    """
    Sous-ensemble pilote : `fraction_pilot` du dataset, utilisé à 100 % pour l'entraînement.

    Pas de découpage train/test en phase pilote — le 80/20 est réservé à la phase 2
    (optimisation sur ~80 % du jeu complet). `fraction_train` est ignoré ici.
    Si le dataset est trop petit pour une stratification fiable, tout le jeu est utilisé.
    """
    dossier.mkdir(parents=True, exist_ok=True)
    y = np.asarray(etiquettes).ravel()
    n = len(y)
    classes = np.unique(y)
    n_classes = len(classes)

    chemin_train = dossier / NOM_INDICES_PILOT_TRAIN
    chemin_test = dossier / NOM_INDICES_PILOT_TEST
    if not forcer_recreation and chemin_train.is_file() and chemin_test.is_file():
        train = np.load(chemin_train)
        test = np.load(chemin_test)
        pool = len(train) + len(test)
        return ResumePartitionPilot(
            nb_total=n,
            nb_pool_pilot=pool,
            nb_train=len(train),
            nb_test=len(test),
            fraction_pilot_demandee=fraction_pilot,
            fraction_pilot_effective=pool / n if n else fraction_pilot,
            pilote_integral=pool >= n,
            avertissement="",
        )

    indices_all = np.arange(n)
    cible_pool = max(1, int(round(n * fraction_pilot)))
    min_pool = n_classes * 2
    pilote_integral = False
    avertissement = ""

    if cible_pool < min_pool:
        pilot_pool = indices_all
        pilote_integral = True
        avertissement = (
            f"Dataset de {n} échantillons : le pilote à {fraction_pilot:.0%} "
            f"({cible_pool} échantillon(s)) est trop petit pour une comparaison fiable. "
            "Nous utilisons l'intégralité du jeu pour ce premier essai."
        )
    else:
        try:
            pilot_pool, _ = train_test_split(
                indices_all,
                train_size=cible_pool,
                random_state=graine,
                stratify=y,
            )
            pilot_pool = np.asarray(pilot_pool, dtype=int)
        except ValueError:
            pilot_pool = indices_all
            pilote_integral = True
            avertissement = "Stratification impossible : pilote sur 100 % du dataset."

    indices_train = np.asarray(pilot_pool, dtype=int)
    indices_test = np.array([], dtype=int)

    np.save(chemin_train, indices_train)
    np.save(chemin_test, indices_test)

    pool = len(indices_train) + len(indices_test)
    return ResumePartitionPilot(
        nb_total=n,
        nb_pool_pilot=pool,
        nb_train=len(indices_train),
        nb_test=len(indices_test),
        fraction_pilot_demandee=fraction_pilot,
        fraction_pilot_effective=pool / n if n else fraction_pilot,
        pilote_integral=pilote_integral,
        avertissement=avertissement,
    )


def partitionner_et_sauvegarder(dossier: Path, etiquettes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    dossier.mkdir(parents=True, exist_ok=True)
    for nom in (NOM_INDICES_TRAIN, NOM_INDICES_TEST):
        chemin = dossier / nom
        if chemin.is_file():
            chemin.unlink()
    return assurer_partition(dossier, etiquettes)


def resume_partition(dossier: Path, *, nb_total: int) -> ResumePartition | None:
    nom_train, nom_test = _noms_indices_pilot()
    chemin_train = dossier / nom_train
    chemin_test = dossier / nom_test
    if not chemin_train.is_file() or not chemin_test.is_file():
        return None
    nb_train = int(len(np.load(chemin_train)))
    nb_test = int(len(np.load(chemin_test)))
    fraction = nb_train / nb_total if nb_total else FRACTION_APPRENTISSAGE_DEFAUT
    return ResumePartition(nb_train=nb_train, nb_test=nb_test, fraction_train=fraction)


def libelle_jeu_test(dossier: Path) -> str:
    if mode_pilot_actif():
        return "pilote (100 % entraînement, pas de jeu test)"
    nom_train, nom_test = _noms_indices_pilot()
    chemin_train = dossier / nom_train
    chemin_test = dossier / nom_test
    if chemin_train.is_file() and chemin_test.is_file():
        nb_train = int(len(np.load(chemin_train)))
        nb_test = int(len(np.load(chemin_test)))
        nb_total = nb_train + nb_test
        pct_test = int(round(nb_test / nb_total * 100)) if nb_total else 20
        return f"jeu de test ({pct_test} %)"
    pct_test = int(round((1.0 - FRACTION_APPRENTISSAGE_DEFAUT) * 100))
    return f"jeu de test ({pct_test} %)"
