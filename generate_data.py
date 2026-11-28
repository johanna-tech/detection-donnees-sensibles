"""Génère un corpus SYNTHÉTIQUE de documents hospitaliers fictifs, étiquetés selon
quatre niveaux de sensibilité inspirés d'une politique de classification :
Public, Interne, Confidentiel, RPS (renseignements personnels sur la santé).

Aucune donnée réelle n'est utilisée : noms, numéros et situations sont inventés.
Chaque document provient d'un « gabarit » ; l'évaluation se fait sur des gabarits
jamais vus à l'entraînement, pour mesurer la généralisation à de nouvelles formulations.
"""
import csv
import random

R = random.Random(42)

PRENOMS = ["Marie", "Jean", "Fatou", "Luc", "Amina", "Olivier", "Sophie", "Karim", "Nadia", "Paul",
           "Chloé", "Mamadou", "Isabelle", "Hugo", "Léa", "Samuel", "Aïcha", "Thomas", "Julie", "Yves"]
NOMS = ["Tremblay", "Gagnon", "Diallo", "Roy", "Côté", "Bouchard", "Traoré", "Lavoie", "Fortin", "Ndiaye",
        "Gauthier", "Morin", "Kouassi", "Pelletier", "Bélanger", "Mensah", "Lévesque", "Girard", "Ouellet", "Simard"]
SERVICES = ["l'urgence", "la cardiologie", "l'oncologie", "la pédiatrie", "la santé mentale", "la radiologie",
            "la chirurgie", "la maternité", "les soins intensifs", "la gériatrie"]
DIAGNOSTICS = ["un diabète de type 2", "une insuffisance cardiaque", "une pneumonie", "un trouble anxieux",
               "un cancer du sein", "une fracture du fémur", "une hypertension", "une dépression majeure",
               "une infection urinaire", "un AVC ischémique"]
MEDICAMENTS = ["metformine", "ramipril", "sertraline", "amoxicilline", "furosémide", "apixaban", "insuline glargine"]
SUJETS_PUBLICS = ["la vaccination contre la grippe", "le lavage des mains", "la prévention des chutes",
                  "les heures de visite", "le stationnement", "la campagne de don de sang", "la saine alimentation"]
PROJETS = ["la migration vers SharePoint Online", "le renouvellement des postes de travail", "le nouveau logiciel de paie",
           "la refonte de l'intranet", "le déploiement de Microsoft Teams", "la mise à jour du pare-feu"]
FILLER = ["Merci de votre collaboration.", "Pour toute question, communiquez avec le bureau concerné.",
          "Ce document a été révisé récemment.", "Veuillez conserver ce document pour référence.",
          "La version précédente est remplacée.", "Bonne journée à toutes et à tous."]


def sans_article(service):
    """« la cardiologie » -> « cardiologie », « l'urgence » -> « urgence »."""
    return service.replace("l'", "").split(" ", 1)[-1] if service.startswith(("la ", "les ")) else service.replace("l'", "")


def nom():
    return f"{R.choice(PRENOMS)} {R.choice(NOMS)}"


def nas():
    """Numéro d'assurance sociale fictif mais valide selon l'algorithme de Luhn."""
    while True:
        d = [R.randint(1, 9)] + [R.randint(0, 9) for _ in range(8)]
        total = 0
        for i, x in enumerate(d):
            x = x * 2 if i % 2 else x
            total += x - 9 if x > 9 else x
        if total % 10 == 0:
            s = "".join(map(str, d))
            return f"{s[:3]} {s[3:6]} {s[6:]}"


def carte_sante():
    s = "".join(str(R.randint(0, 9)) for _ in range(10))
    return f"{s[:4]}-{s[4:7]}-{s[7:]}-{R.choice('ABCDEFGHJK')}{R.choice('ABCDEFGHJK')}"


def date_naissance():
    return f"{R.randint(1, 28):02d}/{R.randint(1, 12):02d}/{R.randint(1935, 2015)}"


def dossier():
    return f"MRN-{R.randint(100000, 999999)}"


def courriel(n):
    p, f = n.lower().split()
    return f"{p}.{f}@exemple-hopital.ca".replace("ï", "i").replace("é", "e").replace("ô", "o").replace("è", "e")


def tel():
    return f"613-{R.randint(200, 999)}-{R.randint(1000, 9999)}"


