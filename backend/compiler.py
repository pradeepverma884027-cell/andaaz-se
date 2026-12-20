"""Turns a timed Hindi/Hinglish/English transcript into a structured recipe.
Default: offline rule engine (no keys, no internet).
Optional: a local vision model through Ollama (set OLLAMA_MODEL, e.g. qwen2.5vl:7b or llava)."""
import base64, json, os, re, subprocess, urllib.request
from pathlib import Path

import lexicon as L
from schema import Recipe


def _pat(words, stem=False):
    """stem=True: romanized words may continue (ubaal aa -> ubaal aane)."""
    parts = []
    for w in sorted(words, key=len, reverse=True):
        e = re.escape(w)
        parts.append((rf"\b{e}" if stem else rf"\b{e}\b") if w.isascii() else e)
    return re.compile("|".join(parts), re.I)


ING = [(name, cat, _pat(p)) for name, cat, p in L.INGREDIENTS]
NUM = _pat(list(L.NUMBERS)) 
UNIT = [(_pat(w), u) for w, u in L.UNITS]
LITTLE, PINCH, JUDGE, LOTS = _pat(L.LITTLE), _pat(L.PINCH), _pat(L.JUDGE), _pat(L.LOTS)
VERBS = [(_pat(w), v) for w, v in L.VERBS]
STATES = [(_pat(w, stem=True), s) for w, s in L.STATES]
UNTIL = _pat(["jab tak", "tab tak", "until", "till", "जब तक", "तक"])
NUMTOK = r"(\d+(?:[.,/]\d+)?|" + "|".join(sorted(map(re.escape, L.NUMBERS), key=len, reverse=True)) + ")"
TIME = re.compile(NUMTOK + r"\s*" + L.TIME_WORDS, re.I)
WHISTLE = re.compile(NUMTOK + r"\s*" + L.WHISTLE_WORDS, re.I)
TITLE = re.compile(r"(?:aaj|आज)\s+(?:hum|ham|हम|main|मैं)?\s*(.{3,40}?)\s+(?:banayenge|banaenge|banane|bana rahe|banate|banaungi|banaunga|बनाएंगे|बनाने|बना रहे|बनाते|बनाऊंगी)"
                   r"|(?:making|recipe (?:of|for)|let'?s make)\s+(.{3,40}?)(?:[.,!]|$)", re.I)
ORDER = {"spoken": 3, "estimate": 2, "none": 1}


def _num(tok):
    tok = tok.lower()
    return L.NUMBERS.get(tok, tok)


def _quantities(text):
    """explicit amounts: [(pos, '2 tbsp')]"""
    out = []
    for um, unit in UNIT:
        for m in um.finditer(text):
            before = text[max(0, m.start() - 14):m.start()]
            n = re.search(NUMTOK + r"\s*$", before, re.I)
            q = _num(n.group(1)) if n else "1"
            if unit == "handful":
                amt = "a handful" if q == "1" else f"{q} handfuls"
            else:
                plural = unit.split(" ")[0] + ("s" if q not in ("1", "½") and unit.split(" ")[0] in ("cup", "glass", "katori", "litre") else "")
                amt = f"{q} {plural}" + (" " + unit.split(" ", 1)[1] if " " in unit else "")
            out.append((m.start(), amt))
    return out


def _amount(text, pos, cat):
    """Amount for an ingredient mentioned at pos -> (amount, source, confidence).
    Hindi puts the amount before the noun ("do cup paani"), English often after ("salt, a pinch")."""
    little, lots = L.VAGUE.get(cat, ("as needed", "as needed"))
    cands = [(p, a, "spoken", "high") for p, a in _quantities(text)]
    for rx, amt, conf in ((PINCH, "a pinch (~⅛ tsp)", "medium"), (LOTS, lots, "low"),
                          (LITTLE, little, "medium"), (JUDGE, little, "low")):
        cands += [(m.start(), amt, "estimate", conf) for m in rx.finditer(text)]
    best = None
    for p, a, src, conf in cands:
        d = pos - p if p < pos else (p - pos) * 2.5  # prefer amounts said before the ingredient
        limit = 28 if p < pos else 40
        if abs(p - pos) <= limit and (best is None or d < best[0]):
            best = (d, a, src, conf)
    if best:
        return best[1], best[2], best[3]
    return ("to taste" if cat == "salt" else "as needed"), "none", "low"


