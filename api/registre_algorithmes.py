"""
Registre des algorithmes ML intégrés (binaires `cpp_lib/build/ml_*`).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from api.modeles import TypeModele

TypeInference = Literal["lineaire", "msv", "pmc", "rbf", "knn", "regression", "aucune"]


@dataclass(frozen=True)
class AlgorithmeMl:
    """Description d'un algorithme utilisable par le client (dataset + image)."""

    identifiant: str
    libelle_client: str
    executable_cpp: str
    cle_chemins_jeux: str
    prefixe_resultats: str
    type_inférence: TypeInference
    fichier_modele_persistant: str | None = None
    activation_pmc: str | None = None
    intégré: bool = True

    @property
    def adapté_inférence_image(self) -> bool:
        return self.type_inférence in ("lineaire", "msv", "pmc", "rbf", "knn")

    @property
    def est_pmc(self) -> bool:
        return self.type_inférence == "pmc"

    @classmethod
    def depuis_type_modele(cls, modele: TypeModele) -> AlgorithmeMl:
        type_inférence: TypeInference
        activation_pmc: str | None = None
        fichier_modele = modele.fichier_modele_persistant

        if modele == TypeModele.REGRESSION_LINEAIRE:
            type_inférence = "regression"
        elif modele == TypeModele.RBF:
            type_inférence = "rbf"
        elif modele.est_pmc:
            type_inférence = "pmc"
            activation_pmc = modele.value
        elif modele == TypeModele.MSV:
            type_inférence = "msv"
        elif modele == TypeModele.ALGORITHME_PERSONNALISE:
            type_inférence = "knn"
        else:
            type_inférence = "lineaire"

        return cls(
            identifiant=modele.value,
            libelle_client=modele.libelle_client,
            executable_cpp=modele.executable_cpp,
            cle_chemins_jeux=modele.cle_chemins_jeux,
            prefixe_resultats=modele.prefixe_resultats,
            type_inférence=type_inférence,
            fichier_modele_persistant=fichier_modele,
            activation_pmc=activation_pmc,
            intégré=True,
        )


def lister_algorithmes(*, recharger: bool = False) -> list[AlgorithmeMl]:
    """Tous les algorithmes intégrés disponibles."""
    del recharger
    return [AlgorithmeMl.depuis_type_modele(modele) for modele in TypeModele.pour_client()]


def libelles_pour_client() -> list[str]:
    return [algorithme.libelle_client for algorithme in lister_algorithmes()]


def depuis_libelle_client(libelle: str) -> AlgorithmeMl:
    cle_recherche = libelle.strip().lower()
    for algorithme in lister_algorithmes():
        if algorithme.libelle_client.lower() == cle_recherche:
            return algorithme

    try:
        modele = TypeModele.depuis_libelle_client(libelle)
        return AlgorithmeMl.depuis_type_modele(modele)
    except ValueError as erreur:
        choix = ", ".join(libelles_pour_client())
        raise ValueError(f"Algorithme inconnu : {libelle!r}. Choix : {choix}") from erreur


def depuis_identifiant(identifiant: str) -> AlgorithmeMl | None:
    cle_recherche = identifiant.strip().lower()
    for algorithme in lister_algorithmes():
        if algorithme.identifiant.lower() == cle_recherche:
            return algorithme
    return None


def cles_chemins_jeux_standard() -> tuple[str, ...]:
    """Clés écrites dans chemins_jeux.txt."""
    from api.donnees.chemins_jeux import CLES_STANDARD

    return CLES_STANDARD


def recharger_registre() -> list[AlgorithmeMl]:
    """Compatibilité client : retourne la liste intégrée."""
    return lister_algorithmes(recharger=True)
