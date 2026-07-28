# 06 — Jeux de données (`datasets/`)

> **Public visé :** étudiant. Ce document explique **où sont les données**, **comment elles sont organisées**, et **comment une image devient un CSV** que le C++ peut lire.

**Alignement code actuel :** pas de dossier `scripts/` (orchestration via `api.services.*`) ; client UI en **5 groupes** (`fenetre_principale.py`) ; hyperparamètres **distincts genre ≠ mode** (`docs/metriques/registre/meilleurs_hyperparametres.json`) ; pilote via `api.services.pilot_gameplay`.

---

## 1. Vue d’ensemble du dossier `datasets/`

```text
datasets/
├── sujet/                          # Jeu réel gameplay (screenshots)
│   ├── brute/                      # Images + vecteurs + CSV fusion
│   │   ├── FPS/ Solo/ …           # Arborescence genre / mode
│   │   ├── MOBA/ …
│   │   ├── RTS/ …
│   │   ├── vecteurs/
│   │   │   ├── 32/                 # X_32.npy, y_genre_32.npy, …
│   │   │   └── 64/                 # X_64.npy, …
│   │   ├── fusion_genre.csv
│   │   ├── fusion_mode.csv
│   │   ├── chemins_jeux.txt
│   │   ├── indices_train.npy       # partition 80/20
│   │   ├── indices_test.npy
│   │   └── .resolution_active      # 32 ou 64
│   ├── pilot/                      # Sous-ensemble pilote (~10 %)
│   └── scripts_image_vers_vecteurs/
│       ├── redimensionner_image.py
│       └── vectoriser_images.py
└── cas de tests/                   # 12 jeux synthétiques (validation C++)
    ├── cl_synth_simple_cpp.csv
    ├── … (11 autres CSV)
    ├── chemins_jeux.txt
    ├── index_cas_de_tests.json
    └── 1/ … 12/                    # Métriques archivées par cas
```

**Deux mondes distincts :**

| Dossier | But | Taille typique |
|---------|-----|----------------|
| `sujet/brute/` | Classifier de **vrais screenshots** FPS/MOBA/RTS | Centaines d’images → vecteurs 3072 ou 12288 |
| `cas de tests/` | **Vérifier** le C++ sur données du cours (XOR, croix, régression…) | 12 CSV petits, reproductibles |

---

## 2. Jeu gameplay : structure `sujet/brute/`

### 2.1 Arborescence des images

Les étiquettes viennent du **chemin du fichier**, pas d’un fichier annexe :

```text
datasets/sujet/brute/FPS/Solo/mon_jeu.jpg   →  genre=FPS (0), mode=Solo (0)
datasets/sujet/brute/MOBA/Multijoueur/x.png →  genre=MOBA (1), mode=Multijoueur (1)
```

Mapping défini dans `api/images/vectorisation_sujet.py` :

- **Genre :** FPS=0, MOBA=1, RTS=2 (TPS compte comme RTS)
- **Mode :** Solo=0, Multijoueur=1

### 2.2 Fichiers NumPy : `X_32.npy` et variantes

Après vectorisation, chaque résolution a son sous-dossier :

```text
datasets/sujet/brute/vecteurs/32/
    X_32.npy           # matrice (N, 3072) — N images, pixels aplatis
    y_genre_32.npy     # vecteur (N,) — ids 0/1/2
    y_mode_32.npy      # vecteur (N,) — ids 0/1
    X.npy              # copie canonique normalisée 0–1 (compatibilité pipeline)
    y_genre.npy
    y_mode.npy
```

**Dimensions :**

| Résolution | Pixels | Descripteurs (×3 canaux RGB) |
|------------|--------|------------------------------|
| 32×32 | 1024 | **3072** |
| 64×64 | 4096 | **12288** |

Le fichier `.resolution_active` (une ligne : `32` ou `64`) indique quelle version le client et l’API utilisent.

