"""Exercice 3 : gestion de tâches professionnelles avec des mixins."""
import datetime


class ValidationMixin:
    """Contrôle le titre à chaque affectation, y compris à la création."""

    def __setattr__(self, nom, valeur):
        if nom == "titre" and (not isinstance(valeur, str) or not valeur.strip()):
            raise ValueError("Le titre est obligatoire et ne peut pas être vide.")
        super().__setattr__(nom, valeur)


class HistoriqueMixin:
    """Conserve les anciennes versions de la description."""

    def enregistrer_version(self, contenu):
        if not hasattr(self, "_historique"):
            self._historique = []
        self._historique.append((datetime.datetime.now(), contenu))

    def afficher_historique(self):
        versions = getattr(self, "_historique", [])
        if not versions:
            print("Aucune ancienne version.")
            return
        for numero, (date, contenu) in enumerate(versions, start=1):
            print(f"Version {numero} (remplacée le "
                  f"{date:%d/%m/%Y à %H:%M:%S}) : {contenu}")


class JournalisationMixin:
    """Affiche une trace des actions."""

    def journaliser(self, action):
        date = datetime.datetime.now()
        print(f"[{date:%Y-%m-%d %H:%M:%S}] {action}")


class Tâche(ValidationMixin, HistoriqueMixin, JournalisationMixin):
    def __init__(self, titre, description):
        self.titre = titre
        self.description = description
        self.date_creation = datetime.datetime.now()
        self.journaliser(f"Création de la tâche « {self.titre} »")

    def mettre_a_jour(self, description):
        if description == self.description:
            self.journaliser(f"Aucun changement pour « {self.titre} »")
            return
        self.enregistrer_version(self.description)
        self.description = description
        self.journaliser(f"Modification de la tâche « {self.titre} »")


if __name__ == "__main__":
    tache = Tâche("Rapport mensuel", "Rédiger le brouillon")
    tache.mettre_a_jour("Relire le brouillon")
    tache.mettre_a_jour("Envoyer la version finale")

    print(f"\nDescription actuelle : {tache.description}")
    print("\n--- Historique ---")
    tache.afficher_historique()

    print("\n--- Tests de validation ---")
    try:
        Tâche("   ", "Tâche sans titre")
    except ValueError as erreur:
        print(f"Erreur à la création : {erreur}")

    try:
        tache.titre = ""
    except ValueError as erreur:
        print(f"Erreur à la modification : {erreur}")
    print(f"Titre conservé : {tache.titre}")
