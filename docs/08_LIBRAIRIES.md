# 08 — Bibliothèques et outils de build

> **Public visé :** étudiant. Ce document liste **toutes les dépendances Python**, le **Makefile C++** et **`setup.py`**, avec le rôle de chaque élément, les fichiers qui l’utilisent, et ce qui casse si on le retire.

**Alignement code actuel :** UI client en **5 groupes** (pas de case « Mode API REST ») ; pas de dossier `scripts/` (orchestration via `api.services.*`) ; HP **genre ≠ mode** (`docs/metriques/registre/meilleurs_hyperparametres.json`) ; C++ **CPU + OpenMP**.

---

## 1. Fichiers de dépendances Python

Le projet sépare les besoins en **quatre fichiers** à la racine :

| Fichier | Installe | Usage |
|---------|----------|-------|
| `requirements.txt` | Base commune | `api/`, `cpp-python/`, notebooks |
| `requirements-api.txt` | Base + serveur REST | FastAPI, uvicorn |
| `requirements-client.txt` | Base + bureau | PyQt5, httpx |
| `requirements-dev.txt` | Base + qualité | pytest, ruff |

Installation typique :

```bash
pip install -r requirements-client.txt    # client seul
pip install -r requirements-api.txt       # API seule
pip install -r requirements-dev.txt       # développement
```

---

## 2. `requirements.txt` (commun)

Contenu :

```text
numpy>=1.26
scikit-learn>=1.4
matplotlib>=3.8
Pillow>=10.0
cython>=3.0
setuptools>=65
```

### 2.1 NumPy

| Aspect | Détail |
|--------|--------|
| **Rôle** | Tableaux `.npy`, vecteurs image, calculs inférence Python |
| **Fichiers principaux** | `api/services/dataset.py`, `partition_jeu.py`, `csv_fusion.py`, `resolution_gameplay.py`, `entrainement.py`, `meilleurs_hyperparametres.py`, `pilot_gameplay.py`, `api/cpp/inference.py`, `client/facade_api.py`, `client/actions.py` |
| **Si retiré** | ❌ Projet inutilisable : plus de chargement données, plus d’inférence |

### 2.2 scikit-learn

| Aspect | Détail |
|--------|--------|
| **Rôle** | **Uniquement** utilitaires : `train_test_split` (partition 80/20), `confusion_matrix` (évaluation) |
| **Fichiers** | `api/services/partition_jeu.py`, `evaluation_jeu.py`, `archivage_gameplay.py`, `cpp-python/graphiques/tracer_gameplay.py` |
| **Si retiré** | ⚠️ Partition et matrices de confusion cassées ; **les algos ML restent en C++** |
| **Note pédagogique** | sklearn ne remplace **pas** nos implémentations — il prépare les indices et trace la confusion |

### 2.3 Matplotlib

| Aspect | Détail |
|--------|--------|
| **Rôle** | Graphiques PNG : courbes de perte, comparaisons, cas de tests, pilot |
| **Fichiers** | `api/services/rapport_entrainement.py`, `graphiques_cas_de_tests.py`, `graphiques_pilot.py`, `evaluation_jeu.py`, `analyse_biasing.py`, `archivage_gameplay.py`, `cpp-python/graphiques/tracer_gameplay.py`, notebooks |
| **Si retiré** | ⚠️ Entraînement OK, mais **plus de graphiques** dans le client et les rapports |

### 2.4 Pillow (PIL)

| Aspect | Détail |
|--------|--------|
| **Rôle** | Ouvrir JPG/PNG, redimensionner avec padding (contrat sujet) |
| **Fichiers** | `api/images/vectorisation_sujet.py`, `datasets/sujet/scripts_image_vers_vecteurs/redimensionner_image.py`, `api/services/jeu_synthetique_gameplay.py`, route FastAPI `/predire` (via vectorisation) |
| **Si retiré** | ❌ Plus de vectorisation image → plus de classification gameplay |

### 2.5 Cython

| Aspect | Détail |
|--------|--------|
| **Rôle** | Compiler le module optionnel `ml_core` (liaison directe C++/Python) |
| **Fichiers** | `cpp-python/setup.py`, `cpp-python/ml_core.pyx` |
| **Si retiré** | ⚠️ Mode **subprocess + CSV** inchangé ; seule la voie Cython/DLL devient impossible |

### 2.6 setuptools

| Aspect | Détail |
|--------|--------|
| **Rôle** | Build du package extension `ml_core` |
| **Fichiers** | `cpp-python/setup.py` |
| **Si retiré** | ⚠️ Même impact que Cython pour la compilation extension |

---

## 3. `requirements-api.txt`

```text
-r requirements.txt
fastapi>=0.110
uvicorn[standard]>=0.27
python-multipart>=0.0.9
```

### 3.1 FastAPI

