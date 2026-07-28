"""
Façade client → lib `api`.

Point d'entrée unique pour le client lourd : prépare le dataset,
lance l'entraînement C++ et classifie les images proposées.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import httpx
import numpy as np

from api.config import DOSSIER_SUJET_BRUTE, racine_projet, s_assurer_racine_dans_path
from api.cpp.resultats import MetriquesModele, lire_metriques
from api.cpp.lanceur_binaires import ResultatExecution, binaires_disponibles
from api.images.vectorisation import image_vers_vecteur_ml
from api.registre_algorithmes import AlgorithmeMl, depuis_libelle_client
from api.services.dataset import DatasetPrepare, pipeline_brut_vers_jeu_ml, preparer_depuis_images_traitees, synchroniser_dataset_cible, jeu_brute_valide
from api.services.resolution_gameplay import (
    ecrire_resolution_active,
    jeu_resolution_valide,
    lire_resolution_active,
)
from api.services.entrainement import ResultatEntrainement, entrainer_modele, entrainer_tous
from api.services.cas_de_tests import executer_tous_cas_de_tests
from api.services.inference import PredictionImage, classifier_fichier_image, classifier_vecteur
from api.services.rapport_entrainement import chemin_graphique_modele, generer_graphiques

s_assurer_racine_dans_path()

CibleClassification = Literal["genre", "mode"]


@dataclass
class EtatClientMl:
    dossier_jeu: Path | None = None
    dataset: DatasetPrepare | None = None
    derniere_image: Path | None = None
    dernier_vecteur: np.ndarray | None = None
    cible: CibleClassification = "genre"
    resolution: int = 64


class ClientMl:
    """Backend métier du client : encapsule les appels à `api`."""

    def __init__(self) -> None:
        self.etat = EtatClientMl(resolution=lire_resolution_active())

    def definir_cible(self, libelle: str) -> None:
        libelle_minuscule = libelle.strip().lower()
        if libelle_minuscule.startswith("mode"):
            self.etat.cible = "mode"
        else:
            self.etat.cible = "genre"
        dossier = self.etat.dossier_jeu
        if dossier is not None and jeu_brute_valide(dossier):
            self._recharger_dataset_cible()

    def definir_resolution(self, resolution: int) -> None:
        if not jeu_resolution_valide(resolution):
            raise ValueError(f"Jeu vectorisé {resolution}×{resolution} indisponible ou invalide.")
        ecrire_resolution_active(resolution)
        self.etat.resolution = resolution
        if jeu_brute_valide(DOSSIER_SUJET_BRUTE):
            self._recharger_dataset_cible()

    def _recharger_dataset_cible(self) -> None:
        dossier = self.etat.dossier_jeu or DOSSIER_SUJET_BRUTE
        if not jeu_brute_valide(dossier) and self.etat.dossier_jeu is None:
            return
        self.etat.dataset = synchroniser_dataset_cible(
            dossier,
            cible=self.etat.cible,
            resolution=self.etat.resolution,
        )
        if jeu_brute_valide(DOSSIER_SUJET_BRUTE):
            self.etat.dossier_jeu = DOSSIER_SUJET_BRUTE.resolve()

    def binaires_pret(self) -> dict[str, bool]:
        return binaires_disponibles()

    def charger_dossier_npy(self, dossier: Path, *, cible: CibleClassification = "genre") -> DatasetPrepare:
        dataset = synchroniser_dataset_cible(dossier, cible=cible, resolution=self.etat.resolution)
        self.etat.dossier_jeu = dataset.dossier_jeu
        self.etat.dataset = dataset
        self.etat.cible = cible
        return dataset

    def preparer_depuis_traite(
        self,
        dossier_images: Path,
        *,
        cible: CibleClassification = "genre",
    ) -> DatasetPrepare:
        dataset = preparer_depuis_images_traitees(
            dossier_images,
            cible=cible,
            resolution=self.etat.resolution,
        )
        self.etat.dossier_jeu = dataset.dossier_jeu
        self.etat.dataset = dataset
        self.etat.cible = cible
        return dataset

    def preparer_depuis_brut(
        self,
        dossier_brut: Path,
        *,
        cible: CibleClassification = "genre",
    ) -> DatasetPrepare:
        dataset = pipeline_brut_vers_jeu_ml(
            dossier_brut,
            cible=cible,
            resolution=self.etat.resolution,
        )
        self.etat.dossier_jeu = dataset.dossier_jeu
        self.etat.dataset = dataset
        self.etat.cible = cible
        return dataset

    def charger_dossier_jeu(self, dossier: Path) -> None:
        if not dossier.is_dir():
            raise NotADirectoryError(dossier)
        self.etat.dossier_jeu = dossier.resolve()
        self.etat.dataset = None

    def entrainer(self, modele: AlgorithmeMl) -> ResultatEntrainement:
        if self.etat.dossier_jeu is None:
            raise RuntimeError("Aucun jeu de données chargé.")
        return entrainer_modele(modele, self.etat.dossier_jeu, cible=self.etat.cible)

    def entrainer_tous_les_modeles(self) -> ResultatEntrainement:
        if self.etat.dossier_jeu is None:
            raise RuntimeError("Aucun jeu de données chargé.")
        return entrainer_tous(self.etat.dossier_jeu, cible=self.etat.cible)

    def executer_cas_de_tests(self) -> dict:
        return executer_tous_cas_de_tests()

    def lire_metriques(self, modele: AlgorithmeMl) -> MetriquesModele:
        from api.services.modeles_cible import dossier_resultats_pour_cible

        return lire_metriques(modele, dossier_resultats_pour_cible(self.etat.cible))

    def generer_graphiques(self) -> None:
        generer_graphiques()

    def chemin_graphique(self, modele: AlgorithmeMl) -> Path | None:
        return chemin_graphique_modele(modele)

    def entrainer_par_libelle(self, libelle: str) -> ResultatEntrainement:
        return self.entrainer(depuis_libelle_client(libelle))

    def vectoriser_image(self, chemin: Path) -> np.ndarray:
        """Pipeline redimensionner_image.py (pad N×N) + aplatissement — résolution active."""
        vecteur = image_vers_vecteur_ml(chemin, resolution=self.etat.resolution)
        self.etat.derniere_image = chemin.resolve()
        self.etat.dernier_vecteur = vecteur
        return vecteur

    def selectionner_image(self, chemin: Path) -> np.ndarray:
        return self.vectoriser_image(chemin)

    def image_aleatoire(self) -> tuple[Path, np.ndarray] | None:
        if self.etat.dataset is None:
            return None
        jeu = self.etat.dataset.jeu_vectorise
        chemins_images = jeu.chemins
        if chemins_images:
            indice = np.random.randint(0, len(chemins_images))
            chemin_image = chemins_images[indice]
            vecteur = self.vectoriser_image(chemin_image)
            return chemin_image, vecteur

        matrice = jeu.matrice_descripteurs
        if matrice is None or len(matrice) == 0:
            return None
        indice = int(np.random.randint(0, len(matrice)))
        vecteur = np.asarray(matrice[indice], dtype=np.float64)
        dossier = self.etat.dossier_jeu or DOSSIER_SUJET_BRUTE
        chemin_fictif = dossier / f"echantillon_{indice}.npy"
        self.etat.derniere_image = chemin_fictif
        self.etat.dernier_vecteur = vecteur
        return chemin_fictif, vecteur

    def _vecteur_pour_inference(
        self,
        *,
        chemin_image: Path | None,
        vecteur: np.ndarray | None,
    ) -> np.ndarray:
        from api.images.vectorisation import dimension_vecteur_image

        attendu = dimension_vecteur_image(self.etat.resolution)

        if vecteur is not None:
            if int(vecteur.shape[0]) != attendu:
                if chemin_image is not None and chemin_image.is_file():
                    return self.vectoriser_image(chemin_image)
                if self.etat.derniere_image is not None and self.etat.derniere_image.is_file():
                    return self.vectoriser_image(self.etat.derniere_image)
                raise RuntimeError(
                    f"Vecteur obsolète ({vecteur.shape[0]} ≠ {attendu}). "
                    f"Réouvrez l'image en résolution {self.etat.resolution}×{self.etat.resolution}."
                )
            return vecteur

        if chemin_image is not None:
            # Fichier image réel → vectoriser ; sinon (échantillon .npy) → vecteur déjà en mémoire
            if chemin_image.is_file() and chemin_image.suffix.lower() in {
                ".png",
                ".jpg",
                ".jpeg",
                ".webp",
                ".bmp",
            }:
                return self.vectoriser_image(chemin_image)
            if self.etat.dernier_vecteur is not None and int(self.etat.dernier_vecteur.shape[0]) == attendu:
                return self.etat.dernier_vecteur
            raise RuntimeError(
                f"Impossible de classifier « {chemin_image.name} » : "
                "choisissez une vraie image ou rechargez un échantillon au hasard."
            )

        if self.etat.dernier_vecteur is not None:
            if int(self.etat.dernier_vecteur.shape[0]) == attendu:
                return self.etat.dernier_vecteur
            if self.etat.derniere_image is not None and self.etat.derniere_image.is_file():
                return self.vectoriser_image(self.etat.derniere_image)

        if self.etat.derniere_image is not None:
            return self.vectoriser_image(self.etat.derniere_image)

        raise RuntimeError("Aucune image à classifier.")

    def classifier(
        self,
        libelle_modele: str,
        *,
        chemin_image: Path | None = None,
        vecteur: np.ndarray | None = None,
    ) -> PredictionImage:
        vecteur = self._vecteur_pour_inference(chemin_image=chemin_image, vecteur=vecteur)
        return classifier_vecteur(
            vecteur,
            libelle_modele,
            cible=self.etat.cible,
        )

    def classifier_fichier(self, chemin: Path, libelle_modele: str) -> PredictionImage:
        self.etat.derniere_image = chemin.resolve()
        self.etat.dernier_vecteur = image_vers_vecteur_ml(chemin, resolution=self.etat.resolution)
        return classifier_fichier_image(
            chemin,
            libelle_modele,
            cible=self.etat.cible,
        )

    @property
    def dossier_jeu_courant(self) -> Path | None:
        return self.etat.dossier_jeu

    @property
    def dossier_par_defaut(self) -> Path:
        return DOSSIER_SUJET_BRUTE


# --- client HTTP (ex-client_api_http.py) ---

from api.cpp.resultats import lire_toutes_les_metriques
from api.services.rapport_entrainement import (
    RapportEntrainement,
    deserialiser_rapport,
    reconstruire_rapports_depuis_disque,
)

URL_API_DEFAUT = "http://127.0.0.1:8000"


class ClientApiHttp:
    """Même interface que ClientMl, appels via FastAPI (mode client/serveur)."""

    def __init__(self, url_base: str = URL_API_DEFAUT, delai_secondes: float = 300.0) -> None:
        self.url_base = url_base.rstrip("/")
        self.delai_secondes = delai_secondes
        self._client_local = ClientMl()
        self.etat = EtatClientMl(resolution=self._client_local.etat.resolution)

    def api_disponible(self) -> bool:
        try:
            reponse = httpx.get(
                f"{self.url_base}/health",
                timeout=min(self.delai_secondes, 3.0),
            )
            return reponse.status_code == 200
        except httpx.HTTPError:
            return False

    def definir_cible(self, libelle: str) -> None:
        self._client_local.definir_cible(libelle)
        self.etat.cible = self._client_local.etat.cible
        self.etat.dataset = self._client_local.etat.dataset
        self.etat.resolution = self._client_local.etat.resolution
        if self.etat.dossier_jeu is not None:
            self._client_local.etat.dossier_jeu = self.etat.dossier_jeu
        dossier = self.etat.dossier_jeu or DOSSIER_SUJET_BRUTE
        if jeu_brute_valide(dossier) and self.api_disponible():
            try:
                self._charger_via_api(
                    dossier,
                    type_dataset="Brut (sujet/brute)",
                    cible=self.etat.cible,
                )
            except (RuntimeError, httpx.HTTPError):
                pass

    def definir_resolution(self, resolution: int) -> None:
        self._client_local.definir_resolution(resolution)
        self.etat.resolution = self._client_local.etat.resolution
        self.etat.dataset = self._client_local.etat.dataset
        self.etat.dossier_jeu = self._client_local.etat.dossier_jeu
        if self.api_disponible() and jeu_brute_valide(DOSSIER_SUJET_BRUTE):
            try:
                self._charger_via_api(
                    DOSSIER_SUJET_BRUTE,
                    type_dataset="Brut (sujet/brute)",
                    cible=self.etat.cible,
                )
            except (RuntimeError, httpx.HTTPError):
                pass

    def assurer_dataset_sur_serveur(self) -> None:
        """Recharge le jeu vectorisé (vecteurs/32 ou vecteurs/64) sur le serveur API avant entraînement."""
        dossier = self.etat.dossier_jeu or DOSSIER_SUJET_BRUTE
        if not jeu_brute_valide(dossier):
            if self.etat.dossier_jeu is None:
                raise RuntimeError(
                    "Aucun dataset chargé. Placez les fichiers dans "
                    f"{DOSSIER_SUJET_BRUTE / 'vecteurs' / '32'} ou "
                    f"{DOSSIER_SUJET_BRUTE / 'vecteurs' / '64'}."
                )
            return
        dataset = synchroniser_dataset_cible(
            dossier,
            cible=self.etat.cible,
            resolution=self.etat.resolution,
        )
        self.etat.dataset = dataset
        self.etat.dossier_jeu = dataset.dossier_jeu
        if not self.api_disponible():
            raise RuntimeError(
                "L'API n'est pas joignable. Démarrez : python lancer_api.py (à la racine du projet)."
            )
        self._charger_via_api(
            dossier,
            type_dataset="Brut (sujet/brute)",
            cible=self.etat.cible,
        )

    def binaires_pret(self) -> dict[str, bool]:
        try:
            reponse = httpx.get(
                f"{self.url_base}/systeme/binaires",
                timeout=self.delai_secondes,
            )
            reponse.raise_for_status()
            return reponse.json()
        except httpx.HTTPError:
            return self._client_local.binaires_pret()

    def charger_dossier_npy(self, dossier: Path, *, cible: CibleClassification = "genre"):
        return self._charger_via_api(
            dossier,
            type_dataset="Brut (sujet/brute)",
            cible=cible,
        )

    def preparer_depuis_traite(self, dossier_images: Path, *, cible: CibleClassification = "genre"):
        return self._charger_via_api(
            dossier_images,
            type_dataset="Traité (images → script sujet)",
            cible=cible,
        )

    def preparer_depuis_brut(self, dossier_brut: Path, *, cible: CibleClassification = "genre"):
        return self._charger_via_api(
            dossier_brut,
            type_dataset="Brut (sujet/brute)",
            cible=cible,
        )

    def _charger_via_api(self, chemin: Path, *, type_dataset: str, cible: str):
        if cible == "genre":
            libelle_cible = "Genre de jeu"
        else:
            libelle_cible = "Mode solo / multijoueur"

        reponse = httpx.post(
            f"{self.url_base}/dataset/charger",
            json={
                "chemin": str(chemin.resolve()),
                "type_dataset": type_dataset,
                "libelle_cible": libelle_cible,
                "resolution": self.etat.resolution,
            },
            timeout=self.delai_secondes,
        )
        if reponse.status_code >= 400:
            detail = reponse.json().get("detail", reponse.text)
            raise RuntimeError(detail)

        reponse_etat = httpx.get(f"{self.url_base}/dataset/etat", timeout=self.delai_secondes)
        reponse_etat.raise_for_status()
        donnees = reponse_etat.json()

        dossier_jeu = None
        if donnees.get("dossier_jeu"):
            dossier_jeu = Path(donnees["dossier_jeu"])

        self.etat.dossier_jeu = dossier_jeu
        self.etat.cible = cible

        if dossier_jeu is not None and jeu_brute_valide(dossier_jeu):
            dataset = synchroniser_dataset_cible(
                dossier_jeu,
                cible=cible,
                resolution=self.etat.resolution,
            )
            self.etat.dataset = dataset
            self._client_local.etat.dossier_jeu = dossier_jeu
            self._client_local.etat.dataset = dataset
            self._client_local.etat.resolution = self.etat.resolution
            return dataset

        self._client_local.etat.dossier_jeu = dossier_jeu
        self.etat.dataset = None
        return None

    def charger_dossier_jeu(self, dossier: Path) -> None:
        self._charger_via_api(
            dossier,
            type_dataset="Autre (CSV / cas de tests)",
            cible=self.etat.cible,
        )

    def _rapports_depuis_reponse_json(
        self,
        donnees: dict,
        modele: AlgorithmeMl | None,
    ) -> list[RapportEntrainement]:
        rapports_json = donnees.get("rapports") or []
        rapports: list[RapportEntrainement] = []
        for entree in rapports_json:
            if not isinstance(entree, dict):
                continue
            rapport = deserialiser_rapport(entree)
            if rapport is not None:
                rapports.append(self._completer_chemins_rapport_distant(rapport, entree))
        if rapports:
            return rapports
        dossier = self.etat.dossier_jeu or DOSSIER_SUJET_BRUTE
        return reconstruire_rapports_depuis_disque(dossier, modele)

    def _completer_chemins_rapport_distant(
        self,
        rapport: RapportEntrainement,
        entree: dict,
    ) -> RapportEntrainement:
        racine = racine_projet()
        for cle in ("graphique_convergence", "graphique_modele"):
            chemin_local = getattr(rapport, cle)
            if chemin_local is not None and chemin_local.is_file():
                continue
            relatif = entree.get(cle)
            if not relatif or not isinstance(relatif, str):
                continue
            local = racine / relatif
            if local.is_file():
                setattr(rapport, cle, local)
                continue
            try:
                reponse = httpx.get(
                    f"{self.url_base}/rapports/fichier",
                    params={"chemin": relatif},
                    timeout=self.delai_secondes,
                )
                if reponse.status_code == 200:
                    local.parent.mkdir(parents=True, exist_ok=True)
                    local.write_bytes(reponse.content)
                    setattr(rapport, cle, local)
            except httpx.HTTPError:
                pass
        return rapport

    def _delai_pour_entrainement(self, modele: AlgorithmeMl | None = None) -> float:
        """PMC sur gameplay vectorisé peut dépasser plusieurs minutes."""
        if modele is not None and modele.est_pmc:
            return max(self.delai_secondes, 1800.0)
        return max(self.delai_secondes, 900.0)

    def entrainer(self, modele: AlgorithmeMl) -> ResultatEntrainement:
        self.assurer_dataset_sur_serveur()
        reponse = httpx.post(
            f"{self.url_base}/entrainer",
            json={"libelle_modele": modele.libelle_client},
            timeout=self._delai_pour_entrainement(modele),
        )
        if reponse.status_code >= 400:
            raise RuntimeError(reponse.json().get("detail", reponse.text))

        donnees = reponse.json()
        dossier = self.etat.dossier_jeu or DOSSIER_SUJET_BRUTE
        rapports = self._rapports_depuis_reponse_json(donnees, modele)
        return ResultatEntrainement(
            modele=modele,
            execution=ResultatExecution(
                code_retour=0,
                stdout=donnees.get("message", ""),
                stderr="",
                executable=Path("api"),
                dossier_donnees=dossier,
            ),
            metriques=[lire_metriques(modele)],
            rapports=rapports,
            cas_de_test=donnees.get("cas_de_test"),
        )

    def entrainer_tous_les_modeles(self) -> ResultatEntrainement:
        self.assurer_dataset_sur_serveur()
        reponse = httpx.post(
            f"{self.url_base}/entrainer/tous",
            timeout=self._delai_pour_entrainement(),
        )
        if reponse.status_code >= 400:
            raise RuntimeError(reponse.json().get("detail", reponse.text))

        donnees = reponse.json()
        dossier = self.etat.dossier_jeu or DOSSIER_SUJET_BRUTE
        rapports = self._rapports_depuis_reponse_json(donnees, None)
        return ResultatEntrainement(
            modele=None,
            execution=ResultatExecution(
                code_retour=0,
                stdout=donnees.get("message", ""),
                stderr="",
                executable=Path("ml_runner"),
                dossier_donnees=dossier,
            ),
            metriques=lire_toutes_les_metriques(),
            rapports=rapports,
            cas_de_test=donnees.get("cas_de_test"),
        )

    def executer_cas_de_tests(self) -> dict:
        reponse = httpx.post(
            f"{self.url_base}/cas-de-tests/executer",
            timeout=max(self.delai_secondes, 600.0),
        )
        if reponse.status_code >= 400:
            raise RuntimeError(reponse.json().get("detail", reponse.text))
        return reponse.json()

    def lire_metriques(self, modele: AlgorithmeMl) -> MetriquesModele:
        return self._client_local.lire_metriques(modele)

    def generer_graphiques(self) -> None:
        self._client_local.generer_graphiques()

    def chemin_graphique(self, modele: AlgorithmeMl) -> Path | None:
        return self._client_local.chemin_graphique(modele)

    def entrainer_par_libelle(self, libelle: str) -> ResultatEntrainement:
        return self.entrainer(depuis_libelle_client(libelle))

    def vectoriser_image(self, chemin_image: Path) -> np.ndarray:
        with chemin_image.open("rb") as fichier:
            reponse = httpx.post(
                f"{self.url_base}/images/vectoriser",
                files={"fichier": (chemin_image.name, fichier, "image/jpeg")},
                data={"resolution": str(self.etat.resolution)},
                timeout=self.delai_secondes,
            )
        if reponse.status_code >= 400:
            raise RuntimeError(reponse.json().get("detail", reponse.text))

        self.etat.derniere_image = chemin_image.resolve()
        self.etat.dernier_vecteur = self._client_local.vectoriser_image(chemin_image)
        return self.etat.dernier_vecteur

    def selectionner_image(self, chemin_image: Path) -> np.ndarray:
        return self.vectoriser_image(chemin_image)

    def image_aleatoire(self) -> tuple[Path, np.ndarray] | None:
        return self._client_local.image_aleatoire()

    def classifier(
        self,
        libelle_modele: str,
        *,
        chemin_image: Path | None = None,
        vecteur: np.ndarray | None = None,
    ) -> PredictionImage:
        del vecteur
        chemin = chemin_image or self.etat.derniere_image
        if chemin is None or not chemin.is_file():
            raise RuntimeError("Aucune image à envoyer à l'API.")

        if self.etat.cible == "mode":
            libelle_cible = "Mode solo / multijoueur"
        else:
            libelle_cible = "Genre de jeu"

        with chemin.open("rb") as fichier:
            reponse = httpx.post(
                f"{self.url_base}/predire",
                files={"fichier": (chemin.name, fichier, "image/jpeg")},
                data={
                    "libelle_modele": libelle_modele,
                    "libelle_cible": libelle_cible,
                    "resolution": str(self.etat.resolution),
                },
                timeout=self.delai_secondes,
            )
        if reponse.status_code >= 400:
            raise RuntimeError(reponse.json().get("detail", reponse.text))

        donnees = reponse.json()
        algorithme = depuis_libelle_client(libelle_modele)
        return PredictionImage(
            modele=algorithme,
            cible=donnees["cible"],
            classe_id=donnees["classe_id"],
            classe_nom=donnees["classe_nom"],
            scores=donnees.get("scores", {}),
            dimension_entree=donnees["dimension_entree"],
        )

    def classifier_fichier(self, chemin_image: Path, libelle_modele: str) -> PredictionImage:
        self.etat.derniere_image = chemin_image.resolve()
        return self.classifier(libelle_modele, chemin_image=chemin_image)

    @property
    def dossier_jeu_courant(self) -> Path | None:
        return self.etat.dossier_jeu

    @property
    def dossier_par_defaut(self) -> Path:
        return DOSSIER_SUJET_BRUTE
