"""Detect vague / visual cue phrases in Hindi (Devanagari + romanized) and English."""
import re

# Strong cues: always flag
STRONG = [
    r"थोड़ा", r"थोड़ी", r"थोड़े", r"इतना", r"इतनी", r"ऐसे", r"ऐसा", r"रंग", r"जब तक", r"अंदाज़", r"अंदाज",
    r"\bthod[ae]?\b", r"\bthodi\b", r"\bitn[aie]\b", r"\baise\b", r"\baisa\b", r"\brang\b", r"\bjab tak\b",
    r"\bandaaz\b", r"\bandaz\b", r"\bchutki\b", r"चुटकी", r"\bmutthi\b", r"मुट्ठी",
    r"\ba little\b", r"\bthis much\b", r"\blike this\b", r"\buntil\b", r"\bcolou?r\b", r"\bpinch\b", r"\bhandful\b",
]
# Weak cues: only flag when near a quantity / ingredient word
WEAK = [r"\bab\b", r"अब", r"\bdekho\b", r"देखो", r"\blook\b"]
CONTEXT = [
    r"namak", r"नमक", r"ghee", r"घी", r"tel", r"तेल", r"cheeni", r"चीनी", r"doodh", r"दूध", r"masala", r"मसाला",
    r"haldi", r"हल्दी", r"mirch", r"मिर्च", r"chammach", r"चम्मच", r"katori", r"कटोरी", r"pani", r"पानी",
    r"salt", r"sugar", r"oil", r"milk", r"spoon", r"cup", r"water",
]
_strong = re.compile("|".join(STRONG), re.I)
_weak = re.compile("|".join(WEAK), re.I)
_ctx = re.compile("|".join(CONTEXT), re.I)


def detect_cues(segments, max_cues=10):
    """segments: [{start, end, text}] -> list of cue dicts."""
    cues = []
    for seg in segments:
        t = seg["text"]
        m = _strong.search(t)
        reason = None
        if m:
            reason = m.group(0)
        else:
            w = _weak.search(t)
            if w and _ctx.search(t):
                reason = w.group(0)
        if reason:
            cues.append({"id": f"cue_{int(seg['start']*10):05d}", "time": seg["start"], "end": seg["end"],
                         "text": t, "trigger": reason})
    return cues[:max_cues]
