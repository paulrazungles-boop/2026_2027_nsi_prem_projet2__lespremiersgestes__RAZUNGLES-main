import json
import unicodedata

negation = ["ne", "n", "pas", "jamais", "aucun", "aucune", "rien", "personne", "ni", "non", "sans", "guere", "nul", "nulle"]
petits_mots = [
    "le", "la", "les", "un", "une", "des", "du", "de", "d", "l",
    "au", "aux", "a", "en", "dans", "et", "ou", "que", "qui",
    "ce", "cet", "cette", "ces", "son", "sa", "ses", "il", "elle",
    "ils", "elles", "je", "j", "tu", "on", "nous", "vous", "est",
    "sont", "etre", "peut", "peuvent", "pour", "avec", "sur", "par", "se", "s", "c"
]
mots_a_verifier = [
    "impossible", "impossibles",
    "faux", "fausse", "fausses",
    "incorrect", "incorrecte", "incorrects", "incorrectes",
    "inexact", "inexacte", "inexacts", "inexactes",
    "errone", "erronee", "errones", "erronees",
    "erreur", "erreurs",
    "contradiction", "contradictions", "contradictoire", "contradictoires",
    "incoherent", "incoherente", "incoherents", "incoherentes",
    "invalide", "invalides",
    "absurde", "absurdes",
]

with open('exemples_reponses_knn.json', 'r') as f:
    donnees_knn = json.load(f)
    
def recuperer_exemples(identifiant_quiz):
    """recup les exemples du quiz"""
    for i in donnees_knn["questions"]:
        if i["id"] == identifiant_quiz:
            return i["exemples"]
    return []
    
def recuperer_question(identifiant_quiz):
    """cherche la question avec son id"""
    for i in donnees_knn["questions"]:
        if i["id"] == identifiant_quiz:
            return i
    return None


def calculer_distance(liste0,liste1):
    """compte les cases differentes"""
    compteur = 0
    taille = len(liste0)
    if len(liste1) < taille:
        taille = len(liste1)
    for i in range(taille):
        if liste0[i] != liste1[i]:
            compteur += 1
    return compteur

def mots_utiles(texte):
    """garde les mots utiles sans doublons"""
    mots = normaliser_texte(texte).split()
    resultat = []
    for mot in mots:
        if mot not in petits_mots and mot not in resultat:
            resultat.append(mot)
    return resultat


def distance_listes(liste1, liste2):
    """compare 2 listes de mots"""
    mots_communs = 0
    total = len(liste1)
    for element in liste2:
        if element in liste1:
            mots_communs += 1
        else:
            total += 1
    if total == 0:
        return 1
    return 1 - mots_communs / total


def distance_mots(texte1, texte2):
    """calcule la distance entre les mots"""
    mots1 = mots_utiles(texte1)
    mots2 = mots_utiles(texte2)
    if not mots1 or not mots2:
        return 1
    return distance_listes(mots1, mots2)


def exemple_incertain(texte, identifiant_quiz):
    """verifie si l'exemple est ambigu"""
    question = recuperer_question(identifiant_quiz)
    if question is None:
        return True
    _, incertain = analyser_reponse(texte, question)
    return incertain


def comparer_aux_exemples(vecteur_eleve, exemples, reponse, identifiant_quiz):
    """compare l'eleve aux exemples du json"""
    resultats = []
    for exemple in exemples:
        if not exemple["vecteur"] or exemple["categorie"] == "a_verifier":
            continue
        vecteur_exemple = exemple["vecteur"][:-1]
        if len(vecteur_eleve) == len(vecteur_exemple):
            distance = calculer_distance(vecteur_eleve,vecteur_exemple)
            distance += 0.5 * distance_mots(reponse, exemple["texte"])
            if exemple_incertain(exemple["texte"], identifiant_quiz):
                distance += 1
            resultat = {"distance" : distance,
                        "categorie" : exemple["categorie"],
                        "texte" : exemple["texte"],
                        }
            resultats.append(resultat)
    return resultats

def choisir_voisins(resultats,k=3):
    """trie les distances et garde les plus proches"""
    resultats_tries = []
    for resultat in resultats:
        resultats_tries.append(resultat)
    for i in range(len(resultats_tries)):
        for j in range(len(resultats_tries) - 1 - i):
            if resultats_tries[j]["distance"] > resultats_tries[j + 1]["distance"]:
                temporaire = resultats_tries[j]
                resultats_tries[j] = resultats_tries[j + 1]
                resultats_tries[j + 1] = temporaire
    return resultats_tries[:k]

def voter_categorie(resultat_trie):
    """compte les votes avec leur poids"""
    compteur_de_votes = {}
    for vote in resultat_trie:
        categorie = vote["categorie"]
        poids = 1 / (0.1 + vote["distance"])
        if categorie not in compteur_de_votes:
            compteur_de_votes[categorie] = poids
        else:
            compteur_de_votes[categorie] += poids
    if not compteur_de_votes:
        return "a_verifier"
    nombre_max = 0
    for categorie in compteur_de_votes:
        if compteur_de_votes[categorie] > nombre_max:
            nombre_max = compteur_de_votes[categorie]
    gagnants = []
    for categorie in compteur_de_votes:
        if compteur_de_votes[categorie] == nombre_max:
            gagnants.append(categorie)
    if len(gagnants) != 1:
        return "a_verifier"
    return gagnants[0]


