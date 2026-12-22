"""Exercice 2 : mixins de sérialisation, historique et journalisation."""
import csv
import io
import json
import xml.etree.ElementTree as ET
from datetime import datetime


class Serializable:
    def donnees(self):
        """Attributs métier : sans l'historique ni les attributs internes."""
        return {k: v for k, v in vars(self).items()
                if k != "historique" and not k.startswith("_")}

    def to_json(self):
        return json.dumps(self.donnees(), ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str):
        return cls(**json.loads(json_str))


class Historisable:
    def __init__(self):
        self.historique = []

    def enregistrer_etat(self):
        etat = {k: v for k, v in vars(self).items()
                if k != "historique" and not k.startswith("_")}
        self.historique.append((datetime.now(), etat))


class Journalisable:
    def journaliser(self, message):
        print(f"[Journal] {datetime.now()}: {message}")


# --- Extensions ---
class Horodatable:
    def horodater(self):
        # Attribut interne (préfixe _) : il n'apparaît pas dans les exports
        self._derniere_operation = datetime.now()

    @property
    def derniere_operation(self):
        return getattr(self, "_derniere_operation", None)


class ExportableCSV:
    def to_csv(self):
        sortie = io.StringIO()
        donnees = self.donnees()
        ecrivain = csv.DictWriter(sortie, fieldnames=donnees.keys(),
                                  lineterminator="\n")
        ecrivain.writeheader()
        ecrivain.writerow(donnees)
        return sortie.getvalue()


class ExportableXML:
    def to_xml(self):
        racine = ET.Element(type(self).__name__.lower())
        for cle, valeur in self.donnees().items():
            ET.SubElement(racine, cle).text = str(valeur)
        return ET.tostring(racine, encoding="unicode")


# --- Base commune, pour ne pas répéter la liste des mixins ---
class ObjetMetier(Serializable, Historisable, Journalisable,
                  Horodatable, ExportableCSV, ExportableXML):
    article = "du"  # pour les messages du journal

    def mettre_a_jour(self, champ, valeur):
        self.journaliser(
            f"Modification {self.article} "
            f"{type(self).__name__.lower()} {self.id}")
        self.enregistrer_etat()  # état AVANT la modification
        setattr(self, champ, valeur)
        self.horodater()


# --- Classes métier ---
class Contrat(ObjetMetier):
    def __init__(self, id, description):
        super().__init__()
        self.id = id
        self.description = description

    def modifier(self, nouvelle_desc):
        self.mettre_a_jour("description", nouvelle_desc)


class Commande(ObjetMetier):
    article = "de la"

    def __init__(self, id, montant):
        super().__init__()
        self.id = id
        self.montant = montant

    def modifier(self, nouveau_montant):
        self.mettre_a_jour("montant", nouveau_montant)


class Client(ObjetMetier):
    def __init__(self, id, nom):
        super().__init__()
        self.id = id
        self.nom = nom

    def modifier(self, nouveau_nom):
        self.mettre_a_jour("nom", nouveau_nom)


if __name__ == "__main__":
    c = Contrat(1, "Initial")
    c.modifier("Révisé")
    print(c.to_json())

    print("\n--- Historique ---")
    for date, etat in c.historique:
        print(date, etat)
    print("Dernière opération :", c.derniere_operation)

    print("\n--- Reconstruction depuis JSON ---")
    print(Contrat.from_json(c.to_json()).description)

    print("\n--- Exports ---")
    print(c.to_csv(), end="")
    print(c.to_xml())

    print("\n--- Autres classes métier ---")
    commande = Commande(10, 250.0)
    commande.modifier(300.0)
    print(commande.to_json())

    client = Client(5, "Amine")
    client.modifier("Amine Alaoui")
    print(client.to_xml())
