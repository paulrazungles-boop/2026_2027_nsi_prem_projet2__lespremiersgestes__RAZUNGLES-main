from flask import Flask, render_template, url_for, abort, request
import json

app = Flask(__name__)

with open("cours.json", "r", encoding="utf-8") as fichier:
    cours_data = json.load(fichier)


@app.route("/")
def accueil():
    return render_template("accueil.html")


@app.route("/cours")
def cours():
    liste_cours = []
    for identifiant in cours_data:
        un_cours = {
            "titre": cours_data[identifiant]["title"],
            "lien": url_for("detail_cours", identifiant=identifiant)
        }
        liste_cours.append(un_cours)
    return render_template("cours.html", liste_cours=liste_cours)


def construire_slides(cours):
    """prepare les slides du cours"""
    slides = []
    for etape in cours["etapes"]:
        slides.append({"type": "etape", "contenu": etape})
    for quiz in cours["quiz"]:
        slides.append({"type": "quiz", "contenu": quiz})
    slides.append({"type": "memo", "contenu": cours["memo"]})
    return slides


def evaluer_qcm(reponses_choisies, bonnes_reponses):
    """compare les choix avec les reponses attendues"""
    if len(reponses_choisies) == 0:
        return "vide"

    nombre_bonnes = 0
    mauvaise_reponse = False

    for reponse in reponses_choisies:
        if reponse in bonnes_reponses:
            nombre_bonnes = nombre_bonnes + 1
        else:
            mauvaise_reponse = True

    if nombre_bonnes == len(bonnes_reponses) and mauvaise_reponse == False:
        return "correcte"
    elif nombre_bonnes > 0 and mauvaise_reponse == False:
        return "partielle"
    else:
        return "incorrecte"


@app.route("/cours/<identifiant>", defaults={"numero": 0}, methods=["GET", "POST"])
@app.route("/cours/<identifiant>/slide/<int:numero>", methods=["GET", "POST"])
def detail_cours(identifiant, numero):
    if identifiant not in cours_data:
        abort(404)

    cours_selectionne = cours_data[identifiant]
    slides = construire_slides(cours_selectionne)

    if numero >= len(slides):
        abort(404)

    slide = slides[numero]
    score = None
    reponses_choisies = []
    essais = 0

    if request.method == "POST" and slide["type"] == "quiz":
        reponses_choisies = request.form.getlist("reponse")
        essais = int(request.form.get("essais", "0"))
        bonnes_reponses = slide["contenu"]["bonnes_reponses"]
        if essais < 2:
            score = evaluer_qcm(reponses_choisies, bonnes_reponses)
            if score != "vide":
                essais = essais + 1
        else:
            score = "termine"

    return render_template(
        "detail_cours.html",
        cours=cours_selectionne,
        slide=slide,
        numero=numero,
        total=len(slides),
        identifiant=identifiant,
        score=score,
        reponses_choisies=reponses_choisies,
        essais=essais
    )


@app.errorhandler(404)
def page_introuvable(erreur):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(port=5001)
