# 05 — Client PyQt5 (interface graphique)

> **Public visé :** étudiant qui découvre le projet. Ce document décrit le **client lourd** : démarrage, UI en **5 groupes**, lien vers `api.services.*`, et capacité REST **hors case UI**.

**Alignement code actuel :** Entraîner → `executer_meilleur_profil` ; HP **genre ≠ mode** (`docs/metriques/registre/meilleurs_hyperparametres.json`) ; plus de Brut/Traité, combo résolution, Entraîner tous, Comparer, case Mode API REST.

---

## 1. Rôle du client dans le projet

Le dossier `client/` est l’**interface utilisateur bureau**. Il ne contient **pas** les algorithmes ML : il affiche des boutons et listes déroulantes (flux en **5 groupes**), puis délègue le travail à :

- **`ClientMl`** — appels Python directs à `api/` (**mode utilisé par la fenêtre**) ;
- **`ClientApiHttp`** — mêmes opérations via HTTP vers FastAPI (**capacité technique** ; plus de case dans l’UI pour basculer).

Fichiers principaux :

| Fichier | Rôle |
|---------|------|
| `client/main.py` | Point d’entrée : lance PyQt5 |
| `client/facade_api.py` | Façades `ClientMl` et `ClientApiHttp` |
| `client/actions.py` | Actions métier (chargement, entraînement, inférence…) |
| `client/interface/fenetre_principale.py` | Fenêtre, widgets, branchement signaux |
| `client/interface/ui_helpers.py` | Threads + textes d’aide |
| `client/interface/style_fenetre_principale.py` | Feuille de style Qt (thème sombre) |

---

## 2. Démarrage : `client/main.py`

```python
# client/main.py (schéma simplifié)
RACINE_PROJET = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE_PROJET))  # pour importer api/

app = QApplication(sys.argv)
fenetre = FenetrePrincipale()
fenetre.show()
sys.exit(app.exec_())
```

**Ce qu’il faut retenir :**

1. La racine du projet est ajoutée à `sys.path` pour que `from api.config import …` fonctionne.
2. Une seule fenêtre `FenetrePrincipale` est créée.
3. La boucle Qt (`app.exec_()`) reste active tant que l’utilisateur n’a pas fermé la fenêtre.

**Commande typique :**

```bash
python client/main.py
```

---

## 3. Architecture en couches

```text
┌─────────────────────────────────────────────────────────┐
│  fenetre_principale.py  (PyQt5 : boutons, combos, tabs) │
└───────────────────────────┬─────────────────────────────┘
                            │ appelle
┌───────────────────────────▼─────────────────────────────┐
│  actions.py  (charger_dataset, entrainer_*, inferer_*)  │
└───────────────────────────┬─────────────────────────────┘
                            │ utilise
┌───────────────────────────▼─────────────────────────────┐
│  facade_api.py : ClientMl  OU  ClientApiHttp            │
└───────────────────────────┬─────────────────────────────┘
                            │
         ┌──────────────────┴──────────────────┐
         │                                     │
   api/ (Python local)              FastAPI (lancer_api.py)
   entrainer_modele, …               POST /entrainer, …
```

Le client **ne compile pas** le C++ : il vérifie que les binaires existent (`cpp_lib/build/ml_*`) et lance l’entraînement via `api/`.

---

## 4. `facade_api.py` : les deux backends

### 4.1 État partagé : `EtatClientMl`

```python
@dataclass
class EtatClientMl:
    dossier_jeu: Path | None = None      # ex. datasets/sujet/brute
    dataset: DatasetPrepare | None = None
    derniere_image: Path | None = None
    dernier_vecteur: np.ndarray | None = None
    cible: Literal["genre", "mode"] = "genre"
    resolution: int = 64                 # 32 ou 64
```

Cet objet mémorise **où** on travaille et **sur quoi** (genre FPS/MOBA/RTS ou mode solo/multi).

### 4.2 `ClientMl` — mode local

Encapsule les appels directs à `api/` :

| Méthode | Appel sous-jacent |
|---------|-------------------|
| `definir_cible("Genre de jeu")` | Met `etat.cible = "genre"`, resynchronise le dataset |
| `definir_resolution(32)` | Écrit `.resolution_active`, recharge les `.npy` |
| `charger_dossier_npy` / `preparer_depuis_brut` | `api.services.dataset` |
| `entrainer(modele)` | `api.services.entrainement.entrainer_modele` (sous-jacent ; l’UI passe par `executer_meilleur_profil`) |
| `entrainer_tous_les_modeles()` | `entrainer_tous` + binaire `ml_runner` (**hors UI principale**) |
| `vectoriser_image(chemin)` | `api.images.vectorisation.image_vers_vecteur_ml` |
| `classifier(libelle, …)` | `api.services.inference.classifier_vecteur` |
| `executer_cas_de_tests()` | `api.services.cas_de_tests.executer_tous_cas_de_tests` |