**Pourquoi `X_32.npy` ?** Le suffixe `_32` désigne le jeu **complet** consolidé ; `X.npy` dans le même dossier est une **copie dérivée** pour le pipeline C++ (`api/services/resolution_gameplay.py`).

---

## 3. Partition train / test (80 / 20)

Implémentée dans `api/services/partition_jeu.py`.

### 3.1 Principe

- **80 %** des échantillons → entraînement (`indices_train.npy`)
- **20 %** → test (`indices_test.npy`)
- **Stratification** : chaque classe (FPS, MOBA, RTS) garde la même proportion dans train et test
- **Graine fixe** `42` pour reproduire le même découpage

```python
FRACTION_APPRENTISSAGE_DEFAUT = 0.8
train, test = train_test_split(indices, train_size=0.8, stratify=y, random_state=42)
```

### 3.2 Où c’est utilisé

1. **Fusion CSV** : seuls les indices **train** entrent dans `fusion_genre.csv` / `fusion_mode.csv` pour l’entraînement C++.
2. **Bouton « Tester sur le jeu de test »** du client : évalue les modèles sur les indices **test** (`api/services/evaluation_jeu.py`).

### 3.3 Mode pilote (10 %)

Pour des essais rapides, un sous-ensemble **pilote** existe (`indices_pilot_train.npy`). En phase pilote, 100 % du sous-ensemble sert à l’entraînement (pas de test).

**Orchestration :** `api.services.pilot_gameplay` — `charger_comparatif()` / `executer_pilot_complet()`. JSON principal : `datasets/sujet/pilot/comparatif_pilot_32_64.json`, avec repli éventuel sous `docs/metriques/pilot/`. Pas de scripts CLI dédiés.

---

## 4. Format `chemins_jeux.txt`

Fichier **obligatoire** dans le dossier passé au binaire C++. Il indique **quel CSV** lire pour chaque algorithme.

### 4.1 Syntaxe

```text
# genere par api.donnees.chemins_jeux

classification_binaire=fusion_genre.csv
regression_diabetes=fusion_genre.csv
rbf_regression=fusion_genre.csv
pmc_tanh_iris_2d=fusion_genre.csv
algorithme_personnalise=fusion_genre.csv
```

- Une ligne = `cle=fichier.csv`
- Lignes `# …` = commentaires (ignorées)
- Les **clés** sont fixes (`api/donnees/chemins_jeux.py`, constante `CLES_STANDARD`)

### 4.2 Gameplay vs cas de tests

| Contexte | Valeurs typiques |
|----------|------------------|
| `sujet/brute/` (gameplay) | Toutes les clés → `fusion_genre.csv` ou `fusion_mode.csv` |
| `cas de tests/` | Chaque cas pointe vers **son** CSV synthétique (ex. `cl_synth_xor_cpp.csv`) |

Le binaire lit la clé qui correspond à son algorithme (ex. `ml_classif` → `classification_binaire`).

---

## 5. Fusion CSV : `fusion_genre.csv` / `fusion_mode.csv`

Générées par `api/donnees/csv_fusion.py`.

### 5.1 Contenu

Chaque **ligne** = un échantillon d’entraînement :

```text
[descripteur_1, descripteur_2, …, descripteur_D, cible_1, cible_2, …]
```

- Colonnes 0…D−1 : pixels normalisés **0–1**
- Colonnes suivantes : cibles encodées pour le C++

### 5.2 Encodage des cibles

| Cible | Encodage |
|-------|----------|
| **Genre** (3 classes) | 3 colonnes one-hot en **±1** (FPS/MOBA/RTS) |
| **Mode** (binaire) | 1 colonne : +1 ou −1 |

Fonction : `encoder_cibles()` dans `csv_fusion.py`.

### 5.3 Synchronisation

` synchroniser_fusions(dossier, cible="genre", indices_entrainement=train)` :

1. Charge `X` et `y_*` depuis `vecteurs/<resolution>/`
2. Filtre sur les indices train
3. Écrit `fusion_genre.csv` ou `fusion_mode.csv`
4. Régénère `chemins_jeux.txt`