# --- Gabarits par niveau de sensibilité (chaque fonction = une famille de formulations) ---
PUBLIC = [
    lambda: f"Avis à la population : l'hôpital rappelle l'importance de {R.choice(SUJETS_PUBLICS)}. Des dépliants sont offerts à l'accueil.",
    lambda: f"Communiqué de presse. Le service de {sans_article(R.choice(SERVICES))} inaugure de nouveaux locaux ouverts au public dès lundi.",
    lambda: f"Les heures de visite sont de 9 h à 20 h. Le stationnement est gratuit pour les visiteurs le dimanche.",
    lambda: f"Conseils santé : pour réduire les risques liés à {R.choice(DIAGNOSTICS)}, adoptez une alimentation équilibrée et faites de l'activité physique.",
    lambda: f"Offre d'emploi : nous recrutons des infirmières et infirmiers pour {R.choice(SERVICES)}. Postulez sur notre site Web.",
    lambda: f"La fondation de l'hôpital remercie les donateurs pour la campagne sur {R.choice(SUJETS_PUBLICS)}.",
    lambda: f"Foire aux questions : comment prendre rendez-vous ? Appelez la centrale ou utilisez le portail en ligne.",
    lambda: f"Bulletin communautaire : une séance d'information gratuite sur {R.choice(SUJETS_PUBLICS)} aura lieu à la bibliothèque municipale.",
    lambda: f"Horaire des fêtes : la cafétéria sera ouverte de 7 h à 15 h. Les cliniques externes seront fermées le 25 décembre.",
    lambda: f"Rapport annuel destiné au public : l'hôpital a accueilli plus de {R.randint(50, 90)} 000 visites à l'urgence cette année.",
    lambda: f"Événement ouvert à tous : marche-bénéfice pour {R.choice(SERVICES)} le samedi matin, inscription gratuite.",
    lambda: f"Article du site Web : cinq conseils pour mieux dormir et prévenir le stress au quotidien.",
    lambda: f"Plan d'accès : l'entrée principale se trouve sur le boulevard ; un service de navette relie le stationnement aux cliniques.",
    lambda: f"Programme de bénévolat : rejoignez notre équipe pour accompagner les visiteurs et animer des activités.",
]
INTERNE = [
    lambda: f"Note de service aux employés : {R.choice(PROJETS)} débutera le mois prochain. Une formation sera offerte à chaque unité.",
    lambda: f"Compte rendu de la réunion d'équipe de {R.choice(SERVICES)} : révision des horaires de garde et rappel de la procédure d'accueil.",
    lambda: f"Procédure interne : avant d'imprimer un document, vérifiez son étiquette de sensibilité dans Microsoft 365.",
    lambda: f"Rappel au personnel : la formation obligatoire de sensibilisation à l'hameçonnage doit être terminée avant le 30 du mois.",
    lambda: f"Statistiques d'achalandage de {R.choice(SERVICES)} pour le trimestre : hausse de {R.randint(3, 25)} % des consultations, sans donnée nominative.",
    lambda: f"Plan de projet : {R.choice(PROJETS)}. Responsable : équipe des technologies de l'information. Échéance prévue au printemps.",
    lambda: f"Message de la direction aux gestionnaires : la politique de télétravail est mise à jour, consultez l'intranet.",
    lambda: f"Guide de l'utilisateur interne pour réserver une salle de réunion et accéder au portail SharePoint de l'unité.",
    lambda: f"Ordre du jour du comité qualité : suivi des indicateurs, retour sur la visite d'agrément et questions diverses.",
    lambda: f"Bulletin interne de l'équipe TI : maintenance planifiée du serveur de fichiers samedi soir, interruption de deux heures.",
    lambda: f"Organigramme mis à jour de la direction des soins infirmiers, à l'usage exclusif du personnel.",
    lambda: f"Gabarit de présentation à utiliser pour les réunions internes de {R.choice(SERVICES)}.",
    lambda: f"Liste de vérification pour l'accueil des nouveaux employés : badge, compte réseau, formation sur la confidentialité.",
    lambda: f"Calendrier des formations du personnel pour le prochain trimestre, incluant {R.choice(PROJETS)}.",
]
CONFIDENTIEL = [
    lambda: f"Dossier d'employé : {nom()}, NAS {nas()}, salaire annuel de {R.randint(48, 120)} 000 $. Évaluation de rendement jointe.",
    lambda: f"Contrat fournisseur confidentiel pour {R.choice(PROJETS)} : montant négocié de {R.randint(80, 900)} 000 $, clauses de pénalité en annexe.",
    lambda: f"Rapport d'incident de sécurité : compromission présumée du compte {courriel(nom())}. Accès révoqué, enquête en cours.",
    lambda: f"Procès-verbal du comité de direction (huis clos) : restructuration prévue de {R.choice(SERVICES)} et abolition de {R.randint(2, 15)} postes.",
    lambda: f"Coordonnées bancaires pour le dépôt de la paie de {nom()} : transit {R.randint(10000, 99999)}, compte {R.randint(1000000, 9999999)}.",
    lambda: f"Plainte en matière de harcèlement déposée par {nom()} contre un gestionnaire. Joindre au {tel()} uniquement.",
    lambda: f"Résultats de l'audit de sécurité : {R.randint(3, 20)} vulnérabilités critiques non corrigées sur les serveurs de {R.choice(SERVICES)}.",
    lambda: f"Mot de passe temporaire du compte administrateur du pare-feu transmis à l'équipe réseau. Ne pas diffuser.",
    lambda: f"Budget préliminaire non approuvé : réduction de {R.randint(2, 9)} % des dépenses de {R.choice(SERVICES)} l'an prochain.",
    lambda: f"Enquête administrative visant {nom()} pour accès non autorisé à des systèmes. Ne pas transmettre.",
    lambda: f"Négociation collective : position patronale sur les augmentations salariales, document réservé au comité.",
    lambda: f"Avis juridique au sujet d'une poursuite intentée contre l'établissement. Protégé par le secret professionnel.",
    lambda: f"Fiche d'embauche de {nom()} : NAS {nas()}, adresse personnelle et contact d'urgence au {tel()}.",
    lambda: f"Schéma de l'architecture réseau et adresses IP des serveurs critiques de l'hôpital.",
]
RPS = [
    lambda: f"Note d'évolution : {nom()}, né(e) le {date_naissance()}, dossier {dossier()}, présente {R.choice(DIAGNOSTICS)}. Poursuivre {R.choice(MEDICAMENTS)}.",
    lambda: f"Résumé de congé : patient(e) {nom()}, carte santé {carte_sante()}, hospitalisé(e) en {sans_article(R.choice(SERVICES))} pour {R.choice(DIAGNOSTICS)}.",
    lambda: f"Ordonnance pour {nom()} ({dossier()}) : {R.choice(MEDICAMENTS)} 10 mg une fois par jour. Allergie connue à la pénicilline.",
    lambda: f"Résultat de laboratoire de {nom()}, DDN {date_naissance()} : glycémie élevée, compatible avec {R.choice(DIAGNOSTICS)}.",
    lambda: f"Demande de consultation en {sans_article(R.choice(SERVICES))} pour {nom()}, carte santé {carte_sante()}, antécédents de {R.choice(DIAGNOSTICS)}.",
    lambda: f"Rapport de radiologie, dossier {dossier()} : la patiente {nom()} présente des signes évocateurs d'{R.choice(['une pneumonie', 'une fracture', 'une masse suspecte'])}.",
    lambda: f"Formulaire d'admission : {nom()}, {tel()}, né(e) le {date_naissance()}, motif : {R.choice(DIAGNOSTICS)}.",
    lambda: f"Plan de soins infirmiers pour {nom()} ({dossier()}) : surveillance des signes vitaux et ajustement de la dose de {R.choice(MEDICAMENTS)}.",
    lambda: f"Consentement éclairé signé par {nom()} pour une chirurgie prévue le {date_naissance()[:6]}2026, dossier {dossier()}.",
    lambda: f"Note de triage à l'urgence : {nom()}, {R.randint(18, 95)} ans, douleur thoracique, antécédents de {R.choice(DIAGNOSTICS)}.",
    lambda: f"Lettre de référence du médecin de famille concernant {nom()} (carte santé {carte_sante()}) pour évaluation en {R.choice(['cardiologie', 'oncologie', 'neurologie'])}.",
    lambda: f"Liste des patients hospitalisés à l'étage avec leur diagnostic : {nom()} ({R.choice(DIAGNOSTICS)}), {nom()} ({R.choice(DIAGNOSTICS)}).",
    lambda: f"Résultats d'imagerie transmis à {nom()} : aucune anomalie, suivi recommandé dans six mois. Dossier {dossier()}.",
    lambda: f"Note de séance en santé mentale : {nom()} rapporte des idées noires et des troubles du sommeil. Prochain rendez-vous fixé.",
]

CLASSES = {"Public": PUBLIC, "Interne": INTERNE, "Confidentiel": CONFIDENTIEL, "RPS": RPS}


def generate(n_per_template=60, path="donnees_synthetiques.csv"):
    rows = []
    for label, templates in CLASSES.items():
        for t_id, template in enumerate(templates):
            for _ in range(n_per_template):
                text = template()
                if R.random() < 0.5:  # bruit : phrase neutre commune à toutes les classes
                    text = f"{text} {R.choice(FILLER)}"
                rows.append({"texte": text, "niveau": label, "gabarit": f"{label}_{t_id}"})
    R.shuffle(rows)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["texte", "niveau", "gabarit"])
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    rows = generate()
    print(f"{len(rows)} documents synthétiques générés dans donnees_synthetiques.csv")
