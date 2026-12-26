"""Le masquage, sur des exemples inventés : aucun vrai texte d'usager ici."""
import pytest

from masquage import masquer


@pytest.mark.parametrize("texte, attendu", [
    ("Écrivez à jeanne.durand@exemple.fr svp", "Écrivez à [EMAIL] svp"),
    ("Tel 06 12 34 56 78 merci", "Tel [TELEPHONE] merci"),
    ("au 0612345678.", "au [TELEPHONE]."),
    ("au +33 6 12 34 56 78", "au [TELEPHONE]"),
    ("au 0 809 000 000", "au [TELEPHONE]"),
    ("mon numéro 1 85 05 78 006 084 36", "mon numéro [NUMERO]"),
    ("dossier 123456789 bloqué", "dossier [NUMERO] bloqué"),
    ("référence : AB-2024-55012", "référence : [NUMERO]"),
    ("ma voiture AB-123-CD", "ma voiture [PLAQUE]"),
    ("IBAN FR76 3000 6000 0112 3456 7890 189", "IBAN [IBAN]"),
    ("J'habite 12 rue des Lilas, merci", "J'habite [ADRESSE], merci"),
    ("né le 12/03/1980 à Lyon", "né le [DATE] à Lyon"),
    ("née le 3 mai 1980", "née le [DATE]"),
    ("Je m'appelle Jeanne Durand et je", "Je m'appelle [NOM] et je"),
    ("mon prénom véritable est Zorgluba et", "mon prénom véritable est [NOM] et"),
    ("Mme Durand m'a dit", "Mme [NOM] m'a dit"),
    ("Cordialement, Zorglub Durand", "Cordialement, [NOM]"),
    ("Cordialement\nJeanne", "Cordialement\n[NOM]"),
    ("Merci à Nicolas Durand pour", "Merci à [NOM] pour"),
    ("https://site.fr/reset?key=45244827076", "https://site.fr/reset"),
])
def test_masque(texte, attendu):
    assert masquer(texte) == attendu


@pytest.mark.parametrize("texte", [
    "Erreur Y010009 puis erreur 404",
    "le 12/03/2024 et le 01-01-2025",
    "année 2023-2024",
    "le formulaire 2042-C-PRO",
    "le cerfa 12345*06",
    "France Travail et France Titres à Paris",
    "la fiche F35113 sur https://www.service-public.fr/particuliers/vosdroits/R49258",
    "Bonjour Madame, Monsieur, Je vous écris",
    "la mairie de Saint-Denis",
    "Cordialement, L'Assurance Retraite",
    "le 3960 ne répond pas",
    "un code à 6 chiffres",
    "Veuillez agréer mes salutations distinguées.",
    "la gare de St Etienne",
    "le cerfa n°13437*03",
    "le décret n° 2002-1371",
    "du 01/04/2012 31/07/2025",
])
def test_garde_ce_qui_sert_a_l_enquete(texte):
    assert masquer(texte) == texte


def test_pseudonyme():
    assert masquer("signé nicolas", "Nicolas") == "signé [NOM]"
    assert masquer("la carte grise", "carte grise") == "la carte grise"
    assert masquer("Bonjour Zorglub, nous", "Zorglub") == "Bonjour [NOM], nous"


def test_vide():
    assert masquer(None) == "" and masquer("") == ""