**Appelée automatiquement** avant chaque entraînement (`api/services/entrainement.py`).

---

## 6. Pipeline de vectorisation (image → vecteur)

### 6.1 Schéma global

```text
Image JPG/PNG (dossier FPS/MOBA/RTS/…)
        │
        ▼
redimensionner_image.py  (padding centré, LANCZOS)
        │
        ▼
Image N×N RGB (32 ou 64)
        │
        ▼
Aplatissement + division par 255
        │
        ▼
Vecteur numpy longueur N²×3
        │
        ▼
Sauvegarde X_32.npy / y_genre_32.npy / y_mode_32.npy
        │
        ▼
Partition 80/20 → fusion CSV → chemins_jeux.txt
```

### 6.2 Scripts du sujet

Emplacement : `datasets/sujet/scripts_image_vers_vecteurs/`

#### `redimensionner_image.py`

- `taille_cible(resolution)` → `(N, N)`
- `redimensionner_avec_padding(image, taille)` :
  - conserve le ratio ;
  - ajoute des bandes noires ;
  - centre l’image sur un canvas N×N.

**Contrat du sujet** : même comportement que demandé dans l’énoncé.

#### `vectoriser_images.py`

Script **batch** à lancer une fois (ou après ajout d’images) :

```bash
python datasets/sujet/scripts_image_vers_vecteurs/vectoriser_images.py --resolution 32
python datasets/sujet/scripts_image_vers_vecteurs/vectoriser_images.py --resolution 64
```

Étapes internes :

1. Parcourt récursivement les images (`EXTENSIONS_IMAGE` dans `api/config.py`)
2. Pour chaque image : `image_vers_vecteur_sujet` + `etiquettes_depuis_chemin`
3. Sauve `vecteurs/<res>/X.npy`, `y_genre.npy`, `y_mode.npy`
4. Crée partition + fusions + `chemins_jeux.txt`

### 6.3 Chemin runtime (client / API)

À l’inférence, le code n’appelle pas directement le script batch : il passe par :

- `api/images/vectorisation_sujet.py` → charge dynamiquement le module sujet
- `api/images/vectorisation.py` → façade `image_vers_vecteur_ml(chemin, resolution=…)`

---

## 7. Les 12 cas de tests (CSV)

Définis dans `cpp-python/outils/lancer_cas_de_tests.py` :

| N° | Identifiant | Fichier CSV | Type principal |
|----|-------------|-------------|----------------|
| 1 | cl_synth_simple | `cl_synth_simple_cpp.csv` | Classification linéaire simple |
| 2 | cl_synth_multi | `cl_synth_multi_cpp.csv` | Multi-classes |
| 3 | cl_synth_xor_classif | `cl_synth_xor_cpp.csv` | XOR (non linéairement séparable) |
| 4 | pmc_xor | `pmc_xor_cpp.csv` | XOR pour PMC |
| 5 | cl_synth_cross | `cl_synth_cross_cpp.csv` | Croix |
| 6 | mc_lineaire | `mc_lineaire_cpp.csv` | Multi-classes linéaire |
| 7 | mc_cross | `mc_cross_cpp.csv` | Croix multi-classes |
| 8 | reg_synth_lin1d | `reg_synth_lin1d_cpp.csv` | Régression 1D linéaire |
| 9 | reg_synth_nonlin2d | `reg_synth_nonlin2d_cpp.csv` | Régression 2D non linéaire |
| 10 | reg_synth_3dlin | `reg_synth_3dlin_cpp.csv` | Régression 3D linéaire |
| 11 | reg_synth_3dtricky | `reg_synth_3dtricky_cpp.csv` | Régression 3D piège |
| 12 | reg_synth_3dnonlin | `reg_synth_3dnonlin_cpp.csv` | Régression 3D non linéaire |

**Emplacement :** `datasets/cas de tests/*.csv`

### 7.1 Exécution

