"""Fenêtre principale PyQt5 — flux simple : question → données → algo → entraîner."""

from __future__ import annotations

from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import (
    QComboBox,
    QFileDialog,
    QGroupBox,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import numpy as np

from api.config import DOSSIER_SUJET_BRUTE
from api.registre_algorithmes import depuis_libelle_client, libelles_pour_client
from api.services.meilleurs_hyperparametres import (
    DOSSIER_GRAPH_FINAL,
    LIBELLES_PARTITION,
    obtenir_meilleur_depuis_libelle,
)
from client.actions import (
    charger_dataset,
    executer_meilleur_profil,
    inferer_sur_image,
    lancer_tous_cas_de_tests,
    ouvrir_et_vectoriser,
    tirer_image_aleatoire,
)
from client.facade_api import ClientMl
from client.interface.style_fenetre_principale import STYLESHEET
from client.interface.ui_helpers import lancer_dans_thread

# Dossier des cas de tests du syllabus
DOSSIER_CAS_TESTS = Path(__file__).resolve().parents[2] / "datasets" / "cas de tests"


def _bouton(texte: str, *, secondaire: bool = False) -> QPushButton:
    bouton = QPushButton(texte)
    bouton.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
    bouton.setMinimumHeight(38)
    if secondaire:
        bouton.setObjectName("secondaire")
    return bouton


class FenetrePrincipale(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Client ML — Gameplay")
        self.resize(1100, 720)
        self.setStyleSheet(STYLESHEET)

        self._client = ClientMl()
        self._taches_actives: list = []
        self._source_donnees = "projet"  # projet | dossier | cas_tests
        self._dossier_choisi: Path | None = None
        self._chemin_image: Path | None = None

        self._construire_ui()
        self._connecter_signaux()
        self._appliquer_source_projet(silencieux=True)
        self._remplir_metriques_modele()
        self.onglets.setCurrentWidget(self.zone_metriques)

    def _construire_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        racine = QVBoxLayout(central)
        racine.setContentsMargins(12, 12, 12, 12)
        racine.setSpacing(8)

        titre = QLabel("Gameplay ML")
        titre.setObjectName("titre")
        racine.addWidget(titre)

        self.label_statut = QLabel("Choisissez la question, les données, l’algo, puis Entraîner.")
        self.label_statut.setObjectName("statut")
        self.label_statut.setWordWrap(True)
        racine.addWidget(self.label_statut)

        splitter = QSplitter(Qt.Horizontal)
        racine.addWidget(splitter, stretch=1)

        gauche_w = QWidget()
        gauche_w.setMinimumWidth(300)
        gauche_w.setMaximumWidth(380)
        gauche = QVBoxLayout(gauche_w)
        gauche.setSpacing(10)

        # --- 1. Mode / question ---
        g1 = QGroupBox("1. Que classer ?")
        l1 = QVBoxLayout(g1)
        self.combo_cible = QComboBox()
        self.combo_cible.addItems(
            [
                "Type de jeu (FPS / MOBA / RTS)",
                "Mode de jeu (solo / multi)",
            ]
        )
        l1.addWidget(self.combo_cible)
        gauche.addWidget(g1)

        # --- 2. Dataset ---
        g2 = QGroupBox("2. Données")
        l2 = QVBoxLayout(g2)
        hint2 = QLabel("Une seule source à la fois.")
        hint2.setObjectName("hint")
        self.combo_donnees = QComboBox()
        self.combo_donnees.addItems(
            [
                "Jeu du projet (899 vecteurs)",
                "Importer un dossier…",
                "Cas de tests du cours",
            ]
        )
        self.label_donnees = QLabel("Source : jeu du projet")
        self.label_donnees.setObjectName("hint")
        self.label_donnees.setWordWrap(True)
        self.btn_recharger = _bouton("Recharger les données", secondaire=True)
        label_part = QLabel("Entraîner / mesurer sur")
        label_part.setObjectName("hint")
        self.combo_partition = QComboBox()
        # 10 % = essai rapide, 80 % = train, 20 % = validation test
        self.combo_partition.addItems(
            [
                LIBELLES_PARTITION["pilote_10"],
                LIBELLES_PARTITION["train_80"],
                LIBELLES_PARTITION["test_20"],
            ]
        )
        self.combo_partition.setCurrentText(LIBELLES_PARTITION["test_20"])
        self.combo_partition.setToolTip(
            "10 % : essai rapide (pilote)\n"
            "80 % : jeu d’entraînement\n"
            "20 % : jeu de validation / test"
        )
        l2.addWidget(hint2)
        l2.addWidget(self.combo_donnees)
        l2.addWidget(self.label_donnees)
        l2.addWidget(self.btn_recharger)
        l2.addWidget(label_part)
        l2.addWidget(self.combo_partition)
        gauche.addWidget(g2)

        # --- 3. Algo ---
        g3 = QGroupBox("3. Algorithme")
        l3 = QVBoxLayout(g3)
        self.combo_modele = QComboBox()
        self.combo_modele.addItems(libelles_pour_client())
        l3.addWidget(self.combo_modele)
        gauche.addWidget(g3)

        # --- 4. Entraîner ---
        g4 = QGroupBox("4. Entraîner")
        l4 = QVBoxLayout(g4)
        hint4 = QLabel(
            "Meilleurs réglages auto (type ou mode).\n"
            "La partition 10 % / 80 % / 20 % est choisie à l’étape 2.\n"
            "Peut prendre plusieurs minutes."
        )
        hint4.setObjectName("hint")
        hint4.setWordWrap(True)
        self.btn_entrainer = _bouton("Entraîner")
        l4.addWidget(hint4)
        l4.addWidget(self.btn_entrainer)
        gauche.addWidget(g4)

        # --- 5. Image ---
        g5 = QGroupBox("5. Tester une image")
        l5 = QVBoxLayout(g5)
        hint5 = QLabel("Après l’entraînement : image du jeu ou fichier à téléverser.")
        hint5.setObjectName("hint")
        hint5.setWordWrap(True)
        self.btn_hasard = _bouton("Image au hasard (dataset)", secondaire=True)
        self.btn_televerser = _bouton("Téléverser une image…", secondaire=True)
        self.btn_predire = _bouton("Prédire")
        self.label_image_info = QLabel("Aucune image sélectionnée.")
        self.label_image_info.setObjectName("hint")
        self.label_image_info.setWordWrap(True)
        l5.addWidget(hint5)
        l5.addWidget(self.btn_hasard)
        l5.addWidget(self.btn_televerser)
        l5.addWidget(self.btn_predire)
        l5.addWidget(self.label_image_info)
        gauche.addWidget(g5)
        gauche.addStretch()
        splitter.addWidget(gauche_w)

        # Droite : résultats
        self.onglets = QTabWidget()
        self.zone_metriques = QTextEdit()
        self.zone_metriques.setReadOnly(True)
        self.zone_log = QTextEdit()
        self.zone_log.setReadOnly(True)
        self.label_apercu = QLabel("Aperçu : utilisez « Image au hasard » ou « Téléverser ».")
        self.label_apercu.setAlignment(Qt.AlignCenter)
        self.label_apercu.setMinimumHeight(180)
        self.label_graphique = QLabel("Graphique principal")
        self.label_graphique.setAlignment(Qt.AlignCenter)
        self.label_graphique.setMinimumHeight(200)
        self.label_graphique_2 = QLabel("Graphique secondaire")
        self.label_graphique_2.setAlignment(Qt.AlignCenter)
        self.label_graphique_2.setMinimumHeight(180)
        visu = QWidget()
        lv = QVBoxLayout(visu)
        lv.addWidget(self.label_apercu)
        lv.addWidget(self.label_graphique)
        lv.addWidget(self.label_graphique_2)
        self.onglets.addTab(visu, "Résultats")
        self.onglets.addTab(self.zone_metriques, "Métriques")
        self.onglets.addTab(self.zone_log, "Journal")
        splitter.addWidget(self.onglets)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([320, 780])

    def _connecter_signaux(self) -> None:
        self.combo_cible.currentTextChanged.connect(self._changer_cible)
        self.combo_modele.currentTextChanged.connect(self._changer_modele)
        self.combo_donnees.currentIndexChanged.connect(self._changer_source_donnees)
        self.btn_recharger.clicked.connect(self._recharger_donnees)
        self.btn_entrainer.clicked.connect(self._action_entrainer)
        self.btn_hasard.clicked.connect(self._action_hasard)
        self.btn_televerser.clicked.connect(self._action_televerser)
        self.btn_predire.clicked.connect(self._action_predire)

    def _changer_modele(self, _libelle: str = "") -> None:
        self._remplir_metriques_modele()
        self.onglets.setCurrentWidget(self.zone_metriques)

    def _journal(self, message: str) -> None:
        self.zone_log.append(message)

    def _cible(self) -> str:
        return "mode" if "mode" in self.combo_cible.currentText().lower() else "genre"

    def _afficher_pixmap(self, label: QLabel, chemin: Path, *, largeur: int = 640, hauteur: int = 360) -> bool:
        if not chemin.is_file():
            return False
        pixmap = QPixmap(str(chemin)).scaled(
            largeur, hauteur, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        label.setPixmap(pixmap)
        return True

    def _apercu_depuis_vecteur(self) -> bool:
        """Reconstruit une miniature 32×32 RGB depuis le vecteur courant."""
        vecteur = self._client.etat.dernier_vecteur
        if vecteur is None:
            return False
        res = int(self._client.etat.resolution)
        attendu = res * res * 3
        plat = np.asarray(vecteur, dtype=np.float64).ravel()
        if plat.size != attendu:
            return False
        rgb = np.clip(plat.reshape(res, res, 3) * 255.0, 0, 255).astype(np.uint8)
        # QImage attend des lignes contiguës RGB888
        rgb = np.ascontiguousarray(rgb)
        image = QImage(rgb.data, res, res, res * 3, QImage.Format_RGB888).copy()
        pixmap = QPixmap.fromImage(image).scaled(
            256, 256, Qt.KeepAspectRatio, Qt.FastTransformation
        )
        self.label_apercu.setPixmap(pixmap)
        return True

    def _graphiques_pour_modele(self) -> list[Path]:
        """
        Graphiques utiles, par priorité :
        1) comparaison finale train/test (campagne d'optimisation)
        2) courbe de convergence
        3) matrice de confusion / comparaison modèles
        (on évite vue_modele.png qui est peu lisible en multi-classes)
        """
        cible = self._cible()
        try:
            algo = depuis_libelle_client(self.combo_modele.currentText())
            prefixe = algo.prefixe_resultats
        except Exception:
            prefixe = "pmc_tanh"

        racine = Path(__file__).resolve().parents[2]
        ordres = [
            DOSSIER_GRAPH_FINAL / (
                "comparaison_finale_genre_train_test.png"
                if cible == "genre"
                else "comparaison_finale_mode_train_test.png"
            ),
            DOSSIER_GRAPH_FINAL / "comparaison_finale_train_test.png",
            racine / "cpp-python" / "rapports" / prefixe / f"brute_{cible}" / "convergence.png",
            racine / "datasets" / "sujet" / "graphiques" / "evaluation_test" / cible / f"confusion_{prefixe}.png",
            racine / "datasets" / "sujet" / "graphiques" / "evaluation_test" / cible / "comparaison_modeles.png",
            racine / "docs" / "graphiques" / cible / "comparaisons" / "comparaison_modeles.png",
        ]
        vus: list[Path] = []
        for chemin in ordres:
            if chemin.is_file() and chemin not in vus:
                vus.append(chemin)
        return vus

    def _remplir_metriques_modele(self, *, prediction_texte: str | None = None) -> None:
        """Remplit l'onglet Métriques (registre + éventuelle prédiction)."""
        cible = self._cible()
        modele = self.combo_modele.currentText()
        lignes = [
            f"Question : {cible}",
            f"Algorithme : {modele}",
            "",
        ]
        if prediction_texte:
            lignes.extend(["=== Prédiction ===", prediction_texte, ""])

        info = obtenir_meilleur_depuis_libelle(modele, cible)
        if info is not None:
            lignes.extend(
                [
                    "=== Meilleurs scores enregistrés (optimisation) ===",
                    f"Itération : {info.get('iteration')}",
                    f"Train : {100 * float(info['train_accuracy']):.1f} %",
                    f"Test  : {100 * float(info['test_accuracy']):.1f} %",
                    f"Phase : {info.get('phase', '—')}",
                    "",
                ]
            )
        else:
            lignes.append("Aucun score optimal enregistré pour ce couple algo / question.")
            lignes.append("")

        graphs = self._graphiques_pour_modele()
        if graphs:
            self._afficher_pixmap(self.label_graphique, graphs[0])
            lignes.append(f"Graphique 1 : {graphs[0].name}")
            if len(graphs) > 1:
                self._afficher_pixmap(self.label_graphique_2, graphs[1], largeur=640, hauteur=280)
                lignes.append(f"Graphique 2 : {graphs[1].name}")
            else:
                self.label_graphique_2.setText("Pas de second graphique pour ce modèle.")
        else:
            self.label_graphique.setText(
                "Aucun graphique d’optimisation trouvé.\nLancez Entraîner pour en générer."
            )
            self.label_graphique_2.setText("")
            lignes.append("Aucun graphique trouvé (lancez Entraîner).")

        self.zone_metriques.setPlainText("\n".join(lignes))

    def _changer_cible(self, libelle: str) -> None:
        self._client.definir_cible(libelle)
        self._journal(f"Question : {libelle}")
        self.label_statut.setText(f"Question : {libelle}")
        self._remplir_metriques_modele()
        self.onglets.setCurrentWidget(self.zone_metriques)

    def _changer_source_donnees(self, index: int) -> None:
        if index == 0:
            self._appliquer_source_projet()
        elif index == 1:
            dossier = QFileDialog.getExistingDirectory(self, "Importer un dossier de données")
            if not dossier:
                self.combo_donnees.blockSignals(True)
                self.combo_donnees.setCurrentIndex(0 if self._source_donnees == "projet" else 2)
                self.combo_donnees.blockSignals(False)
                return
            self._appliquer_source_dossier(Path(dossier))
        else:
            self._appliquer_source_cas_tests()

    def _recharger_donnees(self) -> None:
        if self._source_donnees == "projet":
            self._appliquer_source_projet()
        elif self._source_donnees == "dossier" and self._dossier_choisi is not None:
            self._appliquer_source_dossier(self._dossier_choisi)
        else:
            self._appliquer_source_cas_tests()

    def _appliquer_source_projet(self, *, silencieux: bool = False) -> None:
        self._source_donnees = "projet"
        self._dossier_choisi = DOSSIER_SUJET_BRUTE
        resultat = charger_dataset(
            self._client,
            DOSSIER_SUJET_BRUTE,
            type_dataset="Brut",
            libelle_cible=self.combo_cible.currentText(),
        )
        self.label_donnees.setText("Source : jeu du projet (899 vecteurs 32×32)")
        self.combo_partition.setEnabled(True)
        msg = "Jeu du projet chargé." if resultat.ok else resultat.message
        if not silencieux or not resultat.ok:
            self._journal(msg)
        self.label_statut.setText(msg if resultat.ok else f"Erreur : {msg}")
        if not resultat.ok and not silencieux:
            QMessageBox.warning(self, "Données", resultat.message)

    def _appliquer_source_dossier(self, dossier: Path) -> None:
        self._source_donnees = "dossier"
        self._dossier_choisi = dossier
        # "Autre" pointe le dossier ; "Brut" synchronise si vecteurs présents
        type_ds = "Brut"
        resultat = charger_dataset(
            self._client,
            dossier,
            type_dataset=type_ds,
            libelle_cible=self.combo_cible.currentText(),
        )
        if not resultat.ok:
            resultat = charger_dataset(
                self._client,
                dossier,
                type_dataset="Autre",
                libelle_cible=self.combo_cible.currentText(),
            )
        self.label_donnees.setText(f"Source : {dossier}")
        self.combo_partition.setEnabled(True)
        self._journal(resultat.message)
        self.label_statut.setText(resultat.message if resultat.ok else f"Erreur : {resultat.message}")
        if not resultat.ok:
            QMessageBox.warning(self, "Données", resultat.message)

    def _appliquer_source_cas_tests(self) -> None:
        self._source_donnees = "cas_tests"
        self._dossier_choisi = DOSSIER_CAS_TESTS
        if not DOSSIER_CAS_TESTS.is_dir():
            msg = f"Dossier introuvable : {DOSSIER_CAS_TESTS}"
            self.label_donnees.setText(msg)
            self._journal(msg)
            self.label_statut.setText(msg)
            QMessageBox.warning(self, "Cas de tests", msg)
            return
        resultat = charger_dataset(
            self._client,
            DOSSIER_CAS_TESTS,
            type_dataset="Autre",
            libelle_cible=self.combo_cible.currentText(),
        )
        self.label_donnees.setText("Source : cas de tests du cours")
        self.combo_partition.setEnabled(False)
        self._journal(resultat.message)
        self.label_statut.setText(
            "Cas de tests prêts — Entraîner lancera la batterie du cours."
            if resultat.ok
            else resultat.message
        )
        if not resultat.ok:
            QMessageBox.warning(self, "Cas de tests", resultat.message)

    def _set_busy(self, actif: bool, message: str = "") -> None:
        for w in (
            self.btn_entrainer,
            self.btn_hasard,
            self.btn_televerser,
            self.btn_predire,
            self.combo_cible,
            self.combo_donnees,
            self.combo_modele,
            self.combo_partition,
            self.btn_recharger,
        ):
            w.setEnabled(not actif)
        # Cas de tests : pas de partition 10/20/80
        if not actif and self._source_donnees == "cas_tests":
            self.combo_partition.setEnabled(False)
        if actif:
            self.label_statut.setText(f"En cours : {message}\nPatientez…")
            self.onglets.setCurrentWidget(self.zone_log)
            self._journal(f"→ {message}…")
        else:
            self.label_statut.setText(message or "Prêt.")

    def _action_entrainer(self) -> None:
        # Cas de tests : lance la batterie syllabus
        if self._source_donnees == "cas_tests":
            self._set_busy(True, "Cas de tests du cours")
            lancer_dans_thread(
                self,
                lancer_tous_cas_de_tests,
                self._apres_entrainement,
                self._erreur,
                self._client,
            )
            return

        if self._client.etat.dossier_jeu is None:
            QMessageBox.information(self, "Entraîner", "Chargez d’abord des données (étape 2).")
            return

        modele = self.combo_modele.currentText()
        cible = self._cible()
        partition = self.combo_partition.currentText()
        self._client.definir_cible("Mode" if cible == "mode" else "Type")
        self._set_busy(True, f"Entraînement — {modele} / {partition}")
        lancer_dans_thread(
            self,
            executer_meilleur_profil,
            self._apres_entrainement,
            self._erreur,
            self._client,
            modele,
            partition,
            reentrainer=True,
            cible=cible,
        )

    def _apres_entrainement(self, resultat) -> None:
        ok = getattr(resultat, "ok", True)
        message = getattr(resultat, "message", str(resultat))
        self._journal(message)
        metriques = getattr(resultat, "metriques_texte", "") or ""
        if metriques:
            self.zone_metriques.setPlainText(metriques)
        else:
            self._remplir_metriques_modele(prediction_texte=message)

        graph_ok = False
        for candidat in (
            getattr(resultat, "graphique", None),
            getattr(resultat, "graphique_modele", None),
        ):
            if candidat is None:
                continue
            chemin = Path(candidat)
            if chemin.is_file() and chemin.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                self._afficher_pixmap(self.label_graphique, chemin)
                graph_ok = True
                break
            if chemin.is_file():
                self._journal(f"Courbe : {chemin}")
        if not graph_ok:
            fallbacks = self._graphiques_pour_modele()
            if fallbacks:
                self._afficher_pixmap(self.label_graphique, fallbacks[0])
                if len(fallbacks) > 1:
                    self._afficher_pixmap(self.label_graphique_2, fallbacks[1], largeur=640, hauteur=280)
                graph_ok = True

        self.onglets.setCurrentIndex(0 if graph_ok else 1)
        self._set_busy(False, "Entraînement terminé." if ok else "Échec — voir le Journal.")
        if not ok:
            QMessageBox.warning(self, "Entraîner", message)

    def _afficher_apercu(self, chemin: Path) -> None:
        if chemin.is_file() and chemin.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".bmp"}:
            self._afficher_pixmap(self.label_apercu, chemin, largeur=360, hauteur=240)
            self.label_image_info.setText(f"Image : {chemin.name}")
        else:
            if not self._apercu_depuis_vecteur():
                self.label_apercu.setText(f"Échantillon\n{chemin.name}")
            self.label_image_info.setText(f"Échantillon : {chemin.name}")
        self.onglets.setCurrentIndex(0)

    def _action_hasard(self) -> None:
        if self._client.etat.dataset is None:
            QMessageBox.information(
                self, "Image", "Chargez d’abord des données (étape 2)."
            )
            return
        resultat = tirer_image_aleatoire(self._client)
        self._journal(resultat.message)
        if not resultat.ok:
            QMessageBox.information(self, "Image", resultat.message)
            return
        if resultat.chemin_image is not None:
            self._chemin_image = resultat.chemin_image
            self._afficher_apercu(resultat.chemin_image)
            self.label_statut.setText("Échantillon prêt — cliquez sur Prédire.")

    def _action_televerser(self) -> None:
        chemin, _ = QFileDialog.getOpenFileName(
            self,
            "Téléverser une image",
            "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)",
        )
        if not chemin:
            return
        fichier = Path(chemin)
        resultat = ouvrir_et_vectoriser(self._client, fichier)
        self._journal(resultat.message)
        if not resultat.ok:
            QMessageBox.warning(self, "Image", resultat.message)
            return
        self._chemin_image = fichier
        self._afficher_apercu(fichier)
        self.label_statut.setText(f"Image téléversée : {fichier.name}")

    def _action_predire(self) -> None:
        if self._chemin_image is None and self._client.etat.dernier_vecteur is None:
            QMessageBox.information(
                self,
                "Prédire",
                "Choisissez une image au hasard ou téléversez un fichier.",
            )
            return
        resultat = inferer_sur_image(
            self._client,
            self.combo_modele.currentText(),
            chemin_image=self._chemin_image,
            vecteur=self._client.etat.dernier_vecteur,
        )
        self._journal(resultat.message)
        self.label_statut.setText(resultat.message)
        if not resultat.ok:
            QMessageBox.warning(self, "Prédire", resultat.message)
            return
        # Afficher métriques + aperçu + graphique existant
        if self._chemin_image is not None:
            self._afficher_apercu(self._chemin_image)
        self._remplir_metriques_modele(prediction_texte=resultat.message)
        self.onglets.setCurrentWidget(self.zone_metriques)

    def _erreur(self, message: str) -> None:
        self._set_busy(False, "Erreur — voir le Journal.")
        self._journal(f"Erreur : {message}")
        QMessageBox.critical(self, "Erreur", message)
