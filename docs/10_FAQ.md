# 10 — FAQ soutenance (100+ questions)

**Groupe :** Mathis De Castro, Rayane Belkassi, Axel Josse  
**Niveau :** étudiant — PA 3 Big Data & Machine Learning  
**Usage :** préparation orale, jury, auto-évaluation.

> **Nombre total de questions : 116** (réparties en 8 catégories).

**Alignement code actuel :** pas de dossier `scripts/` (tout via `api.services.*`) ; UI **5 groupes** ; Entraîner → `executer_meilleur_profil` ; HP **genre ≠ mode** (`docs/metriques/registre/meilleurs_hyperparametres.json`) ; pas de case Mode API REST ; C++ **CPU + OpenMP** ; `tests/` non livré comme obligatoire.

---

## Architecture (Q01–Q15)

### Q01. Quel est l'objectif principal du projet ?

**Réponse :** Classifier des captures d'écran de jeux vidéo pour prédire le **genre** (FPS, MOBA, RTS) et le **mode** (solo ou multijoueur). Les images sont converties en vecteurs numériques puis traitées par des algorithmes de ML implémentés en C++.

### Q02. Pourquoi le projet est-il découpé en plusieurs dossiers ?

**Réponse :** Pour séparer les responsabilités : `cpp_lib/` pour le calcul lourd, `api/` pour l'orchestration Python, `client/` pour l'interface, `cpp-python/` pour l'échange CSV et les graphiques. Chaque couche peut évoluer sans tout casser.

### Q03. Quels sont les quatre flux principaux du système ?

**Réponse :** (1) préparation des jeux → CSV, (2) entraînement C++ → CSV de modèles, (3) inférence image → prédiction Python, (4) validation cas de tests → métriques + graphiques.

### Q04. Qu'est-ce que le contrat `chemins_jeux.txt` ?

**Réponse :** Fichier texte `cle=fichier.csv` lu par le C++. Les 5 clés standard sont définies dans `api/donnees/chemins_jeux.py` (`CLES_STANDARD`). En gameplay, toutes pointent vers `fusion_genre.csv` ou `fusion_mode.csv`.

### Q05. Pourquoi l'inférence ne relance-t-elle pas le C++ ?

**Réponse :** Les poids sont déjà exportés en CSV par l'entraînement. Python relit ces fichiers (`api/cpp/inference.py`) et fait le forward pass localement — plus simple et plus rapide à chaque clic utilisateur.

### Q06. Où sont stockés les modèles entraînés ?

**Réponse :** Dans `cpp-python/resultats/genre/` et `cpp-python/resultats/mode/` après copie par `api/services/entrainement.py`. Les CSV globaux temporaires sont aussi dans `cpp-python/resultats/`.

### Q07. Quelle est la différence entre `api/` et `client/` ?

**Réponse :** `api/` contient toute la logique métier réutilisable (entraînement, inférence, dataset). `client/` ne contient que l'interface PyQt5 et des adaptateurs (`facade_api.py`, `actions.py`).

### Q08. À quoi sert `cpp-python/` ?

**Réponse :** Zone « pont » historique du syllabus : `resultats/` pour les CSV C++, `graphiques/` pour tracer, `outils/` pour lancer les cas de tests. Les chemins sont centralisés dans `api/config.py`.

### Q09. Comment le client et l'API partagent-ils le code ?

**Réponse :** Tous deux appellent les mêmes services dans `api/services/`. Le client local importe directement ; le client HTTP appelle `api/rest/app.py` qui réutilise les mêmes fonctions.

### Q10. Qu'est-ce que `TypeModele` dans `api/modeles.py` ?

**Réponse :** Une énumération Python qui fait le lien entre identifiant interne, libellé affiché, binaire C++, préfixe CSV et clé `chemins_jeux.txt`. C'est la source de vérité côté Python.

### Q11. Pourquoi deux cibles genre et mode ?

**Réponse :** Ce sont deux questions de classification distinctes sur la même image. Séparer les modèles simplifie les métriques, les rapports et l'explication à l'oral.

### Q12. Qu'est-ce que le pont Cython optionnel ?

