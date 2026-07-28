# Documentation C++ — `cpp_lib/`

**Projet annuel 3 — Big Data & Machine Learning**  
**Groupe :** Mathis De Castro, Rayane Belkassi, Axel Josse

Ce document décrit en détail la bibliothèque C++ du projet : structure des fichiers, algorithmes implémentés, orchestration via `lancer_taches`, sorties CSV, et procédure pour ajouter un nouvel algorithme.

---

## Table des matières

1. [Rôle du dossier cpp_lib](#1-rôle-du-dossier-cpp_lib)
2. [Arborescence complète](#2-arborescence-complète)
3. [Compilation](#3-compilation)
4. [Contrat d'entrée : chemins_jeux.txt](#4-contrat-dentrée--chemins_jeuxtxt)
5. [Utilitaires CSV](#5-utilitaires-csv)
6. [Classe NaiveMLP (PMC)](#6-classe-naivemlp-pmc)
7. [Chaque algorithme](#7-chaque-algorithme)
8. [lancer_taches — orchestrateur](#8-lancer_taches--orchestrateur)
9. [Trace ml_runner](#9-trace-ml_runner)
10. [gameplay_cycle_tuning.hpp](#10-gameplay_cycle_tuninghpp)
11. [Sorties CSV](#11-sorties-csv)
12. [ml_core_bridge — pont Python](#12-ml_core_bridge--pont-python)
13. [Comment ajouter un nouvel algorithme](#13-comment-ajouter-un-nouvel-algorithme)

---

## 1. Rôle du dossier cpp_lib

Le cours exige que les algorithmes de machine learning soient implémentés **en C++**, pas uniquement via des bibliothèques Python. Le dossier `cpp_lib/` contient :

- Les **implémentations** des algorithmes (`src/`, `include/`)
- Les **points d'entrée** exécutables (`tools/ml_*.cpp`)
- Le **Makefile** et le script de compilation

Python ne réimplémente pas l'entraînement : il **lance** les binaires compilés et **lit** les CSV produits. L'orchestration batch / UI passe par `api.services.entrainement` et `api.services.meilleurs_hyperparametres` (profils **genre ≠ mode**) ; le client UI (5 groupes) appelle `executer_meilleur_profil`.

Les binaires tournent en **CPU + OpenMP** (`-fopenmp` dans le Makefile) — **pas de GPU**.

```
Python (api/cpp/lanceur_binaires.py)
        │
        │ subprocess (CPU / OpenMP)
        ▼
cpp_lib/build/ml_classif.exe  datasets/sujet/brute
        │
        │ lit chemins_jeux.txt + fusion_genre.csv
        ▼
cpp-python/resultats/classification_lineaire_*.csv
        │
        │ lecture
        ▼
Python (api/cpp/resultats.py, inference.py)
```

---

## 2. Arborescence complète

```
cpp_lib/
├── compiler_cpp.ps1              # Script PowerShell de compilation
├── build/
│   └── Makefile                  # Build GNU make
├── include/                      # 12 en-têtes .hpp
│   ├── algorithme_personnalise.hpp
│   ├── classification_lineaire.hpp
│   ├── gameplay_cycle_tuning.hpp
│   ├── lancer_pmc.hpp
│   ├── lancer_pmc_commun.hpp
│   ├── lancer_taches.hpp
│   ├── ml_core_bridge.hpp
│   ├── msv.hpp
│   ├── pmc.hpp
│   ├── rbf.hpp
│   ├── regression_lineaire.hpp
│   └── utilitaires_csv.hpp
├── src/                          # 14 fichiers .cpp
│   ├── algorithme_personnalise.cpp
│   ├── classification_lineaire.cpp
│   ├── lancer_pmc_relu.cpp       # stub (non compilé)
│   ├── lancer_pmc_sigm.cpp         # stub (non compilé)
│   ├── lancer_pmc_tanh.cpp         # stub (non compilé)
│   ├── lancer_taches.cpp           # ~970 lignes — orchestrateur
│   ├── ml_core_bridge.cpp
│   ├── msv.cpp
│   ├── pmc_relu.cpp
│   ├── pmc_sigm.cpp
│   ├── pmc_tanh.cpp
│   ├── rbf.cpp
│   ├── regression_lineaire.cpp
│   └── utilitaires_csv.cpp
└── tools/                        # 10 fichiers
    ├── ml_classif.cpp
    ├── ml_custom.cpp
    ├── ml_msv.cpp
    ├── ml_pmc.cpp
    ├── ml_pmc_relu.cpp
    ├── ml_pmc_sigm.cpp
    ├── ml_rbf.cpp
    ├── ml_regression.cpp
    ├── ml_runner.cpp
    └── outil_main.hpp
```

**Total : ~38 fichiers source.**

---

## 3. Compilation

### 3.1 Script PowerShell

**Fichier :** `cpp_lib/compiler_cpp.ps1`

À lancer **hors notebooks** (terminal / CI). Détecte `g++` et `make` (MSYS2 UCRT64 ou MinGW64), compile la bibliothèque statique `libml.a`, produit 9 binaires dans `cpp_lib/build/`, et compile optionnellement `ml_core.dll` / l'extension Cython.

Les flags OpenMP (`OMPFLAGS = -fopenmp` dans `cpp_lib/build/Makefile`) activent le parallélisme **CPU** (ex. boucles PMC). Aucune cible CUDA / GPU.

**Commande :**

```powershell
.\cpp_lib\compiler_cpp.ps1
```

> Après un changement de profil HP (`api.services.meilleurs_hyperparametres.appliquer_profil_et_compiler`), le tuning C++ (`gameplay_cycle_tuning.hpp`) est régénéré puis le binaire concerné est recompilé — profils distincts selon la cible genre ou mode.
### 3.2 Makefile

**Fichier :** `cpp_lib/build/Makefile`

| Cible | Produit |
|-------|---------|
| `libml.a` | Bibliothèque statique (tous les algos sauf PMC dupliqués) |
| `ml_classif` | Classification linéaire |
| `ml_regression` | Régression linéaire |
| `ml_msv` | SVM (MSV) |
| `ml_rbf` | RBF |
| `ml_pmc` | PMC tanh (lié à `pmc_tanh.o`) |
| `ml_pmc_relu` | PMC ReLU (lié à `pmc_relu.o`) |
| `ml_pmc_sigm` | PMC sigmoïde (lié à `pmc_sigm.o`) |
| `ml_custom` | k-NN personnalisé |
| `ml_runner` | Tous les algorithmes |
| `ml_core.dll` / `libml_core.so` | Pont ctypes/Cython |

> **Point pédagogique :** chaque variante PMC est un binaire séparé car l'activation (tanh, ReLU, sigmoïde) est compilée dans un seul `.o` à la fois. On ne peut pas lier les trois variantes dans un même exécutable sans conflit de symboles.

### 3.3 Usage CLI commun

Tous les binaires `ml_*` (sauf `ml_runner` qui appelle les autres) partagent la même interface :

```
ml_<nom>.exe <dossier_jeu>
```

Où `<dossier_jeu>` contient `chemins_jeux.txt` et les CSV référencés.

**Helpers CLI** (`tools/outil_main.hpp`) :

```cpp
int code_depuis_args(int argc, char** argv);  // vérifie argc >= 2
std::filesystem::path dossier_jeu_depuis_args(int argc, char** argv);  // argv[1]
```

---

## 4. Contrat d'entrée : chemins_jeux.txt

### 4.1 Format

Fichier texte dans le dossier jeu :

```
# genere par api.donnees.chemins_jeux
classification_binaire=fusion_genre.csv
regression_diabetes=fusion_genre.csv
rbf_regression=fusion_genre.csv
pmc_tanh_iris_2d=fusion_genre.csv
algorithme_personnalise=fusion_genre.csv
```

### 4.2 Clés standard

| Clé | Algorithme(s) C++ |
|-----|-------------------|
| `classification_binaire` | Classification linéaire, MSV |
| `regression_diabetes` | Régression linéaire |
| `rbf_regression` | RBF |
| `pmc_tanh_iris_2d` | PMC tanh, ReLU, sigmoïde |
| `algorithme_personnalise` | k-NN |

### 4.3 Lecture côté C++

**Fichier :** `cpp_lib/src/utilitaires_csv.cpp`

| Fonction | Rôle |
|----------|------|
| `lire_chemins_jeux(chemin_fichier)` | Parse le mapping clé → nom CSV |
| `resoudre_chemin_csv(dossier_jeu, cle)` | Retourne le chemin absolu du CSV |

**Fichier :** `cpp_lib/include/utilitaires_csv.hpp`

```cpp
struct JeuCsv {
    std::vector<std::vector<double>> X;  // features
    std::vector<std::vector<double>> Y;  // cibles encodées
    std::size_t nb_features;
    std::size_t nb_exemples;
    std::size_t nb_sorties;
};
```

---

## 5. Utilitaires CSV

**Fichiers :** `include/utilitaires_csv.hpp`, `src/utilitaires_csv.cpp`

### 5.1 Lecture

| Fonction | Description |
|----------|-------------|
| `lire_csv_jeu(chemin)` | Charge un CSV en struct `JeuCsv` |
| `lire_chemins_jeux(chemin)` | Parse chemins_jeux.txt |
| `resoudre_chemin_csv(dossier, cle)` | Résout une clé vers un fichier |

### 5.2 Écriture

| Fonction | Fichier produit |
|----------|-----------------|
| `ecrire_courbe_csv(rep, prefixe, courbe)` | `{prefixe}_courbe.csv` |
| `ecrire_poids_csv(rep, prefixe, poids)` | `{prefixe}_poids.csv` |
| `ecrire_poids_ovr_csv(rep, prefixe, poids_ovr)` | `{prefixe}_ovr_poids.csv` |
| `ecrire_metrics_csv(rep, prefixe, metriques)` | `{prefixe}_metrics.csv` |
| `ecrire_parametres_csv(rep, prefixe, params)` | `{prefixe}_parametres.csv` |
| `ecrire_modele_pmc_csv(rep, prefixe, mlp)` | `{prefixe}_modele.csv` |
| `ecrire_modele_rbf_csv(rep, prefixe, modele)` | `{prefixe}_modele.csv` |
| `ecrire_modele_knn_csv(rep, prefixe, modele)` | `{prefixe}_modele.csv` |
| `ecrire_points_regression_csv(...)` | `{prefixe}_points.csv` |
| `ecrire_points_pmc_csv(...)` | `{prefixe}_points.csv` |

### 5.3 Répertoire de sortie

```cpp
std::filesystem::path repertoire_resultats();
// → cpp-python/resultats/ (relatif à la racine projet)
```

---

## 6. Classe NaiveMLP (PMC)

### 6.1 Déclaration

**Fichier :** `cpp_lib/include/pmc.hpp`

```cpp
class NaiveMLP {
public:
    explicit NaiveMLP(
        const std::vector<std::size_t>& npl,
        unsigned graine_init = 42u);

    void propager(const std::vector<double>& entree, bool classification);
    std::vector<double> predire(const std::vector<double>& entree, bool classification);

    void entrainer(
        const std::vector<std::vector<double>>& entrees,
        const std::vector<std::vector<double>>& sorties_attendues,
        std::size_t pas_entrainement,
        double taux_apprentissage,
        bool classification);

    const std::vector<std::size_t>& tailles_couches() const;
    const std::vector<std::vector<std::vector<double>>>& poids() const;

private:
    std::vector<std::size_t> d_;           // tailles des couches
    std::size_t L_;                          // nb couches pondérées
    std::vector<std::vector<std::vector<double>>> W_;  // poids (biais indice 0)
    std::vector<std::vector<double>> X_;     // activations post-non-linéarité
    std::vector<std::vector<double>> Z_;     // pré-activations (critique pour ReLU)
    std::vector<std::vector<double>> deltas_; // erreurs rétropropagation
};
```

### 6.2 Principe pédagogique

Le PMC (Perceptron Multi-Couches) est un réseau de neurones entraîné par **rétropropagation du gradient** avec descente stochastique (un exemple aléatoire par pas).

```
Entrée x ──► Couche 1 ──► f(z) ──► Couche 2 ──► … ──► Sortie y
                W_1         tanh/ReLU/sigm
```

- `npl` définit l'architecture : `[nb_features, neurones_caches, nb_sorties]`
- Init des poids : uniforme [-1, 1], biais à 0
- Sortie : linéaire (pas de sigmoïde en dernière couche)

### 6.3 Trois variantes d'activation

Chaque variante est dans un fichier `.cpp` séparé (une seule liée par binaire) :

| Fichier | Activation cachée | Dérivée |
|---------|-------------------|---------|
| `pmc_tanh.cpp` | `tanh(z)` | `1 - tanh²(z)` |
| `pmc_relu.cpp` | `max(0, z)` | indicatrice z > 0 (via `Z_`) |
| `pmc_sigm.cpp` | `1/(1+e^(-z))` | sigmoïde × (1 - sigmoïde) |

### 6.4 Démos PMC

**Fichier :** `cpp_lib/include/lancer_pmc_commun.hpp`

Contient l'implémentation inline complète :

| Fonction | Rôle |
|----------|------|
| `detail_pmc::demo_pmc_generique(...)` | Entraînement multi-essais avec early stopping |
| `demo_pmc_tanh(rep, csv, prefixe)` | Wrapper tanh |
| `demo_pmc_relu(rep, csv, prefixe)` | Wrapper ReLU |
| `demo_pmc_sigm(rep, csv, prefixe)` | Wrapper sigmoïde |

Hyperparamètres adaptés via `tuning_gameplay_cycle()` pour le dataset gameplay.

---

## 7. Chaque algorithme

### 7.1 Classification linéaire

**Fichiers :** `include/classification_lineaire.hpp`, `src/classification_lineaire.cpp`  
**Binaire :** `ml_classif`  
**Clé chemins_jeux :** `classification_binaire`

| Fonction | Description |
|----------|-------------|
| `entrainer_classification_lineaire(X, Y, pas, lr, lambda_l2)` | Perceptron linéaire SGD, labels ±1 |
| `prediction_classification_lineaire(x, poids)` | Score linéaire |
| `evaluer_taux_erreur(X, Y, poids)` | Précision sur jeu |

**Principe :** séparateur linéaire appris par descente de gradient. Pour multi-classes (genre : 3 classes), mode **One-Vs-Rest (OVR)** : un classifieur binaire par classe.

**Démo :** `demo_classification_lineaire(rep, csv)` dans `lancer_taches.cpp`

---

### 7.2 Régression linéaire

**Fichiers :** `include/regression_lineaire.hpp`, `src/regression_lineaire.cpp`  
**Binaire :** `ml_regression`  
**Clé chemins_jeux :** `regression_diabetes`

| Fonction | Description |
|----------|-------------|
| `entrainer_regression_lineaire(X, y, pas, lr)` | MSE par descente de gradient |
| `prediction_regression_lineaire(x, poids)` | Valeur prédite |
| `ajouter_biais(X)` | Ajoute colonne de 1 |
| `evaluer_regression_lineaire(X, y, poids)` | MSE |

**Note :** sur le dataset gameplay, la régression linéaire utilise le même CSV que la classification (fusion_genre.csv) — c'est un héritage du contrat syllabus où la clé `regression_diabetes` pointe vers un CSV de régression sur les cas de tests.

**Démo :** `demo_regression_lineaire(rep, csv)`

---

### 7.3 MSV (SVM linéaire primal)

**Fichiers :** `include/msv.hpp`, `src/msv.cpp`  
**Binaire :** `ml_msv`  
**Clé chemins_jeux :** `classification_binaire`

| Fonction | Description |
|----------|-------------|
| `entrainer_msv_sgd(X, Y, pas, lr, lambda)` | SVM hinge loss + SGD primal |
| `prediction_msv(x, poids)` | Score de marge |
| `evaluer_precision_msv(X, Y, poids)` | Précision |

**Principe :** maximise la marge entre classes via loss hinge. Régularisation L2 contrôlée par `lambda_msv_adaptatif()` (modulé par `GameplayCycleTuning`).

**Démo :** `demo_msv(rep, csv)`

---

### 7.4 RBF (Radial Basis Function)

**Fichiers :** `include/rbf.hpp`, `src/rbf.cpp`  
**Binaire :** `ml_rbf`  
**Clé chemins_jeux :** `rbf_regression`

| Fonction / struct | Description |
|-------------------|-------------|
| `EntrainementRBF` | Struct résultat (centres, sigma, poids) |
| `entrainer_rbf(X, y, k, sigma)` | k-means centres + régression linéaire sur Φ |
| `prediction_rbf(x, modele)` | Somme des RBF gaussiennes |
| k-means interne | Sélection des centres |

**Principe :** transforme l'espace d'entrée en features RBF (Gaussiennes centrées), puis régression linéaire sur ces features. Adapté aux frontières non linéaires.

**Démo :** `demo_rbf(rep, csv)`

---

### 7.5 Algorithme personnalisé (k-NN)

**Fichiers :** `include/algorithme_personnalise.hpp`, `src/algorithme_personnalise.cpp`  
**Binaire :** `ml_custom`  
**Clé chemins_jeux :** `algorithme_personnalise`  
**Config JSON :** `algorithmes/algorithme.json`

| Fonction / struct | Description |
|-------------------|-------------|
| `ModeleKnn` | Struct : k, X_train, y_train |
| `predire_knn(x, modele)` | Vote majoritaire k voisins |
| `choisir_k_optimal(X, y)` | Leave-one-out pour sélectionner k |
| `demo_algorithme_personnalise(rep, csv)` | Entraînement + écriture modèle |
| `ecrire_modele_knn_csv(...)` | Sérialise le modèle |

**Principe :** algorithme non paramétrique — mémorise les exemples d'entraînement, prédit par vote des k plus proches voisins (distance euclidienne). k optimal choisi par validation leave-one-out.

**Inférence Python :** `api/cpp/knn_inference.py` → `predire_knn_simple()`

---

### 7.6 Tableau récapitulatif binaires

| Binaire | Source tools/ | Fonction demo | Préfixe CSV |
|---------|---------------|---------------|-------------|
| `ml_classif` | `ml_classif.cpp` | `demo_classification_lineaire` | `classification_lineaire` |
| `ml_regression` | `ml_regression.cpp` | `demo_regression_lineaire` | `regression_lineaire` |
| `ml_msv` | `ml_msv.cpp` | `demo_msv` | `msv` |
| `ml_rbf` | `ml_rbf.cpp` | `demo_rbf` | `rbf` |
| `ml_pmc` | `ml_pmc.cpp` | `demo_pmc_tanh` | `pmc_tanh` |
| `ml_pmc_relu` | `ml_pmc_relu.cpp` | `demo_pmc_relu` | `pmc_relu` |
| `ml_pmc_sigm` | `ml_pmc_sigm.cpp` | `demo_pmc_sigm` | `pmc_sigm` |
| `ml_custom` | `ml_custom.cpp` | `demo_algorithme_personnalise` | `algorithme_personnalise` |
| `ml_runner` | `ml_runner.cpp` | `executer_toutes_les_taches` | tous |

---

## 8. lancer_taches — orchestrateur

### 8.1 Fichiers

- **Header :** `cpp_lib/include/lancer_taches.hpp`
- **Implémentation :** `cpp_lib/src/lancer_taches.cpp` (~970 lignes)

### 8.2 Fonctions publiques

```cpp
int executer_toutes_les_taches(const std::filesystem::path& dossier_jeu);

int demo_classification_lineaire(rep, csv);
int demo_msv(rep, csv);
int demo_regression_lineaire(rep, csv);
int demo_rbf(rep, csv);
int demo_algorithme_personnalise(rep, csv);

int executer_binaire_local(nom_binaire, dossier_jeu);
```

### 8.3 Fonctions internes (namespace anonyme)

| Fonction | Rôle |
|----------|------|
| `max_pas_adaptatif(nb_ex, nb_features)` | Limite epochs sur gros jeux |
| `norme_deplacement(poids_avant, poids_apres)` | Mesure changement poids |
| `colonne_unique(Y, idx)` | Extrait colonne cible |
| `mediane(valeurs)` | Médiane pour heuristiques |
| `classe_depuis_one_hot(Y_row)` | Décode one-hot ±1 |
| `labels_pour_classif(jeu)` | Prépare labels classification |
| `cibles_regression(jeu)` | Prépare cibles régression |
| `apprentissage_adaptatif(...)` | Boucle SGD avec early stopping |
| `est_gameplay_hd_petit(nb_features, nb_ex)` | Détecte jeu gameplay HD petit |
| `normaliser_jeu_si_requis(jeu, tuning)` | Normalisation L2 optionnelle |
| `lambda_l2_adaptatif(...)` | Lambda L2 selon tuning |
| `sigma_rbf_adaptatif(...)` | Sigma RBF selon tuning |
| `lambda_msv_adaptatif(...)` | Lambda MSV selon tuning |
| `entrainer_classif_ovr(jeu, ...)` | One-vs-rest multi-classes |
| `precision_ovr(...)` | Évalue précision OVR |
| `peut_arreter_stagnation(...)` | Early stopping sur poids |

### 8.4 Constantes d'entraînement

```cpp
constexpr std::size_t kMaxPas = 8000;
constexpr std::size_t kPatience = 80;
constexpr double kEpsPerte = 1e-6;
constexpr double kEpsPoids = 1e-7;
```

Arrêt anticipé si la perte stagne ou si le déplacement des poids devient négligeable.

### 8.5 `executer_toutes_les_taches` — séquence

```
executer_toutes_les_taches(dossier_jeu)
  │
  ├── repertoire_resultats() → cpp-python/resultats/
  │
  ├── resoudre_chemin_csv(dossier, "classification_binaire")
  │     → demo_classification_lineaire(rep, csv)
  │
  ├── resoudre_chemin_csv(dossier, "classification_binaire")
  │     → demo_msv(rep, csv)   [même CSV, algorithme différent]
  │
  ├── resoudre_chemin_csv(dossier, "regression_diabetes")
  │     → demo_regression_lineaire(rep, csv)
  │
  ├── resoudre_chemin_csv(dossier, "rbf_regression")
  │     → demo_rbf(rep, csv)
  │
  ├── resoudre_chemin_csv(dossier, "algorithme_personnalise")
  │     → demo_algorithme_personnalise(rep, csv)
  │
  ├── executer_binaire_local("ml_pmc", dossier)
  │     → std::system("ml_pmc.exe dossier")
  │
  ├── executer_binaire_local("ml_pmc_relu", dossier)
  │
  └── executer_binaire_local("ml_pmc_sigm", dossier)
  
  return max(codes_retour);  // 0 = tout OK
```

### 8.6 Détection gameplay

```cpp
bool est_gameplay_hd_petit(std::size_t nb_features, std::size_t nb_ex) {
    return nb_features >= 512 && nb_ex <= 200;
}
```

Pour le dataset réel 32×32 (~899 ex., 3072 features), cette condition est vraie → applique `GameplayCycleTuning` pour éviter le sur-apprentissage et limiter le temps CPU.

---

## 9. Trace ml_runner

### 9.1 Code source

**Fichier :** `cpp_lib/tools/ml_runner.cpp`

```cpp
#include <lancer_taches.hpp>
#include <outil_main.hpp>

int main(int argc, char** argv)
{
    if (const int err = code_depuis_args(argc, argv)) {
        return err;
    }
    return executer_toutes_les_taches(dossier_jeu_depuis_args(argc, argv));
}
```

### 9.2 Trace d'exécution complète

```
$ cpp_lib/build/ml_runner.exe "datasets/sujet/brute"

main()                                    [tools/ml_runner.cpp]
  │
  ├─ code_depuis_args(argc, argv)         [tools/outil_main.hpp]
  │    └─ vérifie argc >= 2, sinon stderr "Usage : ml_runner <dossier_jeu>"
  │
  ├─ dossier_jeu_depuis_args(argc, argv)
  │    └─ retourne Path("datasets/sujet/brute")
  │
  └─ executer_toutes_les_taches(dossier)  [src/lancer_taches.cpp]
       │
       ├─ repertoire_resultats()
       │    └─ "cpp-python/resultats/"
       │
       ├─ lire_chemins_jeux("datasets/sujet/brute/chemins_jeux.txt")
       │    └─ {classification_binaire: fusion_genre.csv, ...}
       │
       ├─ demo_classification_lineaire(rep, "datasets/.../fusion_genre.csv")
       │    ├─ lire_csv_jeu()
       │    ├─ entrainer_classif_ovr() ou binaire
       │    ├─ ecrire_poids_csv(), ecrire_courbe_csv(), ecrire_metrics_csv()
       │    └─ return 0
       │
       ├─ demo_msv(rep, csv)
       ├─ demo_regression_lineaire(rep, csv)
       ├─ demo_rbf(rep, csv)
       ├─ demo_algorithme_personnalise(rep, csv)
       │
       ├─ executer_binaire_local("ml_pmc", dossier)
       │    └─ std::system("ml_pmc.exe datasets/sujet/brute")
       │         └─ demo_pmc_tanh() → pmc_tanh_*.csv
       │
       ├─ executer_binaire_local("ml_pmc_relu", dossier)
       └─ executer_binaire_local("ml_pmc_sigm", dossier)
       
       return max(codes);  // 0 si succès
```

### 9.3 Diagramme ASCII

```
ml_runner.exe
     │
     ▼
executer_toutes_les_taches
     │
     ├─── IN-PROCESS (libml.a) ───────────────────────────┐
     │    demo_classification_lineaire                     │
     │    demo_msv                                         │
     │    demo_regression_lineaire                         │
     │    demo_rbf                                         │
     │    demo_algorithme_personnalise                     │
     │                                                     │
     └─── SUBPROCESS (binaires séparés) ──────────────────┤
          ml_pmc.exe      → pmc_tanh                       │
          ml_pmc_relu.exe → pmc_relu                        │
          ml_pmc_sigm.exe → pmc_sigm                        │
                                                          ▼
                                              cpp-python/resultats/*.csv
```

---

## 10. gameplay_cycle_tuning.hpp

### 10.1 Fichier

**Chemin :** `cpp_lib/include/gameplay_cycle_tuning.hpp`

### 10.2 Structure

```cpp
struct GameplayCycleTuning {
    int cycle;
    double facteur_lambda_l2;
    double facteur_lambda_msv;
    double facteur_sigma_rbf;
    double facteur_k_rbf;
    bool rbf_normalisation_l2;
    bool linear_normalisation_l2;
    bool pmc_essais_binaires;
    int k_knn_force;
    bool desactiver_norm_knn;
    double facteur_lr_pmc;
    double facteur_neurones_pmc;
    double facteur_nb_essais_pmc;
    double facteur_kmax_pmc;
};
```

### 10.3 Valeurs par défaut

**Fonction :** `tuning_gameplay_cycle()` (inline)

| Champ | Valeur | Effet |
|-------|--------|-------|
| `cycle` | 1 | Numéro de cycle tuning |
| `facteur_lambda_l2` | 1.0 | Régularisation L2 linéaire |
| `facteur_lambda_msv` | 1.0 | Régularisation MSV |
| `facteur_sigma_rbf` | 1.0 | Largeur Gaussienne RBF |
| `facteur_k_rbf` | 1.0 | Nombre de centres RBF |
| `rbf_normalisation_l2` | false | Normalisation L2 entrées RBF |
| `linear_normalisation_l2` | false | Normalisation L2 entrées linéaire |
| `pmc_essais_binaires` | false | Essais PMC binaires uniquement |
| `k_knn_force` | 0 | k forcé (0 = auto LOO) |
| `desactiver_norm_knn` | false | Désactive normalisation k-NN |
| `facteur_lr_pmc` | 1.0 | Taux d'apprentissage PMC |
| `facteur_neurones_pmc` | **0.75** | Réduit neurones cachés PMC |
| `facteur_nb_essais_pmc` | **0.25** | Réduit nb essais PMC |
| `facteur_kmax_pmc` | **0.2** | Réduit max pas PMC |

### 10.4 Consommateurs

| Fichier | Champs utilisés |
|---------|-----------------|
| `lancer_taches.cpp` | lambda L2, sigma RBF, lambda MSV, normalisation L2 |
| `lancer_pmc_commun.hpp` | facteur_lr, facteur_neurones, facteur_nb_essais, facteur_kmax |
| `algorithme_personnalise.cpp` | k_knn_force, desactiver_norm_knn |

### 10.5 Pourquoi ce fichier existe

Le dataset gameplay (~899 captures, 3072 features) est **haute dimension / relativement peu d'exemples** pour un réseau de neurones naïf. Sans tuning, le PMC sur-apprendrait et les entraînements seraient trop longs en **CPU OpenMP**. Ce fichier centralise les facteurs de réduction.

En production pédagogique, les valeurs sont poussées depuis le registre Python `docs/metriques/registre/meilleurs_hyperparametres.json` (**profils distincts genre vs mode**) via `api.services.meilleurs_hyperparametres` — le client UI (5 groupes) applique le profil avant d'entraîner.
---

## 11. Sorties CSV

### 11.1 Répertoire

Tous les CSV sont écrits dans : **`cpp-python/resultats/`**

Python copie ensuite vers `cpp-python/resultats/genre/` ou `mode/` via `_promouvoir_resultats_cible()`.

### 11.2 Par algorithme

#### Classification linéaire

| Fichier | Colonnes | Contenu |
|---------|----------|---------|
| `classification_lineaire_poids.csv` | `indice,valeur` | Poids du séparateur |
| `classification_lineaire_ovr_poids.csv` | `classe,indice,valeur` | Poids OVR multi-classes |
| `classification_lineaire_courbe.csv` | `etape,perte,deplacement_poids` | Convergence |
| `classification_lineaire_metrics.csv` | `cle,valeur` | accuracy, nb_pas, etc. |
| `classification_lineaire_parametres.csv` | `cle,valeur` | lr, lambda, etc. |

#### MSV

| Fichier | Colonnes |
|---------|----------|
| `msv_poids.csv` | `indice,valeur` |
| `msv_courbe.csv` | `etape,perte,deplacement_poids` |
| `msv_metrics.csv` | `cle,valeur` |
| `msv_parametres.csv` | `cle,valeur` |

#### Régression linéaire

| Fichier | Colonnes |
|---------|----------|
| `regression_lineaire_poids.csv` | `indice,valeur` |
| `regression_lineaire_points.csv` | features + `y_pred` |
| `regression_lineaire_courbe.csv` | `etape,perte,deplacement_poids` |
| `regression_lineaire_metrics.csv` | `cle,valeur` |
| `regression_lineaire_parametres.csv` | `cle,valeur` |

#### RBF

| Fichier | Colonnes |
|---------|----------|
| `rbf_modele.csv` | sigma, centres, poids |
| `rbf_courbe.csv` | convergence |
| `rbf_points.csv` | points + prédictions |
| `rbf_metrics.csv` | métriques |
| `rbf_parametres.csv` | hyperparamètres |

#### PMC (tanh / relu / sigm)

| Fichier | Colonnes |
|---------|----------|
| `{prefixe}_modele.csv` | `cle,valeur` + lignes `poids,l,i,j,val` |
| `{prefixe}_points.csv` | features + `classe_attendue,classe_predite` |
| `{prefixe}_courbe.csv` | convergence |
| `{prefixe}_metrics.csv` | métriques |
| `{prefixe}_parametres.csv` | hyperparamètres |

Préfixes : `pmc_tanh`, `pmc_relu`, `pmc_sigm`

#### k-NN (algorithme personnalisé)

| Fichier | Colonnes |
|---------|----------|
| `algorithme_personnalise_modele.csv` | k, exemples mémorisés |
| `algorithme_personnalise_points.csv` | points + prédictions |
| `algorithme_personnalise_courbe.csv` | courbe (k vs erreur LOO) |
| `algorithme_personnalise_metrics.csv` | métriques |
| `algorithme_personnalise_parametres.csv` | k choisi, etc. |

### 11.3 Lecture côté Python

**Fichier :** `api/cpp/resultats.py`

```python
lire_metriques(algorithme, dossier)       # → MetriquesModele
lire_metrics_csv(chemin)                  # → dict clé/valeur
lire_poids_csv(chemin)                    # → array poids
chemin_poids(algo, cible)                 # → Path
chemin_modele_pmc_rbf(algo, cible)        # → Path modèle
```

---

## 12. ml_core_bridge — pont Python

### 12.1 Fichiers

- **Header :** `cpp_lib/include/ml_core_bridge.hpp`
- **Source :** `cpp_lib/src/ml_core_bridge.cpp`
- **Extension Cython :** `cpp-python/ml_core.pyx`
- **Bindings ctypes :** `api/cpp/ml_core_ctypes.py`

### 12.2 Rôle

Expose une API C (`extern "C"`) pour entraîner certains algorithmes **sans subprocess** :

| Fonction C | Algorithme |
|------------|------------|
| `py_entrainer_classification_lineaire` | Classification linéaire |
| `py_entrainer_msv_sgd` | MSV |
| `py_entrainer_regression_lineaire` | Régression linéaire |

> **Limitation :** PMC, RBF et k-NN ne passent **pas** par ml_core — uniquement subprocess.

### 12.3 Flux Python

```
entrainer_algorithme(algo, dossier)
  │
  ├─ entrainer_via_ml_core()  [api/cpp/ml_core_entrainement.py]
  │    ├─ charger_ml_core() → ml_core.pyd ou ml_core.dll
  │    └─ si linéaire/MSV et dispo → entraîne in-process
  │
  └─ sinon executer_binaire(algo.executable_cpp, dossier)
```

L'état du pont (`api/cpp/pont_cpp.py` :: `EtatPontCpp`) expose notamment `mode_entrainement` (`pyd` si `ml_core` dispo, sinon subprocess canonique) et `mode_inference_image` (toujours lecture CSV / Python). Visible via `GET /systeme/pont-cpp`.
---

## 13. Comment ajouter un nouvel algorithme

Procédure pas à pas pour ajouter par exemple un algorithme « arbre de décision » maison.

### Étape 1 — Implémenter en C++

```
cpp_lib/include/mon_algorithme.hpp    # déclarations
cpp_lib/src/mon_algorithme.cpp        # implémentation
```

Fonctions minimales :
- `entrainer_mon_algorithme(JeuCsv, ...)`
- `predire_mon_algorithme(x, modele)`
- `ecrire_modele_mon_algo_csv(rep, prefixe, modele)`

### Étape 2 — Ajouter une démo dans lancer_taches

```cpp
// lancer_taches.hpp
int demo_mon_algorithme(rep, csv);

// lancer_taches.cpp
int demo_mon_algorithme(rep, csv) {
    auto jeu = lire_csv_jeu(csv);
    auto modele = entrainer_mon_algorithme(jeu, ...);
    ecrire_modele_mon_algo_csv(rep, "mon_algorithme", modele);
    ecrire_metrics_csv(rep, "mon_algorithme", {...});
    return 0;
}
```

Optionnel : ajouter l'appel dans `executer_toutes_les_taches()`.

### Étape 3 — Créer le binaire

```cpp
// tools/ml_mon_algo.cpp
#include <lancer_taches.hpp>
#include <outil_main.hpp>

int main(int argc, char** argv) {
    if (const int err = code_depuis_args(argc, argv)) return err;
    auto rep = repertoire_resultats();
    auto csv = resoudre_chemin_csv(dossier_jeu_depuis_args(argc, argv), "ma_cle");
    return demo_mon_algorithme(rep, csv);
}
```

### Étape 4 — Mettre à jour le Makefile

Ajouter la cible `ml_mon_algo` dans `cpp_lib/build/Makefile`, lier `mon_algorithme.o`.

### Étape 5 — Ajouter la clé chemins_jeux

```python
# api/donnees/chemins_jeux.py
CLES_STANDARD = (
    ...,
    "ma_cle",
)
```

Mettre à jour `assurer_chemins_gameplay()` pour inclure la nouvelle clé.

### Étape 6 — Enregistrer côté Python

```python
# api/modeles.py
class TypeModele(str, Enum):
    MON_ALGORITHME = "mon_algorithme"
    # + propriétés libelle_client, executable_cpp, cle_chemins_jeux, etc.
```

### Étape 7 — Inférence Python (si nécessaire)

```python
# api/cpp/mon_algo_inference.py
def predire_mon_algo_simple(vecteur, chemin_modele): ...

# api/cpp/inference.py — ajouter branche dans classifier_vecteur()
```

### Étape 8 — Compiler et tester

```powershell
.\cpp_lib\compiler_cpp.ps1
cpp_lib\build\ml_mon_algo.exe "datasets/cas de tests"
# Vérifier cpp-python/resultats/mon_algorithme_*.csv
```

### Checklist récapitulative

```
□ include/mon_algorithme.hpp
□ src/mon_algorithme.cpp
□ demo_mon_algorithme() dans lancer_taches.cpp
□ tools/ml_mon_algo.cpp
□ Makefile mis à jour
□ CLES_STANDARD + assurer_chemins_gameplay()
□ TypeModele + registre_algorithmes
□ module inference Python (si inférence image)
□ BINAIRES_ATTENDUS dans lanceur_binaires.py
□ Test cas de tests puis gameplay
```

---

## Annexe — Correspondance Python ↔ C++

| Python (`TypeModele`) | C++ source | Binaire | Inférence Python |
|-----------------------|------------|---------|------------------|
| `CLASSIFICATION_LINEAIRE` | `classification_lineaire.cpp` | `ml_classif` | `uno_contre_tous.py` |
| `REGRESSION_LINEAIRE` | `regression_lineaire.cpp` | `ml_regression` | (pas inférence image) |
| `MSV` | `msv.cpp` | `ml_msv` | `uno_contre_tous.py` |
| `RBF` | `rbf.cpp` | `ml_rbf` | `rbf_inference.py` |
| `PMC_TANH` | `pmc_tanh.cpp` | `ml_pmc` | `pmc_inference.py` |
| `PMC_RELU` | `pmc_relu.cpp` | `ml_pmc_relu` | `pmc_inference.py` |
| `PMC_SIGM` | `pmc_sigm.cpp` | `ml_pmc_sigm` | `pmc_inference.py` |
| `ALGORITHME_PERSONNALISE` | `algorithme_personnalise.cpp` | `ml_custom` | `knn_inference.py` |

Pour l'architecture globale : `docs/01_Architecture.md`  
Pour le flux entraînement/inférence : `docs/02_Fonctionnement_global.md`  
Pour l'API REST : `docs/04_API.md`