**Inférence locale :** le vecteur peut être réutilisé en mémoire (`dernier_vecteur`). Si la résolution change, le client re-vectorise automatiquement l’image.

### 4.3 `ClientApiHttp` — capacité REST (hors case UI)

Même interface publique, via **httpx** vers `http://127.0.0.1:8000` (`python lancer_api.py`).  
La fenêtre **n’expose plus** de case « Mode API REST » : ce backend sert une démo manuelle ou des appels HTTP hors UI.
| Méthode | Endpoint HTTP |
|---------|---------------|
| `api_disponible()` | `GET /health` |
| `binaires_pret()` | `GET /systeme/binaires` (repli local si erreur) |
| `_charger_via_api` | `POST /dataset/charger` puis `GET /dataset/etat` |
| `entrainer(modele)` | `POST /entrainer` |
| `entrainer_tous_les_modeles()` | `POST /entrainer/tous` |
| `executer_cas_de_tests()` | `POST /cas-de-tests/executer` |
| `vectoriser_image` | `POST /images/vectoriser` (+ recalcul local pour l’état) |
| `classifier` | `POST /predire` (envoi du **fichier image**, pas du vecteur) |

Un **`ClientMl` interne** (`self._client_local`) sert de secours pour : métriques, graphiques, image aléatoire, synchronisation locale du dataset.

**Avant chaque entraînement API :** `assurer_dataset_sur_serveur()` recharge le jeu sur le serveur via `POST /dataset/charger`.

---

## 5. `actions.py` — logique métier de l’UI

Ce fichier transforme les clics en résultats affichables (`ResultatInference`, `ResultatActionEntrainement`, etc.).

### Fonctions principales

| Fonction | Rôle |
|----------|------|
| `charger_dataset(client, chemin, …)` | Délègue à `api.services.chargement.charger_dataset_depuis_chemin` |
| `tirer_image_aleatoire(client)` | `client.image_aleatoire()` |
| `ouvrir_et_vectoriser(client, chemin)` | Vectorise et met à jour `etat.dernier_vecteur` |
| `inferer_sur_image(client, libelle, …)` | `client.classifier(…)` + formatage du message |
| `executer_meilleur_profil(client, libelle, partition, …)` | **Point d’entrée UI Entraîner** → registre HP genre ≠ mode puis entraînement |
| `entrainer_modele_selectionne(client, libelle)` | Entraînement direct d’un algo (sans profil registre) |
| `entrainer_tous_les_modeles(client)` | Lance `ml_runner` (**hors UI**) |
| `tester_modele_selectionne` / `tester_tous_les_modeles` | Évaluation sur partition (capacité actions) |
| `lancer_tous_cas_de_tests(client)` | 12 CSV synthétiques (via source Cas de tests + Entraîner) |

> `comparer_modeles_sur_image` / export CSV comparaison peuvent exister dans le code actions mais **ne sont plus des boutons** de la fenêtre.

**Modèles compatibles inférence image** (via `_modeles_pour_image`) : classification linéaire, MSV, RBF, PMC ×3, k-NN. La régression linéaire est exclue (tâche de régression, pas de classe sur screenshot).

---

## 6. `fenetre_principale.py` — l’interface (5 groupes)

### 6.1 Zones de l’écran

**Gauche — cinq groupes :**

1. **Que classer ?** — genre (FPS/MOBA/RTS) ou mode (solo/multi)
2. **Données** — jeu du projet / importer un dossier / cas de tests + partition **10 % / 80 % / 20 %**
3. **Algorithme** — combo modèle
4. **Entraîner** — un bouton ; appelle `executer_meilleur_profil` (profils **HP distincts genre ≠ mode**)
5. **Tester une image** — Image au hasard / Téléverser / **Prédire**

**Droite (onglets) :** Résultats (aperçu + graphiques), Métriques, Journal.

**Retiré de l’UI :** Brut/Traité, combo résolution, Entraîner tous, Comparer, case Mode API REST.

### 6.2 Client unique dans la fenêtre

```python
self._client = ClientMl()   # pas de bascule API dans l’UI
```

Le chargement dataset et l’entraînement passent par ce `ClientMl` local.

---

## 7. Trace complète : événement UI → appel API

### 7.1 Actions **synchrones** (thread UI principal)