| Aspect | Détail |
|--------|--------|
| **Rôle** | Framework REST : routes typées, validation Pydantic, upload fichiers |
| **Fichiers** | `api/rest/app.py` (toutes les routes `/health`, `/entrainer`, `/predire`, …) |
| **Si retiré** | ❌ Mode **API REST** (`lancer_api.py`, `ClientApiHttp`) inutilisable ; client **local** (UI 5 groupes) OK |

**Note :** le projet utilise **FastAPI**, pas Flask. L’UI PyQt5 **n’expose plus** de case « Mode API REST » — l’API se lance à part pour une démo manuelle.

### 3.2 uvicorn

| Aspect | Détail |
|--------|--------|
| **Rôle** | Serveur ASGI qui exécute l’application FastAPI |
| **Fichiers** | `lancer_api.py` (`uvicorn.run("api.rest.app:app", …)`) |
| **Si retiré** | ❌ Impossible de lancer `python lancer_api.py` |

### 3.3 python-multipart

| Aspect | Détail |
|--------|--------|
| **Rôle** | Parser les formulaires `multipart/form-data` (upload image) |
| **Fichiers** | `api/rest/app.py` — endpoints `POST /images/vectoriser` et `POST /predire` avec `UploadFile` |
| **Si retiré** | ❌ Upload d’images via API échoue (422 / erreur parsing) |

---

## 4. `requirements-client.txt`

```text
-r requirements.txt
PyQt5>=5.15
httpx>=0.27
```

### 4.1 PyQt5

| Aspect | Détail |
|--------|--------|
| **Rôle** | Interface graphique bureau (fenêtre, boutons, threads, aperçu image) |
| **Fichiers** | `client/main.py`, `client/interface/fenetre_principale.py`, `client/interface/ui_helpers.py`, `client/interface/style_fenetre_principale.py` |
| **Si retiré** | ❌ Plus de client lourd ; restent API REST (`lancer_api.py`), services `api.services.*`, notebooks |

### 4.2 httpx

| Aspect | Détail |
|--------|--------|
| **Rôle** | Client HTTP pour `ClientApiHttp` (GET/POST vers localhost:8000) |
| **Fichiers** | `client/facade_api.py` (`ClientApiHttp`) |
| **Si retiré** | ⚠️ `ClientApiHttp` cassé ; le client UI (5 groupes) reste en **local** (`ClientMl`) — pas de case Mode API REST dans la fenêtre |

---

## 5. `requirements-dev.txt`

```text
-r requirements.txt
pytest>=8.0
ruff>=0.4
```

### 5.1 pytest

| Aspect | Détail |
|--------|--------|
| **Rôle** | Outil de tests automatisés **optionnel** (dev) — le dépôt de rendu **ne livre pas** un dossier `tests/` comme livrable obligatoire |
| **Si retiré** | ⚠️ Aucun impact sur client, API, entraînement C++ ni notebooks |

### 5.2 ruff

| Aspect | Détail |
|--------|--------|
| **Rôle** | Linter / formatage rapide (style, imports) |
| **Si retiré** | ⚠️ Pas d’impact runtime ; perte de vérification qualité en dev |

---

## 6. Makefile C++ — `cpp_lib/build/Makefile`

**Emplacement :** `cpp_lib/build/Makefile` (relatif à la racine du dépôt).

Il n’y a **pas** de Makefile à la racine du projet Python ; la compilation ML est **uniquement** dans `cpp_lib/build/`. Les binaires tournent en **CPU + OpenMP** (pas de GPU).

### 6.1 Rôle

- Compile la bibliothèque statique `libml.a`
- Produit les exécutables `ml_classif`, `ml_regression`, `ml_msv`, `ml_rbf`, `ml_pmc`, `ml_pmc_relu`, `ml_pmc_sigm`, `ml_custom`, `ml_runner`
- Produit la DLL/so `ml_core.dll` / `libml_core.so` pour Python (optionnel)

### 6.2 Prérequis

- `g++` (C++17) avec **OpenMP**, GNU `make`
- Sous Windows : MinGW/MSYS2 ou script `.\cpp_lib\compiler_cpp.ps1` (compilation OK)

### 6.3 Commandes utiles

```bash
cd cpp_lib/build
make                    # tout compiler
make ml_classif         # un seul binaire
make clean              # nettoyer objets
```

### 6.4 Fichiers sources liés

| Variable Makefile | Contenu |
|-------------------|---------|
| `LIB_SOURCES` | `classification_lineaire.cpp`, `regression_lineaire.cpp`, `msv.cpp`, `rbf.cpp`, `algorithme_personnalise.cpp`, `utilitaires_csv.cpp`, `lancer_taches.cpp` |
| `PMC_OBJECTS` | `pmc_tanh.o`, `pmc_relu.o`, `pmc_sigm.o` |
| `TOOL_OBJECTS` | `ml_*.cpp` dans `cpp_lib/tools/` |