**Réponse :** `cpp-python/ml_core.pyx` et `ml_core_bridge.cpp` permettent un entraînement in-process via DLL. Si absent, le projet utilise `subprocess` + CSV (`api/cpp/pont_cpp.py`).

### Q13. Où configure-t-on les chemins du projet ?

**Réponse :** `api/config.py` définit `DOSSIER_RESULTATS`, `DOSSIER_SUJET_BRUTE`, `DOSSIER_BUILD`, etc. Tous les modules importent ces constantes.

### Q14. Que se passe-t-il si on renomme `cpp-python/resultats/` ?

**Réponse :** Tout casse : le C++ écrit au mauvais endroit, Python ne trouve plus les métriques ni les poids. Il faut modifier `api/config.py` et les chemins d'écriture C++ dans `utilitaires_csv.cpp`.

### Q15. Quel fichier résume l'architecture pour un nouveau membre ?

**Réponse :** Commencer par `README.md` (index), puis `docs/02_Fonctionnement_global.md` pour le fil conducteur, `docs/01_Architecture.md` pour le détail des dossiers, `docs/12_CHOIX_ARCHITECTURE.md` pour les choix, et `docs/10_FAQ.md` pour l'oral. (Ancien fichier `GUIDE_COMPLET_PROJET.md` : retiré / non maintenu.)

---

## C++ (Q16–Q35)

### Q16. Quelle version de C++ utilisez-vous ?

**Réponse :** C++17, compilé avec g++ (`-std=c++17 -Wall -O3`, **OpenMP** pour le multi-cœurs CPU — **pas de GPU**) via `cpp_lib/build/Makefile` ou `.\cpp_lib\compiler_cpp.ps1`.

### Q17. Liste des binaires produits ?

**Réponse :** `ml_classif`, `ml_regression`, `ml_msv`, `ml_rbf`, `ml_pmc`, `ml_pmc_relu`, `ml_pmc_sigm`, `ml_custom`, `ml_runner` — dans `cpp_lib/build/`.

### Q18. Que fait `ml_runner` ?

**Réponse :** Orchestre l'entraînement de tous les algorithmes via `lancer_taches.cpp` : classif linéaire, MSV, régression, RBF, k-NN, puis les trois PMC en subprocess.

### Q19. Qu'est-ce que `libml.a` ?

**Réponse :** Bibliothèque statique regroupant le code commun des algorithmes (`classification_lineaire.cpp`, `msv.cpp`, etc.). Les binaires `ml_*` sont liés contre elle.

### Q20. Pourquoi trois binaires PMC séparés ?

**Réponse :** Contrainte cours : une variante d'activation par fichier objet (`pmc_tanh.cpp`, `pmc_relu.cpp`, `pmc_sigm.cpp`). Chaque binaire a son `main` dans `tools/`.

### Q21. Où est la boucle d'entraînement commune ?

**Réponse :** `cpp_lib/src/lancer_taches.cpp` : max 8000 pas (`kMaxPas`), patience 80, learning rate `0.1/√dim`, arrêt si perte < 1e-6 ou déplacement poids < 1e-7.

### Q22. Qu'est-ce que `gameplay_cycle_tuning.hpp` ?

**Réponse :** Fichier d'hyperparamètres pour le gameplay haute dimension (régularisation L2, σ RBF, k-NN forcé, facteurs PMC). Lu via `tuning_gameplay_cycle()` dans `lancer_taches.cpp` et `algorithme_personnalise.cpp`.

### Q23. Pourquoi la classification linéaire échoue sur XOR (cas 3) ?

**Réponse :** XOR n'est pas linéairement séparable. Un seul hyperplan ne peut pas séparer les deux classes — c'est le comportement attendu et pédagogique.

### Q24. Qu'est-ce que l'entraînement OvR ?

**Réponse :** One-vs-Rest : un hyperplan par classe, puis vote au moment de la prédiction. Utilisé quand `nb_sorties > 2` (cas 6, gameplay genre). Export dans `classification_lineaire_ovr_poids.csv`.

### Q25. Comment le MSV gère-t-il le multi-classe ?

**Réponse :** En pratique sur jeux multi-classes, il entraîne un classifieur binaire « classe 0 vs reste » (`labels_pour_classif` dans `lancer_taches.cpp`). C'est documenté dans les graphiques cas 6/7.

