"""Niveau 5 : un seul outil pour le campus, le routeur et le datacenter."""
import argparse
import os
import runpy

import datacenter
import routeur
from commun import ETUDIANT, executer

# Le routeur peut rester seul en plan B (sandbox en panne)
if os.getenv("PLAN_B_ROUTEUR", "0") == "1":
    routeur.PLAN_B = True
    import commun

commun.DELAI = 60
datacenter.DELAI = 60
NOTE = " (plan B, simulé)" if routeur.PLAN_B else ""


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
        print(f"1/3 Routeur : {nom} déjà là")
    else:
        routeur.creer()
        print(f"1/3 Routeur : {nom} créée{NOTE}")

    s = datacenter.connexion()
    if tenant_present(s):
        print(f"2/3 Datacenter : {datacenter.TENANT} déjà là")
    else:
        datacenter.deployer(s)
        print(f"2/3 Datacenter : {datacenter.TENANT} créé")

    print("3/3 Vérification :")
    routeur.verifier()
    datacenter.verifier(s)


def etat():
    presente = "présente" if loopback_presente() else "absente"
    print(f"Routeur : {routeur.nom_loopback()} {presente}{NOTE}")
    s = datacenter.connexion()
    present = "présent" if tenant_present(s) else "absent"
    print(f"Datacenter : {datacenter.TENANT} {present}")


def nettoyer():
    if loopback_presente():
        routeur.supprimer()
    else:
        print(f"{routeur.nom_loopback()} : déjà absente{NOTE}")

    s = datacenter.connexion()
    if tenant_present(s):
        datacenter.supprimer(s)
    else:
        print(f"{datacenter.TENANT} : déjà absent")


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