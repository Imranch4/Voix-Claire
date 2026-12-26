"""Masque les données personnelles restées dans un texte.

    masquer("Contactez-moi au 06 12 34 56 78")  ->  "Contactez-moi au [TELEPHONE]"

Le principe : en cas de doute sur une personne, on masque. Mais on garde ce qui sert à
l'enquête : codes d'erreur, dates, numéros de formulaire, adresses de sites.
"""
import html
import re
from pathlib import Path

PRENOMS = set(Path(__file__).with_name("prenoms_insee.txt").read_text(encoding="utf-8").split("\n")) - {""}

# Prénoms qui sont surtout des mots, des lieux ou des sigles dans ces textes.
# Ils sont quand même masqués après un indice (« Mme », « je m'appelle », signature…).
AMBIGUS = set("""france paris saint sainte iban janvier avril mai juin mars juste antony germain noël noel ariane
grâce grace marianne nancy blanche anonyme claire clair cerise milan aude can parfait ena mel fleur marin argentine
marine don constant constante aime aimé modeste vital vitale prudence victoire lorraine violette rose perle ambre
olive fidèle fidele franc franco prosper désiré cher chère sans mars sage royal idéal bienvenue personne merci soit
tous tout même meme les des une est pas par mes ses non oui car aux eux moi lui elle leur santé sante vie paix
bien bon bonne nature charge pole pôle nîmes tours laval valence florence iris eve ève céleste celeste jour
jan harmonie lourdes maurice ange capucine marguerite flore reine loire orne ain var lot india chine israël israel eden réunion""".split())

# Mots à ne pas prendre pour un nom de famille.
MOTS = set("""je j il elle on nous vous ils elles le la les un une des du de et ou mais donc or ni car ce cet cette ces
mon ma mes ton ta tes son sa ses notre nos votre vos leur leurs bonjour bonsoir merci cordialement madame monsieur
mme mr mlle messieurs mesdames si en au aux par pour dans sur avec sans depuis suite est a ai suis sont pas ne qui
que quoi quand comment pourquoi tout tous toute toutes même aucun aucune après avant pendant afin alors aussi
président présidente ministre préfet préfète maire directeur directrice responsable conseiller conseillère médiateur
nom prénom prenom bien équipe equipe service services courage salutations bonne bon caf cpam msa urssaf ants anef
distinguées distinguees respectueuses cordiales sincères meilleures carsat cnav inpi impôts impots ameli france travail franceconnect assurance retraite sip dgfip cnam anah date""".split())

MAJ = "A-ZÀ-ÖØ-Þ"
LETTRE = "A-Za-zÀ-ÖØ-öø-ÿ"
NOM_PROPRE = rf"[{MAJ}][{LETTRE}'’]*(?:-[{LETTRE}'’]+)*"
DATE = r"\d{1,2}\s?[./ -]\s?\d{1,2}\s?[./ -]\s?(?:19|20)?\d{2}"
VOIE = r"(?:rue|avenue|av\.|boulevard|bd|blvd|chemin|all[ée]e|impasse|place|route|quai|cours|square)"
INDICE = (r"(?:dossiers?|r[ée]f[ée]rences?|r[ée]f\.?|num[ée]ros?|n°|matricule|allocataire|usager|[ée]tranger|neph|agdref|"
          r"fiscal|siret|siren|commande|contrat|suivi|plainte|demande|t[ée]l[ée]d[ée]claration|identifiant)")

EMAIL = re.compile(r"[\w.+-]+\s?(?:@|\(at\)|\[at\]|\barobase\b)\s?[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}")
LIEN = re.compile(r"((?:https?://|www\.)[^\s?#)]+)[?#][^\s)]*")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,7}(?:\s?[A-Z0-9]{1,3})?\b")
SECU = re.compile(r"(?<!\d)[12]\s?\d{2}\s?(?:0[1-9]|1[0-2])\s?(?:\d{2}|2[AB])\s?\d{3}\s?\d{3}(?:\s?\d{2})?(?!\d)")
TEL = re.compile(r"(?<![\d/-])(?!\d{1,2}\s?[./-]\s?\d{1,2}\s?[./-]\s?(?:19|20)\d{2})(?:(?:\+|00)\s?33\s?(?:\(0\)\s?)?|0\s?)[1-9](?:[ .\-/]{0,2}\d){8}(?!\d)")
TEL_ETRANGER = re.compile(r"\+\s?\d(?:[ .\-]?\d){7,14}(?!\d)")
PLAQUE = re.compile(r"\b[A-Z]{2}[- ]\d{3}[- ][A-Z]{2}\b")
NAISSANCE = re.compile(rf"(?i)(\bn[ée]+e?s?\s+le\s+|date de naissance\s*:?\s*)(?:{DATE}|\d{{1,2}}(?:er)?\s+[a-zûé]+\s+\d{{2,4}})")
CHIFFRES = re.compile(r"(?<![\w.,/-])\d(?:[ .\-]?\d){6,}(?!\w)")
NUM_INDICE = re.compile(rf"(?i)(\b{INDICE}\b[^\w\n]{{0,4}}(?:(?:est|le|la|suivant|numéro|n°|de|dossier)[^\w\n]{{1,3}}){{0,3}})"
                        r"((?=[A-Z0-9/_-]*\d{4})[A-Z0-9][A-Z0-9/_-]{4,})(?!\*\d)")
