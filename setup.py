print("Setup des questions d'authentification\nVous devrez entrer des informations", end="\n\n")

questions = [
    ["birth_year", "Entrez votre année de naissance :"],
    ["prof", "Entrez le nom de famille de votre professeur principal suivi de la première lettre de son prénom et d'un point (TOUT EN MAJUSCULE)\nExemple : pour Jean DUPONT, entrez \"DUPONT J.\" :"],
    ["birth_day", "Entrez votre jour de naissance :"],
    ["birth_month", "Entrez votre mois de naissance :"],
    ["class", "Entrez votre classe (exemple: 6ème A) :"]
]

lines = []

for question in questions:
    lines.append(f"{question[0]}={input(question[1])}")

with open("2fa_config.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
