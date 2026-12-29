# Atlas NetOps (étudiant E69)

Outil Python qui inventorie, supervise et configure le réseau d'Atlas Distribution.

## Installation
    python -m venv venv
    venv\Scripts\activate
    pip install requests python-dotenv ncclient

## Configuration
Copier .env.exemple en .env et le remplir. Le fichier .env n'est pas versionné.

## Commandes
    python atlas.py -h
    python atlas.py inventaire
    python atlas.py sante
    python atlas.py deployer
    python atlas.py etat
    python atlas.py nettoyer

## Mode plan B
PLAN_B=1 utilise les réponses enregistrées du dossier planb.
PLAN_B_ROUTEUR=1 met seulement le routeur en plan B dans atlas.py.
En plan B, les créations et suppressions sont simulées.