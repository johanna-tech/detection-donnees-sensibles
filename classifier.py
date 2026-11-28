"""Entraîne et évalue le classifieur de sensibilité.

1. Modèle NLP : les identifiants détectés sont d'abord remplacés par leur type
   (ex. « [NAS] »), puis le texte passe dans un TF-IDF (mots et paires de mots)
   et un SVM linéaire.
2. Approche hybride : le modèle propose un niveau, les règles de detecteurs.py
   imposent un niveau plancher (ex. une carte santé => au moins RPS).

Évaluation : les gabarits de test ne sont JAMAIS vus à l'entraînement (GroupKFold),
ce qui mesure la capacité à reconnaître de nouvelles formulations.
"""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import FunctionTransformer
from sklearn.svm import LinearSVC
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline

from detecteurs import caviarder, niveau_minimal
from generate_data import generate

NIVEAUX = ["Public", "Interne", "Confidentiel", "RPS"]
RANG = {n: i for i, n in enumerate(NIVEAUX)}


def construire_modele():
    masquage = FunctionTransformer(lambda textes: [caviarder(t) for t in textes])
    return make_pipeline(masquage,
                         TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
                         LinearSVC(C=0.5, class_weight="balanced"))


def hybride(textes, predictions):
    """Applique le niveau plancher des règles : on ne descend jamais sous ce qu'elles imposent."""
    sortie = []
    for texte, pred in zip(textes, predictions):
        plancher = niveau_minimal(texte)
        sortie.append(plancher if plancher and RANG[plancher] > RANG[pred] else pred)
    return np.array(sortie)


def evaluer():
    df = pd.DataFrame(generate())
    X, y, groupes = df["texte"].values, df["niveau"].values, df["gabarit"].values
    pred_ml = np.empty(len(df), dtype=object)
    for train, test in GroupKFold(n_splits=5).split(X, y, groupes):
        modele = construire_modele().fit(X[train], y[train])
        pred_ml[test] = modele.predict(X[test])
    pred_hyb = hybride(X, pred_ml)

    print(f"Documents : {len(df)} | gabarits : {df['gabarit'].nunique()} | validation : GroupKFold (5 plis)\n")
    print(f"F1 macro - modèle NLP seul : {f1_score(y, pred_ml, average='macro'):.3f}")
    print(f"F1 macro - hybride (NLP + règles) : {f1_score(y, pred_hyb, average='macro'):.3f}\n")
    print(classification_report(y, pred_hyb, labels=NIVEAUX, digits=3))
    print("Matrice de confusion - lignes : niveau réel, colonnes : niveau prédit")
    print(pd.DataFrame(confusion_matrix(y, pred_hyb, labels=NIVEAUX), index=NIVEAUX, columns=NIVEAUX))

    # Erreur la plus coûteuse : un document moins protégé qu'il ne devrait (risque de divulgation)
    sous = np.mean([RANG[p] < RANG[t] for p, t in zip(pred_hyb, y)])
    rps = np.mean([p != "RPS" for p, t in zip(pred_hyb, y) if t == "RPS"])
    print(f"\nDocuments sous-classés (tous niveaux) : {100 * sous:.1f} %")
    print(f"Documents RPS non reconnus comme RPS : {100 * rps:.1f} %")


if __name__ == "__main__":
    evaluer()
