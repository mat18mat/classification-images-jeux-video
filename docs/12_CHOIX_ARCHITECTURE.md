# 12 — Choix d'architecture du projet

**Groupe :** Mathis De Castro, Rayane Belkassi, Axel Josse  
**Niveau :** étudiant — PA 3 Big Data & Machine Learning  
**Objectif :** expliquer **pourquoi** le projet est structuré ainsi, quelles **alternatives** ont été envisagées et **pourquoi elles ont été écartées**.

**Alignement code actuel :** UI client en **5 groupes** ; Entraîner → `executer_meilleur_profil` ; HP **genre ≠ mode** (`docs/metriques/registre/meilleurs_hyperparametres.json`) ; pas de dossier `scripts/` (automatisation via `api.services.*`) ; C++ **CPU + OpenMP** (pas de GPU).

---

## 1. Résumé en une phrase

On a séparé le projet en **quatre couches** : algorithmes en **C++** (performance et conformité cours), orchestration en **Python** (données, API, inférence), **passerelle CSV** entre les deux, et **client PyQt5 / API REST** pour l'utilisateur — avec **Cython optionnel** pour un pont in-process non obligatoire.

---

## 2. Schéma des couches

```text
┌─────────────────────────────────────────────────────────────┐
│  Présentation : client/ (PyQt5)  +  api/rest/ (FastAPI)     │
├─────────────────────────────────────────────────────────────┤
│  Métier Python : api/services/, api/images/, api/donnees/   │
├─────────────────────────────────────────────────────────────┤
│  Pont : api/cpp/  +  cpp-python/resultats/*.csv           │
├─────────────────────────────────────────────────────────────┤
│  Calcul lourd : cpp_lib/ (C++17, binaires ml_*)             │
└─────────────────────────────────────────────────────────────┘
```

**Principe :** chaque couche ne connaît que la couche du dessous via des **contrats stables** (fichiers CSV, `chemins_jeux.txt`, Enum `TypeModele`).

---

## 3. Pourquoi C++ pour les algorithmes ?

### 3.1 Raisons retenues

| Raison | Détail dans notre projet |
|--------|--------------------------|
| **Exigence du cours** | Les modèles du syllabus (linéaire, PMC, RBF, SVM/MSV) doivent être implémentés par le groupe, pas seulement appelés via sklearn |
| **Contrôle total** | On peut expliquer chaque boucle SGD, chaque activation PMC, chaque centre RBF à la soutenance |
| **Performance** | Entraînement sur ~900 exemples × 3072 features : acceptable en Python pour l'inférence, mais l'entraînement itératif (8000 pas max) est plus confortable en C++ optimisé (`-O3`, **OpenMP** multi-cœurs CPU — **pas de GPU**) |
| **Validation syllabus** | 12 cas de tests avec seuils précis — code C++ reproductible, indépendant de versions sklearn |

### 3.2 Où vit le C++

- Sources : `cpp_lib/src/*.cpp`, `cpp_lib/include/*.hpp`
- Binaires : `cpp_lib/build/ml_classif`, `ml_msv`, `ml_rbf`, `ml_pmc`, `ml_pmc_relu`, `ml_pmc_sigm`, `ml_custom`, `ml_runner`
- Compilation : `cpp_lib/build/Makefile` ou `.\cpp_lib\compiler_cpp.ps1` (CPU + OpenMP)

### 3.3 Ce que le C++ ne fait pas chez nous

- **Pas d'inférence image à chaque clic** : Python relit les CSV de poids (`api/cpp/inference.py`)
- **Pas d'interface graphique** : réservée au client PyQt5
- **Pas de partition train/test** : fait par Python (`api/services/partition_jeu.py` avec sklearn)

---

## 4. Pourquoi Python pour l'orchestration ?

### 4.1 Raisons retenues

| Rôle Python | Modules concernés |
|-------------|-------------------|
| Préparer les jeux (fusion CSV, indices) | `api/donnees/csv_fusion.py`, `api/services/dataset.py` |
| Lancer les binaires C++ | `api/cpp/lanceur_binaires.py` |
| Lire métriques et tracer | `api/cpp/resultats.py`, `cpp-python/graphiques/` |
| Inférence sur image | `api/images/vectorisation.py`, `api/cpp/inference.py` |
| API REST et client | `api/rest/app.py`, `client/facade_api.py` |
| Cas de tests et notebooks | `api/services/cas_de_tests.py`, `notebooks/` |

### 4.2 Pourquoi pas tout en C++ ?

- Manipulation de `.npy`, Pillow, matplotlib, FastAPI, PyQt5 : écosystème **Python** mature
- Itérations rapides sur l'API et l'UI pendant le projet
- sklearn autorisé pour partition et matrices de confusion (pas pour les algos principaux)

### 4.3 Pourquoi un dossier `api/` séparé de `client/` ?

**Décision :** la logique métier vit dans `api/`, le client n'est qu'une **façade** (UI **5 groupes** dans `fenetre_principale.py`).

**Avantages :**

