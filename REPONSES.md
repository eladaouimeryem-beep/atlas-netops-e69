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