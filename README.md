# Python Ecole Directe

> [!NOTE]
> The readme is also [in English](https://github.com/m1k4b/python-ecoledirecte-api/blob/main/ENGLISH_README.md)

Python Ecole Directe est une API non officielle pour EcoleDirecte, écrite en Python.

Aussi sur [PyPi](https://pypi.org/project/py-ecoledirecte/) !

# Features
Python Ecole Directe permet d'accéder aux fonctionnalités du site EcoleDirecte telles que l'emploi du temps, ou les notes.
Notez que le projet est toujours en développement, et les fonctionnalités sont actuellement un peu limitées.

# Installation
Éxecutez la fonction setup() pour initialiser les questions d'authentification.

# Documentation

**Importez la librairie**
```python
from py_ecoledirecte import *
```

**Puis initialisez un objet EcoleDirecte() avec l'identifiant et le mot de passe**
```python
ed = EcoleDirecte(login="[identifiant]", password="[motdepasse]", cache_session=True, secret_key="cleSecrete") # secret_key est utilisé pour chiffrer les sessions enregistrées
```

> [!NOTE]
> Si vous souhaitez *désactiver* les logs, vous pouvez appeler ```pyecoledirecte.set_logs(False)```

> [!IMPORTANT]
> Il est très fortement recommendé de définir ```cache_session``` sur ```True```. Cela enregistre les sessions (chiffré via `secret_key`), et donc évite de devoir se connecter trop souvent. 
> 
> À l'aide de la fonction ```ed.from_cached()```, vous pouvez recharger la dernière session enregistrée. 
> Si la session mise en cache est expirée/invalide, ou qu'aucune session n'a été mise en cache, une erreur ```py_ecoledirecte.main.InvalidCachedSessionError``` sera levée.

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
        "start_timestamp": 1798142559, # Début du cours en timestamp
        "end_timestamp": 1798144559, # Fin du cours en timestamp
        "color": "#cf9ced", # Couleur d'affichage du cours
        
        "dispensable": False, 
        "dispense": 0,
        
        "prof": "DUPONT J.", # Nom du prof
        "salle": "A03", # Salle de cours
        
        "classe": "6\u00e8me A", # Nom de la classe 
        "classeId": 24, # Identifiant de la classe
        "classeCode": "6A", # Code de la classe
        "evenementId": 0, 
        "groupe": "",
        "groupeCode": "",
        "isFlexible": False,
        "groupeId": 0,
        "icone": "",
        "isModifie": False, # Si le cours a été déplacé/modifié
        "contenuDeSeance": False, # Contenu de séance
        "devoirAFaire": False, # Si il y a un devoir à faire pour la matière
        "isAnnule": False # Si le cours est annulé
    },
    ...
]
```

**Récupérer les devoirs**

Vous pouvez utiliser la fonction ```get_devoirs()``` qui ne prend aucun argument.

```python
devoirs = ed.get_devoirs()
```

Cette fonction retourne un dictionnaire contenant tous les devoirs à venir :
```python
{
    "2027-01-04": [ #Date des devoirs
        {
            "entityCode": "6ABALL", #Code du groupe 
            "entityLibelle": "6A- 6B Allemand", # Nom du groupe
            "entityType": "G", # Type du groupe (C = classe, G = groupe)
            "matiere": "ALLEMAND LV2", # Nom de la matière
            "codeMatiere": "ALL2", # Code de la matière
            "nomProf": "M. EINSTEIN A.", # Nom du prof
            "id": 8731, # ID du devoir
            "interrogation": False, # Est-ce une interrogation ?
            "blogActif": False,
            "nbJourMaxRenduDevoir": 0, 
            "aFaire": {
                "idDevoir": 8731, # ID du devoir
                "contenu": "PHA+TWFuZ2V6IGRl", # Contenu du devoir en HTML, encodé en base64
                "parsed_contenu": "Mangez des knackis", # Contenu du devoir, en texte lisible
                "images": ["data:image/png;base64,"], # Images jointes dans le devoir (pour convertir en image pillow, utilisez ed.load_base64_image(base64_str: str))
                "rendreEnLigne": False,
                "donneLe": "2026-12-17", # Date d'upload du devoir
                "effectue": False, # Le devoir est-il effectué ?
                "ressource": "",
                "documentsRendusDeposes": False,
                "ressourceDocuments": [],
                "documents": [ # Pour télécharger un document, appelez ed.download_document(dict_du_document) (voir docu)
                    {
                        "id":2042, # Identifiant du document
                        "libelle":"infos_nutritionnelles_knackis.pdf", # Filename du fichier 
                        "date":"2026-12-17", # Date d'upload du document
                        "taille":788512, # Taille en bits
                        "type":"FICHIER_CDT", # Type du fichier
                        "signatureDemandee":False,
                        "etatSignatures":[], 
                        "signature":{}
                     }
                ], # Documents
                "elementsProg": [],
                "liensManuel": [],
                "documentsRendus": [],
                "tags": [],
                "cdtPersonnalises": [],
                "contenuDeSeance": {
                    "contenu": "PHA+TWFuZ2V6IGRl", # Contenu du contenu de séance en HTML, encodé en base64
                    "documents": [], # Même que les documents du devoir
                    "parsed_contenu": "",  # Contenu du contenu de séance, en texte lisible
                    "images": []# Images jointes dans le contenu de séance (pour convertir en image pillow, utilisez ed.load_base64_image(base64_str: str))
                },
            }
        }
    ],
}
```

**Récupérer les fichiers du "Cloud"**

Pour cela, utilisez la fonction ```ed.get_cloud()``` qui ne prend aucun arguments
```python
cloud = ed.get_cloud()
```

Cette fonction retournera un dictionnaire contenant l'arborescence du cloud depuis la racine /
```python
# Les attributs se répètent beaucoup, alors je n'ai pas légendé tous les doubles
[
    {
        "type": "folder", # type de l'objet (file ou folder)
        "libelle": "/", # nom du dossier ou fichier (ce dossier est particulier, c'est la racine, donc il n'a pas de nom)
        "date": "2026-09-14 21:28:00", # Date d'upload
        "taille": 400972712, # Taille en bytes
        "quota": 5368709120, # Espace maximum du cloud en bytes (quota)
        "id": "\\0352923Z\\E\\8991", # Identifiant de l'objet
        "isLoaded": True, # Est-ce que son contenu apparait dans "children"
        "readonly": False, # Est-ce que l'objet est read-only 
        "hidden": False, # Est-ce que l'objet est caché
        "isTrash": False, # Est-ce que l'objet a été placé dans la corbeille
        "children": [
            {
                "type": "folder",
                "libelle": "extraits", # nom du dossier ou fichier
                "date": "2026-12-07 07:24:00",
                "taille": 1134046, # Taille en bytes
                "id": "\\0352923Z\\E\\8991\\extraits", # Identifiant de l'objet
                "isLoaded": True,
                "readonly": False,
                "hidden": False,
                "isTrash": False,
                "children": [
                    {
                        "type": "file",
                        "libelle": "neverGonnaGiveYouUp.mp3",
                        "date": "2026-12-07 07:24:00",
                        "taille": 479827, # Taille en bytes
                        "id": "\\\\CLOUD02\\cloud\\0352923Z\\E\\8991\\extraits\\Gnossienne No.1 de Erik Satie.mp3",
                        "readonly": False,
                        "hidden": False,
                        "isTrash": False,
                        "proprietaire": {
                            "id": 8860, # Identifiant du propriétaire
                            "type": "E", # Type de l'entité (élève, prof...)
                            "nom": "Martin", # Nom du propriétaire
                            "prenom": "Albert", # Prénom du propriétaire
                            "particule": "Du Moulin" # Particule du propriétaire
                        }
                    }
                ],
                "proprietaire": {
                    "id": 8860, # Identifiant du propriétaire
                    "type": "E", # Type de l'entité (élève, prof...)
                    "nom": "Martin", # Nom du propriétaire
                    "prenom": "Albert", # Prénom du propriétaire
                    "particule": "Du Moulin" # Particule du propriétaire
                }
            }
        ],
        "proprietaire": {
            "id": 8860, # Identifiant du propriétaire
            "type": "E", # Type de l'entité (élève, prof...)
            "nom": "Martin", # Nom du propriétaire
            "prenom": "Albert", # Prénom du propriétaire
            "particule": "Du Moulin" # Particule du propriétaire
        }
    }
]
```

**Télécharger un fichier du cloud**

Pour télécharger un fichier du cloud, vous pouvez utiliser la fonction ```ed.download_cloud_file(file_obj: dict, force_filename=None)```

> [!NOTE]
> *force_filename* sert à forcer l'écriture du fichier sous *force_filename*
>
> Exemple: ```download_cloud_file(file_obj, force_filename="filename_custom.png")```

```python
download_cloud_file(my_file_obj)
```

> [!NOTE]
> Ici, my_file_obj correspond à un dictionnaire contenant les informations sur le fichier, le même que l'on trouve dans ```get_cloud()``` :
> ```python
> {
>    "type": "file",
>    "libelle": "neverGonnaGiveYouUp.mp3",
>    "date": "2026-12-07 07:24:00",
>    "taille": 479827, # Taille en bytes
>    "id": "\\\\CLOUD02\\cloud\\0352923Z\\E\\8991\\extraits\\Gnossienne No.1 de Erik Satie.mp3",
>    "readonly": False,
>    "hidden": False,
>    "isTrash": False,
>    "proprietaire": {
>        "id": 8860, # Identifiant du propriétaire
>        "type": "E", # Type de l'entité (élève, prof...)
>        "nom": "Martin", # Nom du propriétaire
>        "prenom": "Albert", # Prénom du propriétaire
>        "particule": "Du Moulin" # Particule du propriétaire
>    }
> }
> ```


**Supprimer un fichier du cloud**

Pour supprimer un fichier du cloud, vous devez utiliser la fonction ```delete_cloud_file(files_to_delete: list[dict])```

```python
delete_cloud_file(
    [
        file_obj
    ]
)
```

L'argument files_to_delete contient tous les fichiers cloud que l'on souhaite supprimer. 
Chaque élément de cette liste suit le même format qu'expliqué dans **télécharger un fichier du cloud**

**Uploader un fichier cloud**

Pour uploader un fichier cloud, vous pouvez utiliser la fonction ```upload_cloud_file(binary_content: bytes, dest: str = """)``` :

```python
upload_cloud_file(
    open("rickRollRemixed.mp4", "wb").read(),
    "/songs_remix"
)
```

Dans cette exemple, si le dossier ```"/songs_remix"``` n'existe pas, il sera alors créé.

L'argument ```dest``` (le deuxième) correspond au dossier dans le quel vous voulez uploader le fichier.
Si vous voulez upload à la racine, ne précisez pas l'argument ou mettez "/".

La fonction retournera alors un dictionnaire du même format que les dictionnaires de fichiers, représentant le fichier que l'on vient d'uploader :
```python
{
    "type": "file",
    "libelle": "rickRollRemixed.mp4",
    "date": "2026-12-07 07:24:00",
    "taille": 479827,
    "id": "\\\\CLOUD02\\cloud\\0352923Z\\E\\8991\\extraits\\Gnossienne No.1 de Erik Satie.mp3",
    "readonly": False,
    "hidden": False,
    "isTrash": False,
    "proprietaire": {
        "id": 8991,
        "type": "E",
        "nom": "MARTIN",
        "prenom": "Albert",
        "particule": "du Moulin"
    }
},
```

**Récupérer les notes et les compétences**
```python
{
    "foStat": "31110090027",
    "periodes": [ # Périodes
      {
        "idPeriode": "A001", # Id de la période
        "codePeriode": "A001", # Code de la période
        "periode": "1er Trimestre", # Nom de la période
        "annuel": False,
        "dateDebut": "2026-09-04", # Date de début de la période
        "dateFin": "2026-11-30", # Date de fin de la période
        "examenBlanc": False, # Y a-t-il eu un examen blanc
        "cloture": True, # le trimestre est-il cloturé
        "dateConseil": "2026-11-27", # Date du conseil
        "heureConseil": "11:15", # Heure du conseil
        "salleConseil": "Salle de conseil", # Salle du conseil
        "moyNbreJoursApresConseil": 0,
        "ensembleMatieres": {
          "dateCalcul": "2026-11-26 06:46", # Date de calcul de la moyenne générale
          "moyenneGenerale": "18,31", # Moyenne générale
          "moyenneClasse": "16,66", # Moyenne de la classe
          "moyenneMin": "5", 
          "moyenneMax": "10",
          "nomPP": "M. EINSTEIN A.", # Nom du prof principale
          "nomCE": "",
          "decisionDuConseil": "",
          "disciplines": [
            {
              "id": 4496, # Id de la matière
              "codeMatiere": "FRANC", # Code de la matière
              "codeSousMatiere": "",
              "discipline": "FRANCAIS", # Nom de la matière
              "moyenne": "18,92", # Moyenne de la matière
              "moyenneClasse": "16,76",  # Moyenne de la classe
              "moyenneMin": "4", 
              "moyenneMax": "15",
              "coef": 1, # Coef
              "effectif": 30, # Nombre de personne dans la classe 
              "rang": 28, # Classement dans la matière, en commençant par le dernier (dans cet exemple, je suis #2)
              "groupeMatiere": False,
              "idGroupeMatiere": 0,
              "option": 0,
              "sousMatiere": False,
              "saisieAppreciationSSMat": False,
              "professeurs": [
                {
                  "id": 627, # Identifiant du professeur
                  "nom": "Mme BUENOS K." # Nom du professeur
                }
              ]
            }
          ]
        }
      }
    ],
    "notes": [ # Toutes notes obtenues
        {
            "id": 10991607, # Identifiant du contrôle
            "devoir": "Dictée sur les Knackis (miam miam)", # Nom du contrôle
            "codePeriode": "A001", # Code de la période sur laquelle le contrôle a été effectué
            "codeMatiere": "FRANC", # Code de la matière
            "libelleMatiere": "FRANCAIS", # Nom de la matière
            "codeSousMatiere": "",
            "typeDevoir": "Divers", # Type du devoir
            "enLettre": False, 
            "commentaire": "",
            "uncSujet": "",
            "uncCorrige": "",
            "date": "2026-09-18", # Date du contrôle 
            "dateSaisie": "2026-09-19", # Date de saisie des notes sur ED
            "coef": "1", # Coef du contrôle
            "noteSur": "20", # note sur combien (dénominateur)
            "valeur": "18.75", # note obtenue (numérateur)
            "valeurisee": False,
            "nonSignificatif": False,
            "moyenneClasse": "16.57", # Moyenne de la classe
            "elementsProgramme": [ # Compétences du contrôle
                {
                    "descriptif": "Savoir flatter les Knackis", # Description de la compétence
                    "idElemProg": 12,
                    "valeur": "4", # Note (sur 4)
                    "cdt": False,
                    "idCompetence": 3,
                    "idConnaissance": 0,
                    "libelleCompetence": "Knackis", # Nom de la compétence
                    "afc": 0
                }
            ]
        }
    ],
    "LSUN": { # Toutes les compétences, classées par trimestre
        "A001": [ # Trimestre
            {
                "cdt": False,
                "codeMatiere": "FRANC", # Code de la matière
                "libelleMatiere": "FRANCAIS", # Nom de la matière
                "isFirstOfMatiere": True, 
                "nbElemProgMatiere": 7, # Nombre de compétences dans la matière
                "codeSousMatiere": "",
                "libelleSousMatiere": "",
                "isFirstOfSousMatiere": False,
                "nbElemProgSousMatiere": 0,
                "libelleElementProgramme": "Savoir flatter les Knackis", # Description de la compétence
                "idElemProg": 2,
                "valeur": "4", # Note (sur 4)
                "afc": 0,
                "professeurs": [
                    {
                      "id": 627, # Identifiant du professeur
                      "nom": "Mme BUENOS K." # Nom du professeur
                    }
                ]
            }
        ]
    }
}
```

**Calculer la moyenne générale**

Sur un compte étudiant, EcoleDirecte ne donne pas la moyenne générale du trimestre actuel.
Cependant, il est possible de la calculer, car toutes les notes obtenues sont disponibles, même sur un compte étudiant.

Vous pourriez récupérer les notes avec `ed.get_notes()` et calculer manuellement la moyenne générale, mais la fonction intégrée `ed.calculate_moyenne(period_code: str, prevent_from_zero_division: bool = True)` rend cela plus facile et rapide.

```python
moyenne = ed.calculate_moyenne("A002") # A002 correspond au code de période du deuxième trimestre
print(moyenne)
```

*Output :*
```python
18.33
```

> [!WARNING]
> Ce projet n'est ni affilié, ni associé, ni approuvé par ÉcoleDirecte ou Aplim.
