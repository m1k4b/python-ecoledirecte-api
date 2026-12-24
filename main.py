import requests
import json
import urllib
import base64
import urllib3
from datetime import datetime
import bs4
from PIL import Image
import io
import os
import sys

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class EcoleDirecte:
    class Questions:
        def __init__(self):
            self.questions = {
                "birth_year": {
                    "keywords": ["naissance", "année"],
                    "response": ""
                },
                "prof": {
                    "keywords": ["professeur", "principal"],
                    "response": ""
                },
                "birth_day": {
                    "keywords": ["jour", "naissance"],
                    "response": ""
                },
                "birth_month": {
                    "keywords": ["mois", "naissance"],
                    "response": ""
                },
                "class": {
                    "keywords": ["classe"],
                    "response": ""
                },
            }

            if not os.path.exists("2fa_config.txt"):
                print("Fichier de configuration 2fa_config.txt introuvable. Lancez setup.py pour le configurer.")
                sys.exit()

            config = open("2fa_config.txt", "r", encoding="utf-8").read().split("\n")
            for [question, answer] in [qa.split("=") for qa in config]:
                self.questions[question]["response"] = answer

            print(self.questions)

        def answer_question(self, question):
            question = question.lower().replace("?", "")
            words = question.split(" ")
            for question_title, question_data in self.questions.items():
                if all([keyword in words for keyword in question_data["keywords"]]):
                    print(f"DETECTED QUESTION TYPE {question_title}")
                    return base64.b64encode(question_data["response"].encode()).decode()
            return None

    class Student:
        def __init__(self, data):
            self.data = data

    def __init__(self, login, password):
        self.username = login
        self.password = password

        self.cookies = {}

        self.x_gtk = None
        self.x_token = None
        self._2fa = None

        self.cn = None
        self.cv = None

        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36"

        self.student_data = None

    def save_tokens(self, res):
        for n, value in dict(res.cookies).items():
            if not n in self.cookies:
                print(f"New cookie : {n}={value}")
            if n.lower() == "gtk":
                self.x_gtk = value
            self.cookies[n] = value

        in_headers_tokens = [
            ["x-token", "x_token"]
        ]

        for h in in_headers_tokens:
            if h[0] in res.headers:
                setattr(self, h[1], res.headers[h[0]])

    def string_cookies(self):
        return "; ".join([name + "=" + value for name, value in self.cookies.items()])

    def _load_page(self, add="/"):
        r = requests.get(f'https://www.ecoledirecte.com{add}', verify=False)
        self.save_tokens(r)

    def get_base_headers(self):
        headers = {
            "cookie": self.string_cookies(),
            "User-Agent": self.user_agent,
        }

        if self.x_gtk:
            headers["x-gtk"] = self.x_gtk

        if self.x_token:
            headers["x-token"] = self.x_token

        if self._2fa:
            headers["2fa-token"] = self._2fa

        return headers

    def login(self):
        r = requests.get("https://api.ecoledirecte.com/v3/login.awp?gtk=1&v=4.104.9", verify=False, headers=self.get_base_headers())

        self.save_tokens(r)

        r = requests.post("https://api.ecoledirecte.com/v3/login.awp?v=4.104.9", verify=False, headers=self.get_base_headers(), data={"data": json.dumps({
            "identifiant": self.username,
            "motdepasse": urllib.parse.quote(self.password),
            "isReLogin": False,
            "uuid": "",
            "fa": []
        })})

        self.save_tokens(r)

        self._2fa = r.headers["2fa-token"]

        req_headers = self.get_base_headers()

        r = requests.post("https://api.ecoledirecte.com/v3/connexion/doubleauth.awp?verbe=get&v=4.104.9", verify=False, headers=req_headers, data={"data": "{}"})

        question = base64.b64decode(r.json()["data"]["question"]).decode()
        print("QUESTION:", question)

        questions = self.Questions()
        answer = questions.answer_question(question)
        if answer is None:
            answer = base64.b64encode(input(f"Question inconnue\n{question}\nVotre réponse: ").encode()).decode()

        self._2fa = r.headers["2fa-token"]

        auth_headers = self.get_base_headers()

        r = requests.post("https://api.ecoledirecte.com/v3/connexion/doubleauth.awp?verbe=post&v=4.104.9", verify=False, headers=auth_headers, data={"data": json.dumps({
            "choix": answer
        })})

        self.cn = r.json()["data"]["cn"]
        self.cv = r.json()["data"]["cv"]

        r = requests.post("https://api.ecoledirecte.com/v3/login.awp?v=4.104.9", verify=False,headers=self.get_base_headers(), data={"data": json.dumps({
            "identifiant": self.username,
            "motdepasse": urllib.parse.quote(self.password),
            "isReLogin": False,
            "uuid": "",
            "cn": self.cn,
            "cv": self.cv,
            "fa": [
                {
                    "cn": self.cn,
                    "cv": self.cv
                }
            ]
        })})

        self.save_tokens(r)
        self.student_data = self.Student(r.json()["data"]["accounts"][0])

    @staticmethod
    def timestamp_to_date(ts):
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d")

    def get_emploi_du_temps(self, time_range):
        res = requests.post(f"https://api.ecoledirecte.com/v3/E/{self.student_data.data["id"]}/emploidutemps.awp?verbe=get&v=4.104.9", verify=False, headers=self.get_base_headers(), data={
            "data": json.dumps({
                "dateDebut": time_range[0],
                "dateFin": time_range[1],
                "avecTrous": False
            })
        })

        self.save_tokens(res)

        return res.json()["data"]

    @staticmethod
    def load_base64_image(base64_str):
        if "base64," in base64_str:
            base64_str = base64_str.split("base64,")[1]

        image_bytes = base64.b64decode(base64_str)
        image_buffer = io.BytesIO(image_bytes)
        return Image.open(image_buffer)

    @staticmethod
    def parse_html_doc(encoded_doc):
        content_soup = bs4.BeautifulSoup(base64.b64decode(encoded_doc.encode()).decode(),"html.parser")
        elements = content_soup.find_all(string=True)
        images_element = content_soup.find_all("img")

        parsed_text = ""

        for paragraph in elements:
            if paragraph.text != "":
                inner_text = paragraph.text
                parsed_text += ("\n" if len(parsed_text) > 0 else "") + inner_text

        images = []
        for image in images_element:
            images.append(image.attrs["src"])

        return {
            "parsed_text": parsed_text,
            "images": images,
        }

    def get_devoirs(self):
        r = requests.post(f"https://api.ecoledirecte.com/v3/Eleves/{self.student_data.data["id"]}/cahierdetexte.awp?verbe=get&v=4.104.9", headers=self.get_base_headers(), data={"data": "{}"}, verify=False)
        raw_devoirs = r.json()["data"]
        self.save_tokens(r)

        devoirs = {}

        days = raw_devoirs.keys()
        for i,day in enumerate(days):
            devoirs[day] = []
            r = requests.post(f"https://api.ecoledirecte.com/v3/Eleves/{self.student_data.data["id"]}/cahierdetexte/{day}.awp?verbe=get&v=4.104.9", headers=self.get_base_headers(), data={"data": "{}"}, verify=False)
            self.save_tokens(r)
            for matiere in r.json()["data"]["matieres"]:
                new_matiere_data = matiere.copy()

                parsed = self.parse_html_doc(matiere["aFaire"]["contenu"])

                new_matiere_data["aFaire"]["parsed_contenu"] = parsed["parsed_text"]
                new_matiere_data["aFaire"]["images"] = parsed["images"]

                parsed = self.parse_html_doc(new_matiere_data["aFaire"]["contenuDeSeance"]["contenu"])
                new_matiere_data["aFaire"]["contenuDeSeance"]["parsed_contenu"] = parsed["parsed_text"]
                new_matiere_data["aFaire"]["contenuDeSeance"]["images"] = parsed["images"]

                devoirs[day].append(new_matiere_data)

        return devoirs

    def download_document(self, document, force_filename=None):
        r = requests.post(f"https://api.ecoledirecte.com/v3/telechargement.awp?verbe=get&fichierId={document["id"]}&leTypeDeFichier={document["type"]}&v=4.104.9", headers=self.get_base_headers(), data={"data": json.dumps({
            "forceDownload": 0,
            "idContext": self.student_data.data["id"],
            "typeContext": "E"
        })}, verify=False)
        with open(document["libelle"] if force_filename is None else force_filename, "wb") as f:
            f.write(r.content)

    def get_notes(self):
        res = requests.post(f"https://api.ecoledirecte.com/v3/eleves/{self.student_data.data["id"]}/notes.awp?verbe=get&v=4.104.9", headers=self.get_base_headers(), verify=False, data={"data": "{}"})
        self.save_tokens(res)
        return res.json()["data"]