### 6.5 Si Makefile / make absent

| Conséquence |
|-------------|
| ❌ Aucun binaire `ml_*` → entraînement impossible |
| ❌ Client affiche « Binaire C++ manquant » |
| ❌ Cas de tests et gameplay bloqués côté C++ |
| ⚠️ Inférence Python seule impossible sans modèles pré-entraînés |

**Fichiers Python qui invoquent les binaires :** `api/cpp/lanceur_binaires.py`, `api/services/entrainement.py`, `client/actions.py` (`_verifier_binaire_pour_modele`).

---

## 7. `cpp-python/setup.py`

**Emplacement :** `cpp-python/setup.py` (racine du dépôt).

### 7.1 Rôle

Compile l’extension Cython **`ml_core`** qui lie Python à la DLL `ml_core.dll` / `libml_core.so` produite par le Makefile.

### 7.2 Structure

```python
Extension(
    "ml_core",
    sources=["cpp-python/ml_core.pyx"],
    include_dirs=["cpp_lib/include"],
    library_dirs=["cpp_lib/build"],
    libraries=["ml", "ml_core"],
    language="c++",
)
```

### 7.3 Commande d’installation

```bash
cd cpp-python
pip install -e .
# ou : python setup.py build_ext --inplace
```

**Prérequis :** Makefile déjà exécuté (`libml.a` + `ml_core.dll` présents).

### 7.4 Fichiers consommateurs

| Fichier | Usage |
|---------|-------|
| `cpp-python/ml_core.pyx` | Bindings Cython |
| `api/cpp/ml_core_ctypes.py` | Fallback ctypes |
| `api/cpp/ml_core_entrainement.py` | Entraînement via pont (optionnel) |
| `api/cpp/pont_cpp.py` | État du pont C++/Python |

### 7.5 Si setup.py / ml_core absent

| Impact |
|--------|
| ⚠️ **Chemin principal intact** : subprocess + CSV (`lanceur_binaires.py`) |
| ⚠️ Perte du mode entraînement « direct » via extension Python |
| Endpoint `/systeme/pont-cpp` peut indiquer pont indisponible |

---

## 8. Tableau synthèse : dépendance → criticité

| Dépendance | Critique ? | Mode affecté si absent |
|------------|------------|------------------------|
| numpy | ✅ Oui | Tout |
| Pillow | ✅ Oui | Vectorisation images |
| PyQt5 | Client UI | GUI seulement |
| FastAPI + uvicorn + multipart | API | Serveur REST (`lancer_api.py`) — hors case UI |
| httpx | API client | `ClientApiHttp` (démo manuelle, pas de case Mode API REST) |
| scikit-learn | Partiel | Partition + confusion |
| matplotlib | Partiel | Graphiques |
| Cython + setuptools | Optionnel | Extension ml_core |
| pytest / ruff | Dev optionnel | Pas de livrable `tests/` obligatoire |
| Makefile / g++ + OpenMP | ✅ Oui (ML) | Entraînement C++ (CPU, pas GPU) |

---

## 9. Bibliothèques standard Python (sans pip)

Utilisées partout, **pas** listées dans requirements :

| Module | Exemple d’usage |
|--------|-----------------|
| `pathlib` | Chemins datasets et résultats |
| `subprocess` | Lancement binaires `ml_*` |
| `csv`, `json` | Métriques, export comparaison client |
| `dataclasses` | Structures `EtatClientMl`, résultats actions |
| `threading` / Qt threads | `ui_helpers.py` |

---

## 10. Ordre d’installation recommandé (étudiant)

1. **Python 3.10+** et environnement virtuel
2. `pip install -r requirements-client.txt` (ou `-api` / `-dev`)
3. Compiler C++ : `.\cpp_lib\compiler_cpp.ps1` ou `make` dans `cpp_lib/build` (**CPU + OpenMP**)
4. *(Optionnel)* `pip install -e cpp-python/` pour `ml_core`
5. Vectoriser dataset : `datasets/sujet/scripts_image_vers_vecteurs/vectoriser_images.py`
6. Lancer client : `python client/main.py` (UI **5 groupes** ; Entraîner → `executer_meilleur_profil`, HP **genre ≠ mode**)
7. *(Optionnel API)* `python lancer_api.py` dans un second terminal — **pas** de case Mode API REST dans l’UI

---

## 11. Références

| Sujet | Document |
|-------|----------|
| Client UI 5 groupes | `docs/05_CLIENT.md` |
| Données | `docs/06_DATASETS.md` |
| Algorithmes C++ / OpenMP | `docs/07_ALGORITHMES.md` |
| Architecture | `docs/12_CHOIX_ARCHITECTURE.md` |
| HP genre ≠ mode | `docs/metriques/registre/meilleurs_hyperparametres.json` |