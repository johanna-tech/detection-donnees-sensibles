"""Détection d'identifiants sensibles par expressions régulières et caviardage.

Inspiré des « types d'informations sensibles » de Microsoft Purview : chaque détecteur
combine un motif et, quand c'est possible, une validation (somme de contrôle de Luhn pour le NAS).
"""
import re

PATTERNS = {
    "NAS": re.compile(r"\b(\d{3})[ -]?(\d{3})[ -]?(\d{3})\b"),
    "CARTE_SANTE_ON": re.compile(r"\b\d{4}-?\d{3}-?\d{3}-?[A-Z]{2}\b"),
    "DOSSIER_MEDICAL": re.compile(r"\bMRN-\d{6}\b"),
    "DATE_NAISSANCE": re.compile(r"(?:né\(e\) le|née? le|DDN)\s*\d{2}/\d{2}/\d{4}", re.IGNORECASE),
    "COURRIEL": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"),
    "TELEPHONE": re.compile(r"\b\d{3}-\d{3}-\d{4}\b"),
}

# Identifiants qui rattachent un document à une personne précise (patient ou employé)
IDENTIFIANTS_SANTE = {"CARTE_SANTE_ON", "DOSSIER_MEDICAL", "DATE_NAISSANCE"}


def luhn_valide(chiffres: str) -> bool:
    total = 0
    for i, c in enumerate(chiffres):
        x = int(c) * 2 if i % 2 else int(c)
        total += x - 9 if x > 9 else x
    return total % 10 == 0


def detecter(texte: str) -> list[tuple[str, str]]:
    """Retourne la liste des (type, valeur) trouvés dans le texte."""
    trouves = []
    for nom, motif in PATTERNS.items():
        for m in motif.finditer(texte):
            valeur = m.group(0)
            if nom == "NAS":
                chiffres = re.sub(r"\D", "", valeur)
                # un NAS valide passe Luhn et ne fait pas partie d'une carte santé
                if not luhn_valide(chiffres) or PATTERNS["CARTE_SANTE_ON"].search(texte[max(0, m.start() - 5):m.end() + 6]):
                    continue
            trouves.append((nom, valeur))
    return trouves


def caviarder(texte: str) -> str:
    """Remplace chaque identifiant détecté par son type, ex. [NAS]."""
    for nom, valeur in sorted(detecter(texte), key=lambda x: -len(x[1])):
        texte = texte.replace(valeur, f"[{nom}]")
    return texte


def niveau_minimal(texte: str) -> str | None:
    """Niveau plancher imposé par les règles, quel que soit l'avis du modèle."""
    types = {t for t, _ in detecter(texte)}
    if types & IDENTIFIANTS_SANTE:
        return "RPS"
    if "NAS" in types:
        return "Confidentiel"
    return None