### Q26. Qu'est-ce que l'algorithme personnalisé du groupe ?

**Réponse :** Un k-NN implémenté dans `algorithme_personnalise.cpp` avec sélection automatique de k (impairs, leave-one-out). Binaire `ml_custom`, config doc dans `algorithmes/algorithme.json`.

### Q27. Quels CSV le C++ produit-il ?

**Réponse :** Pour chaque algorithme : `{prefixe}_metrics.csv`, `{prefixe}_courbe.csv`, et selon le modèle `{prefixe}_poids.csv` ou `{prefixe}_modele.csv`. Géré par `utilitaires_csv.cpp`.

### Q28. Comment le C++ lit-il les données d'entrée ?

**Réponse :** Il parse `chemins_jeux.txt` dans le dossier passé en argument, charge le CSV référencé (features + labels), détecte régression vs classification via le format.

### Q29. Pourquoi `max_pas_adaptatif` limite les epochs sur gros jeux ?

**Réponse :** Sur ~900 exemples (gameplay), 8000 pas seraient trop longs en CPU. Si `nb_ex > 800`, max 300 pas ; si `nb_ex > 200`, max 1200 pas.

### Q30. Qu'est-ce que `ml_core_bridge.cpp` ?

**Réponse :** API C exportée pour ctypes/Cython — entraînement in-process optionnel. Produit `ml_core.dll` sous Windows.

### Q31. Comment compiler après modification C++ ?

**Réponse :** `.\cpp_lib\compiler_cpp.ps1` depuis la racine, ou `make` dans `cpp_lib/build/`. Vérifier avec `api/cpp/lanceur_binaires.py` → `binaires_disponibles()`.

### Q32. Pourquoi MSYS2/MinGW sur Windows ?

**Réponse :** Les binaires g++ ont besoin des DLL `libstdc++`, `libgcc`. `api/config.py` → `environnement_sous_processus_cpp()` ajoute `C:\msys64\ucrt64\bin` au PATH.

### Q33. Où est corrigé le bug RNG cas 1 (classification linéaire) ?

**Réponse :** `classification_lineaire.cpp` : graine dérivée de `hash(poids) XOR pas_externe` au lieu de re-seed fixe 42 à chaque pas externe. Documenté dans `docs/EVOLUTIONS_ALGORITHMES_CAS_DE_TESTS.md`.

### Q34. Pourquoi la sortie PMC est-elle linéaire en classification ?

**Réponse :** Appliquer tanh/ReLU/sigmoid sur la couche de sortie avec cibles ±1 saturait les neurones (cas 7 bloqué à ~49 %). Correction dans `pmc_tanh.cpp` et miroir `api/cpp/pmc_inference.py`.

### Q35. Le C++ fait-il la partition train/test ?

**Réponse :** Non. Python écrit `fusion_*.csv` avec uniquement les exemples d'entraînement (`indices_train.npy`). Le C++ n'a jamais accès au jeu de test.

---

## Python (Q36–Q50)

### Q36. Quelle version de Python est requise ?

**Réponse :** Python 3.11+ (annotations modernes, typage utilisé dans `api/`).

### Q37. Où est l'orchestration d'entraînement ?

**Réponse :** `api/services/entrainement.py` : prépare le dossier, lance le binaire, copie les résultats par cible, archive les rapports.

### Q38. Comment Python lance-t-il le C++ ?

**Réponse :** `api/cpp/lanceur_binaires.py` utilise `subprocess.run([exe, dossier_jeu])`. Tente d'abord `ml_core_entrainement.py` si la DLL est disponible.

### Q39. Où lit-on les métriques après entraînement ?

**Réponse :** `api/cpp/resultats.py` → `lire_metriques()`, `lire_metrics_csv()`. Fichiers `{prefixe}_metrics.csv`.

### Q40. Comment fonctionne la fusion CSV ?

**Réponse :** `api/donnees/csv_fusion.py` → `synchroniser_fusions()` lit `X.npy` et `y_*.npy`, filtre avec `indices_train.npy`, écrit `fusion_genre.csv` / `fusion_mode.csv`.

### Q41. Où est la partition 80/20 ?

**Réponse :** `api/services/partition_jeu.py` avec scikit-learn (`train_test_split` stratifié). Indices sauvés en `.npy`.

