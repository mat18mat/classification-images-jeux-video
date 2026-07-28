"""Helpers UI : exécution en arrière-plan et textes d'aide."""

from __future__ import annotations

from PyQt5.QtCore import QObject, QThread, pyqtSignal


class Travailleur(QObject):
    """Lance une tâche longue sans bloquer la fenêtre."""

    termine = pyqtSignal(object)
    erreur = pyqtSignal(str)

    def __init__(self, fonction, *arguments, **parametres) -> None:
        super().__init__()
        self._fonction = fonction
        self._arguments = arguments
        self._parametres = parametres

    def executer(self) -> None:
        try:
            resultat = self._fonction(*self._arguments, **self._parametres)
            self.termine.emit(resultat)
        except Exception as erreur:  # noqa: BLE001 — remonter au UI
            self.erreur.emit(str(erreur))


def lancer_dans_thread(parent, fonction, callback_succes, callback_erreur, *arguments, **parametres) -> QThread:
    """
    Lance `fonction` dans un QThread.

    Important : le parent doit conserver une référence au thread et au travailleur
    (sinon le GC Python peut tuer la tâche avant qu'elle ne tourne).
    """
    fil = QThread(parent)
    travailleur = Travailleur(fonction, *arguments, **parametres)
    travailleur.setParent(parent)
    travailleur.moveToThread(fil)

    # Empêcher le GC pendant l'exécution
    if not hasattr(parent, "_taches_actives"):
        parent._taches_actives = []
    parent._taches_actives.append((fil, travailleur))

    def _nettoyer() -> None:
        actifs = getattr(parent, "_taches_actives", [])
        parent._taches_actives = [(f, t) for f, t in actifs if f is not fil]

    fil.started.connect(travailleur.executer)
    travailleur.termine.connect(callback_succes)
    travailleur.erreur.connect(callback_erreur)
    travailleur.termine.connect(fil.quit)
    travailleur.erreur.connect(fil.quit)
    fil.finished.connect(_nettoyer)
    fil.finished.connect(travailleur.deleteLater)
    fil.finished.connect(fil.deleteLater)
    fil.start()
    return fil
