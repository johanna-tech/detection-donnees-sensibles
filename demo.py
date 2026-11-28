"""Démonstration : classe quelques documents fictifs et caviarde les identifiants détectés."""
from classifier import construire_modele, hybride
from detecteurs import caviarder, detecter
from generate_data import generate

EXEMPLES = [
    "Bienvenue à la journée portes ouvertes de l'hôpital : visites guidées et kiosques d'information.",
    "Rappel aux équipes : la nouvelle procédure d'archivage des dossiers papier entre en vigueur lundi.",
    "Évaluation de rendement de Karim Diallo, NAS 046 454 286, recommandation de non-renouvellement.",
    "Patiente Julie Roy, carte santé 1234-567-890-AB, suivie pour une insuffisance rénale chronique.",
]

if __name__ == "__main__":
    lignes = generate()
    modele = construire_modele().fit([l["texte"] for l in lignes], [l["niveau"] for l in lignes])
    niveaux = hybride(EXEMPLES, modele.predict(EXEMPLES))
    for texte, niveau in zip(EXEMPLES, niveaux):
        print(f"[{niveau}] {caviarder(texte)}")
        if detecter(texte):
            print("    identifiants :", ", ".join(t for t, _ in detecter(texte)))
