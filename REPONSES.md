# Niveau 0
1. POST : on envoie des identifiants pour créer un jeton. GET sert à lire.
2. En-tête X-Auth-Token. Quand le jeton expire, l'API répond 401 : il faut en redemander un.
3. Le campus compte 4 équipements (sw1 à sw4). Aucun n'est injoignable.
4. Code 401 : la requête n'est pas authentifiée.
5. 200 : succès ; 201 : créé ; 204 : succès sans contenu ; 401 : non authentifié ; 404 : introuvable.
6. La clé "response". Champs : hostname, managementIpAddress, softwareVersion.

Requête réussie : POST https://sandboxdnac.cisco.com/dna/system/api/v1/auth/token,
authentification Basic (en-tête Authorization), code 200,
corps de la réponse : un JSON avec la clé "Token".

# Niveau 1
1. timeout limite l'attente. Sans lui, le script peut rester bloqué indéfiniment.
2. raise_for_status() déclenche une erreur si le code HTTP est 4xx ou 5xx.
3. Pour ne pas exposer les mots de passe dans le code ou dans Git.
4. Sans vérification du certificat, un attaquant peut se faire passer pour le serveur et intercepter les identifiants.
## Niveau 2

1. Non : les trois ressources ont une clé "response", mais son contenu diffère. La santé des clients est la plus difficile à lire car elle est imbriquée (response, scoreDetail, scoreCategory.value).

2. Le rapport fait 5 requêtes : 1 POST pour le jeton et 4 GET. Pour aller plus vite : réutiliser le jeton, utiliser requests.Session() et lancer les GET en parallèle.

3. Avec SNMP, on interroge chaque équipement et on interprète les valeurs soi-même. Catalyst Center centralise les données, calcule des scores de santé, classe les incidents par priorité et les expose par une API REST.

Preuve de l'alerte : la sandbox donne un score de 100. L'alerte étant levée si le score est inférieur au seuil, j'ai utilisé un seuil de 101 au lieu de 100.