- Le même code sert le client lourd, l'API REST (`lancer_api.py`, hors case UI), et les notebooks
- Validation via cas de tests C++ / notebooks (pas de livrable `tests/` obligatoire)
- Rendu 3 : démo client/serveur sans dupliquer le ML

**Alternative écartée :** tout mettre dans `client/` → duplication dès qu'on ajoute l'API ou un batch via `api.services.*`.

---

## 5. Pourquoi la passerelle CSV + subprocess ?

### 5.1 Mécanisme actuel

1. Python écrit `chemins_jeux.txt` + `fusion_genre.csv` / `fusion_mode.csv`
2. `subprocess.run([ml_runner.exe, dossier_jeu])` (`api/cpp/lanceur_binaires.py`)
3. C++ écrit dans `cpp-python/resultats/*.csv`
4. Python lit les CSV pour métriques, graphiques et inférence

### 5.2 Raisons de ce choix

| Avantage | Explication |
|----------|-------------|
| **Débogage simple** | On ouvre les CSV dans Excel ou un éditeur ; on relance un `.exe` à la main |
| **Découplage** | Le C++ ne dépend pas de la version Python |
| **Reproductibilité soutenance** | Démontrer `ml_classif.exe "datasets/cas de tests"` sans lancer tout le client |
| **Contrat stable** | Format documenté : `{prefixe}_metrics.csv`, `_poids.csv`, `_modele.csv` |

### 5.3 Alternative écartée : appeler le C++ à chaque inférence

**Envisagé :** recharger la DLL et prédire en C++ pour chaque image.

**Écarté parce que :**

- Latence subprocess/DLL à chaque clic utilisateur
- Duplication de la logique de prédiction (C++ entraînement + C++ inférence + Python inférence)
- Les poids CSV sont déjà sérialisés — recoder le forward en Python est court (`uno_contre_tous.py`, `pmc_inference.py`, etc.)

---

## 6. Cython / ctypes : optionnel, pas obligatoire

### 6.1 Ce qui existe

| Fichier | Rôle |
|---------|------|
| `cpp-python/ml_core.pyx` | Extension Cython vers `ml_core_bridge.cpp` |
| `cpp-python/setup.py` | Compilation de `ml_core.pyd` / `.so` |
| `cpp_lib/src/ml_core_bridge.cpp` | API C exportée |
| `api/cpp/ml_core_ctypes.py` | Chargement DLL alternative |
| `api/cpp/ml_core_entrainement.py` | Tente l'entraînement in-process avant subprocess |
| `api/cpp/pont_cpp.py` | Indique si le pont in-process est disponible |

### 6.2 Pourquoi optionnel

- Le projet **fonctionne entièrement** avec subprocess + CSV
- Cython ajoute une étape de compilation (`pip install -e cpp-python/`) et des problèmes de PATH DLL sous Windows
- Utile pour le **syllabus** (« C++ manipulé depuis Python ») mais pas bloquant pour la démo

### 6.3 Alternative écartée : Cython obligatoire partout

**Écarté :** complexité d'installation pour les correcteurs et coéquipiers ; le subprocess est plus robuste pour un rendu reproductible.

---

## 7. Pourquoi FastAPI pour l'API REST ?

### 7.1 Contexte

Rendu 3 du projet : architecture **client / serveur** avec upload d'images et entraînement distant.

**Fichiers :** `api/rest/app.py`, `lancer_api.py`, `client/facade_api.py` (`ClientApiHttp`). L’UI PyQt5 (**5 groupes**) n’a **pas** de case « Mode API REST » — la démo HTTP est manuelle.

### 7.2 Raisons du choix

| Critère | FastAPI | Flask (alternative) |
|---------|---------|-------------------|
| Validation des entrées | Pydantic (`RequeteChargerDataset`) | Manuel ou extension |
| Documentation auto | `/docs` OpenAPI | Flask-Swagger en plus |
| Upload async | `UploadFile` natif | Possible mais moins intégré |
| Typage | Annotations Python 3.11+ | Moins structuré |

### 7.3 Alternative écartée : pas d'API du tout

**Possible** pour le rendu 2 (client seul).

**Retenu pour rendu 3 :** montrer qu'on sait exposer le même métier (`api/services/`) via HTTP sans réécrire la logique.

### 7.4 Alternative écartée : gRPC ou WebSocket

**Écarté :** surdimensionné pour classifier une image ; REST + multipart suffit pour la soutenance.

---

## 8. Séparation des responsabilités par dossier

| Dossier | Responsabilité unique | Ne doit pas |
|---------|----------------------|-------------|
| `cpp_lib/` | Entraînement numérique (CPU + OpenMP), export CSV | Parser des JPEG, servir HTTP |
| `api/` | Orchestration (`api.services.*`), inférence, contrats données | Dessiner des widgets Qt |
| `cpp-python/` | Zone d'échange (resultats/, graphiques/) | Logique métier gameplay complexe |
| `client/` | UX en **5 groupes**, signaux boutons, threads UI | Implémenter un algorithme ML |
| `datasets/` | Données persistantes | Code exécutable métier |
| `notebooks/` | Démonstration et rapport interactif (flags `LANCER_*`) | Production |