### Q42. Comment une image devient-elle un vecteur ?

**Réponse :** `api/images/vectorisation.py` → `vectorisation_sujet.py` → script du sujet `datasets/sujet/scripts_image_vers_vecteurs/redimensionner_image.py`. Sortie : vecteur aplati RGB normalisé [0,1].

### Q43. Pourquoi réutiliser le script du sujet ?

**Réponse :** Garantir le même prétraitement à l'entraînement et à l'inférence. Sinon le modèle voit des distributions différentes.

### Q44. Où est l'inférence multi-classes linéaire ?

**Réponse :** `api/cpp/uno_contre_tous.py` : charge les poids OvR, calcule un score par classe, retourne argmax.

### Q45. Quels modules d'inférence spécialisés existent ?

**Réponse :** `pmc_inference.py`, `rbf_inference.py`, `knn_inference.py` — chacun lit le CSV modèle correspondant.

### Q46. Où sont générés les graphiques de convergence ?

**Réponse :** `api/services/rapport_entrainement.py` et `cpp-python/graphiques/tracer_resultats.py` / `tracer_gameplay.py` (matplotlib).

### Q47. Qu'est-ce que `archivage_gameplay.py` ?

**Réponse :** Crée un dossier horodaté dans `datasets/sujet/runs/` avec métriques JSON, PNG, copies CSV — traçabilité des expériences.

### Q48. sklearn est-il utilisé pour les algorithmes principaux ?

**Réponse :** Non pour l'entraînement des modèles du cours. Oui pour partition train/test et matrices de confusion (`evaluation_jeu.py`).

### Q49. Où sont les tests automatisés ?

**Réponse :** Le dépôt de rendu **ne livre pas** un dossier `tests/` comme livrable obligatoire. La validation se fait via les **12 cas de tests** C++, le client (UI 5 groupes), les notebooks (`LANCER_CAS_TESTS`, etc.) et éventuellement une suite pytest **locale optionnelle** si on en ajoute une en développement.

### Q50. Comment un module hors racine importe-t-il `api` ?

**Réponse :** `api/config.py` → `s_assurer_racine_dans_path()` ajoute la racine du dépôt à `sys.path`. Utilisé par les services (`api.services.*`), le client et les notebooks — **pas** de dossier `scripts/` opérationnel.

---

## API (Q51–Q62)

### Q51. Quel framework REST utilisez-vous ?

**Réponse :** FastAPI (`api/rest/app.py`), servi par uvicorn via `lancer_api.py` sur `http://127.0.0.1:8000`.

### Q52. Liste des routes principales ?

**Réponse :** `/health`, `/modeles`, `/systeme/binaires`, `/dataset/etat`, `/dataset/charger`, `/entrainer`, `/entrainer/tous`, `/cas-de-tests/executer`, `/images/vectoriser`, `/predire`, `/rapports/fichier`.

### Q53. Comment charger un dataset via l'API ?

**Réponse :** `POST /dataset/charger` avec JSON `{ "chemin": "...", "libelle_cible": "Genre de jeu", "resolution": 64 }`. Met à jour `api/rest/etat_serveur.py`.

### Q54. Que renvoie `POST /predire` ?

**Réponse :** JSON avec `cible`, `classe_id`, `classe_nom`, `scores` (par classe), `dimension_entree`. Appelle `classifier_fichier_image()`.

### Q55. Pourquoi `python-multipart` est-il requis ?

**Réponse :** Pour les uploads d'images (`UploadFile`, `Form`) sur `/predire` et `/images/vectoriser`. Listé dans `requirements-api.txt`.

### Q56. Où est mémorisé l'état du serveur ?

**Réponse :** `api/rest/etat_serveur.py` — dossier jeu chargé, cible (genre/mode), résolution. Réinitialisé au startup de l'API.

### Q57. Comment vérifier que les binaires C++ sont présents via l'API ?

**Réponse :** `GET /systeme/binaires` → dictionnaire `{ "ml_classif": true, ... }` depuis `lanceur_binaires.binaires_disponibles()`.

### Q58. Comment lancer tous les cas de tests via l'API ?

**Réponse :** `POST /cas-de-tests/executer` → `api/services/cas_de_tests.executer_tous_cas_de_tests()`.

