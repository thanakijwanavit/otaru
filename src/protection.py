# -*- coding: utf-8 -*-
"""Derive protection style (trad / sport / mixed / toprope / boulder) from the
guidebook's own markers, rather than assuming it from the alpine/free split.

The book's own note on grading says free-climbing routes "can be climbed
expecting solid bolts to be installed for running belay", while its alpine
routes are defined as ones "where protection is not well maintained". So:

  alpine                      -> trad   (cams, nuts, ancient pitons)
  free marked NP              -> trad   (the book flags these explicitly)
  free marked Tr              -> toprope
  free stated as bolts-or-NP  -> mixed
  free, otherwise             -> sport
  boulder                     -> boulder

Aid pitches (A0/A1/A2) are trad — they need a rack — but are flagged separately.
"""

PRO_LABEL = {
    "trad":    ("Trad",    "Rack required — cams, nuts, old pitons"),
    "sport":   ("Sport",   "Bolt-protected"),
    "mixed":   ("Mixed",   "Bolts or natural pro"),
    "toprope": ("Top rope","Set up from above"),
    "boulder": ("Boulder", "Unroped"),
}
PRO_COLOR = {
    "trad":    "#C8202A",   # the book's red topo lines
    "sport":   "#17629E",   # the book's blue topo lines
    "mixed":   "#7A4FA3",
    "toprope": "#0F8C7A",
    "boulder": "#8C3A22",
}
PRO_ORDER = ["sport","trad","mixed","toprope","boulder"]

def classify(r):
    """Return (pro, is_aid)."""
    orig = r.get("orig") or ""
    note = r.get("note") or ""
    length = r.get("length") or ""
    grade = r.get("grade") or ""
    kind = r.get("kind")

    # Aid is only claimed from the grade fields, as standalone tokens.
    # Never infer it from prose: "Hokkaido" contains "aid", and many free
    # routes are described as freeing an old aid line.
    import re as _re
    blob = f"{orig} {grade} {length}"
    is_aid = bool(_re.search(r"\bA[012]\b", blob))

    if kind == "boulder":
        return "boulder", False
    if "Tr" in orig.split() or "Tr)" in orig or orig.strip().endswith("Tr"):
        return "toprope", is_aid
    if "natural pro" in note or "or NP" in note:
        return "mixed", is_aid
    if "NP" in orig.split() or orig.strip().endswith("NP"):
        return "trad", is_aid
    if kind == "alpine":
        return "trad", is_aid
    return "sport", is_aid


def annotate(ZONES):
    """Attach pro/aid to every route; return counts."""
    counts = {k: 0 for k in PRO_LABEL}
    for z in ZONES:
        for c in z["crags"]:
            tally = {k: 0 for k in PRO_LABEL}
            for r in c["routes"]:
                pro, aid = classify(r)
                r["pro"] = pro
                r["aid"] = aid
                counts[pro] += 1
                tally[pro] += 1
            c["pro_tally"] = tally
    return counts
