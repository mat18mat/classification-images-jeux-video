"""Registre des algorithmes implémentés dans `cpp_lib`."""

from __future__ import annotations

from enum import Enum


class TypeModele(str, Enum):
    """Un membre par fichier d'algorithme dans `cpp_lib/src/`."""

    CLASSIFICATION_LINEAIRE = "classification_lineaire"
    REGRESSION_LINEAIRE = "regression_lineaire"
    MSV = "msv"
    RBF = "rbf"
    PMC_TANH = "pmc_tanh"
    PMC_RELU = "pmc_relu"
    PMC_SIGM = "pmc_sigm"
    ALGORITHME_PERSONNALISE = "algorithme_personnalise"

    @classmethod
    def pour_client(cls) -> list["TypeModele"]:
        """Ordre affiché dans le combo du client lourd."""
        return [
            cls.CLASSIFICATION_LINEAIRE,
            cls.REGRESSION_LINEAIRE,
            cls.MSV,
            cls.RBF,
            cls.PMC_TANH,
            cls.PMC_RELU,
            cls.PMC_SIGM,
            cls.ALGORITHME_PERSONNALISE,
        ]

    @classmethod
    def libelles_pour_client(cls) -> list[str]:
        from api.registre_algorithmes import libelles_pour_client as liste_libelles

        return liste_libelles()

    @classmethod
    def depuis_libelle_client(cls, libelle: str) -> "TypeModele":
        cle_recherche = libelle.strip().lower()
        for modele in cls:
            if modele.libelle_client.lower() == cle_recherche:
                return modele

        alias = {
            "modèle linéaire": cls.CLASSIFICATION_LINEAIRE,
            "modele lineaire": cls.CLASSIFICATION_LINEAIRE,
            "classification linéaire": cls.CLASSIFICATION_LINEAIRE,
            "classification lineaire": cls.CLASSIFICATION_LINEAIRE,
            "régression linéaire": cls.REGRESSION_LINEAIRE,
            "regression lineaire": cls.REGRESSION_LINEAIRE,
            "svm": cls.MSV,
            "msv": cls.MSV,
            "pmc": cls.PMC_TANH,
            "pmc tanh": cls.PMC_TANH,
            "pmc relu": cls.PMC_RELU,
            "pmc sigmoïde": cls.PMC_SIGM,
            "pmc sigmoide": cls.PMC_SIGM,
            "rbf": cls.RBF,
            "k-nn": cls.ALGORITHME_PERSONNALISE,
            "knn": cls.ALGORITHME_PERSONNALISE,
            "algorithme personnalise": cls.ALGORITHME_PERSONNALISE,
            "algorithme personnalisé": cls.ALGORITHME_PERSONNALISE,
        }
        if cle_recherche in alias:
            return alias[cle_recherche]

        choix = ", ".join(cls.libelles_pour_client())
        raise ValueError(f"Algorithme inconnu : {libelle!r}. Choix : {choix}")

    @property
    def libelle_client(self) -> str:
        libelles = {
            TypeModele.CLASSIFICATION_LINEAIRE: "Classification linéaire",
            TypeModele.REGRESSION_LINEAIRE: "Régression linéaire",
            TypeModele.MSV: "SVM (MSV)",
            TypeModele.RBF: "RBF",
            TypeModele.PMC_TANH: "PMC (tanh)",
            TypeModele.PMC_RELU: "PMC (ReLU)",
            TypeModele.PMC_SIGM: "PMC (sigmoïde)",
            TypeModele.ALGORITHME_PERSONNALISE: "k-NN (groupe)",
        }
        return libelles[self]

    @property
    def executable_cpp(self) -> str:
        executables = {
            TypeModele.CLASSIFICATION_LINEAIRE: "ml_classif",
            TypeModele.REGRESSION_LINEAIRE: "ml_regression",
            TypeModele.MSV: "ml_msv",
            TypeModele.RBF: "ml_rbf",
            TypeModele.PMC_TANH: "ml_pmc",
            TypeModele.PMC_RELU: "ml_pmc_relu",
            TypeModele.PMC_SIGM: "ml_pmc_sigm",
            TypeModele.ALGORITHME_PERSONNALISE: "ml_custom",
        }
        return executables[self]

    @property
    def prefixe_resultats(self) -> str:
        return self.value

    @property
    def est_pmc(self) -> bool:
        return self in (TypeModele.PMC_TANH, TypeModele.PMC_RELU, TypeModele.PMC_SIGM)

    @property
    def adapté_inférence_image(self) -> bool:
        return self in (
            TypeModele.CLASSIFICATION_LINEAIRE,
            TypeModele.MSV,
            TypeModele.PMC_TANH,
            TypeModele.PMC_RELU,
            TypeModele.PMC_SIGM,
            TypeModele.RBF,
            TypeModele.ALGORITHME_PERSONNALISE,
        )

    @property
    def cle_chemins_jeux(self) -> str:
        cles = {
            TypeModele.CLASSIFICATION_LINEAIRE: "classification_binaire",
            TypeModele.REGRESSION_LINEAIRE: "regression_diabetes",
            TypeModele.MSV: "classification_binaire",
            TypeModele.RBF: "rbf_regression",
            TypeModele.PMC_TANH: "pmc_tanh_iris_2d",
            TypeModele.PMC_RELU: "pmc_tanh_iris_2d",
            TypeModele.PMC_SIGM: "pmc_tanh_iris_2d",
            TypeModele.ALGORITHME_PERSONNALISE: "algorithme_personnalise",
        }
        return cles[self]

    @property
    def fichier_modele_persistant(self) -> str | None:
        if self == TypeModele.PMC_TANH:
            return "pmc_tanh_modele.csv"
        if self == TypeModele.PMC_RELU:
            return "pmc_relu_modele.csv"
        if self == TypeModele.PMC_SIGM:
            return "pmc_sigm_modele.csv"
        if self == TypeModele.RBF:
            return "rbf_modele.csv"
        if self == TypeModele.ALGORITHME_PERSONNALISE:
            return "algorithme_personnalise_modele.csv"
        if self in (TypeModele.CLASSIFICATION_LINEAIRE, TypeModele.MSV):
            return f"{self.value}_poids.csv"
        return None