| Événement UI | Handler | Chaîne d’appels |
|--------------|---------|-----------------|
| Changer cible (groupe 1) | `_changer_cible` | `client.definir_cible` → resync dataset |
| Changer source données (groupe 2) | `_changer_source_donnees` | jeu projet / importer dossier / cas de tests |
| Recharger | `_recharger_donnees` | `charger_dataset` → `api.services.chargement` |
| Image au hasard (groupe 5) | `_action_hasard` | `tirer_image_aleatoire` |
| Téléverser (groupe 5) | `_action_televerser` | `ouvrir_et_vectoriser` → `vectoriser_image` |
| Prédire (groupe 5) | `_action_predire` | `inferer_sur_image` → `classifier_vecteur` |

### 7.2 Actions **asynchrones** (thread secondaire)

| Événement UI | Fonction thread | Effet |
|--------------|-----------------|-------|
| Entraîner (groupe 4) — gameplay | `executer_meilleur_profil` | Registre HP genre ≠ mode → subprocess `ml_*` |
| Entraîner — source cas de tests | `lancer_tous_cas_de_tests` | Batterie 12 cas |

Callback succès : `_apres_entrainement` → journal + métriques + graphiques.  
Callback erreur : `_erreur` → journal + `QMessageBox`.

---

## 8. Threads : `ui_helpers.py`

```text
QThread
  └── Travailleur (QObject)
        └── executer() appelle fonction(*args)
              ├── termine → callback_succes(resultat)
              └── erreur  → callback_erreur(message)
```

**Pourquoi un thread ?** PyQt5 exige que l’interface reste réactive. L’entraînement C++ est bloquant ; sans thread, la fenêtre « gèle ».

**Ce qui n’est PAS threadé :** ouverture / téléversement d’image, prédiction unitaire. Seuls Entraîner (meilleur profil ou cas de tests) partent en arrière-plan.

---

## 9. API REST : capacité hors UI principale

L’API FastAPI (`python lancer_api.py`) et `ClientApiHttp` restent documentés pour une architecture client/serveur. **La fenêtre n’a plus de case** pour basculer.

| Point | Explication |
|-------|-------------|
| **Serveur optionnel** | Lancer `lancer_api.py` seulement pour une démo HTTP manuelle |
| **UI = ClientMl** | Tous les clics des 5 groupes passent en local |
| **Inférence HTTP** | Si on utilise `ClientApiHttp` hors UI : upload fichier via `POST /predire` |
| **Timeouts longs** | PMC gameplay : jusqu’à 1800 s côté API |

En résumé : le mode API sert une **démonstration technique** éventuelle ; le parcours utilisateur standard est 100 % local.

---

## 10. Fichiers et dossiers utiles côté client

| Chemin | Usage |
|--------|-------|
| `datasets/sujet/brute/` | Dataset gameplay par défaut |
| `docs/metriques/registre/meilleurs_hyperparametres.json` | Profils HP distincts genre ≠ mode |
| `cpp_lib/build/ml_*` | Binaires à compiler (`compiler_cpp.ps1`, OpenMP) avant entraînement |
| `cpp-python/resultats/genre/` et `mode/` | Modèles CSV pour inférence |
| `lancer_api.py` | Démarre FastAPI sur le port 8000 (hors case UI) |

---

## 11. Schéma récapitulatif : prédire une image (mode local)

```text
[Clic « Prédire » — groupe 5]
    → fenetre_principale._action_predire
    → actions.inferer_sur_image(client, libelle, chemin_image)
    → client.classifier(libelle, chemin_image=…)
    → api.images.vectorisation.image_vers_vecteur_ml
    → api.cpp.inference.classifier_vecteur
    → lecture CSV (cpp-python/resultats/genre/ ou mode/)
    → ResultatInference dans le journal / métriques
```

```text
[Clic « Entraîner » — groupe 4]
    → executer_meilleur_profil(client, modele, partition, cible)
    → docs/metriques/registre/meilleurs_hyperparametres.json  (HP genre ≠ mode)
    → entrainer_modele → binaires C++ (CPU + OpenMP)
```

Si l’on utilise `ClientApiHttp` **hors UI**, vectorisation + prédiction peuvent passer par `POST /predire`.

---

## 12. Pour aller plus loin

- Architecture : `docs/01_Architecture.md`
- Fonctionnement global : `docs/02_Fonctionnement_global.md`
- Données : `docs/06_DATASETS.md`
- Algorithmes : `docs/07_ALGORITHMES.md`
- Dépendances PyQt5 / httpx : `docs/08_LIBRAIRIES.md`
- Vue d’ensemble : `README.md`
