# Python Ecole Directe
Python Ecole Directe is an unofficial API for EcoleDirecte, written in Python.

Also on [PyPi](https://pypi.org/project/py-ecoledirecte/)!

# Features
Python Ecole Directe gives you access to features of the EcoleDirecte website, such as your timetable or your grades.
Note that the project is still in development, and its features are currently a bit limited.

# Installation
Run the setup() function to initialize the authentication questions.

# Documentation

**Import the library**
```python
from py_ecoledirecte import *
```

**Then initialize an EcoleDirecte() object with your username and password**
```python
ed = EcoleDirecte(login="[username]", password="[password]", cache_session=True, secret_key="secretKey")
```

> [!NOTE]
> If you want to *disable* logs, you can call ```pyecoledirecte.set_logs(False)```

> [!IMPORTANT]
> Setting ```cache_session``` to ```True``` is very strongly recommended. It saves your sessions (encrypted with `secret_key`), so you don't have to log in too often.
>
> With the ```ed.from_cached()``` function, you can reload the last saved session.
> If the cached session is expired/invalid, or if no session has been cached, a ```pyecoledirecte.main.InvalidCachedSessionError``` will be raised.


**Authentication**

*Before using the API, you must first authenticate*

Use the ```.login()``` function, which takes no arguments:
```python
ed.login()
```
You are now authenticated.

**Retrieving the timetable**

You can use the ```.get_emploi_du_temps(time_range: list)``` function
```python
# time_range is the period of time for which we'll retrieve the timetable.
# dates are in year-month-day format
result = ed.get_emploi_du_temps([
    "2026-12-24", # Start
    "2026-12-31" # End
])
```
*Note*: If you'd rather provide the time as a timestamp, the ```.timestamp_to_date(ts: float)``` function is there to convert a timestamp to a date in year-month-day format.

The function will return a list containing all the classes, in order, in the following format:
```python
[
    {
        "id": 96804, # Class ID
        "text": "ANGLAIS LV1", # Class title
        "matiere": "ANGLAIS LV1", # Subject name
        "codeMatiere": "AGL1", # Subject code
        "typeCours": "COURS",
        "start_date": "2027-01-06 08:15", # Class start time
        "end_date": "2027-01-06 9:10", # Class end time
        "start_timestamp": 1798142559, # Class start as a timestamp
        "end_timestamp": 1798144559, # Class end as a timestamp
        "color": "#cf9ced", # Display color of the class
        
        "dispensable": False, 
        "dispense": 0,
        
        "prof": "DUPONT J.", # Teacher's name
        "salle": "A03", # Classroom
        
        "classe": "6\u00e8me A", # Name of the class group
        "classeId": 24, # Class group ID
        "classeCode": "6A", # Class group code
        "evenementId": 0, 
        "groupe": "",
        "groupeCode": "",
        "isFlexible": False,
        "groupeId": 0,
        "icone": "",
        "isModifie": False, # Whether the class has been moved/modified
        "contenuDeSeance": False, # Lesson content
        "devoirAFaire": False, # Whether there is homework to do for the subject
        "isAnnule": False # Whether the class is canceled
    },
    ...
]
```

**Retrieving homework**

You can use the ```get_devoirs()``` function, which takes no arguments.

```python
devoirs = ed.get_devoirs()
```

This function returns a dictionary containing all upcoming homework:
```python
{
    "2027-01-04": [ # Homework date
        {
            "entityCode": "6ABALL", # Group code
            "entityLibelle": "6A- 6B Allemand", # Group name
            "entityType": "G", # Group type (C = class, G = group)
            "matiere": "ALLEMAND LV2", # Subject name
            "codeMatiere": "ALL2", # Subject code
            "nomProf": "M. EINSTEIN A.", # Teacher's name
            "id": 8731, # Homework ID
            "interrogation": False, # Is it a test?
            "blogActif": False,
            "nbJourMaxRenduDevoir": 0, 
            "aFaire": {
                "idDevoir": 8731, # Homework ID
                "contenu": "PHA+TWFuZ2V6IGRl", # Homework content in HTML, base64-encoded
                "parsed_contenu": "Mangez des knackis", # Homework content, as readable text
                "images": ["data:image/png;base64,"], # Images attached to the homework (to convert to a Pillow image, use ed.load_base64_image(base64_str: str))
                "rendreEnLigne": False,
                "donneLe": "2026-12-17", # Homework upload date
                "effectue": False, # Has the homework been done?
                "ressource": "",
                "documentsRendusDeposes": False,
                "ressourceDocuments": [],
                "documents": [ # To download a document, call ed.download_document(document_dict) (see docs)
                    {
                        "id":2042, # Document ID
                        "libelle":"infos_nutritionnelles_knackis.pdf", # Filename
                        "date":"2026-12-17", # Document upload date
                        "taille":788512, # Size in bits
                        "type":"FICHIER_CDT", # File type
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
                    "contenu": "PHA+TWFuZ2V6IGRl", # Lesson content in HTML, base64-encoded
                    "documents": [], # Same as the homework documents
                    "parsed_contenu": "",  # Lesson content, as readable text
                    "images": [] # Images attached to the lesson content (to convert to a Pillow image, use ed.load_base64_image(base64_str: str))
                },
            }
        }
    ],
}
```

**Retrieving files from the "Cloud"**

To do this, use the ```ed.get_cloud()``` function, which takes no arguments
```python
cloud = ed.get_cloud()
```

This function will return a dictionary containing the cloud's file tree, starting from the root /
```python
# The attributes repeat a lot, so I haven't annotated all the duplicates
[
    {
        "type": "folder", # object type (file or folder)
        "libelle": "/", # folder or file name (this folder is special: it's the root, so it has no name)
        "date": "2026-09-14 21:28:00", # Upload date
        "taille": 400972712, # Size in bytes
        "quota": 5368709120, # Maximum cloud space in bytes (quota)
        "id": "\\0352923Z\\E\\8991", # Object ID
        "isLoaded": True, # Whether its contents appear in "children"
        "readonly": False, # Whether the object is read-only
        "hidden": False, # Whether the object is hidden
        "isTrash": False, # Whether the object has been moved to the trash
        "children": [
            {
                "type": "folder",
                "libelle": "extraits", # folder or file name
                "date": "2026-12-07 07:24:00",
                "taille": 1134046, # Size in bytes
                "id": "\\0352923Z\\E\\8991\\extraits", # Object ID
                "isLoaded": True,
                "readonly": False,
                "hidden": False,
                "isTrash": False,
                "children": [
                    {
                        "type": "file",
                        "libelle": "neverGonnaGiveYouUp.mp3",
                        "date": "2026-12-07 07:24:00",
                        "taille": 479827, # Size in bytes
                        "id": "\\\\CLOUD02\\cloud\\0352923Z\\E\\8991\\extraits\\Gnossienne No.1 de Erik Satie.mp3",
                        "readonly": False,
                        "hidden": False,
                        "isTrash": False,
                        "proprietaire": {
                            "id": 8860, # Owner ID
                            "type": "E", # Entity type (student, teacher...)
                            "nom": "Martin", # Owner's last name
                            "prenom": "Albert", # Owner's first name
                            "particule": "Du Moulin" # Owner's nobiliary particle
                        }
                    }
                ],
                "proprietaire": {
                    "id": 8860, # Owner ID
                    "type": "E", # Entity type (student, teacher...)
                    "nom": "Martin", # Owner's last name
                    "prenom": "Albert", # Owner's first name
                    "particule": "Du Moulin" # Owner's nobiliary particle
                }
            }
        ],
        "proprietaire": {
            "id": 8860, # Owner ID
            "type": "E", # Entity type (student, teacher...)
            "nom": "Martin", # Owner's last name
            "prenom": "Albert", # Owner's first name
            "particule": "Du Moulin" # Owner's nobiliary particle
        }
    }
]
```

**Downloading a file from the cloud**

To download a file from the cloud, you can use the ```ed.download_cloud_file(file_obj: dict, force_filename=None)``` function

> [!NOTE]
> *force_filename* is used to force the file to be written as *force_filename*
>
> Example: ```ed.download_cloud_file(file_obj, force_filename="filename_custom.png")```

```python
ed.download_cloud_file(my_file_obj)
```

> [!NOTE]
> Here, my_file_obj is a dictionary containing the file's information, the same one found in ```ed.get_cloud()```:
> ```python
> {
>    "type": "file",
>    "libelle": "neverGonnaGiveYouUp.mp3",
>    "date": "2026-12-07 07:24:00",
>    "taille": 479827, # Size in bytes
>    "id": "\\\\CLOUD02\\cloud\\0352923Z\\E\\8991\\extraits\\Gnossienne No.1 de Erik Satie.mp3",
>    "readonly": False,
>    "hidden": False,
>    "isTrash": False,
>    "proprietaire": {
>        "id": 8860, # Owner ID
>        "type": "E", # Entity type (student, teacher...)
>        "nom": "Martin", # Owner's last name
>        "prenom": "Albert", # Owner's first name
>        "particule": "Du Moulin" # Owner's nobiliary particle
>    }
> }
> ```


**Deleting a file from the cloud**

To delete a file from the cloud, you need to use the ```ed.delete_cloud_file(files_to_delete: list[dict])``` function

```python
ed.delete_cloud_file(
    [
        file_obj
    ]
)
```

The files_to_delete argument contains all the cloud files you want to delete.
Each item in this list follows the same format as explained in **Downloading a file from the cloud**

**Uploading a cloud file**

To upload a cloud file, you can use the ```ed.upload_cloud_file(binary_content: bytes, dest: str = "")``` function:

```python
ed.upload_cloud_file(
    open("rickRollRemixed.mp4", "rb").read(),
    "/songs_remix"
)
```

In this example, if the ```"/songs_remix"``` folder doesn't exist, it will be created.

The ```dest``` argument (the second one) is the folder you want to upload the file to.
If you want to upload to the root, leave the argument out or set it to "/".

The function will then return a dictionary in the same format as the file dictionaries, representing the file you just uploaded:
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

**Retrieving grades and skills**

You can use ```ed.get_notes()```, which will return a dictionary like this:

```python
{
    "foStat": "31110090027",
    "periodes": [ # Terms
      {
        "idPeriode": "A001", # Term ID
        "codePeriode": "A001", # Term code
        "periode": "1er Trimestre", # Term name
        "annuel": False,
        "dateDebut": "2026-09-04", # Term start date
        "dateFin": "2026-11-30", # Term end date
        "examenBlanc": False, # Whether there was a mock exam
        "cloture": True, # whether the term is closed
        "dateConseil": "2026-11-27", # Date of the class council
        "heureConseil": "11:15", # Time of the class council
        "salleConseil": "Salle de conseil", # Room of the class council
        "moyNbreJoursApresConseil": 0,
        "ensembleMatieres": {
          "dateCalcul": "2026-11-26 06:46", # Date the overall average was calculated
          "moyenneGenerale": "18,31", # Overall average
          "moyenneClasse": "16,66", # Class average
          "moyenneMin": "5", 
          "moyenneMax": "10",
          "nomPP": "M. EINSTEIN A.", # Homeroom teacher's name
          "nomCE": "",
          "decisionDuConseil": "",
          "disciplines": [
            {
              "id": 4496, # Subject ID
              "codeMatiere": "FRANC", # Subject code
              "codeSousMatiere": "",
              "discipline": "FRANCAIS", # Subject name
              "moyenne": "18,92", # Subject average
              "moyenneClasse": "16,76",  # Class average
              "moyenneMin": "4", 
              "moyenneMax": "15",
              "coef": 1, # Weight
              "effectif": 30, # Number of people in the class
              "rang": 28, # Rank in the subject, counting from last place (in this example, I'm #3)
              "groupeMatiere": False,
              "idGroupeMatiere": 0,
              "option": 0,
              "sousMatiere": False,
              "saisieAppreciationSSMat": False,
              "professeurs": [
                {
                  "id": 627, # Teacher ID
                  "nom": "Mme BUENOS K." # Teacher's name
                }
              ]
            }
          ]
        }
      }
    ],
    "notes": [ # All grades received
        {
            "id": 10991607, # Test ID
            "devoir": "Dictée sur les Knackis (miam miam)", # Test name
            "codePeriode": "A001", # Code of the term in which the test took place
            "codeMatiere": "FRANC", # Subject code
            "libelleMatiere": "FRANCAIS", # Subject name
            "codeSousMatiere": "",
            "typeDevoir": "Divers", # Assignment type
            "enLettre": False, 
            "commentaire": "",
            "uncSujet": "",
            "uncCorrige": "",
            "date": "2026-09-18", # Test date
            "dateSaisie": "2026-09-19", # Date the grades were entered on ED
            "coef": "1", # Test weight
            "noteSur": "20", # what the grade is out of (denominator)
            "valeur": "18.75", # grade received (numerator)
            "valeurisee": False,
            "nonSignificatif": False,
            "moyenneClasse": "16.57", # Class average
            "elementsProgramme": [ # Skills covered by the test
                {
                    "descriptif": "Savoir flatter les Knackis", # Skill description
                    "idElemProg": 12,
                    "valeur": "4", # Grade (out of 4)
                    "cdt": False,
                    "idCompetence": 3,
                    "idConnaissance": 0,
                    "libelleCompetence": "Knackis", # Skill name
                    "afc": 0
                }
            ]
        }
    ],
    "LSUN": { # All skills, sorted by term
        "A001": [ # Term
            {
                "cdt": False,
                "codeMatiere": "FRANC", # Subject code
                "libelleMatiere": "FRANCAIS", # Subject name
                "isFirstOfMatiere": True, 
                "nbElemProgMatiere": 7, # Number of skills in the subject
                "codeSousMatiere": "",
                "libelleSousMatiere": "",
                "isFirstOfSousMatiere": False,
                "nbElemProgSousMatiere": 0,
                "libelleElementProgramme": "Savoir flatter les Knackis", # Skill description
                "idElemProg": 2,
                "valeur": "4", # Grade (out of 4)
                "afc": 0,
                "professeurs": [
                    {
                      "id": 627, # Teacher ID
                      "nom": "Mme BUENOS K." # Teacher's name
                    }
                ]
            }
        ]
    }
}
```

**Calculating the overall average**

On a student account, EcoleDirecte doesn't provide the overall average for the current term.
However, it can be calculated, since all the grades received are available, even on a student account.

You could retrieve the grades with `ed.get_notes()` and calculate the overall average manually, but the built-in `ed.calculate_moyenne(period_code: str, prevent_from_zero_division: bool = True)` function makes this easier and faster.

```python
moyenne = ed.calculate_moyenne("A002") # A002 is the period code for the second term
print(moyenne)
```

*Output:*
```python
18.33
```

And there you go! You now have your overall average!

> [!WARNING]
> This project is not affiliated with, associated with, or endorsed by ÉcoleDirecte or Aplim.
