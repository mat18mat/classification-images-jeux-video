import sys
from pathlib import Path

RACINE_PROJET = Path(__file__).resolve().parents[1]
DOSSIER_CLIENT = Path(__file__).resolve().parent

for chemin in (RACINE_PROJET, DOSSIER_CLIENT):
    chemin_str = str(chemin)
    if chemin_str not in sys.path:
        sys.path.insert(0, chemin_str)

from PyQt5.QtWidgets import QApplication
from interface.fenetre_principale import FenetrePrincipale

app = QApplication(sys.argv)
fenetre = FenetrePrincipale()
fenetre.show()
sys.exit(app.exec_())
