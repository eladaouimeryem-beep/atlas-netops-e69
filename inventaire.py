import csv
import requests
from commun import DELAI, PLAN_B, VERIFIER_TLS, executer, param, planb

def jeton():
    r = requests.post(f"{param('DNAC_URL')}/dna/system/api/v1/auth/token",
                      auth=(param("DNAC_USER"), param("DNAC_PASSWORD")),
                      verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    return r.json()["Token"]

def lire(chemin, token, fichier_planb):
    if PLAN_B:
        return planb(fichier_planb)["response"]
    r = requests.get(param("DNAC_URL") + chemin,
                     headers={"X-Auth-Token": token},
                     verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    return r.json()["response"]

def equipements(token):
    return lire("/dna/intent/api/v1/network-device", token, "dnac_network_device.json")

def main():
    token = None if PLAN_B else jeton()
    champs = ["hostname", "managementIpAddress", "platformId",
              "softwareVersion", "reachabilityStatus"]
    liste = equipements(token)
    with open("inventaire.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Nom", "Adresse IP", "Modèle", "Version", "État"])
        print("Nom | Adresse IP | Modèle | Version | État")
        for e in liste:
            ligne = [str(e.get(c) or "-") for c in champs]
            print(" | ".join(ligne))
            w.writerow(ligne)
    print(f"{len(liste)} équipements · fichier : inventaire.csv")

if __name__ == "__main__":
    executer(main)