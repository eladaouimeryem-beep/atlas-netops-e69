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

# Niveau 2
1. Non : les trois ressources ont une clé "response", mais son contenu diffère. La santé des clients est la plus difficile à lire car elle est imbriquée (response, scoreDetail, scoreCategory.value).

2. Le rapport fait 5 requêtes : 1 POST pour le jeton et 4 GET. Pour aller plus vite : réutiliser le jeton, utiliser requests.Session() et lancer les GET en parallèle.

3. Avec SNMP, on interroge chaque équipement et on interprète les valeurs soi-même. Catalyst Center centralise les données, calcule des scores de santé, classe les incidents par priorité et les expose par une API REST.

Preuve de l'alerte : la sandbox donne un score de 100. L'alerte étant levée si le score est inférieur au seuil, j'ai utilisé un seuil de 101 au lieu de 100.

# Niveau 3
Niveau réalisé en mode plan B (sandbox injoignable, voir README). Les réponses 1 et 4 sont les résultats attendus, non observés sur un routeur réel.

1. Attendu : 201 au premier creer (interface créée), puis 204 au second, car elle existe déjà et elle est remplacée sans contenu en retour.
2. PUT crée ou remplace la ressource à une URL connue (idempotent). PATCH modifie une partie d'une ressource. POST crée un élément sous le parent et échoue (409) s'il existe déjà.
3. Oui, c'est le même modèle YANG (ietf-interfaces et ietf-ip), encodé en JSON par RESTCONF et en XML par NETCONF.
4. Attendu : interface Loopback169, avec la description « Projet Atlas - etudiant E69 » et ip address 10.100.69.1 255.255.255.255.

# Niveau 4
1. Le second deployer renvoie encore 200, sans erreur ni doublon : l'APIC compare le modèle à l'existant. C'est l'idempotence, on peut relancer le script sans risque.
2. L'EPG db fournit le contrat et l'EPG web le consomme. Un flux HTTP de web vers db est bloqué, car le contrat autorise seulement TCP 5432.
3. L'interface montre les mêmes objets que le JSON, avec la même arborescence : tenant, VRF, bridge domain, profil applicatif, EPG et contrat.
4. Au niveau 4, on décrit une intention et l'APIC l'applique au fabric. Au niveau 3, on configure un équipement précis.