"""Niveau 3 : configurer la Loopback de l'étudiant (RESTCONF et NETCONF)."""
import argparse
from xml.dom import minidom

import requests

from commun import (DELAI, ETUDIANT, PLAN_B, VERIFIER_TLS, executer,
                    numero_etudiant, param, planb)

MASQUE = "255.255.255.255"
YANG_JSON = "application/yang-data+json"

# A VERIFIER : mettre les noms exacts des fichiers du dossier planb
PLANB_NOM = "restconf_hostname.json"
PLANB_INTERFACES = "restconf_interfaces.json"
PLANB_NETCONF = "netconf_loopback.xml"


def nom_loopback():
    return f"Loopback{100 + numero_etudiant()}"


def adresse_loopback():
    return f"10.100.{numero_etudiant()}.1"


def requete(methode, chemin, corps=None):
    """Envoie une requête RESTCONF et renvoie la réponse."""
    url = (f"https://{param('XE_HOST')}:{param('XE_RESTCONF_PORT', '443')}"
           f"/restconf/data/{chemin}")
    return requests.request(methode, url, json=corps,
                            auth=(param("XE_USER"), param("XE_PASSWORD")),
                            headers={"Accept": YANG_JSON, "Content-Type": YANG_JSON},
                            verify=VERIFIER_TLS, timeout=DELAI)


def obtenir(chemin, fichier_planb):
    if PLAN_B:
        return planb(fichier_planb)
    r = requete("GET", chemin)
    r.raise_for_status()
    return r.json()


def interfaces():
    donnees = obtenir("ietf-interfaces:interfaces", PLANB_INTERFACES)
    return donnees["ietf-interfaces:interfaces"]["interface"]


def adresses(interface):
    liste = interface.get("ietf-ip:ipv4", {}).get("address", [])
    return ", ".join(f"{a['ip']}/{a.get('netmask', '')}" for a in liste) or "-"


def lire():
    nom = obtenir("Cisco-IOS-XE-native:native/hostname", PLANB_NOM)
    print(f"Routeur : {nom.get('Cisco-IOS-XE-native:hostname', '?')}")
    print("Interface | Adresse | Active | Description")
    for i in interfaces():
        print(f"{i['name']} | {adresses(i)} | {i.get('enabled')} | "
              f"{i.get('description', '-')}")


def creer():
    nom = nom_loopback()
    corps = {"ietf-interfaces:interface": {
        "name": nom,
        "description": f"Projet Atlas - etudiant {ETUDIANT}",
        "type": "iana-if-type:softwareLoopback",
        "enabled": True,
        "ietf-ip:ipv4": {"address": [{"ip": adresse_loopback(), "netmask": MASQUE}]},
    }}
    if PLAN_B:
        print(f"{nom} : création simulée (plan B)")
        return
    r = requete("PUT", f"ietf-interfaces:interfaces/interface={nom}", corps)
    r.raise_for_status()
    etat = "créée" if r.status_code == 201 else "déjà là, remplacée"
    print(f"{nom} : {etat} (HTTP {r.status_code})")


def verifier():
    nom = nom_loopback()
    for i in interfaces():
        if i["name"] == nom and adresses(i) == f"{adresse_loopback()}/{MASQUE}":
            print(f"Vérification : {nom} {adresses(i)} « {i.get('description', '')} »")
            return True
    print(f"Vérification : {nom} absente ou adresse incorrecte")
    return False


def netconf():
    nom = nom_loopback()
    if PLAN_B:
        xml = planb(PLANB_NETCONF)
    else:
        from ncclient import manager

        filtre = ('<interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">'
                  f"<interface><name>{nom}</name></interface></interfaces>")
        try:
            with manager.connect(host=param("XE_HOST"),
                                 port=int(param("XE_NETCONF_PORT", "830")),
                                 username=param("XE_USER"),
                                 password=param("XE_PASSWORD"),
                                 hostkey_verify=False, look_for_keys=False,
                                 allow_agent=False, timeout=DELAI,
                                 device_params={"name": "iosxe"}) as session:
                xml = session.get_config(source="running",
                                         filter=("subtree", filtre)).xml
        except Exception as e:
            raise SystemExit(f"NETCONF impossible (port 830) : {e}")
    print(minidom.parseString(xml.encode()).toprettyxml(indent="  "))


def supprimer():
    nom = nom_loopback()
    if PLAN_B:
        print(f"{nom} : suppression simulée (plan B)")
        return
    r = requete("DELETE", f"ietf-interfaces:interfaces/interface={nom}")
    if r.status_code == 404:
        print(f"{nom} : déjà absente (HTTP 404)")
        return
    r.raise_for_status()
    print(f"{nom} : supprimée (HTTP {r.status_code})")
    restantes = [i["name"] for i in interfaces()]
    print("Vérification :", "toujours présente" if nom in restantes else "absente")


ACTIONS = {"lire": lire, "creer": creer, "verifier": verifier,
           "netconf": netconf, "supprimer": supprimer}


def main():
    analyseur = argparse.ArgumentParser(description="Loopback de l'étudiant")
    analyseur.add_argument("action", nargs="?", choices=ACTIONS)
    action = analyseur.parse_args().action
    for nom in [action] if action else ["lire", "creer", "verifier", "netconf"]:
        ACTIONS[nom]()


if __name__ == "__main__":
    executer(main)
