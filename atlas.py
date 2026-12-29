"""Niveau 5 : un seul outil pour le campus, le routeur et le datacenter."""
import argparse
import os
import runpy

import commun
import datacenter
import routeur
from commun import ETUDIANT, executer

# Chaque sandbox en panne peut passer indépendamment en mode plan B
if os.getenv("PLAN_B_ROUTEUR", "0") == "1":
    routeur.PLAN_B = True
if os.getenv("PLAN_B_APIC", "0") == "1":
    datacenter.PLAN_B = True

commun.DELAI = 60
routeur.DELAI = 60
datacenter.DELAI = 60
NOTE_ROUTEUR = " (plan B, simulé)" if routeur.PLAN_B else ""
NOTE_APIC = " (plan B, simulé)" if datacenter.PLAN_B else ""


def loopback_presente():
    return any(i["name"] == routeur.nom_loopback() for i in routeur.interfaces())


def tenant_present(s):
    return datacenter.TENANT in datacenter.lister_tenants(s)


def inventaire():
    runpy.run_module("inventaire", run_name="__main__")


def sante():
    runpy.run_module("sante", run_name="__main__")


def deployer():
    print(f"Déploiement de l'application de l'étudiant {ETUDIANT}")
    nom = routeur.nom_loopback()
    if loopback_presente():
        print(f"1/3 Routeur : {nom} déjà là{NOTE_ROUTEUR}")
    else:
        routeur.creer()
        print(f"1/3 Routeur : {nom} créée{NOTE_ROUTEUR}")

    s = datacenter.connexion()
    if tenant_present(s):
        print(f"2/3 Datacenter : {datacenter.TENANT} déjà là{NOTE_APIC}")
    else:
        datacenter.deployer(s)
        print(f"2/3 Datacenter : {datacenter.TENANT} créé{NOTE_APIC}")

    print("3/3 Vérification :")
    routeur.verifier()
    datacenter.verifier(s)


def etat():
    presente = "présente" if loopback_presente() else "absente"
    print(f"Routeur : {routeur.nom_loopback()} {presente}{NOTE_ROUTEUR}")
    s = datacenter.connexion()
    present = "présent" if tenant_present(s) else "absent"
    print(f"Datacenter : {datacenter.TENANT} {present}{NOTE_APIC}")


def nettoyer():
    if loopback_presente():
        routeur.supprimer()
    else:
        print(f"{routeur.nom_loopback()} : déjà absente{NOTE_ROUTEUR}")

    s = datacenter.connexion()
    if tenant_present(s):
        datacenter.supprimer(s)
    else:
        print(f"{datacenter.TENANT} : déjà absent{NOTE_APIC}")


COMMANDES = {
    "inventaire": (inventaire, "inventaire du campus"),
    "sante": (sante, "rapport de santé du campus"),
    "deployer": (deployer, "crée la Loopback et le tenant, puis vérifie"),
    "etat": (etat, "indique si la Loopback et le tenant sont présents"),
    "nettoyer": (nettoyer, "supprime la Loopback et le tenant"),
}


def main():
    analyseur = argparse.ArgumentParser(description="Outil NetOps Atlas")
    sous = analyseur.add_subparsers(dest="commande", required=True)
    for nom, (_, aide) in COMMANDES.items():
        sous.add_parser(nom, help=aide)
    COMMANDES[analyseur.parse_args().commande][0]()


if __name__ == "__main__":
    executer(main)