"""Exercice : enrichir des classes métier avec des Mixins."""
import json
from abc import ABC, abstractmethod
from datetime import datetime


class Horodatable:
    def horodatage(self):
        print(f"[LOG] Action à {datetime.now()}")


class Validable(ABC):
    """Chaque classe qui hérite de ce mixin doit définir ses propres règles."""

    @abstractmethod
    def champs_obligatoires(self):
        """Retourne les noms des attributs qui ne doivent pas être vides."""

    def valider(self):
        for champ in self.champs_obligatoires():
            if not getattr(self, champ, None):
                raise ValueError(f"{champ.capitalize()} manquant")
        print("Validation OK")


class Serializable:
    def to_json(self):
        # Les attributs commençant par "_" sont internes : on les exclut
        donnees = {k: v for k, v in vars(self).items() if not k.startswith("_")}
        return json.dumps(donnees, ensure_ascii=False, default=str)


class Historisable:
    def ajouter_historique(self, action):
        # La liste est créée au premier appel : aucun __init__ nécessaire
        if not hasattr(self, "_historique"):
            self._historique = []
        self._historique.append((datetime.now(), action))

    def afficher_historique(self):
        for date, action in getattr(self, "_historique", []):
            print(f"{date:%Y-%m-%d %H:%M:%S} - {action}")


class Document(Horodatable, Validable, Serializable, Historisable):
    def __init__(self, titre, contenu):
        self.titre = titre
        self.contenu = contenu

    def champs_obligatoires(self):
        return ["titre"]

    def sauvegarder(self):
        self.horodatage()
        try:
            self.valider()
        except ValueError:
            self.ajouter_historique("Échec de la sauvegarde")
            raise
        self.ajouter_historique("Sauvegarde")
        print(f"Document '{self.titre}' sauvegardé.")


if __name__ == "__main__":
    doc = Document("Rapport", "Contenu important")
    doc.sauvegarder()

    print("\n--- JSON ---")
    print(doc.to_json())

    print("\n--- Document invalide ---")
    vide = Document("", "Sans titre")
    try:
        vide.sauvegarder()
    except ValueError as erreur:
        print(f"Erreur : {erreur}")

    print("\n--- Historiques ---")
    doc.afficher_historique()
    vide.afficher_historique()

    print("\n--- Ordre de résolution (MRO) ---")
    print([classe.__name__ for classe in Document.__mro__])
