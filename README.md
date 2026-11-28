# 🔒 Détection et classification de documents sensibles (NLP + règles)

> Prototype qui attribue automatiquement un **niveau de sensibilité** à un document (Public, Interne, Confidentiel, RPS) et **caviarde les identifiants** qu'il contient (NAS, carte santé, n° de dossier médical…), sur le modèle des étiquettes de sensibilité de Microsoft Purview.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-NLP-F7931E?logo=scikitlearn&logoColor=white)
![Protection des données](https://img.shields.io/badge/Domaine-Protection%20des%20données-red)

---

## 📌 Contexte

Lors de mon stage en cybersécurité et protection des données à l'Hôpital Montfort, j'ai configuré et testé des **étiquettes de sensibilité** dans Microsoft Purview (Public, Interne, Confidentiel, RPS et Restreint) pour protéger les informations sensibles.

Ce projet personnel explore l'autre côté du problème : **comment un modèle d'apprentissage automatique peut-il reconnaître seul le niveau de sensibilité d'un document ?** C'est le principe des classifieurs entraînables et des types d'informations sensibles des outils de prévention des pertes de données (DLP).

> ⚠️ **Toutes les données sont synthétiques.** Les documents, noms et numéros sont générés aléatoirement par `generate_data.py`. Aucune information de l'Hôpital Montfort ni d'aucun patient n'est utilisée.

## 🛠️ Approche

Le système combine deux mécanismes, comme les solutions DLP professionnelles :

1. **Détecteurs à règles** (`detecteurs.py`) : expressions régulières pour 6 types d'identifiants, avec validation par **somme de contrôle de Luhn** pour le NAS afin d'éviter les faux positifs.

   | Type | Exemple fictif |
   |---|---|
   | Numéro d'assurance sociale (NAS) | `046 454 286` |
   | Carte santé de l'Ontario | `1234-567-890-AB` |
   | Numéro de dossier médical | `MRN-482913` |
   | Date de naissance | `né(e) le 14/03/1987` |
   | Courriel, téléphone | `prenom.nom@exemple-hopital.ca`, `613-555-0199` |

2. **Classifieur NLP** (`classifier.py`) : les identifiants détectés sont d'abord remplacés par leur type (ex. `[NAS]`), puis le texte est vectorisé (TF-IDF, mots et paires de mots) et classé par un SVM linéaire.

3. **Politique hybride** : les règles imposent un **niveau plancher**. Un document contenant une carte santé, un n° de dossier ou une date de naissance est au minimum RPS, même si le modèle hésite. Un NAS impose au minimum Confidentiel.

## 📊 Données et évaluation

- **3 360 documents synthétiques** en français : notes de service, communiqués, dossiers d'employés, contrats, notes cliniques, ordonnances…
- **56 familles de formulations** (14 par niveau), avec du bruit commun à toutes les classes.
- **Évaluation exigeante** : validation croisée *GroupKFold* à 5 plis. Les formulations du test ne sont **jamais vues à l'entraînement**, ce qui mesure la capacité à reconnaître une nouvelle manière d'écrire un document, pas à mémoriser des modèles de phrases.

## 📈 Résultats

| Niveau | Précision | Rappel | F1 |
|---|---|---|---|
| Public | 0,641 | 0,758 | 0,695 |
| Interne | 0,702 | 0,695 | 0,699 |
| Confidentiel | 0,860 | 0,438 | 0,580 |
| **RPS** | 0,759 | **1,000** | **0,863** |
| **Moyenne (macro)** | 0,741 | 0,723 | **0,709** |

- ✅ **100 % des documents de santé (RPS) sont reconnus comme RPS** : aucune note clinique n'est moins protégée qu'elle ne devrait l'être.
- ➕ Masquer les identifiants avant le modèle améliore le F1 macro de **0,676 à 0,709** : le modèle apprend « ce document contient une carte santé » plutôt que des numéros précis.
- ⚠️ Le point faible est **Confidentiel sans identifiant** (budget, avis juridique, schéma réseau) : seulement 44 % de rappel. Au total, 17,5 % des documents sont classés moins sensibles qu'ils ne le sont. C'est la limite d'un modèle lexical entraîné sur peu de formulations, et la raison pour laquelle ces outils gardent un humain dans la boucle.

## 🚀 Utilisation

```bash
git clone https://github.com/johanna-tech/detection-donnees-sensibles.git
cd detection-donnees-sensibles
pip install -r requirements.txt
python classifier.py   # génère les données, entraîne et évalue
python demo.py         # classe et caviarde quelques exemples
```

Exemple de sortie de `demo.py` :

```
[Public] Bienvenue à la journée portes ouvertes de l'hôpital : visites guidées et kiosques d'information.
[Interne] Rappel aux équipes : la nouvelle procédure d'archivage des dossiers papier entre en vigueur lundi.
[Confidentiel] Évaluation de rendement de Karim Diallo, NAS [NAS], recommandation de non-renouvellement.
    identifiants : NAS
[RPS] Patiente Julie Roy, carte santé [CARTE_SANTE_ON], suivie pour une insuffisance rénale chronique.
    identifiants : CARTE_SANTE_ON
```

## 📁 Structure

```
├── generate_data.py   # Corpus synthétique de documents hospitaliers fictifs
├── detecteurs.py      # Détection d'identifiants (regex + Luhn) et caviardage
├── classifier.py      # Modèle NLP, politique hybride et évaluation
├── demo.py            # Démonstration sur quelques exemples
└── requirements.txt
```

## 🔭 Pistes d'amélioration

- Détecter aussi les **noms de personnes** (reconnaissance d'entités nommées avec spaCy)
- Utiliser un modèle de langue (CamemBERT) pour mieux comprendre les documents confidentiels sans identifiant
- Ajouter des documents en **anglais**, pour un contexte bilingue comme celui d'Ottawa
- Ajouter le niveau **Restreint** et exporter les règles vers des types d'informations sensibles personnalisés de Purview

## 👩‍💻 Auteure

**Johanna** – [GitHub](https://github.com/johanna-tech)
