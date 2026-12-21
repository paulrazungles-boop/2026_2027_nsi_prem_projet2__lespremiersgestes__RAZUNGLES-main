from flask import Flask, render_template, url_for, abort, request
import json
from knn import evaluer_question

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
    reponse = ""
    if request.method == "POST" and slide["type"] == "quiz":
        reponse = request.form.get("quiz", "")
        id_quiz = identifiant + "_" + slide["contenu"]["id"]
        score = evaluer_question(reponse, id_quiz)

    return render_template(
        "detail_cours.html",
        cours=cours_selectionne,
        slide=slide,
        numero=numero,
        total=len(slides),
        identifiant=identifiant,
        score=score,
        reponse=reponse
    )


@app.errorhandler(404)
def page_introuvable(erreur):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(port=5001)