CODE_LONG = re.compile(r"(?<![\w/.-])(?=[A-Z0-9-]*[A-Z])(?=(?:[A-Z-]*\d){5})[A-Z0-9][A-Z0-9-]{8,}\b")
ADRESSE = re.compile(rf"(?i)\b\d{{1,4}}\s?(?:bis|ter|b)?\s?,?\s+{VOIE}\s+[^\n,.;:()\d]{{2,40}}?"
                     r"(?=\s*(?:[,.;:()\n]|$|\d{5}|\s(?:à|a|et|je|le|sur|est|qui|avait|pour)\s))(?:[\s,]*\d{5}\s+[A-ZÉ][\w-]+)?")

CIVILITE = re.compile(rf"\b(M\.|Mr\.?|Mme\.?|MME|MR|Mlle|Monsieur|Madame|MONSIEUR|MADAME|Maître|Docteur|Dr\.?)[ ]({NOM_PROPRE}(?:[ ]{NOM_PROPRE}){{0,2}})")
APPELLE = re.compile(rf"((?i:je m['’ ]appelle|je me nomme|je soussign[ée]+e?,?|je me pr[ée]sente,?|m['’]appelant|pr[ée]nomm[ée]+e?|nomm[ée]+e?)\s+)"
                     rf"((?:(?:M\.|Mme|Monsieur|Madame)\s)?{NOM_PROPRE}(?:[ ]{NOM_PROPRE}){{0,3}})")
NOM_EST = re.compile(rf"((?i:\b(?:pr[ée]noms?|nom de famille|nom de jeune fille|mon nom)\b(?:\s+[a-zà-ÿ]+){{0,3}}?\s*(?:est|:|=)\s*)[«\"“ ]*)({NOM_PROPRE}(?:[ ]{NOM_PROPRE}){{0,3}})")
PROCHE = re.compile(rf"((?i:fils|fille|mari|époux|épouse|femme|père|mère|frère|sœur|soeur|enfant|bébé|conjointe?|compagne|compagnon)[ ,:]{{1,2}})({NOM_PROPRE})")
SIGNATURE = re.compile(rf"((?i:cordialement|salutations|sincèrement|respectueusement|d['’]avance|remerciements)[\s,.!;:-]+)"
                       rf"([{LETTRE}][{LETTRE}'’.-]*(?:[ ][{LETTRE}][{LETTRE}'’.-]*){{0,2}})(?=\s*[.,!]?\s*(?:$|\n|\[|\d))")
MOT = re.compile(rf"(?<![\w@./-]){NOM_PROPRE}(?:[ ]{NOM_PROPRE}){{0,3}}")
LIEU_AVANT = re.compile(rf"(?i)(?:{VOIE}|lyc[ée]e|universit[ée]|h[ôo]pital|coll[èe]ge|[ée]cole|saint|sainte|st|ste|institut|centre)[ -](?:[^\W\d]+[ -]){{0,2}}$")


def _nu(mot: str) -> str:
    return mot.lower().strip(".'’-")


def _garder_mots(m: re.Match) -> str:
    """Après un indice : masque le nom, sauf si c'est un mot courant (« Madame Bonjour »)."""
    mots = m.group(2).split(" ")
    fin = 0
    while fin < len(mots) and _nu(mots[fin]) not in MOTS and _nu(mots[fin]).split("'")[0].split("’")[0] not in ("l", "d", "j", "c", "s", "n", "qu"):
        fin += 1
    if fin == 0:
        return m.group(0)
    return m.group(1) + (" " if m.re is CIVILITE else "") + " ".join(["[NOM]"] + mots[fin:])