def normaliser_texte(texte):
    """met en minuscule et enleve les accents"""
    texte = texte.lower()
    texte = unicodedata.normalize("NFD", texte)
    texte_filtre = []
    for lettre in texte:
        if unicodedata.combining(lettre) != 0:
            continue
        if lettre.isalnum():
            texte_filtre.append(lettre)
        else:
            texte_filtre.append(" ")
    texte = "".join(texte_filtre)
    return " ".join(texte.split())

def vectoriser_reponse(notions_trouvees):
    """transforme les notions trouvees en 0 et 1"""
    vecteur = []
    for trouvee in notions_trouvees:
        if trouvee:
            vecteur.append(1)
        else:
            vecteur.append(0)
    return vecteur


def groupes_presents(groupes, mots):
    """verifie qu'on retrouve chaque groupe de mots"""
    if not groupes:
        return False
    for groupe in groupes:
        trouve = False
        for mot in groupe:
            if normaliser_texte(mot) in mots:
                trouve = True
                break
        if not trouve:
            return False
    return True


def est_caractere_mot(caractere):
    """verifie si le caractere fait partie d'un mot"""
    return caractere.isalnum() or caractere == "_"


def longueur_separateur(texte, i):
    """donne la taille du separateur a cet endroit"""
    if texte[i] in ".!?;,\n":
        return 1
    for mot in ["et", "mais", "puis"]:
        fin = i + len(mot)
        if texte[i:fin] != mot:
            continue
        debut_mot = i == 0 or not est_caractere_mot(texte[i - 1])
        fin_mot = fin == len(texte) or not est_caractere_mot(texte[fin])
        if debut_mot and fin_mot:
            return len(mot)
    return 0


def separer_propositions(texte):
    """decoupe la rep en petits morceaux"""
    texte = texte.lower()
    propositions = []
    debut = 0
    i = 0
    while i < len(texte):
        separation = longueur_separateur(texte, i)
        if separation > 0:
            proposition = normaliser_texte(texte[debut:i])
            if proposition != "":
                propositions.append(proposition)
            i += separation
            debut = i
        else:
            i += 1
    proposition = normaliser_texte(texte[debut:])
    if proposition != "":
        propositions.append(proposition)
    return propositions


def retirer_formulation(proposition, formulation):
    """enleve la premiere suite de mots trouvee"""
    mots = proposition.split()
    mots_cherchees = formulation.split()
    if not mots_cherchees:
        return None
    for i in range(len(mots) - len(mots_cherchees) + 1):
        trouve = True
        for j in range(len(mots_cherchees)):
            if mots[i + j] != mots_cherchees[j]:
                trouve = False
                break
        if trouve:
            reste = []
            for j in range(len(mots)):
                if j < i or j >= i + len(mots_cherchees):
                    reste.append(mots[j])
            return " ".join(reste)
    return None


def chercher_formulation(proposition, notion):
    """cherche une phrase connue et une negation en plus"""
    doute = False
    for formulation in notion.get("formulations", []):
        formulation = normaliser_texte(formulation)
        reste = retirer_formulation(proposition, formulation)
        if reste is not None:
            if not contient_negation(reste):
                return True, doute
            doute = True
    return False, doute


def groupe_present_dans_reponse(groupe, propositions):
    """cherche un groupe de mots dans toute la reponse"""
    for proposition in propositions:
        mots = proposition.split()
        if groupes_presents([groupe], mots):
            return True
    return False


def analyser_notion(notion, propositions):
    """cherche une notion dans les morceaux de la rep"""
    incertain = False
    for proposition in propositions:
        exacte, doute = chercher_formulation(proposition, notion)
        if doute:
            incertain = True
        if exacte:
            return True, incertain

    groupes = notion.get("groupes_mots", [])
    tous_groupes_trouves = True
    for groupe in groupes:
        if not groupe_present_dans_reponse(groupe, propositions):
            tous_groupes_trouves = False

    if not groupes or not tous_groupes_trouves:
        return False, incertain

    negation_presente = False
    for proposition in propositions:
        groupes_dans_ce_morceau = False
        mots = proposition.split()
        for groupe in groupes:
            if groupes_presents([groupe], mots):
                groupes_dans_ce_morceau = True
        if groupes_dans_ce_morceau and contient_negation(proposition):
            negation_presente = True

    if negation_presente == notion.get("negation_requise", False):
        return True, incertain
    return False, True


def negation_comprise(proposition, notions):
    """verifie si une negation correspond a une notion"""
    for notion in notions:
        exacte, doute = chercher_formulation(proposition, notion)
        if exacte:
            return True
        groupes = notion.get("groupes_mots", [])
        if notion.get("negation_requise", False):
            if groupes_presents(groupes, proposition.split()):
                return True
    return False


