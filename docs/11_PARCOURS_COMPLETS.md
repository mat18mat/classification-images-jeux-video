# 11 — Parcours complets (traces avec chemins réels)

**Groupe :** Mathis De Castro, Rayane Belkassi, Axel Josse  
**Niveau :** étudiant — PA 3 Big Data & Machine Learning  
**Objectif :** suivre **pas à pas** les fichiers réellement appelés pour l'entraînement gameplay, l'inférence image et les cas de tests.

---

## Table des matières

1. [Parcours d'entraînement (gameplay)](#1-parcours-dentraînement-gameplay)
2. [Parcours d'inférence (image → prédiction)](#2-parcours-dinférence-image--prédiction)
3. [Parcours cas de tests (12 jeux synthétiques)](#3-parcours-cas-de-tests-12-jeux-synthétiques)
4. [Variantes d'entrée (services, client, API)](#4-variantes-dentrée-services-client-api)
5. [Arborescence des fichiers produits](#5-arborescence-des-fichiers-produits)

---

## 1. Parcours d'entraînement (gameplay)

### 1.1 Déclenchement typique

**Entrée A — Services Python (orchestration, pas de `scripts/`) :**

```python
from api.services.entrainement import entrainer_tous, entrainer_modele
from api.services.meilleurs_hyperparametres import obtenir_meilleur_depuis_libelle

# Batch gameplay
entrainer_tous(dossier_jeu, cible="genre")  # ou cible="mode"

# Ou lecture d'un profil HP (genre ≠ mode)
info = obtenir_meilleur_depuis_libelle("Classification linéaire", "genre")
```

**Entrée B — Client PyQt5 (UI 5 groupes) :** groupes 1→5 (cible, données, algo, Entraîner, image) → bouton **Entraîner** → `client/actions.py` :: `executer_meilleur_profil()` (applique le registre HP puis entraîne / évalue).

**Entrée C — API REST :** `POST http://127.0.0.1:8000/entrainer/tous`

---

### 1.2 Trace complète (un algorithme, cible genre)

```text
ÉTAPE 0 — Point d'entrée
  api/services/entrainement.py :: entrainer_modele() ou entrainer_tous()
    (ou client : actions.executer_meilleur_profil → meilleurs_hyperparametres + entrainement)
         └─ dossier_jeu = datasets/sujet/brute/  (via api/config.py :: DOSSIER_SUJET_BRUTE)

ÉTAPE 1 — Préparation Python avant C++
  api/services/entrainement.py :: _preparer_dossier_pour_cpp()
    ├─ api/services/partition_jeu.py :: assurer_partition()
    │    └─ lit/écrit datasets/sujet/brute/indices_train.npy
    │    └─ lit/écrit datasets/sujet/brute/indices_test.npy
    └─ api/donnees/csv_fusion.py :: synchroniser_fusions()
         ├─ lit datasets/sujet/brute/vecteurs/64/X.npy  (ou 32/ selon .resolution_active)
         ├─ lit datasets/sujet/brute/vecteurs/64/y_genre.npy
         └─ écrit datasets/sujet/brute/fusion_genre.csv
    └─ api/donnees/chemins_jeux.py :: assurer_chemins_gameplay()
         └─ écrit datasets/sujet/brute/chemins_jeux.txt
              (5 clés → fusion_genre.csv)

ÉTAPE 2 — Lancement C++
  api/cpp/lanceur_binaires.py :: entrainer_algorithme()
    ├─ (option) api/cpp/ml_core_entrainement.py :: entrainer_via_ml_core()
    │    └─ si ml_core.pyd absent → retour None
    └─ subprocess : cpp_lib/build/ml_classif.exe datasets/sujet/brute/
         (ou ml_runner.exe pour entrainer_tous)

ÉTAPE 3 — Exécution C++ interne
  cpp_lib/tools/ml_classif.cpp :: main()
    └─ cpp_lib/src/classification_lineaire.cpp  (entraînement)
    └─ cpp_lib/src/lancer_taches.cpp  (boucle SGD, tuning gameplay)
         └─ cpp_lib/include/gameplay_cycle_tuning.hpp
    └─ cpp_lib/src/utilitaires_csv.cpp  (écriture CSV)
         └─ cpp-python/resultats/classification_lineaire_metrics.csv
         └─ cpp-python/resultats/classification_lineaire_courbe.csv
         └─ cpp-python/resultats/classification_lineaire_poids.csv
              (ou classification_lineaire_ovr_poids.csv si 3 classes)

ÉTAPE 4 — Promotion par cible (genre / mode)
  api/services/entrainement.py :: _promouvoir_resultats_cible()
    └─ api/services/modeles_cible.py :: dossier_resultats_pour_cible("genre")
         └─ copie vers cpp-python/resultats/genre/classification_lineaire_*.csv

ÉTAPE 5 — Lecture métriques et archivage
  api/cpp/resultats.py :: lire_metriques()
  api/services/rapport_entrainement.py :: archiver_rapport_entrainement()
    └─ cpp-python/rapports/  (PNG courbes)
  api/services/archivage_gameplay.py :: archiver_run_gameplay()
    └─ datasets/sujet/runs/<horodatage>/
         ├─ metriques.json
         ├─ graphiques/
         └─ copies CSV
    └─ datasets/sujet/historique_runs.csv  (append)
```

### 1.3 Trace `entrainer_tous` (ml_runner)

```text
api/services/entrainement.py :: entrainer_tous()
  └─ api/cpp/lanceur_binaires.py :: entrainer_tous_binaires()
       └─ cpp_lib/build/ml_runner.exe datasets/sujet/brute/
            └─ cpp_lib/src/lancer_taches.cpp
                 ├─ classification_lineaire
                 ├─ msv
                 ├─ regression_lineaire
                 ├─ rbf
                 ├─ algorithme_personnalise (k-NN)
                 └─ subprocess ml_pmc / ml_pmc_relu / ml_pmc_sigm
  └─ pour chaque algorithme dans api/registre_algorithmes.py :: lister_algorithmes()
       └─ _promouvoir_resultats_cible() → cpp-python/resultats/genre/*.csv
```

### 1.4 Fichiers clés lus / écrits (résumé)

| Phase | Lecture | Écriture |
|-------|---------|----------|
| Partition | `indices_train.npy`, `indices_test.npy` | idem si absent |
| Fusion | `vecteurs/{32\|64}/X.npy`, `y_genre.npy` ou `y_mode.npy` | `fusion_genre.csv`, `fusion_mode.csv` |
| Contrat C++ | — | `chemins_jeux.txt` |
| C++ | `fusion_*.csv` via `chemins_jeux.txt` | `cpp-python/resultats/{prefixe}_*.csv` |
| Archivage | métriques CSV | `datasets/sujet/runs/...` |

---

## 2. Parcours d'inférence (image → prédiction)

### 2.1 Déclenchement typique

**Client :** bouton « Tester sur image » → `client/actions.py` :: `inferer_sur_image()`  
**API :** `POST /predire` avec `UploadFile` + `libelle_modele` + `libelle_cible`

**Point d'entrée commun :** `api/cpp/inference.py` :: `classifier_fichier_image()`

---

### 2.2 Trace complète (Classification linéaire, genre, 64×64)

```text
ÉTAPE 0 — Entrée utilisateur
  client/actions.py :: inferer_sur_image(client, chemin_image)
    └─ client/facade_api.py :: ClientMl.classifier_image()
         └─ api/services/inference.py  (réexport)
              └─ api/cpp/inference.py :: classifier_fichier_image()

ÉTAPE 1 — Vectorisation image (PAS de C++ ici)
  api/cpp/inference.py
    └─ api/services/resolution_gameplay.py :: lire_resolution_active()
         └─ lit datasets/sujet/brute/.resolution_active  (ex. "64")
    └─ api/images/vectorisation.py :: image_vers_vecteur_ml()
         └─ api/images/vectorisation_sujet.py
              └─ api/images/chargement_script_sujet.py
                   └─ datasets/sujet/scripts_image_vers_vecteurs/redimensionner_image.py
         └─ sortie : numpy.ndarray de taille 12288 (64×64×3), valeurs ∈ [0, 1]

ÉTAPE 2 — Résolution algorithme et chemins modèle
  api/cpp/inference.py :: classifier_vecteur()
    └─ api/registre_algorithmes.py :: depuis_libelle_client("Classification linéaire")
    └─ api/services/modeles_cible.py :: dossier_resultats_pour_cible("genre")
         └─ dossier = cpp-python/resultats/genre/

ÉTAPE 3 — Chargement poids CSV (PAS de subprocess)
  api/cpp/inference.py  (branche lineaire/msv)
    └─ api/cpp/resultats.py :: chemin_poids()
         └─ cpp-python/resultats/genre/classification_lineaire_ovr_poids.csv
              (ou classification_lineaire_poids.csv)
    └─ api/cpp/uno_contre_tous.py :: charger_poids_multi_classes()
    └─ api/cpp/uno_contre_tous.py :: predire_un_contre_tous()

ÉTAPE 4 — Libellés classes
  api/donnees/csv_fusion.py :: NOMBRE_CLASSES_GENRE  (3)
  api/images/vectorisation_sujet.py :: ID_VERS_GENRE
    └─ 0 → "FPS", 1 → "MOBA", 2 → "RTS"

ÉTAPE 5 — Retour UI
  api/cpp/inference.py :: PredictionImage
    └─ client/actions.py :: _formater_prediction()
         └─ affichage dans client/interface/fenetre_principale.py
```

### 2.3 Branches inférence par type d'algorithme

| Libellé client | type_inférence | Fichier modèle | Module Python |
|----------------|----------------|----------------|---------------|
| Classification linéaire | lineaire | `classification_lineaire_*_poids.csv` | `uno_contre_tous.py` |
| SVM (MSV) | msv | `msv_poids.csv` | `uno_contre_tous.py` |
| PMC (tanh/ReLU/sigmoïde) | pmc | `pmc_tanh_modele.csv` etc. | `pmc_inference.py` |
| RBF | rbf | `rbf_modele.csv` | `rbf_inference.py` |
| k-NN (groupe) | knn | `algorithme_personnalise_modele.csv` | `knn_inference.py` |

**Chemin mode pour cible mode :** `cpp-python/resultats/mode/` (même structure).

### 2.4 Trace API HTTP équivalente

```text
client/facade_api.py :: ClientApiHttp.predire_image()
  └─ POST http://127.0.0.1:8000/predire
       └─ api/rest/app.py :: predire()
            └─ api/services/inference.py :: classifier_fichier_image()
                 └─ (même chaîne qu'au §2.2)
```

---

## 3. Parcours cas de tests (12 jeux synthétiques)

### 3.1 Déclenchement typique

```powershell
# Préféré : service Python
python -c "from api.services.cas_de_tests import executer_tous_cas_de_tests; print(executer_tous_cas_de_tests())"
```

ou client UI (données « Cas de tests du cours » + **Entraîner**) / `POST /cas-de-tests/executer`

(Alternative bas niveau : `cpp_lib\build\ml_runner.exe "datasets\cas de tests"`)

---

### 3.2 Trace complète (un cas, ex. cas 3 XOR)

```text
ÉTAPE 0 — Orchestration Python
  api/services/cas_de_tests.py :: executer_tous_cas_de_tests()
    └─ charge cpp-python/outils/lancer_cas_de_tests.py
         └─ CAS_DE_TESTS[2] : numero=3, csv=cl_synth_xor_cpp.csv

ÉTAPE 1 — Préparation chemins pour CE cas
  cpp-python/outils/lancer_cas_de_tests.py :: chemins_pour_cas(cas)
    └─ api/donnees/chemins_jeux.py :: ecrire_chemins_jeux()
         └─ datasets/cas de tests/chemins_jeux.txt
              classification_binaire=cl_synth_xor_cpp.csv
              regression_diabetes=cl_synth_xor_cpp.csv
              rbf_regression=cl_synth_xor_cpp.csv
              pmc_tanh_iris_2d=cl_synth_xor_cpp.csv
              algorithme_personnalise=cl_synth_xor_cpp.csv

ÉTAPE 2 — Nettoyage résultats globaux
  api/cpp/resultats.py :: vider_dossier_resultats()
    └─ vide cpp-python/resultats/*.csv

ÉTAPE 3 — Lancement C++
  api/cpp/lanceur_binaires.py :: executer_binaire("ml_runner", datasets/cas de tests)
    └─ cpp_lib/build/ml_runner.exe "datasets/cas de tests"
         └─ cpp_lib/src/lancer_taches.cpp
              ├─ lit chemins_jeux.txt
              ├─ lit datasets/cas de tests/cl_synth_xor_cpp.csv
              └─ écrit cpp-python/resultats/{algo}_metrics.csv, etc.

ÉTAPE 4 — Lecture métriques
  api/cpp/resultats.py :: lire_metrics_csv()
    └─ cpp-python/resultats/classification_lineaire_metrics.csv
    └─ cpp-python/resultats/msv_metrics.csv
    └─ ... (6 préfixes pour cas classif)

ÉTAPE 5 — Graphiques (si code retour 0)
  api/donnees/cas_tests_reference.py :: TOUS_LES_CAS
  api/services/graphiques_cas_de_tests.py :: generer_graphiques_cas()
    └─ datasets/cas de tests/3/graphiques/cas_3_msv.png
    └─ (autres algos selon cas)

ÉTAPE 6 — Validation syllabus
  datasets/cas de tests/3/donnees/metriques.json  (archivage)
  notebooks/Démonstration.ipynb  (affichage interactif)
```

### 3.3 Boucle sur les 12 cas

```text
pour cas in CAS_DE_TESTS (1 → 12) :
  csv = datasets/cas de tests/{cas.csv}
  réécrire chemins_jeux.txt
  vider cpp-python/resultats/
  ml_runner.exe
  lire métriques
  générer graphiques → datasets/cas de tests/{numero}/graphiques/
```

### 3.4 Liste des 12 CSV

| Cas | Fichier | Chemin complet |
|-----|---------|----------------|
| 1 | `cl_synth_simple_cpp.csv` | `datasets/cas de tests/cl_synth_simple_cpp.csv` |
| 2 | `cl_synth_multi_cpp.csv` | `datasets/cas de tests/cl_synth_multi_cpp.csv` |
| 3 | `cl_synth_xor_cpp.csv` | `datasets/cas de tests/cl_synth_xor_cpp.csv` |
| 4 | `pmc_xor_cpp.csv` | `datasets/cas de tests/pmc_xor_cpp.csv` |
| 5 | `cl_synth_cross_cpp.csv` | `datasets/cas de tests/cl_synth_cross_cpp.csv` |
| 6 | `mc_lineaire_cpp.csv` | `datasets/cas de tests/mc_lineaire_cpp.csv` |
| 7 | `mc_cross_cpp.csv` | `datasets/cas de tests/mc_cross_cpp.csv` |
| 8 | `reg_synth_lin1d_cpp.csv` | `datasets/cas de tests/reg_synth_lin1d_cpp.csv` |
| 9 | `reg_synth_nonlin2d_cpp.csv` | `datasets/cas de tests/reg_synth_nonlin2d_cpp.csv` |
| 10 | `reg_synth_3dlin_cpp.csv` | `datasets/cas de tests/reg_synth_3dlin_cpp.csv` |
| 11 | `reg_synth_3dtricky_cpp.csv` | `datasets/cas de tests/reg_synth_3dtricky_cpp.csv` |
| 12 | `reg_synth_3dnonlin_cpp.csv` | `datasets/cas de tests/reg_synth_3dnonlin_cpp.csv` |

**Référence Python des jeux :** `api/donnees/cas_tests_reference.py`  
**Régénération CSV :** `cpp-python/outils/generer_donnees_syllabus.py`

---

## 4. Variantes d'entrée (services, client, API)

| Action | Service Python | Client UI (5 groupes) | API REST |
|--------|----------------|----------------------|----------|
| Entraîner un algo | `api.services.entrainement.entrainer_modele` | Groupe 4 **Entraîner** → `actions.executer_meilleur_profil` | `POST /entrainer` |
| Entraîner tous | `api.services.entrainement.entrainer_tous` | (même bouton avec profil HP ; batch via service) | `POST /entrainer/tous` |
| Meilleurs HP | `api.services.meilleurs_hyperparametres` (genre ≠ mode) | `executer_meilleur_profil` | — |
| Pilote 10 % | `pilot_gameplay.executer_pilot_complet` / `charger_comparatif` | Partition « 10 % » à l'étape 2 | — |
| Prédire image | — | Groupe 5 → `actions.inferer_sur_image` | `POST /predire` |
| Cas de tests | `api.services.cas_de_tests.executer_tous_cas_de_tests` | Données « Cas de tests » + Entraîner | `POST /cas-de-tests/executer` |
| Compiler C++ | `cpp_lib/compiler_cpp.ps1` (hors notebooks) | — | — |

**Tous convergent vers `api/services/` et `api/cpp/`** — jamais de logique ML dupliquée dans `client/interface/`. Pas de case UI « Mode API » : le REST reste un backend optionnel via `ClientApiHttp`, distinct de l'UI à 5 groupes.

---

## 5. Arborescence des fichiers produits

### Après entraînement gameplay (genre)

```text
cpp-python/resultats/
  classification_lineaire_metrics.csv      ← écrit par C++ (temporaire global)
  classification_lineaire_courbe.csv
  classification_lineaire_ovr_poids.csv
  msv_*.csv
  pmc_tanh_*.csv
  rbf_*.csv
  algorithme_personnalise_*.csv
  genre/                                   ← copie par cible
    classification_lineaire_ovr_poids.csv  ← lu à l'inférence
    msv_poids.csv
    ...
cpp-python/rapports/
  convergence_classification_lineaire_genre.png
datasets/sujet/runs/2026-07-14T10-30-00/
  metriques.json
  graphiques/
  csv/
```

### Après inférence (aucun fichier persistant obligatoire)

La prédiction est **en mémoire** (`PredictionImage`). Le client affiche le résultat dans la zone de texte ; l'API renvoie du JSON.

### Après cas de tests

```text
cpp-python/resultats/          ← écrasé à chaque cas
datasets/cas de tests/
  1/graphiques/cas_1_msv.png
  2/graphiques/...
  ...
  12/graphiques/...
  validation_cas_de_tests.json
  index_cas_de_tests.json
```

---

## Références

- Architecture : `docs/01_Architecture.md`
- Fonctionnement global : `docs/02_Fonctionnement_global.md`
- Évolutions : `docs/09_EVOLUTIONS.md`
- Choix d'architecture : `docs/12_CHOIX_ARCHITECTURE.md`
- FAQ : `docs/10_FAQ.md`

> **Historique (ne plus utiliser comme source) :** `docs/GUIDE_COMPLET_PROJET.md`, `docs/ATTRIBUTION.md`, `docs/EVOLUTIONS_PILOT_GAMEPLAY.md`.