def _prenoms(m: re.Match) -> str:
    """Prénom connu, avec les noms à majuscule qui le suivent (« Jeanne Durand »)."""
    mots, sortie, i = m.group(0).split(" "), [], 0
    if not any(_nu(x) in PRENOMS or "-" in x for x in mots):
        return m.group(0)
    if LIEU_AVANT.search(m.string[max(0, m.start() - 40):m.start()]):
        return m.group(0)
    while i < len(mots):
        nu = _nu(mots[i])
        connu = nu in PRENOMS or nu.split("-")[0] in PRENOMS - AMBIGUS and "-" in nu
        lieu = i > 0 and _nu(mots[i - 1]) in ("saint", "sainte", "st", "ste")
        if connu and not lieu and nu not in AMBIGUS and nu not in MOTS and nu.split("-")[0] != "saint":
            i += 1
            while i < len(mots) and _nu(mots[i]) not in MOTS and not re.match(r"[LDJCSNldjcsn]['’]", mots[i]):
                i += 1
            sortie.append("[NOM]")
        else:
            sortie.append(mots[i])
            i += 1
    return " ".join(sortie)


def _chiffres(m: re.Match) -> str:
    """Garde les dates, les périodes et les décrets (« 2002-1371 »), masque les autres longues suites."""
    if re.fullmatch(rf"{DATE}|(?:19|20)\d{{2}}(?:[ .-](?:19|20)\d{{2}})+|(?:19|20)\d{{2}}-\d{{3,4}}|(?:19|20)\d{{2}}[.-]\d{{1,2}}[.-]\d{{1,2}}", m.group(0)):
        return m.group(0)
    return "[NUMERO]"


def _num_indice(m: re.Match) -> str:
    if re.match(rf"(?:{DATE}|(?:19|20)\d{{2}}(?:[-/]\d{{1,4}})?|\d{{1,4}}/(?:19|20)\d{{2}}|\d{{4}}(?:-[A-Z]{{1,3}}){{1,3}})$", m.group(2), re.I):
        return m.group(0)
    return m.group(1) + "[NUMERO]"


def nettoyer(texte: str) -> str:
    """Enlève les restes de HTML et les espaces en trop."""
    texte = re.sub(r"<br\s*/?>|</p>", "\n", html.unescape(texte), flags=re.I)
    texte = re.sub(r"<[a-zA-Z/][^>]{0,300}>", " ", texte).replace("\u00a0", " ").replace("\u202f", " ")
    texte = re.sub(r"[ \t\r]+", " ", texte)
    return re.sub(r" ?\n\s*", "\n", texte).strip()


def masquer(texte: str | None, pseudonyme: str | None = None) -> str:
    if not texte:
        return ""
    t = nettoyer(texte)
    if "@" in t or "(at)" in t or "[at]" in t or "arobase" in t:
        t = EMAIL.sub("[EMAIL]", t)
    t = LIEN.sub(r"\1", t)
    t = IBAN.sub(lambda m: "[IBAN]" if sum(c.isdigit() for c in m.group(0)) >= 10 else m.group(0), t)
    t = SECU.sub("[NUMERO]", t)
    t = NAISSANCE.sub(r"\1[DATE]", t)
    t = TEL.sub("[TELEPHONE]", t)
    t = TEL_ETRANGER.sub("[TELEPHONE]", t)
    t = PLAQUE.sub("[PLAQUE]", t)
    t = ADRESSE.sub("[ADRESSE]", t)
    t = CHIFFRES.sub(_chiffres, t)
    t = NUM_INDICE.sub(_num_indice, t)
    t = CODE_LONG.sub("[NUMERO]", t)
    t = APPELLE.sub(_garder_mots, t)
    t = NOM_EST.sub(_garder_mots, t)
    t = CIVILITE.sub(_garder_mots, t)
    t = PROCHE.sub(lambda m: m.group(1) + "[NOM]" if _nu(m.group(2)) in PRENOMS - MOTS else m.group(0), t)
    t = SIGNATURE.sub(_garder_mots, t)
    t = MOT.sub(_prenoms, t)
    # Le pseudonyme recopié dans le texte, s'il ressemble à un nom de personne.
    if pseudonyme and len(pseudonyme.strip()) > 2 and pseudonyme.strip().lower() in t.lower():
        p = pseudonyme.strip()
        if any(_nu(x) in PRENOMS - AMBIGUS for x in re.split(r"[ .\-_]", p)):
            t = re.sub(rf"(?i)(?<![\w\[]){re.escape(p)}(?!\w)", "[NOM]", t)
        # Les services répondent souvent « Bonjour pseudonyme, ».
        t = re.sub(rf"(?i)(\bbonjour,? ){re.escape(p)}(?![^\W\d_])", r"\1[NOM]", t)
    return re.sub(r"\[NOM\](?: \[NOM\])+", "[NOM]", t)