> **Note :** il n’y a **pas** de dossier `scripts/` — l’automatisation (entraînement, pilote, cas de tests, meilleurs HP) passe par `api.services.entrainement`, `meilleurs_hyperparametres`, `pilot_gameplay`, `cas_de_tests`, `demo_cas_notebook`.

**Bénéfice soutenance :** on peut dire « l'algorithme est dans `cpp_lib` », « l'inférence image est dans `api/cpp/inference.py` », « l'UI est dans `client/` (5 groupes) » — frontières claires.

---

## 9. Deux cibles : genre et mode

### 9.1 Décision

Deux classifications distinctes sur la **même** image vectorisée :

- **Genre** : FPS, MOBA, RTS (`api/services/modeles_cible.py` → `ID_VERS_GENRE`)
- **Mode** : Solo, Multijoueur (`ID_VERS_MODE`)

### 9.2 Conséquence architecture

- CSV séparés après entraînement : `cpp-python/resultats/genre/` et `cpp-python/resultats/mode/`
- L'état client/serveur mémorise `cible` (`client/facade_api.py`, `api/rest/etat_serveur.py`)
- Profils d'hyperparamètres **distincts genre ≠ mode** : `docs/metriques/registre/meilleurs_hyperparametres.json` (bouton Entraîner → `executer_meilleur_profil`)

### 9.3 Alternative écartée : un seul modèle multi-sortie

**Écarté :** moins lisible pour comparer les algorithmes ; métriques et rapports plus confus à la soutenance. Des HP partagés genre/mode auraient aussi masqué les meilleurs réglages par cible.

---

## 10. Résolutions 32×32 et 64×64

### 10.1 Décision

- Vecteurs 32×32×3 = **3072** features ou 64×64×3 = **12288** features
- Fichier actif : `datasets/sujet/brute/.resolution_active`
- Pilote documenté : `datasets/sujet/pilot/comparatif_pilot_32_64.json`

### 10.2 Alternative écartée : 128×128 partout

**Écarté :** 49152 features → entraînement très lent, sur-apprentissage sur ~900 images, peu de gain visuel pour nos modèles linéaires/simples.

---

## 11. Cas de tests avant gameplay

### 11.1 Décision

Valider le C++ sur **12 jeux synthétiques** (`datasets/cas de tests/`) avant d'interpréter les scores sur les vraies images.

### 11.2 Alternative écartée : entraîner directement sur les screenshots

**Écarté :** si le score est mauvais, impossible de savoir si le bug vient du C++ ou du prétraitement image.

---

## 12. sklearn : où oui, où non

| Usage | Autorisé ? | Fichier |
|-------|------------|---------|
| Partition train/test 80/20 | Oui | `api/services/partition_jeu.py` |
| Matrice de confusion | Oui | `api/services/evaluation_jeu.py` |
| Entraînement SVM/PMC/RBF principal | **Non** (C++) | `cpp_lib/src/` |
| k-NN du cours | **Non** — notre k-NN est en C++ | `algorithme_personnalise.cpp` |

---

## 13. Synthèse des alternatives rejetées

| Alternative | Pourquoi rejetée |
|-------------|------------------|
| Tout sklearn | Non conforme au syllabus |
| Tout C++ (UI + API) | Pas de PyQt5/matplotlib/FastAPI natifs |
| Inférence C++ à chaque prédiction | Complexité sans gain (CSV déjà exportés) |
| Cython obligatoire | Installation fragile ; subprocess suffit |
| Flask seul | Moins de typage et docs auto que FastAPI |
| gRPC / microservices | Trop lourd pour un PA3 |
| Un seul modèle genre+mode | Métriques et explication moins claires |
| 128×128 systématique | Coût calcul + sur-apprentissage |
| Logique ML dans le client | Duplication avec API et `api.services.*` |
| Monolithe sans `api/` | Notebooks et rendu 3 plus difficiles |
| Dossier `scripts/` parallèle | Doublon avec les services — écarté ; tout passe par `api.services.*` |

---

## 14. Ce qu'on dirait à l'oral (30 secondes)

> « On a mis les algorithmes du cours en C++ (CPU + OpenMP) pour la performance et la soutenance, Python pour orchestrer les données et l'interface en 5 groupes, et on échange les modèles par CSV. Les meilleurs hyperparamètres sont distincts genre ≠ mode. L'inférence sur image reste en Python. FastAPI existe en option hors case UI ; Cython en option. »

---

## Références

- Architecture détaillée : `docs/01_Architecture.md`
- Évolutions code : `docs/09_EVOLUTIONS.md`
- Parcours complets : `docs/11_PARCOURS_COMPLETS.md`
- FAQ : `docs/10_FAQ.md`
- Client UI 5 groupes : `docs/05_CLIENT.md`
- HP genre ≠ mode : `docs/metriques/registre/meilleurs_hyperparametres.json`