### Q59. La documentation OpenAPI est-elle disponible ?

**Réponse :** Oui, automatiquement sur `http://127.0.0.1:8000/docs` quand l'API tourne.

### Q60. Que fait `GET /rapports/fichier` ?

**Réponse :** Sert un fichier PNG ou CSV du projet via chemin relatif à la racine — sécurisé par vérification `relative_to(racine_projet())`.

### Q61. Différence entre `/entrainer` et `/entrainer/tous` ?

**Réponse :** `/entrainer` lance un seul algorithme (`libelle_modele`). `/entrainer/tous` appelle `ml_runner` pour tous les algorithmes intégrés.

### Q62. Comment démarrer l'API en local ?

**Réponse :** `python lancer_api.py` après `pip install -r requirements-api.txt` et activation du venv.

---

## Client (Q63–Q74)

### Q63. Quelle bibliothèque GUI utilisez-vous ?

**Réponse :** PyQt5 (`client/interface/fenetre_principale.py`). Dépendances dans `requirements-client.txt`.

### Q64. Comment lancer le client ?

**Réponse :** `python client/main.py` depuis la racine, avec venv activé et `requirements-client.txt` installé.

### Q65. Qu'est-ce que `ClientMl` ?

**Réponse :** Classe dans `client/facade_api.py` qui encapsule les appels directs à `api.services.*` — mode **local** utilisé par l'UI (**5 groupes**), sans serveur HTTP.

### Q66. Qu'est-ce que `ClientApiHttp` ?

**Réponse :** Même interface métier mais via `httpx` vers FastAPI — utile pour une démo client/serveur **manuelle**. L'UI **n'a plus** de case « Mode API REST » ; on lance `lancer_api.py` à part si besoin.

### Q67. Pourquoi `actions.py` est-il séparé de la fenêtre ?

**Réponse :** Séparer logique métier (charger, entraîner, prédire) et widgets Qt. Facilite les tests et la lecture du code.

### Q68. Comment éviter de geler l'UI pendant l'entraînement ?

**Réponse :** `client/interface/ui_helpers.py` lance le travail long dans un `QThread` — le C++ peut prendre plusieurs minutes (cas 7, gameplay complet).

### Q69. Comment le combo des modèles est-il rempli ?

**Réponse :** Via `api/registre_algorithmes.lister_algorithmes()` → libellés comme « Classification linéaire », « k-NN (groupe) », etc.

### Q70. Que fait le bouton « Entraîner » / cas de tests ?

**Réponse :** Sur gameplay : `executer_meilleur_profil` (registre **HP genre ≠ mode**). Sur source **Cas de tests** : `actions.lancer_tous_cas_de_tests()` → `api.services.cas_de_tests` → boucle 12 cas + `ml_runner`.

### Q71. Comment comparer plusieurs modèles sur une image ?

**Réponse :** Le bouton **Comparer** a été **retiré** de l’UI (5 groupes). On peut encore évaluer via `api.services.evaluation_jeu` / notebooks, ou entraîner et prédire modèle par modèle dans le client.

### Q72. Où sont exportés les rapports CSV du client ?

**Réponse :** Via les services de rapport / archivage (`api.services.rapport_entrainement`, `archivage_gameplay`) vers `cpp-python/rapports/` et `datasets/sujet/runs/` — plus d’export « Comparer » dédié dans la fenêtre.

### Q73. Comment changer la résolution 32 vs 64 dans le client ?

**Réponse :** Le **combo résolution** a été **retiré** de l’UI. La résolution active reste celle de `datasets/sujet/brute/.resolution_active` (gérée par `api.services.resolution_gameplay`) ; on la fixe en rechargeant / préparant le dataset hors combo UI.

### Q74. Le client peut-il fonctionner sans API ?

**Réponse :** Oui, c’est le **seul** mode de la fenêtre (`ClientMl`, UI 5 groupes). L’API REST est optionnelle (`lancer_api.py`) — **pas** de case Mode API REST dans l’UI.

---

## Datasets (Q75–Q86)

### Q75. Où est le dataset gameplay principal ?

**Réponse :** `datasets/sujet/brute/` — vecteurs dans `vecteurs/32/` et `vecteurs/64/`, fusions CSV, `chemins_jeux.txt`, indices train/test.

