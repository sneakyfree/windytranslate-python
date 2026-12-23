"""Local translation with transformers (pip install "windytranslate[local]")."""
from __future__ import annotations

import re
import warnings
from typing import Optional

from .catalogue import find


# A full stop that ends no sentence: a title or short form, an initial ("J. Smith"), a list number, a German date ("3. Oktober").
SHORT = re.compile(r"(?:^|[\s(\"'«„“¿¡])(?:[Mm]rs?|[Mm]s|[Dd]ra?|[Pp]rof|[Ss]ra?|[Ss]rta|[Ss]t|[Mm]me|[Mm]lle|vs|bzw|ca|[Nn]r|approx|[Ff]ig|[^\W\d_a-zà-ÿ]|(?:[^\W\d_]\.)+[^\W\d_])\.$|^\d{1,3}\.$")
DAY = re.compile(r"(?:^|\s)\d{1,2}\.$")
MONTH = re.compile(r"(?:Januar|Jänner|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\b")
# "ab der 4. Stunde", "im 2. Stock": a number after one of these words and before a noun is German for "fourth", not the end of a sentence.
ORDINAL = re.compile(r"(?:^|\s)(?:de[rmns]|die|das|am|im|ins|zum|zur|ab|vom|beim|bis|jede[mnrs]?|(?:ihr|sein|mein|unser|ein)(?:e[mnrs]?)?)\s\d{1,2}\.$", re.I)
NOUN = re.compile(r"(?!(?:Kannst|Können|Könnt|Kann|Kommst|Kommt|Kommen|Wo|Wann|Was|Wer|Wie|Warum|Viele|Vielen|Mit|Hast|Habt|Haben|Hat|Bist|Seid|Sind|Ist|Wird|Werden|Muss|Müssen|Soll|Sollen|Darf|Geht|Gibt|Bis|Bei|Im|Am|In|An|Auf|Von|Zu|Für|Nach|Vor|Wenn|Falls|Also|Leider|Ja|Nein|Okay|Hallo|Liebe|Viel|Alles|Heute|Morgen|Gestern|Jetzt|Hier|Dort|Da|Ihre|Mein|Meine|Unser|Unsere|Ein|Eine|Er|Sie|Es|Wir|Ich|Ihr|Das|Der|Die|Dann|Danach|Und|Aber|Danke|Bitte|He|She|It|We|You|They|Then|The|This|That|My|And|But|Ela|Ele|Eles|Eu|Nós|Os|As|Depois|Mas|Il|Elle|Ils|Nous|Vous|Je|Le|La|Les|Mais|Puis)\b)[A-ZÄÖÜ][a-zäöüß]")


def _join_short(parts):
    """Pieces cut after "Dr." or "3." are put back together; small models translate "Dr." alone into nonsense."""
    out = []
    for p in parts:
        if out and (SHORT.search(out[-1]) or DAY.search(out[-1]) and MONTH.match(p) or ORDINAL.search(out[-1]) and NOUN.match(p)):
            out[-1] += " " + p
        else:
            out.append(p)
    return out


# A comma or colon counts only with a space behind it: "1,083", "10:30" and "https://" stay whole, and so do "1 000" and "5 kg".
LONGEST = 400  # characters; a model that gets much more in one piece leaves most of it out and does not say so
CUTS = [re.compile(p) for p in (r"(?<=[;:,])\s+|(?<=[，；：、])\s*", r"(?<!\s)\s+(?=(?:and|but|so|because|then|und|aber|dann|weil|et|mais|puis|y|pero|e|mas|porque)\s)", r"(?<![\s\d])\s+(?!\d)")]


def _cut_long(part):
    """A sentence over LONGEST is cut near its middle: at a comma, else before "and", else at a space."""
    if len(part) <= LONGEST:
        return [part]
    for cut in CUTS:
        at = [m for m in cut.finditer(part) if len(part) * 0.2 < m.start() < len(part) * 0.8]
        if at:
            m = min(at, key=lambda m: abs(m.start() - len(part) / 2))
            return _cut_long(part[:m.start()]) + _cut_long(part[m.end():])
    return [part]


def sentences(text: str) -> list:
    """Split on sentence-ending punctuation: small pair models drop or invent
    sentences when given a whole paragraph as one input."""
    # Latin-style ends need whitespace after them; CJK full-width ends don't.
    whole = _join_short([s.strip() for s in re.split(r"(?<=[.!?])\s+|(?<=[。！？])\s*", text.strip()) if s.strip()])
    return [piece for s in whole for piece in _cut_long(s)]


def unreadable(tok, parts: list) -> str:
    """The pieces of `parts` this model's vocabulary lacks (often @, €, emoji), each once, with spaces between."""
    pieces = [t for p in parts for t in tok.tokenize(p) if tok.convert_tokens_to_ids(t) == tok.unk_token_id]
    return " ".join(dict.fromkeys(t.replace("\u2581", "") for t in pieces))


_loaded: dict = {}


def translate(text: str, src: str, tgt: str, repo: Optional[str] = None, num_beams: int = 4) -> str:
    """Translate locally with the best transformers model for src -> tgt (or `repo`).
    Line breaks are kept; each line is translated sentence by sentence. Warns (UserWarning) when the text
    has characters this model cannot read: they are missing or wrong in the translation."""
    try:
        from transformers import MarianMTModel, MarianTokenizer
    except ImportError as e:  # pragma: no cover
        raise ImportError('local translation needs: pip install "windytranslate[local]"') from e
    if repo is None:
        m = find(src, tgt, library="transformers")
        if m.multi_target:
            raise ValueError(f"{m.repo} is multi-target; pass repo= and see {m.page}")
        repo, sub = m.repo, m.subfolder
    else:
        sub = None
    key = (repo, sub)
    if key not in _loaded:
        kw = {"subfolder": sub} if sub else {}
        _loaded[key] = (MarianTokenizer.from_pretrained(repo, **kw), MarianMTModel.from_pretrained(repo, **kw))
    tok, model = _loaded[key]
    out_lines = []
    for line in text.split("\n"):
        parts = sentences(line)
        if not parts:
            out_lines.append(line)
            continue
        lost = unreadable(tok, parts)
        if lost:
            warnings.warn(f"{repo} cannot read: {lost}. Check the translation: they may be missing from it.", stacklevel=2)
        batch = tok(parts, return_tensors="pt", padding=True)
        gen = model.generate(**batch, num_beams=num_beams, max_new_tokens=256)
        out_lines.append(" ".join(tok.batch_decode(gen, skip_special_tokens=True)))
    return "\n".join(out_lines)