def _phrase(text, pos, span=60):
    a, b = max(0, pos - span // 2), min(len(text), pos + span // 2)
    return ("…" if a else "") + text[a:b].strip() + ("…" if b < len(text) else "")


def _rgb(img):
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(img), "-vf", "crop=iw/2:ih/2,scale=1:1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return tuple(raw[:3]) if len(raw) >= 3 else None
    except Exception:
        return None


def _colour(rgb):
    import colorsys
    r, g, b = (c / 255 for c in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    shade = "dark " if l < 0.3 else "light " if l > 0.72 else ""
    if s < 0.15:
        return shade + ("white" if l > 0.8 else "grey" if l > 0.3 else "black")
    h *= 360
    name = ("red" if h < 15 or h >= 345 else "orange" if h < 40 else "golden yellow" if h < 65 else "green" if h < 160
            else "teal" if h < 200 else "blue" if h < 260 else "purple" if h < 300 else "pink")
    if name == "orange" and l < 0.45:
        name = "brown"
    return shade + name


def visual_state(frames):
    cols = [c for c in (_rgb(f["path"]) for f in frames) if c]
    if not cols:
        return ""
    first = _colour(cols[0])
    if len(cols) > 1:
        last = _colour(cols[-1])
        diff = sum(abs(a - b) for a, b in zip(cols[0], cols[-1]))
        if last != first and diff > 40:
            return f"Centre of the frame shifts from {first} to {last} over these seconds."
    return f"Centre of the frame looks mostly {first}."


def compile_rules(segments, cues, frames, lang="hi", filename=""):
    cue_ids = {c["id"] for c in cues}
    ingredients, steps, warnings = {}, [], []
    title = None
    for seg in segments:
        text = seg["text"]
        if not title:
            m = TITLE.search(text)
            if m:
                title = (m.group(1) or m.group(2)).strip(" .,").title()
        found = []
        for name, cat, rx in ING:
            m = rx.search(text)
            if m:
                amt, src, conf = _amount(text, m.start(), cat)
                found.append((m.start(), name, amt, src))
                cur = ingredients.get(name)
                if not cur or ORDER[src] > ORDER[cur["_src"]]:
                    ingredients[name] = {"item": name, "spoken_phrase": _phrase(text, m.start()), "spoken_phrase_en": "",
                                         "estimated_amount": amt, "source": "spoken" if src == "spoken" else "estimate",
                                         "timestamp_sec": seg["start"], "confidence": conf, "_src": src,
                                         "_cat": cat}
        verb = next((v for rx, v in VERBS if rx.search(text)), None)
        state = next((s for rx, s in STATES if rx.search(text)), None)
        tm, wh = TIME.search(text), WHISTLE.search(text)
        cue_id = f"cue_{int(seg['start']*10):05d}"
        if not (verb or found or state or tm or wh or cue_id in cue_ids):
            continue
        found.sort()
        ing_txt = " and ".join(f"{n.lower()} ({a.replace(' (', ', ').rstrip(')')})" if a not in ("as needed",) else n.lower()
                              for _, n, a, _ in found)
        v = verb or ("Add" if found else "Cook")
        parts = [f"{v} {ing_txt}".strip()]
        if tm:
            parts.append(f"for {_num(tm.group(1))} {'minutes' if 'min' in tm.group(2).lower() or 'मिनट' in tm.group(2) else 'seconds'}")
        if wh:
            parts.append(f"for {_num(wh.group(1))} pressure-cooker whistle(s)")
        if state:
            parts.append(("and cook " if v in ("Add", "Mix in") else "") + f"until {state}")
        instr = " ".join(parts).strip() + "."
        instr = instr[0].upper() + instr[1:]
        conf = "high" if (tm or wh or not any(s != "spoken" for *_, s in found)) and (verb or found) else "medium"
        step = {"step_number": len(steps) + 1, "timestamp_sec": seg["start"], "instruction": instr,
                "spoken_cue": text, "spoken_cue_en": instr.rstrip("."), "visual_state": "",
                "frame_keys": [f["key"] for f in frames if f["cue_id"] == cue_id],
                "source": "spoken", "confidence": conf, "safety_note": None}
        if wh:
            step["safety_note"] = "Let the pressure release fully before opening the cooker."
        elif any(n in L.HIGH_RISK for _, n, *_ in found):
            step["safety_note"] = "Make sure this is fully cooked through before serving."
        elif v in ("Fry",) or (found and any(n in ("Oil", "Ghee") for _, n, *_ in found) and v == "Heat"):
            step["safety_note"] = "Hot oil: keep the heat medium and add wet ingredients carefully."
        steps.append(step)

    # merge consecutive steps that are only "Stir"/"Cook" filler into previous one is skipped for clarity
    for s in steps:
        fr = [f for f in frames if f["key"] in s["frame_keys"]]
        s["visual_state"] = visual_state(fr)
    ings = []
    for i in ingredients.values():
        i.pop("_src"); i.pop("_cat")
        ings.append(i)
    if any(i["source"] == "estimate" for i in ings):
        warnings.append("Amounts marked 'Typical estimate' turn the cook's vague words (thoda, itna, chutki) into usual "
                        "home-kitchen amounts. Check the linked video moment and adjust to taste.")
    if not ings:
        warnings.append("No known ingredients were recognised. Try a clearer recording or speak ingredient names aloud.")
    if not steps:
        warnings.append("No cooking actions were recognised in the speech.")
    langs = [lang] + (["en"] if lang != "en" and any(re.search(r"[a-z]", s["text"], re.I) for s in segments) else [])
    return {"title": title or (Path(filename).stem.replace("_", " ").title() if filename else "Family Recipe"),
            "detected_languages": langs, "duration_sec": 0, "ingredients": ings, "steps": steps, "warnings": warnings}


# ---------- optional: local vision model via Ollama ----------
SYSTEM = """You are Andaaz Se, an expert Indian home-cooking assistant. Turn an informal Hindi/Hinglish/English
cooking video (timed transcript + frames at vague-cue moments) into a precise beginner-friendly recipe.
Use frames to estimate vague amounts (compare with spoons, bowls, pan) and describe the visual state
(colour, texture, doneness). Keep the cook's original words in spoken_phrase/spoken_cue and give English
in *_en. source: "spoken" if said explicitly, "visual" if inferred from frames, "both" if they agree.
If nothing supports an amount write "to taste" with confidence low. Never invent ingredients.
Never shorten cooking times or drop safety steps; add safety_note where needed.
frame_keys must only contain frame keys given to you. Return ONLY JSON matching this schema:
""" + json.dumps(Recipe.model_json_schema())


def compile_ollama(segments, cues, frames):
    model = os.environ["OLLAMA_MODEL"]
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    lines = "\n".join(f"[{s['start']:.1f}s] {s['text']}" for s in segments)
    fr = frames[:8]
    prompt = (f"TRANSCRIPT:\n{lines}\n\nCUES:\n" + "\n".join(f"- {c['id']} at {c['time']:.1f}s: {c['text']}" for c in cues)
              + "\n\nIMAGES in order have frame keys: " + ", ".join(f["key"] for f in fr))
    body = {"model": model, "stream": False, "format": "json", "options": {"temperature": 0.2},
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": prompt,
                          "images": [base64.b64encode(Path(f["path"]).read_bytes()).decode() for f in fr]}]}
    req = urllib.request.Request(host + "/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        text = json.loads(r.read())["message"]["content"]
    return Recipe.model_validate_json(re.search(r"\{.*\}", text, re.S).group(0)).model_dump()


def compile_recipe(segments, cues, frames, lang, filename, log=print):
    if os.environ.get("OLLAMA_MODEL"):
        try:
            return compile_ollama(segments, cues, frames), "ollama"
        except Exception as e:  # noqa
            log(f"Ollama failed, using rule engine: {e}")
    return compile_rules(segments, cues, frames, lang, filename), "rules"