### Q76. Quelle arborescence d'images est attendue ?

**Réponse :** `brute/{FPS|MOBA|RTS}/{Solo|Multijoueur}/*.jpg` — parcourue par `datasets/sujet/scripts_image_vers_vecteurs/vectoriser_images.py`.

### Q77. Que contient `fusion_genre.csv` ?

**Réponse :** Une ligne par exemple d'entraînement : colonnes features (pixels) + label genre encodé — format lu par le C++ via `utilitaires_csv.cpp`.

### Q78. À quoi servent `indices_train.npy` et `indices_test.npy` ?

**Réponse :** Indices 80/20 stratifiés. Seul le train va dans `fusion_*.csv` ; le test sert à l'évaluation Python (`evaluation_jeu.py`).

### Q79. Qu'est-ce que `.resolution_active` ?

**Réponse :** Fichier une ligne (`32` ou `64`) dans `datasets/sujet/brute/` — lu par `api/services/resolution_gameplay.py` pour vectorisation et entraînement.

### Q80. Où sont les 12 cas de tests synthétiques ?

**Réponse :** `datasets/cas de tests/*.csv` — XOR, croix, multi-classe, régressions 1D–3D. Liste dans `cpp-python/outils/lancer_cas_de_tests.py`.

### Q81. Qu'est-ce que `cas_tests_reference.py` ?

**Réponse :** `api/donnees/cas_tests_reference.py` — définition Python reproductible des 12 jeux (graine 42), source pour régénérer les CSV.

### Q82. Où sont archivés les runs d'entraînement ?

**Réponse :** `datasets/sujet/runs/<horodatage>/` + index `datasets/sujet/index_runs_gameplay.json` et tableau `historique_runs.csv`.

### Q83. Qu'est-ce que le pilote 10 % ?

**Réponse :** Phase exploratoire sur 10 % stratifié du dataset — résultats dans `datasets/sujet/pilot/comparatif_pilot_32_64.json` (repli `docs/metriques/pilot/`). Orchestration : `api.services.pilot_gameplay.charger_comparatif` / `executer_pilot_complet` (notebooks : flag `LANCER_PILOTE`). Pas de CLI parallèle hors `api.services.*`.

### Q84. Combien de features en 32×32 et 64×64 ?

**Réponse :** 32×32×3 = **3072** ; 64×64×3 = **12288** features par image.

### Q85. Pourquoi 128×128 en interne pour certaines étapes ?

**Réponse :** `api/config.py` définit `TAILLE_IMAGE_DEFAUT = (128, 128)` pour certaines étapes du sujet, mais les vecteurs ML utilisés sont 32 ou 64 selon `.resolution_active`.

### Q86. Les dossiers `datasets/cas de tests/1/` … `12/` contiennent quoi ?

**Réponse :** Graphiques PNG et métriques archivées par cas après exécution (`metriques.json`, `graphiques/cas_N_*.png`).

---

## Algorithmes (Q87–Q101)

### Q87. Quels algorithmes du cours sont implémentés ?

**Réponse :** Classification linéaire, régression linéaire, SVM (MSV), PMC (3 activations), RBF, plus k-NN personnalisé du groupe.

### Q88. Quel algorithme est le « SVM ou proposition du groupe » ?

**Réponse :** MSV (`msv.cpp`) — SVM linéaire primal avec hinge loss et SGD. k-NN est l'autre contribution « algorithme personnalisé ».

### Q89. Pourquoi le linéaire échoue sur le cas 5 (croix) ?

**Réponse :** Frontière non linéaire (deux diagonales). Seuls PMC, RBF ou k-NN peuvent bien performer.

### Q90. Quel algorithme passe le mieux le cas 4 (PMC XOR) ?

**Réponse :** PMC (réseau non linéaire) — c'est précisément le cas de validation PMC sur XOR (`pmc_xor_cpp.csv`).

### Q91. Qu'est-ce que le leave-one-out pour k-NN ?

**Réponse :** Pour chaque k impair candidat, on laisse chaque point dehors, on prédit avec les k-1 voisins, on compte les erreurs. On retient le k minimal. Code dans `algorithme_personnalise.cpp`.

