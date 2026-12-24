# Python Ecole Directe
Python Ecole Directe est une API non officielle pour EcoleDirecte, écrite en Python.
[Maintenant sur PyPi !](https://pypi.org/project/py-ecoledirecte/)

> [!WARNING]  
> Il est recommendé d'installer la librairie sur PyPi car le dépôt Github n'est pas à jour !

# Features
Python Ecole Directe permet d'accéder aux fonctionnalités du site EcoleDirecte telles que l'emploi du temps, ou les notes.
Notez que le projet est toujours en développement, et les fonctionnalités sont actuellement un peu limitées.

# Installation
Exécutez la commande
```py -m pip install -r requirements.txt```
pour installer les dépendances.

Ensuite, lancez le programme setup.py qui vous demandera les questions nécessaires pour l'authentification.

# Documentation

**Importez la librairie**
```python
from py_ecoledirecte import *
```

**Puis initialisez un objet EcoleDirecte() avec l'identifiant et le mot de passe**
```python
ed = EcoleDirecte(login="[identifiant]", password="[motdepasse]")
```


**Authentification**

*Avant d'utiliser l'API, vous devez d'abord vous authentifier*

Utilisez la fonction ```.login()``` qui ne requiert aucun argument:
```python
ed.login()
```
Vous êtes maintenant authentifié.

**Récupération de l'emploi du temps**

Vous pouvez vous servir de la fonction ```.get_emploi_du_temps(time_range: list)```
```python
# time_range correspond à la durée de temps sur la quelle nous allons récupérer l'emploi du temps.
# le temps est au format année-mois-jour
result = ed.get_emploi_du_temps([
    "2026-12-24", # Début
    "2026-12-31" # Fin
])
```
*Note* : Si vous préférez donner le temps en timestamp, la fonction ```.timestamp_to_date(ts: float)``` est prévue pour convertir un timestamp en date au format année-mois-jour.

La fonction retournera une liste contenant tous les cours, dans l'ordre, au format suivant:
```python
[
    {
        "id": 96804, # Identifiant du cours
        "text": "ANGLAIS LV1", # Titre du cours
        "matiere": "ANGLAIS LV1", # Nom de la matière
        "codeMatiere": "AGL1", # Code de la matière
        "typeCours": "COURS",
        "start_date": "2027-01-06 08:15", # Heure de début de cours
        "end_date": "2027-01-06 9:10", # Heure de fin de cours
        "color": "#cf9ced", # Couleur d'affichage du cours
        
        "dispensable": false, 
        "dispense": 0,
        
        "prof": "DUPONT J.", # Nom du prof
        "salle": "A03", # Salle de cours
        
        "classe": "6\u00e8me A", # Nom de la classe 
        "classeId": 24, # Identifiant de la classe
        "classeCode": "6A", # Code de la classe
        "evenementId": 0, 
        "groupe": "",
        "groupeCode": "",
        "isFlexible": false,
        "groupeId": 0,
        "icone": "",
        "isModifie": false, # Si le cours a été déplacé/modifié
        "contenuDeSeance": false, # Contenu de séance
        "devoirAFaire": false, # Si il y a un devoir à faire pour la matière
        "isAnnule": false # Si le cours est annulé
    },
    ...
]
```

*/!\ La documentation est actuellement incomplète*

# Attention
Ce projet n'est ni affilié, ni associé, ni approuvé par ÉcoleDirecte ou Aplim.
