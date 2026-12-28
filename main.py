import time
import requests
import json
import urllib
import base64
from datetime import datetime
import bs4
from PIL import Image
import io
import os
import colorama
from cryptography.fernet import Fernet
import hashlib
import warnings

enable_logs = True
enable_debug_logs = False
verify_requests = True

colorama.init(autoreset=True)

def set_logs(new_value: bool):
    global enable_logs
    enable_logs = new_value

def set_debug_logs(new_value: bool):
    global enable_debug_logs
    enable_debug_logs = new_value
    
def set_verify_requests(new_value: bool):
    global verify_requests
    verify_requests = new_value

def setup(ignore_skipping=False):
    if os.path.exists("2fa_config.txt") and not ignore_skipping:
        if enable_logs: print("Setup skipped because the file already exists")
        return

    questions = [
        ["birth_year", "Entrez votre année de naissance :"],
        ["prof",
         "Entrez le nom de famille de votre professeur principal suivi de la première lettre de son prénom et d'un point (TOUT EN MAJUSCULE)\nExemple : pour Jean DUPONT, entrez \"DUPONT J.\" :"],
        ["birth_day", "Entrez votre jour de naissance :"],
        ["birth_month", "Entrez votre mois de naissance :"],
        ["class", "Entrez votre classe (exemple: 6ème A) :"]
    ]

    lines = []

    for question in questions:
        lines.append(f"{question[0]}={input(question[1])}")

    with open("2fa_config.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("Setup terminé avec succès !")

class LoginError(Exception):
    pass

class NoSetupFileError(Exception):
    pass

class InvalidCachedSessionError(Exception):
    pass

class EmptySecretKeyError(Exception):
    pass

class SecretKeyIsntNeeded(Warning):
    pass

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
                raise NoSetupFileError("le fichier de configuration des questions de 2fa (2fa_config.txt) est absent : call pyecoledirecte.setup()")

            config = open("2fa_config.txt", "r", encoding="utf-8").read().split("\n")
            for [question, answer] in [qa.split("=") for qa in config]:
                self.questions[question]["response"] = answer

        def answer_question(self, question):
            question = question.lower().replace("?", "")
            words = question.split(" ")
            for question_title, question_data in self.questions.items():
                if all([keyword in words for keyword in question_data["keywords"]]):
                    if enable_debug_logs: print(f"DETECTED QUESTION TYPE {question_title}")
                    return base64.b64encode(question_data["response"].encode()).decode()
            return None

    class Student:
        def __init__(self, data):
            self.data = data

    def __init__(self, login: str, password: str, cache_session: bool = False, secret_key: str=""):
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

        self.cache_session = cache_session
        self.secret_key = self.generate_key(secret_key)
        self.cipher = Fernet(self.secret_key)

        if cache_session and secret_key == "":
            raise EmptySecretKeyError("lorsque cache_session est activé, une secret_key est requise")

        if secret_key != "" and not cache_session:
            msg = "secret_key sert à chiffrer les sessions enregistrées via cache_session. Mais ici, cache_session n'est pas activé donc il est inutile de définir une secret_key"
            warnings.warn(msg, SecretKeyIsntNeeded)

        self.HOME_DIRECTORY = os.path.expanduser("~")
        self.LIB_DIRECTORY = os.path.join(self.HOME_DIRECTORY, "py_ecoledirecte")

        if not os.path.exists(self.LIB_DIRECTORY):
            os.makedirs(self.LIB_DIRECTORY)

        self.SAVE_VALUES = [
            "cache_session",
            "cn",
            "cv",
            "x_gtk",
            "_2fa",
            "x_token",
            "cookies",
            "username",
        ]

    def session_file_exists(self):
        return os.path.exists(os.path.join(self.LIB_DIRECTORY, f"{self.username}.session"))

    @staticmethod
    def generate_key(raw_key: str):
        return base64.urlsafe_b64encode(
            hashlib.sha256(raw_key.encode()).digest()
        )

    def _encrypt(self, string):
        return self.cipher.encrypt(string.encode("utf-8"))

    def _decrypt(self, binary: bytes):
        return self.cipher.decrypt(binary).decode("utf-8")

    def from_cached(self):
        if not self.session_file_exists():
            raise InvalidCachedSessionError(f"aucune session avec l'identifiant {self.username} n'a été mise en cache")

        with open(os.path.join(self.LIB_DIRECTORY, f"{self.username}.session"), "rb") as f:
            data = json.loads(self._decrypt(f.read()))

        for attr, value in data.items():
            if attr not in ["student_data"]:
                setattr(self, attr, value)
            elif attr == "student_data":
                self.student_data = self.Student(value)

        status = self.ping()
        if not status:
            raise InvalidCachedSessionError("la session est expirée : re-authentifiez-vous")

    def save_tokens(self, res):
        for n, value in dict(res.cookies).items():
            if not n in self.cookies:
                if enable_debug_logs: print(f"New cookie : {n}={value}")
            if n.lower() == "gtk":
                self.x_gtk = value
            self.cookies[n] = value

        in_headers_tokens = [
            ["x-token", "x_token"]
        ]

        for h in in_headers_tokens:
            if h[0] in res.headers:
                setattr(self, h[1], res.headers[h[0]])

        self._save_session()

    def _save_session(self):
        if self.cache_session:
            with open(os.path.join(self.LIB_DIRECTORY, f"{self.username}.session"), "wb") as f:
                data = {}
                for attr in self.SAVE_VALUES:
                    data[attr] = getattr(self, attr)

                if self.student_data is not None:
                    data["student_data"] = self.student_data.data

                json_dump = json.dumps(data, indent=4)
                f.write(self._encrypt(json_dump))

    def string_cookies(self):
        return "; ".join([name + "=" + value for name, value in self.cookies.items()])

    def _load_page(self, add="/"):
        r = requests.get(f'https://www.ecoledirecte.com{add}', verify=verify_requests)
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

    def ping(self):
        test = self.get_day_devoir(self.timestamp_to_date(time.time()))
        if "code" in test:
            return False
        return True

    def login(self):
        r = requests.get("https://api.ecoledirecte.com/v3/login.awp?gtk=1&v=4.104.9", verify=verify_requests, headers=self.get_base_headers())

        self.save_tokens(r)

        r = requests.post("https://api.ecoledirecte.com/v3/login.awp?v=4.104.9", verify=verify_requests, headers=self.get_base_headers(), data={"data": json.dumps({
            "identifiant": self.username,
            "motdepasse": urllib.parse.quote(self.password),
            "isReLogin": False,
            "uuid": "",
            "fa": []
        })})

        if int(r.json()["code"]) not in [250, 200]:
            raise LoginError(f"login failed ({r.json()["code"]}: {r.json()["message"]})")

        self.save_tokens(r)

        self._2fa = r.headers["2fa-token"]

        req_headers = self.get_base_headers()

        r = requests.post("https://api.ecoledirecte.com/v3/connexion/doubleauth.awp?verbe=get&v=4.104.9", verify=verify_requests, headers=req_headers, data={"data": "{}"})

        question = base64.b64decode(r.json()["data"]["question"]).decode()
        if enable_debug_logs: print("QUESTION:", question)

        questions = self.Questions()
        answer = questions.answer_question(question)
        if answer is None:
            answer = base64.b64encode(input(f"Question inconnue\n{question}\nVotre réponse: ").encode()).decode()

        self._2fa = r.headers["2fa-token"]

        auth_headers = self.get_base_headers()

        r = requests.post("https://api.ecoledirecte.com/v3/connexion/doubleauth.awp?verbe=post&v=4.104.9", verify=verify_requests, headers=auth_headers, data={"data": json.dumps({
            "choix": answer
        })})

        self.cn = r.json()["data"]["cn"]
        self.cv = r.json()["data"]["cv"]

        r = requests.post("https://api.ecoledirecte.com/v3/login.awp?v=4.104.9", verify=verify_requests,headers=self.get_base_headers(), data={"data": json.dumps({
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

        self._save_session()

    @staticmethod
    def timestamp_to_date(ts: float|int):
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d")

    def get_emploi_du_temps(self, time_range: list|tuple):
        res = requests.post(f"https://api.ecoledirecte.com/v3/E/{self.student_data.data["id"]}/emploidutemps.awp?verbe=get&v=4.104.9", verify=verify_requests, headers=self.get_base_headers(), data={
            "data": json.dumps({
                "dateDebut": time_range[0],
                "dateFin": time_range[1],
                "avecTrous": False
            })
        })

        self.save_tokens(res)

        emploi_du_temps = res.json()["data"]

        for cours in emploi_du_temps:
            cours["start_timestamp"] = datetime.strptime(cours["start_date"], "%Y-%m-%d %H:%M").timestamp()
            cours["end_timestamp"] = datetime.strptime(cours["end_date"], "%Y-%m-%d %H:%M").timestamp()

        sorted_emploi_du_temps = sorted(res.json()["data"], key=lambda c: c["start_timestamp"])

        return sorted_emploi_du_temps

    @staticmethod
    def load_base64_image(base64_str: str):
        if "base64," in base64_str:
            base64_str = base64_str.split("base64,")[1]

        image_bytes = base64.b64decode(base64_str)
        image_buffer = io.BytesIO(image_bytes)
        return Image.open(image_buffer)

    @staticmethod
    def parse_html_doc(encoded_doc: str):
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

    def get_day_devoir(self, day: str):
        r = requests.post(
            f"https://api.ecoledirecte.com/v3/Eleves/{self.student_data.data["id"]}/cahierdetexte/{day}.awp?verbe=get&v=4.104.9",
            headers=self.get_base_headers(), data={"data": "{}"}, verify=verify_requests)
        self.save_tokens(r)
        if r.json()["code"] == 520:
            return r.json()

        data = r.json()["data"]

        for matiere in data["matieres"]:
            if "aFaire" in matiere:
                parsed = self.parse_html_doc(matiere["aFaire"]["contenu"])

                matiere["aFaire"]["parsed_contenu"] = parsed["parsed_text"]
                matiere["aFaire"]["images"] = parsed["images"]

                parsed = self.parse_html_doc(matiere["aFaire"]["contenuDeSeance"]["contenu"])
                matiere["aFaire"]["contenuDeSeance"]["parsed_contenu"] = parsed["parsed_text"]
                matiere["aFaire"]["contenuDeSeance"]["images"] = parsed["images"]

            if "contenuDeSeance" in matiere:
                parsed = self.parse_html_doc(matiere["contenuDeSeance"]["contenu"])
                matiere["contenuDeSeance"]["parsed_contenu"] = parsed["parsed_text"]
                matiere["contenuDeSeance"]["images"] = parsed["images"]

        return data

    def get_devoirs(self):
        r = requests.post(
            f"https://api.ecoledirecte.com/v3/Eleves/{self.student_data.data["id"]}/cahierdetexte.awp?verbe=get&v=4.104.9",
            headers=self.get_base_headers(), data={"data": "{}"}, verify=verify_requests)

        if not "data" in r.json():
            return r.json()

        raw_devoirs = r.json()["data"]
        self.save_tokens(r)

        devoirs = {}

        days = raw_devoirs.keys()
        for i, day in enumerate(days):
            day_devoirs = self.get_day_devoir(day)
            devoirs[day] = day_devoirs["matieres"]

        return devoirs

    def download_document(self, document: dict, force_filename=None):
        r = requests.post(f"https://api.ecoledirecte.com/v3/telechargement.awp?verbe=get&fichierId={document["id"]}&leTypeDeFichier={document["type"]}&v=4.104.9", headers=self.get_base_headers(), data={"data": json.dumps({
            "forceDownload": 0,
            "idContext": self.student_data.data["id"],
            "typeContext": "E"
        })}, verify=verify_requests)
        filename = document["libelle"] if force_filename is None else force_filename
        with open(filename, "wb") as f:
            f.write(r.content)
        return filename

    def get_notes(self):
        res = requests.post(f"https://api.ecoledirecte.com/v3/eleves/{self.student_data.data["id"]}/notes.awp?verbe=get&v=4.104.9", headers=self.get_base_headers(), verify=verify_requests, data={"data": "{}"})
        self.save_tokens(res)
        return res.json()["data"] if "data" in res.json() else res.json()

    def get_cloud(self):
        res = requests.post("https://api.ecoledirecte.com/v3/cloud/E/8891.awp?verbe=get&v=4.104.9", verify=verify_requests, headers=self.get_base_headers(), data={"data": json.dumps({"profondeur": 3})})
        #print(json.dumps(json.loads(res.text), indent=4))
        self.save_tokens(res)
        return res.json()["data"] if "data" in res.json() else res.json()

    def download_cloud_file(self, file_obj: dict, force_filename=None):
        res = requests.post("https://api.ecoledirecte.com/v3/telechargement.awp?verbe=get", headers=self.get_base_headers(), verify=verify_requests, data={
            "leTypeDeFichier": "CLOUD",
            "fichierId": file_obj["id"],
            "tabFichiersIds": "",
            "token": self.x_token,
            "data": json.dumps({
                "idEntity": self.student_data.data["id"],
                "typeEntity": "E",
            })
        })

        self.save_tokens(res)

        filename = file_obj["libelle"] if force_filename is None else force_filename
        with open(filename, "wb") as f:
            f.write(res.content)
        return filename

    def upload_cloud_file(self, binary_content: bytes, dest: str = ""):
        dest = dest.replace("/", "\\")
        if dest.startswith("\\"):
            dest = dest[1:]

        res = requests.post(f"https://api.ecoledirecte.com/v3/televersement.awp?verbe=post&mode=CLOUD&dest=\\{self.cookies["OGEC_ED_CAS"]}\\E\\{self.student_data.data["id"]}\\{dest}", headers=self.get_base_headers(), verify=verify_requests, files={"file": binary_content})
        self.save_tokens(res)

        return res.json()["data"] if "data" in res.json() else res.json()

    def delete_cloud_file(self, files_to_delete: list[dict]): # Documenté
        data = {
            "tabNodes": []
        }

        for file in files_to_delete:
            new = file.copy()
            new["displayText"] = file["libelle"]

            data["tabNodes"].append(new)

        res = requests.post(f"https://api.ecoledirecte.com/v3/cloud/E/{self.student_data.data["id"]}/visibility.awp?verbe=delete&v=4.104.9", verify=verify_requests, headers=self.get_base_headers(), data={"data": json.dumps(data)})
        self.save_tokens(res)

    def calculate_moyenne(self, period_code, prevent_from_zero_division=True):
        res = self.get_notes()
        notes = res["notes"]

        period_notes = list(filter(lambda x: x["codePeriode"] == period_code, notes))

        total = 0
        total_coef = 0
        for note in period_notes:
            try:
                coef = float(note["coef"])
                if coef == 0.0 and prevent_from_zero_division:
                    coef = 1

                actual_note = float(note["valeur"].replace(",", ".")) / float(note["noteSur"])

                total += actual_note * coef
                total_coef += coef

            except ValueError:
                pass

        return total / total_coef * 20