### Q92. Comment RBF choisit-il ses centres ?

**Réponse :** k-means sur les features d'entraînement, puis couche linéaire sur les activations radiales. Paramètres K et σ exportés dans `rbf_parametres.csv`.

### Q93. Quelle métrique pour la régression (cas 8–12) ?

**Réponse :** MSE (erreur quadratique moyenne) lue dans `regression_lineaire_metrics.csv` — pas la précision.

### Q94. Pourquoi le cas 12 peut-il « échouer » volontairement ?

**Réponse :** Régression 3D non linéaire difficile — le syllabus accepte un échec documenté de la régression linéaire ; l'important est d'expliquer pourquoi.

### Q95. Quel score attendu MSV cas 7 ?

**Réponse :** Seuil syllabus ≥ 70 % (~76 % obtenu) sur le jeu « croix » multi-classe — documenté dans `EVOLUTIONS_ALGORITHMES_CAS_DE_TESTS.md`.

### Q96. Comment est choisi le learning rate en C++ ?

**Réponse :** `0.1 / √(dimension)` dans la boucle commune — s'adapte automatiquement à 3072 ou 12288 features.

### Q97. La régression linéaire sert-elle à l'inférence image ?

**Réponse :** Non pour le gameplay — elle sert surtout aux cas de tests 8–12. `TypeModele.REGRESSION_LINEAIRE` n'est pas dans `adapté_inférence_image`.

### Q98. Comment compare-t-on les modèles sur le jeu de test ?

**Réponse :** `api/services/evaluation_jeu.py` — précision sur `indices_test.npy`, matrice de confusion sklearn, rapport dans le client via `tester_tous_les_modeles`.

### Q99. Qu'est-ce que l'early stopping (patience 80) ?

**Réponse :** Si la perte n'améliore pas pendant 80 pas consécutifs, l'entraînement s'arrête — évite de tourner inutilement sur 8000 pas max.

### Q100. PMC tanh vs ReLU vs sigmoïde : différence pratique ?

**Réponse :** Même architecture, activation cachée différente. Trois binaires séparés. En gameplay, tanh est souvent le plus stable ; ReLU/sigmoid ont eu des bugs de saturation corrigés sur la couche de sortie.

### Q101. Quel modèle a été ajouté en phase pilote gameplay ?

**Réponse :** Le k-NN a été intégré au comparatif pilote via `api.services.pilot_gameplay` (plus de `scripts/completer_pilot_knn.py`). Voir `charger_comparatif` / `executer_pilot_complet` et le JSON `comparatif_pilot_32_64.json`.

---

## Soutenance (Q102–Q116)

### Q102. Par quoi commencer la démo à l'oral ?

**Réponse :** Montrer un cas de tests simple (cas 1, 3 points, 100 % linéaire) puis enchaîner sur une prédiction image gameplay — prouve C++ validé + application réelle.

### Q103. Comment prouver que le C++ fonctionne avant le gameplay ?

**Réponse :** `ml_runner` sur `datasets/cas de tests/`, notebook `notebooks/Démonstration.ipynb`, métriques dans `validation_cas_de_tests.json`.

### Q104. Que dire si on vous demande pourquoi pas sklearn pour tout ?

**Réponse :** Le syllabus exige nos propres implémentations. sklearn sert uniquement aux utilitaires (split, confusion) — pas aux algorithmes principaux.

### Q105. Comment expliquer le choix 64×64 vs 32×32 ?

**Réponse :** Pilote 10 % (`comparatif_pilot_32_64.json`) : compromis précision / temps / sur-apprentissage. 64×64 retient plus d'info ; 32×32 est plus rapide.

### Q106. Quelle est la limitation principale du projet ?

**Réponse :** Les modèles sont linéaires ou simples sur des pixels bruts — pas de deep learning convolutif. Les screenshots se ressemblent parfois ; le vecteur aplati perd la structure spatiale.

### Q107. Comment justifier le k-NN comme algorithme du groupe ?

**Réponse :** Non paramétrique, intuitif à expliquer, complémentaire aux modèles du cours. Sélection auto de k par LOO montre une démarche rigoureuse (`algorithme_personnalise.cpp`).

### Q108. Que montrer si le jury demande le code d'entraînement ?

