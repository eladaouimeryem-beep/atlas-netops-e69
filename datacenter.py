"""Niveau 4 : déployer le tenant de l'application boutique sur l'APIC."""
import argparse

import requests

from commun import (DELAI, ETUDIANT, PLAN_B, VERIFIER_TLS, executer,
                    numero_etudiant, param, planb)

TENANT = f"Atlas-{ETUDIANT}"


def objet(classe, enfants=None, **attributs):
    contenu = {"attributes": attributs}
    if enfants:
        contenu["children"] = enfants
    return {classe: contenu}


def url(chemin):
    return f"{param('APIC_URL').rstrip('/')}{chemin}"


def connexion():
    s = requests.Session()
    s.verify = VERIFIER_TLS
    if PLAN_B:
        return s
    corps = objet("aaaUser", name=param("APIC_USER"), pwd=param("APIC_PASSWORD"))
    s.post(url("/api/aaaLogin.json"), json=corps, timeout=DELAI).raise_for_status()
    return s


def obtenir(s, chemin, fichier_planb):
    if PLAN_B:
        return planb(fichier_planb)["imdata"]
    r = s.get(url(chemin), timeout=DELAI)
    r.raise_for_status()
    return r.json()["imdata"]


def lister_tenants(s):
    donnees = obtenir(s, "/api/class/fvTenant.json", "aci_tenants.json")
    return [t["fvTenant"]["attributes"]["name"] for t in donnees]


def lister(s):
    noms = lister_tenants(s)
    print(f"{len(noms)} tenants sur l'APIC : {', '.join(noms)}")


def modele_tenant():
    sous_reseau = f"10.{100 + numero_etudiant()}.1.1/24"

    def epg(nom, relation):
        return objet("fvAEPg", name=nom, enfants=[
            objet("fvRsBd", tnFvBDName="bd-boutique"),
            objet(relation, tnVzBrCPName="web-vers-db")])

    return objet("fvTenant", name=TENANT, enfants=[
        objet("fvCtx", name="vrf-prod"),
        objet("fvBD", name="bd-boutique", enfants=[
            objet("fvRsCtx", tnFvCtxName="vrf-prod"),
            objet("fvSubnet", ip=sous_reseau)]),
        objet("vzFilter", name="postgresql", enfants=[
            objet("vzEntry", name="tcp-5432", etherT="ip", prot="tcp",
                  dFromPort="5432", dToPort="5432")]),
        objet("vzBrCP", name="web-vers-db", enfants=[
            objet("vzSubj", name="sql", enfants=[
                objet("vzRsSubjFiltAtt", tnVzFilterName="postgresql")])]),
        objet("fvAp", name="boutique", enfants=[
            epg("web", "fvRsCons"),
            epg("db", "fvRsProv")])])


def deployer(s):
    if PLAN_B:
        print(f"{TENANT} : déploiement simulé (plan B)")
        return
    r = s.post(url("/api/mo/uni.json"), json=modele_tenant(), timeout=DELAI)
    r.raise_for_status()
    print(f"{TENANT} : déployé (HTTP {r.status_code})")


def verifier(s):
    chemin = (f"/api/mo/uni/tn-{TENANT}.json?query-target=subtree"
              "&target-subtree-class=fvCtx,fvBD,fvAEPg,vzBrCP")
    donnees = obtenir(s, chemin, "aci_tenant_contenu.json")
    libelles = {"fvCtx": "VRF", "fvBD": "Bridge domain",
                "fvAEPg": "EPG", "vzBrCP": "Contrat"}
    if not donnees:
        print(f"{TENANT} : aucun objet trouvé")
    for element in donnees:
        for classe, contenu in element.items():
            if classe in libelles:
                print(f"  {libelles[classe]} {contenu['attributes']['name']}")


def supprimer(s):
    if PLAN_B:
        print(f"{TENANT} : suppression simulée (plan B)")
        return
    r = s.delete(url(f"/api/mo/uni/tn-{TENANT}.json"), timeout=DELAI)
    r.raise_for_status()
    print(f"{TENANT} : supprimé (HTTP {r.status_code})")


ACTIONS = {"lister": lister, "deployer": deployer,
           "verifier": verifier, "supprimer": supprimer}


def main():
    analyseur = argparse.ArgumentParser(description="Tenant ACI de l'étudiant")
    analyseur.add_argument("action", nargs="?", choices=ACTIONS)
    action = analyseur.parse_args().action
    s = connexion()
    for nom in [action] if action else ["lister", "deployer", "verifier"]:
        ACTIONS[nom](s)


if __name__ == "__main__":
    executer(main)