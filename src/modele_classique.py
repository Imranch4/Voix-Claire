"""Méthode 2 : un modèle classique (scikit-learn), rapide, qui peut classer tous les commentaires.

Il apprend sur les commentaires classés par l'IA générative (jeu « entrainement »), jamais
sur les 200 du test. Il regarde les mots du texte (TF-IDF) et, s'ils sont calculés, les
vecteurs de sens.
"""
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from mots_cles import simplifier

GRAINE = 42


class ModeleClassique:
    def __init__(self, avec_sens: bool = False, c: float = 1.0, avec_lettres: bool = True, poids_sens: float = 3.0):
        self.avec_sens, self.avec_lettres, self.poids_sens = avec_sens, avec_lettres, poids_sens
        self.mots = TfidfVectorizer(preprocessor=simplifier, ngram_range=(1, 2), min_df=2, sublinear_tf=True)
        self.lettres = TfidfVectorizer(preprocessor=simplifier, analyzer="char_wb", ngram_range=(3, 5), min_df=3,
                                       sublinear_tf=True, max_features=40_000)   # tolère les fautes de frappe
        self.regression = LogisticRegression(alpha=1 / c, max_iter=2000, class_weight="balanced", random_state=GRAINE)

    def _colonnes(self, textes, sens, methode: str):
        """Une ligne par texte, une colonne par mot (et, en option, par groupe de lettres et par vecteur)."""
        blocs = [getattr(self.mots, methode)(textes)]
        if self.avec_lettres:
            blocs.append(getattr(self.lettres, methode)(textes))
        if self.avec_sens:
            blocs.append(csr_matrix(np.asarray(sens, dtype=np.float32) * self.poids_sens))
        return hstack(blocs).tocsr()

    def apprendre(self, textes: list[str], y: list[str], sens=None) -> "ModeleClassique":
        self.regression.fit(self._colonnes(textes, sens, "fit_transform"), y)
        return self

    def probabilites(self, textes: list[str], sens=None) -> np.ndarray:
        return self.regression.predict_proba(self._colonnes(textes, sens, "transform"))

    def predire(self, textes: list[str], sens=None) -> list[str]:
        return list(self.regression.classes_[self.probabilites(textes, sens).argmax(axis=1)])