**Réponse :** `lancer_taches.cpp` (boucle commune) + fichier algo spécifique (ex. `msv.cpp`) + trace `docs/11_PARCOURS_COMPLETS.md`.

### Q109. Comment gérez-vous le sur-apprentissage ?

**Réponse :** Partition train/test, régularisation L2/MSV via `gameplay_cycle_tuning.hpp`, early stopping, graphiques train vs test (`analyse_biasing.py`), archivage des runs.

### Q110. Qui fait quoi dans le groupe ?

**Réponse :** Répartition orale : C++ (`cpp_lib/`), orchestration Python (`api/`), client PyQt5 (UI 5 groupes), datasets / notebooks, documentation `docs/`. (Ancien fichier `ATTRIBUTION.md` : retiré / non maintenu — s'appuyer sur le README et la présentation du groupe.)

### Q111. Quels livrables notebooks ?

**Réponse :** `notebooks/Démonstration.ipynb` (cas de tests) et `notebooks/Rapport interactif.ipynb` (livrable syllabus). Flags : `LANCER_CAS_TESTS`, `LANCER_ENTRAINEMENT_GAMEPLAY`, `LANCER_PILOTE` (`False` = cache ; `True` = recalcul).

### Q112. Comment relancer tout le pipeline gameplay ?

**Réponse :** Après compilation C++ (`compiler_cpp.ps1`) : client → Entraîner (`executer_meilleur_profil`, HP **genre ≠ mode**), ou `api.services.entrainement.entrainer_modele` / notebook avec `LANCER_ENTRAINEMENT_GAMEPLAY=True`. Pour le pilote : `api.services.pilot_gameplay.executer_pilot_complet`. Pas de script CLI de ré-entraînement hors ces services.

### Q113. Que répondre si l'inférence renvoie « Modèle non entraîné » ?

**Réponse :** Les CSV absents dans `cpp-python/resultats/genre/` ou `mode/` — il faut entraîner d'abord via le client (groupe Entraîner) ou `api.services.entrainement`. Vérifier la cible (genre vs mode) et le registre HP.

### Q114. Comment prouver la séparation client/serveur (rendu 3) ?

**Réponse :** Lancer `python lancer_api.py`, appeler les routes (ex. `POST /predire`) via `ClientApiHttp` ou curl/OpenAPI `/docs`. L'UI n'a **plus** de case Mode API REST — la démo HTTP est manuelle.

### Q115. Quels documents lire la veille de la soutenance ?

**Réponse :** `README.md`, `docs/12_CHOIX_ARCHITECTURE.md`, `docs/11_PARCOURS_COMPLETS.md`, cette FAQ, `docs/09_EVOLUTIONS.md`, `docs/05_CLIENT.md` (UI 5 groupes). Éviter les anciens liens morts (`GUIDE_COMPLET_PROJET.md`, `ATTRIBUTION.md`, `EVOLUTIONS_PILOT_GAMEPLAY.md`).

### Q116. Quelle phrase de conclusion pour le jury ?

**Réponse :** « Nous avons validé nos algorithmes C++ sur 12 cas syllabus, puis appliqué la même chaîne à un dataset gameplay réel, avec une architecture modulaire Python/C++ échangeant par CSV, accessible via client PyQt5 et API FastAPI. »

---

## Index rapide par mot-clé

| Mot-clé | Questions |
|---------|-----------|
| chemins_jeux.txt | Q04, Q28 |
| gameplay_cycle_tuning / HP genre≠mode | Q22, Q70, Q112 |
| ml_runner | Q18, Q81 |
| inference.py | Q05, Q45 |
| FastAPI (hors case UI) | Q51–Q62, Q66, Q114 |
| PyQt5 / UI 5 groupes | Q63–Q74 |
| cas de tests | Q80–Q86, Q103 |
| k-NN | Q26, Q91, Q107 |
| OvR | Q24 |
| résolution 32/64 | Q73, Q84, Q105 |
| api.services (pas scripts/) | Q37, Q50, Q83, Q112 |
| OpenMP | Q16 |

---

*Document FAQ — 116 questions numérotées Q01 à Q116 — aligné sur le code actuel (services, UI 5 groupes, HP genre ≠ mode).*