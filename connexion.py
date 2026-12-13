"""Exercice 2 : connexion simulée et fichier de log."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from datetime import datetime


class LoggerMixin:
    """Affiche des messages horodatés."""

    def tracer(self, message):
        """Affiche un message horodaté."""
        print(f"[{datetime.now()}] {message}")


class ConnectionManager(LoggerMixin):
    def __init__(self, service_name):
        """Prépare une connexion à service_name, encore fermée."""
        self.service_name = service_name
        self.connecte = False

    def __enter__(self):
        """Établit la connexion simulée."""
        self.connecte = True
        self.tracer(f"Connexion à {self.service_name} établie.")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """Déconnecte et signale l'erreur éventuelle, sans l'absorber."""
        self.connecte = False
        self.tracer(f"Déconnexion de {self.service_name}.")
        if exc_type:
            print(f"Erreur détectée : {exc_type.__name__} — {exc_value}")
        return False


def executer_tache(service, chemin_log="log.txt", erreur=None):
    """Ouvre le log et la connexion. ExitStack les ferme dans l'ordre inverse."""
    with ExitStack() as stack:
        log = stack.enter_context(open(chemin_log, "a", encoding="utf-8"))
        conn = stack.enter_context(ConnectionManager(service))
        if erreur:
            log.write(f"[{datetime.now()}] Échec sur {conn.service_name}\n")
            raise erreur
        log.write(f"[{datetime.now()}] Tâche effectuée sur {conn.service_name}\n")
    return conn


# Extension : plusieurs connexions traitées en parallèle
def connexions_paralleles(services):
    def traiter(service):
        """Ouvre puis ferme une connexion."""
        with ConnectionManager(service) as conn:
            return conn.service_name

    with ThreadPoolExecutor() as executeur:
        return list(executeur.map(traiter, services))


if __name__ == "__main__":
    executer_tache("Serveur X")

    try:
        executer_tache("Base Y", erreur=RuntimeError("Erreur de traitement"))
    except RuntimeError:
        print("Les deux ressources ont été fermées.")

    connexions_paralleles(["API 1", "API 2"])
