# Atlas NetOps (étudiant E69)

Outil Python qui inventorie, supervise et configure le réseau d'Atlas Distribution (Catalyst Center, routeur IOS XE et Cisco ACI).

## Installation

```bash
python -m venv venv
venv\Scripts\activate
pip install requests python-dotenv ncclient
```

## Configuration

Copier `.env.exemple` en `.env`, puis renseigner `ETUDIANT=E69` ainsi que les adresses et identifiants des sandboxes DevNet.
Le fichier `.env` est exclu par `.gitignore` et n'est jamais versionné dans Git.

## Commandes

```bash
python atlas.py -h
python atlas.py inventaire
python atlas.py sante
python atlas.py deployer
python atlas.py etat
python atlas.py nettoyer
```

## Mode plan B

- `PLAN_B=1` utilise les réponses enregistrées du dossier `planb/` pour toutes les sandboxes.
- `PLAN_B_ROUTEUR=1` met uniquement le routeur IOS XE en mode plan B dans `atlas.py`.
- `PLAN_B_APIC=1` met uniquement le contrôleur APIC (ACI) en mode plan B dans `atlas.py`.
- En mode plan B, les créations et suppressions sont simulées.

## Pannes des sandboxes constatées (Plan B)

1. **Catalyst 8000 Always-On (`devnetsandboxiosxec8k.cisco.com`, port 443) — Niveau 3 et Niveau 5**
   - **Date** : 29/12/2026 (constaté à 12h56, toujours injoignable à 17h19)
   - **Message d'erreur** : `AVERTISSEMENT : TCP connect to (131.226.217.182 : 443) failed` / `PingSucceeded : False` / `TcpTestSucceeded : False`
   - **Action** : passage en mode plan B (`PLAN_B=1` pour `routeur.py`, `PLAN_B_ROUTEUR=1` pour `atlas.py`)
   - **Preuve** : `captures/n3_panne.png`

2. **ACI Simulator Always-On (`sandboxapicdc.cisco.com`, port 443) — Niveau 5**
   - **Date** : 29/12/2026 (fonctionnel lors du niveau 4 entre 13h10 et 13h25, puis injoignable à partir de 14h10 et toujours à 17h19)
   - **Message d'erreur** : `AVERTISSEMENT : TCP connect to (131.226.217.153 : 443) failed` / `AVERTISSEMENT : Ping to 131.226.217.153 failed with status: TimedOut` / `TcpTestSucceeded : False`
   - **Action** : passage en mode plan B (`PLAN_B=1` puis `PLAN_B_APIC=1` pour `atlas.py`)
   - **Preuve** : `captures/n5_panne.png`