def analyser_reponse(reponse, question):
    """cherche les notions et les negations"""
    propositions = separer_propositions(reponse)
    notions_trouvees = []
    incertain = False
    for notion in question["notions"]:
        trouvee, doute = analyser_notion(notion, propositions)
        notions_trouvees.append(trouvee)
        if doute:
            incertain = True
    vecteur = vectoriser_reponse(notions_trouvees)
    for proposition in propositions:
        if contient_negation(proposition):
            if not negation_comprise(proposition, question["notions"]):
                incertain = True
    return vecteur, incertain

def contient_negation(texte):
    """cherche les mots de negation"""
    texte_normalise = normaliser_texte(texte)
    texte_normalise = texte_normalise.split()
    for i in range(len(texte_normalise)):
        mot = texte_normalise[i]
        if mot == "personne":
            if "ne" in texte_normalise or "n" in texte_normalise:
                return True
        elif mot in negation:
            return True
    return False


def elements_phrase(texte):
    """recup les mots les paires et les groupes de lettres"""
    texte = normaliser_texte(texte)
    mots = texte.split()
    mots_uniques = []
    paires = []
    groupes = []
    for mot in mots:
        if mot not in mots_uniques:
            mots_uniques.append(mot)
    for i in range(len(mots) - 1):
        paire = [mots[i], mots[i + 1]]
        if paire not in paires:
            paires.append(paire)
    for i in range(len(texte) - 2):
        groupe = texte[i:i+3]
        if groupe not in groupes:
            groupes.append(groupe)
    return mots_uniques, paires, groupes


def ressemblance_texte(texte1, texte2):
    """calcule la ressemblance entre 2 textes"""
    mots1, paires1, lettres1 = elements_phrase(texte1)
    mots2, paires2, lettres2 = elements_phrase(texte2)
    score_mots = 1 - distance_listes(mots1, mots2)
    score_paires = 1 - distance_listes(paires1, paires2)
    score_lettres = 1 - distance_listes(lettres1, lettres2)
    return (score_mots + score_paires + score_lettres) / 3


def comparer_reponses_proches(reponse, exemples, vecteur):
    """compare aux exemples si la rep est ambigue"""
    meilleurs_scores = {}
    for exemple in exemples:
        if not exemple["vecteur"] or exemple["categorie"] == "a_verifier":
            continue
        categorie = exemple["categorie"]
        score = ressemblance_texte(reponse, exemple["texte"])
        if categorie not in meilleurs_scores or score > meilleurs_scores[categorie]:
            meilleurs_scores[categorie] = score
    if not meilleurs_scores:
        return "a_verifier"
    categorie = ""
    for nom in meilleurs_scores:
        if categorie == "" or meilleurs_scores[nom] > meilleurs_scores[categorie]:
            categorie = nom
    meilleur_autre_score = 0
    for autre in meilleurs_scores:
        if autre != categorie and meilleurs_scores[autre] > meilleur_autre_score:
            meilleur_autre_score = meilleurs_scores[autre]
    score = meilleurs_scores[categorie]
    # on garde une marge entre les 2 meilleurs scores
    if len(meilleurs_scores) > 1 and score >= 0.4:
        if score - meilleur_autre_score >= 0.05:
            if categorie == "incorrecte":
                return "incorrecte"
            if not contient_negation(reponse) and not contient_un_mot_a_verifier(normaliser_texte(reponse)):
                if categorie == "partielle" and 1 in vecteur:
                    return "partielle"
                if categorie == "correcte" and vecteur and 0 not in vecteur:
                    return "correcte"
    return "a_verifier"

def evaluer_question(reponse, identifiant_quiz):
    """fait toute la correction de la rep"""
    reponse_normalisee = normaliser_texte(reponse)
    question = recuperer_question(identifiant_quiz)
    if question is None or len(reponse_normalisee) == 0:
        return "a_verifier"
    if reponse_normalisee == normaliser_texte(question["reponse_modele"]):
        return "correcte"
    vecteur_reponse, incertain = analyser_reponse(reponse, question)
    if 1 not in vecteur_reponse and not incertain:
        return "a_verifier"
    if incertain:
        return comparer_reponses_proches(reponse, recuperer_exemples(identifiant_quiz), vecteur_reponse)
    exemples = recuperer_exemples(identifiant_quiz)
    ordre_vecteur = question["ordre_vecteur"]
    if not ordre_vecteur or ordre_vecteur[-1] != "contradiction":
        return "a_verifier"
    ids_notions = []
    for notion in question["notions"]:
        ids_notions.append(notion["id"])
    if ids_notions != ordre_vecteur[:-1]:
        return "a_verifier"
    if contient_un_mot_a_verifier(reponse_normalisee):
        return comparer_reponses_proches(reponse, exemples, vecteur_reponse)
    resultats = comparer_aux_exemples(vecteur_reponse, exemples, reponse, identifiant_quiz)
    voisins = choisir_voisins(resultats)
    return voter_categorie(voisins)

def contient_un_mot_a_verifier(texte):
    """cherche les mots a verifier"""
    for mot in mots_a_verifier:
        if mot in texte.split():
            return True
    return False
