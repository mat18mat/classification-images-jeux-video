# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:14 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 1
- **Cycle tuning C++ :** 27
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=2.0, neurones=0.08, essais=0.15, kmax=0.05

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 66.9% | 62.8% | 4.1% | progres_partiel |

#### Durées C++

- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (mode) : 0.05 → 0.0625
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres
- **facteur_lr_pmc** (mode) : 2.0 → 1.3
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres
- **facteur_nb_essais_pmc** (mode) : 0.15 → 0.2175
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_01\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_01\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_01\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_01\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_01\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_01\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:15 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 2
- **Cycle tuning C++ :** 28
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3, neurones=0.08, essais=0.2175, kmax=0.0625

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 70.5% | 67.8% | 2.7% | progres_partiel |

#### Durées C++

- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (mode) : 0.0625 → 0.078125
  - *Raison :* Résultats intermédiaires (test 67.8%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_02\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_02\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_02\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_02\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_02\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_02\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:16 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 3
- **Cycle tuning C++ :** 29
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3, neurones=0.08, essais=0.2175, kmax=0.078125

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 66.8% | 61.7% | 5.1% | progres_partiel |

#### Durées C++

- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 1.3 → 0.02
  - *Raison :* Exploration agressive #2 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.08 → 2.0
  - *Raison :* Exploration agressive #2 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.2175 → 3.0
  - *Raison :* Exploration agressive #2 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.078125 → 3.0
  - *Raison :* Exploration agressive #2 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_03\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_03\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_03\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_03\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_03\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_03\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:27 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 4
- **Cycle tuning C++ :** 30
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.02, neurones=2.0, essais=3.0, kmax=3.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 61.2% | 58.9% | 2.3% | progres_partiel |

#### Durées C++

- mode : 5.5 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 0.02 → 2.5
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 2.0 → 1.8
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 3.0 → 0.1
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 3.0 → 0.08
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **pmc_essais_binaires** (mode) : True → False
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_04\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_04\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_04\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_04\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_04\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_04\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:28 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 5
- **Cycle tuning C++ :** 31
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3, neurones=0.08, essais=0.2175, kmax=0.0625

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 68.3% | 61.1% | 7.2% | progres_partiel |

#### Durées C++

- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 1.3 → 0.03
  - *Raison :* Exploration agressive #4 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.08 → 0.1
  - *Raison :* Exploration agressive #4 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.2175 → 2.5
  - *Raison :* Exploration agressive #4 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.0625 → 2.5
  - *Raison :* Exploration agressive #4 (echapper maximum local)
- **pmc_essais_binaires** (mode) : False → True
  - *Raison :* Exploration agressive #4 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_05\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_05\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_05\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_05\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_05\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_05\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:29 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 6
- **Cycle tuning C++ :** 32
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.03, neurones=0.1, essais=2.5, kmax=2.5

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 60.1% | 57.2% | 2.9% | progres_partiel |

#### Durées C++

- mode : 0.5 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 0.03 → 1.5
  - *Raison :* Exploration agressive #5 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.1 → 0.15
  - *Raison :* Exploration agressive #5 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 2.5 → 2.8
  - *Raison :* Exploration agressive #5 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 2.5 → 0.12
  - *Raison :* Exploration agressive #5 (echapper maximum local)
- **pmc_essais_binaires** (mode) : True → False
  - *Raison :* Exploration agressive #5 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_06\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_06\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_06\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_06\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_06\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_06\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:30 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 7
- **Cycle tuning C++ :** 33
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3, neurones=0.08, essais=0.2175, kmax=0.0625

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 66.6% | 59.4% | 7.2% | progres_partiel |

#### Durées C++

- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 1.3 → 0.06
  - *Raison :* Exploration agressive #6 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.08 → 1.9
  - *Raison :* Exploration agressive #6 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.2175 → 0.12
  - *Raison :* Exploration agressive #6 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.0625 → 2.8
  - *Raison :* Exploration agressive #6 (echapper maximum local)
- **pmc_essais_binaires** (mode) : False → True
  - *Raison :* Exploration agressive #6 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_07\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_07\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_07\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_07\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_07\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_07\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:31 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 8
- **Cycle tuning C++ :** 34
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3, neurones=0.08, essais=0.2175, kmax=0.0625

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 69.0% | 61.7% | 7.3% | progres_partiel |

#### Durées C++

- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 1.3 → 2.8
  - *Raison :* Exploration agressive #7 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.08 → 0.5
  - *Raison :* Exploration agressive #7 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.2175 → 1.5
  - *Raison :* Exploration agressive #7 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.0625 → 2.0
  - *Raison :* Exploration agressive #7 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_08\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_08\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_08\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_08\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_08\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_08\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:33 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 9
- **Cycle tuning C++ :** 35
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=2.8, neurones=0.5, essais=1.5, kmax=2.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 65.0% | 63.9% | 1.1% | progres_partiel |

#### Durées C++

- mode : 0.4 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 2.8 → 0.04
  - *Raison :* Exploration agressive #8 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.5 → 2.0
  - *Raison :* Exploration agressive #8 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 1.5 → 0.08
  - *Raison :* Exploration agressive #8 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 2.0 → 0.06
  - *Raison :* Exploration agressive #8 (echapper maximum local)
- **pmc_essais_binaires** (mode) : True → False
  - *Raison :* Exploration agressive #8 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_09\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_09\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_09\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_09\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_09\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_09\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:41 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 10
- **Cycle tuning C++ :** 36
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.04, neurones=2.0, essais=0.08, kmax=0.06

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 64.0% | 65.0% | -1.0% | progres_partiel |

#### Durées C++

- mode : 2.8 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 0.04 → 2.0
  - *Raison :* Exploration agressive #9 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 2.0 → 0.08
  - *Raison :* Exploration agressive #9 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.08 → 0.15
  - *Raison :* Exploration agressive #9 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.06 → 0.05
  - *Raison :* Exploration agressive #9 (echapper maximum local)
- **pmc_essais_binaires** (mode) : False → True
  - *Raison :* Exploration agressive #9 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_10\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_10\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_10\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_10\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_10\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_10\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:42 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 11
- **Cycle tuning C++ :** 37
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=2.0, neurones=0.08, essais=0.15, kmax=0.05

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 69.5% | 60.6% | 9.0% | progres_partiel |

#### Durées C++

- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 2.0 → 0.02
  - *Raison :* Exploration agressive #10 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.08 → 2.0
  - *Raison :* Exploration agressive #10 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.15 → 3.0
  - *Raison :* Exploration agressive #10 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.05 → 3.0
  - *Raison :* Exploration agressive #10 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_11\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_11\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_11\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_11\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_11\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_11\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:53 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 12
- **Cycle tuning C++ :** 38
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.02, neurones=2.0, essais=3.0, kmax=3.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 61.2% | 55.0% | 6.2% | progres_partiel |

#### Durées C++

- mode : 5.8 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 0.02 → 2.5
  - *Raison :* Exploration agressive #11 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 2.0 → 1.8
  - *Raison :* Exploration agressive #11 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 3.0 → 0.1
  - *Raison :* Exploration agressive #11 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 3.0 → 0.08
  - *Raison :* Exploration agressive #11 (echapper maximum local)
- **pmc_essais_binaires** (mode) : True → False
  - *Raison :* Exploration agressive #11 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_12\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_12\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_12\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_12\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_12\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_12\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:54 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 13
- **Cycle tuning C++ :** 39
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3, neurones=0.08, essais=0.2175, kmax=0.0625

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 68.0% | 58.9% | 9.1% | progres_partiel |

#### Durées C++

- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 1.3 → 0.03
  - *Raison :* Exploration agressive #12 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.08 → 0.1
  - *Raison :* Exploration agressive #12 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.2175 → 2.5
  - *Raison :* Exploration agressive #12 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.0625 → 2.5
  - *Raison :* Exploration agressive #12 (echapper maximum local)
- **pmc_essais_binaires** (mode) : False → True
  - *Raison :* Exploration agressive #12 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_13\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_13\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_13\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_13\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_13\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_13\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:55 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 14
- **Cycle tuning C++ :** 40
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3, neurones=0.08, essais=0.2175, kmax=0.0625

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 67.6% | 64.4% | 3.1% | progres_partiel |

#### Durées C++

- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 1.3 → 1.5
  - *Raison :* Exploration agressive #13 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.08 → 0.15
  - *Raison :* Exploration agressive #13 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.2175 → 2.8
  - *Raison :* Exploration agressive #13 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.0625 → 0.12
  - *Raison :* Exploration agressive #13 (echapper maximum local)
- **pmc_essais_binaires** (mode) : True → False
  - *Raison :* Exploration agressive #13 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_14\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_14\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_14\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_14\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_14\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_14\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 22:56 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 15
- **Cycle tuning C++ :** 41
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.5, neurones=0.15, essais=2.8, kmax=0.12

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 69.1% | 62.8% | 6.3% | progres_partiel |

#### Durées C++

- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 1.5 → 0.06
  - *Raison :* Exploration agressive #14 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.15 → 1.9
  - *Raison :* Exploration agressive #14 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 2.8 → 0.12
  - *Raison :* Exploration agressive #14 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.12 → 2.8
  - *Raison :* Exploration agressive #14 (echapper maximum local)
- **pmc_essais_binaires** (mode) : False → True
  - *Raison :* Exploration agressive #14 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_15\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_15\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_15\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_15\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_15\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_15\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 23:03 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 16
- **Cycle tuning C++ :** 42
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.06, neurones=1.9, essais=0.12, kmax=2.8

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 63.0% | 50.6% | 12.4% | sur_apprentissage |

#### Durées C++

- mode : 2.4 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 0.06 → 2.8
  - *Raison :* Exploration agressive #15 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 1.9 → 0.5
  - *Raison :* Exploration agressive #15 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.12 → 1.5
  - *Raison :* Exploration agressive #15 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 2.8 → 2.0
  - *Raison :* Exploration agressive #15 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_16\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_16\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_16\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_16\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_16\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_16\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 23:04 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 17
- **Cycle tuning C++ :** 43
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3, neurones=0.08, essais=0.2175, kmax=0.0625

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 67.5% | 59.4% | 8.0% | progres_partiel |

#### Durées C++

- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 1.3 → 0.04
  - *Raison :* Exploration agressive #16 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.08 → 2.0
  - *Raison :* Exploration agressive #16 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.2175 → 0.08
  - *Raison :* Exploration agressive #16 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.0625 → 0.06
  - *Raison :* Exploration agressive #16 (echapper maximum local)
- **pmc_essais_binaires** (mode) : True → False
  - *Raison :* Exploration agressive #16 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_17\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_17\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_17\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_17\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_17\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_17\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 23:04 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 18
- **Cycle tuning C++ :** 44
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3, neurones=0.08, essais=0.2175, kmax=0.0625

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 67.5% | 61.7% | 5.8% | progres_partiel |

#### Durées C++

- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 1.3 → 2.0
  - *Raison :* Exploration agressive #17 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.2175 → 0.15
  - *Raison :* Exploration agressive #17 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.0625 → 0.05
  - *Raison :* Exploration agressive #17 (echapper maximum local)
- **pmc_essais_binaires** (mode) : False → True
  - *Raison :* Exploration agressive #17 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_18\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_18\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_18\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_18\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_18\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_18\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 23:05 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 19
- **Cycle tuning C++ :** 45
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=2.0, neurones=0.08, essais=0.15, kmax=0.05

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 67.3% | 60.6% | 6.8% | progres_partiel |

#### Durées C++

- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 2.0 → 0.02
  - *Raison :* Exploration agressive #18 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 0.08 → 2.0
  - *Raison :* Exploration agressive #18 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 0.15 → 3.0
  - *Raison :* Exploration agressive #18 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 0.05 → 3.0
  - *Raison :* Exploration agressive #18 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_19\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_19\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_19\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_19\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_19\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_19\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — modes de jeu (FPS/TPS/MOBA/RPG/sport...)
Dernière mise à jour : 2026-07-14 23:15 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 20
- **Cycle tuning C++ :** 46
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.02, neurones=2.0, essais=3.0, kmax=3.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| mode | 59.2% | 50.0% | 9.2% | progres_partiel |

#### Durées C++

- mode : 5.0 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (mode) : 0.02 → 2.5
  - *Raison :* Exploration agressive #19 (echapper maximum local)
- **facteur_neurones_pmc** (mode) : 2.0 → 1.8
  - *Raison :* Exploration agressive #19 (echapper maximum local)
- **facteur_nb_essais_pmc** (mode) : 3.0 → 0.1
  - *Raison :* Exploration agressive #19 (echapper maximum local)
- **facteur_kmax_pmc** (mode) : 3.0 → 0.08
  - *Raison :* Exploration agressive #19 (echapper maximum local)
- **pmc_essais_binaires** (mode) : True → False
  - *Raison :* Exploration agressive #19 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc_mode\iter_20\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc_mode\iter_20\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc_mode\iter_20\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_20\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc_mode\iter_20\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc_mode\iter_20\graphiques\mode\loss_gradient.png`