Depuis le client (UI **5 groupes**) : source **Cas de tests** + bouton **Entraîner** → `api.services.cas_de_tests`.  
Ou directement : `api.services.cas_de_tests.executer_tous_cas_de_tests()`, ou binaire `ml_runner` avec `chemins_jeux.txt` pointant vers le CSV du cas.

Pour chaque cas :

1. Écrit `chemins_jeux.txt` (toutes les clés → le CSV du cas)
2. Lance `cpp_lib/build/ml_runner` sur `datasets/cas de tests/`
3. Lit les métriques dans `cpp-python/resultats/`
4. Archive dans `datasets/cas de tests/<n>/donnees/metriques.json`

### 7.2 Chargement dans le client

Source **Cas de tests** (groupe Données, UI 5 groupes)  
→ `api/services/chargement.py` détecte le dossier et appelle `assurer_chemins_cas_tests()`.

---

## 8. Chargement côté application

Le client (`fenetre_principale.py`) organise le flux en **5 groupes**. Le groupe **Données** propose trois sources (plus de combo Brut/Traité ni combo résolution dédié) :

| Source UI | Comportement |
|-----------|--------------|
| **Jeu du projet** (`sujet/brute`) | Vérifie `vecteurs/32` ou `64`, synchronise fusions |
| **Importer un dossier** | Charge un dossier choisi (fusions / CSV selon contenu) |
| **Cas de tests** | Pointe `datasets/cas de tests/`, pas de vectorisation gameplay |

L’entraînement gameplay passe par **Entraîner** → `executer_meilleur_profil` (profils **HP distincts genre ≠ mode** dans `docs/metriques/registre/meilleurs_hyperparametres.json`).

---

## 9. Fichiers générés vs versionnés

| Fichier | Souvent généré ? | Rôle |
|---------|------------------|------|
| `vecteurs/*/*.npy` | Oui | Matrices d’entraînement |
| `fusion_*.csv` | Oui | Entrée directe du C++ |
| `chemins_jeux.txt` | Oui | Table de routage CSV |
| `indices_train/test.npy` | Oui | Partition |
| `.resolution_active` | Oui | Résolution courante |
| CSV cas de tests | Non (fournis) | Jeux de validation |

---

## 10. Erreurs fréquentes (pédagogie)

| Symptôme | Cause probable | Solution |
|----------|----------------|----------|
| « Aucun dataset chargé » | Pas de `X_32.npy` / `X_64.npy` | Lancer `vectoriser_images.py` |
| « Vecteur obsolète (3072 ≠ 12288) » | Résolution changée sans recharger l’image | Rouvrir l’image après changement 32↔64 |
| Entraînement C++ échoue | `chemins_jeux.txt` absent ou CSV manquant | Recharger le dataset brut |
| Cas de test : mauvaises métriques | Anciens résultats dans `cpp-python/resultats/` | Relancer cas de tests (dossier vidé automatiquement) |

---

## 11. Références code

| Sujet | Fichier |
|-------|---------|
| Pipeline dataset | `api/services/dataset.py` |
| Partition 80/20 | `api/services/partition_jeu.py` |
| Fusion CSV | `api/donnees/csv_fusion.py` |
| chemins_jeux.txt | `api/donnees/chemins_jeux.py` |
| Résolution 32/64 | `api/services/resolution_gameplay.py` |
| Vectorisation | `api/images/vectorisation_sujet.py` |
| 12 cas | `api/services/cas_de_tests.py` (+ `cpp-python/outils/lancer_cas_de_tests.py`) |
| Script batch sujet | `datasets/sujet/scripts_image_vers_vecteurs/vectoriser_images.py` |
| Pilote 10 % | `api/services/pilot_gameplay.py` |
| HP genre ≠ mode | `docs/metriques/registre/meilleurs_hyperparametres.json` |

Voir aussi : `docs/07_ALGORITHMES.md` (comment le C++ lit les CSV) et `docs/05_CLIENT.md` (UI 5 groupes).
