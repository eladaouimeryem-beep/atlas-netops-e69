"""Niveau 2 : superviser le campus Atlas et produire rapport_sante.md."""
from datetime import datetime

from commun import PLAN_B, executer
from inventaire import equipements, jeton, lire

SEUIL_SANTE = 80  # mettre 100 pour la preuve « alerte de score »
FICHIER = "rapport_sante.md"

# A VERIFIER : mettre les noms exacts des fichiers du dossier planb
PLANB_RESEAU = "dnac_network_health.json"
PLANB_CLIENTS = "dnac_client_health.json"
PLANB_INCIDENTS = "dnac_issues.json"


def sante_reseau(token):
    donnees = lire("/dna/intent/api/v1/network-health", token, PLANB_RESEAU)
    return donnees[0] if donnees else {}


def sante_clients(token):
    """Renvoie [(type, nombre, score)] pour ALL, WIRED et WIRELESS."""
    donnees = lire("/dna/intent/api/v1/client-health", token, PLANB_CLIENTS)
    resultat = []
    for site in donnees:
        for detail in site.get("scoreDetail", []):
            type_client = detail.get("scoreCategory", {}).get("value", "?")
            resultat.append((type_client,
                             detail.get("clientCount", 0),
                             detail.get("scoreValue", -1)))
    return resultat


def incidents_ouverts(token):
    donnees = lire("/dna/intent/api/v1/issues", token, PLANB_INCIDENTS)
    actifs = [i for i in donnees
              if str(i.get("status", "active")).lower() == "active"]
    return sorted(actifs, key=lambda i: i.get("priority", "P9"))


def construire_alertes(reseau, appareils, incidents):
    alertes = []
    score = reseau.get("healthScore")
    if score is None:
        alertes.append("Score de santé du réseau non disponible")
    elif score < SEUIL_SANTE:
        alertes.append(f"Santé du réseau à {score}, sous le seuil de {SEUIL_SANTE}")

    injoignables = [a.get("hostname") or "?" for a in appareils
                    if a.get("reachabilityStatus") != "Reachable"]
    if injoignables:
        alertes.append("Équipements injoignables : " + ", ".join(injoignables))

    graves = [i for i in incidents if i.get("priority") in ("P1", "P2")]
    if graves:
        alertes.append(f"{len(graves)} incident(s) actif(s) de priorité P1 ou P2")
    return alertes


def construire_rapport(reseau, appareils, clients, incidents):
    lignes = [f"# État du campus Atlas · {datetime.now():%d/%m/%Y %H:%M}", "",
              "## Alertes", ""]
    alertes = construire_alertes(reseau, appareils, incidents)
    lignes += [f"- {a}" for a in alertes] or ["Aucune alerte."]

    lignes += ["", "## Équipements", "",
               f"Score global : {reseau.get('healthScore', 'n/d')} · "
               f"en bonne santé : {reseau.get('goodCount', 'n/d')} · "
               f"en mauvaise santé : {reseau.get('badCount', 'n/d')}", "",
               "| Nom | Adresse IP | Modèle | Version | État |",
               "|---|---|---|---|---|"]
    for a in appareils:
        champs = ("hostname", "managementIpAddress", "platformId",
                  "softwareVersion", "reachabilityStatus")
        lignes.append("| " + " | ".join(str(a.get(c) or "-") for c in champs) + " |")

    lignes += ["", "## Clients", "", "| Type | Nombre | Score |", "|---|---|---|"]
    for type_client, nombre, score in clients:
        texte = "aucun client" if score == -1 else score
        lignes.append(f"| {type_client} | {nombre} | {texte} |")

    lignes += ["", "## Incidents ouverts", ""]
    if incidents:
        lignes += ["| Priorité | Incident |", "|---|---|"]
        lignes += [f"| {i.get('priority', '?')} | {i.get('name', '?')} |"
                   for i in incidents]
    else:
        lignes.append("Aucun incident ouvert.")
    return "\n".join(lignes) + "\n"


def main():
    token = None if PLAN_B else jeton()
    rapport = construire_rapport(sante_reseau(token), equipements(token),
                                 sante_clients(token), incidents_ouverts(token))
    with open(FICHIER, "w", encoding="utf-8") as f:
        f.write(rapport)
    print(rapport)
    print(f"Fichier : {FICHIER}")


if __name__ == "__main__":
    executer(main)
