"""Demo mode (DEMO=1): sample Hinglish transcript + a pre-written recipe. Safe fallback for the live pitch.
Frames are still really extracted from the uploaded video."""

SAMPLE = [
    (0.05, "Aaj hum dadi wala gajar ka halwa banayenge."),
    (0.15, "Kadhai mein thoda sa ghee daalo, bas itna."),
    (0.28, "Ab gajar daalo, ek kilo kaddukas ki hui."),
    (0.42, "Jab tak gajar ka rang badal na jaaye aur paani sukh jaaye, chalate raho."),
    (0.58, "Jab gajar aise ho jaaye tab doodh daalna, aadha litre."),
    (0.74, "Ab cheeni daalo, apne andaaz se, lagbhag itni."),
    (0.88, "Upar se thode kaju badam aur ek chutki elaichi."),
]


def sample_transcript(dur):
    segs = []
    for i, (f, txt) in enumerate(SAMPLE):
        s = round(f * dur, 1)
        e = round((SAMPLE[i + 1][0] if i + 1 < len(SAMPLE) else 0.98) * dur, 1)
        segs.append({"start": s, "end": e, "text": txt})
    return segs


def demo_recipe(transcript, cues, frames, dur):
    def fk(i):
        c = cues[i] if i < len(cues) else None
        return [f["key"] for f in frames if c and f["cue_id"] == c["id"]]
    t = [s["start"] for s in transcript]
    return {
        "title": "Dadi's Gajar Ka Halwa",
        "detected_languages": ["hi-IN", "en-IN"],
        "duration_sec": dur,
        "ingredients": [
            {"item": "Ghee", "spoken_phrase": "thoda sa ghee, bas itna", "spoken_phrase_en": "a little ghee, just this much",
             "estimated_amount": "~2 tbsp", "source": "visual", "timestamp_sec": t[1], "confidence": "medium"},
            {"item": "Carrots (grated)", "spoken_phrase": "ek kilo kaddukas ki hui", "spoken_phrase_en": "one kilo, grated",
             "estimated_amount": "1 kg", "source": "spoken", "timestamp_sec": t[2], "confidence": "high"},
            {"item": "Full-fat milk", "spoken_phrase": "aadha litre", "spoken_phrase_en": "half a litre",
             "estimated_amount": "500 ml", "source": "spoken", "timestamp_sec": t[4], "confidence": "high"},
            {"item": "Sugar", "spoken_phrase": "apne andaaz se, lagbhag itni", "spoken_phrase_en": "by your own judgement, about this much",
             "estimated_amount": "~3/4 cup (150 g)", "source": "visual", "timestamp_sec": t[5], "confidence": "medium"},
            {"item": "Cashews & almonds", "spoken_phrase": "thode kaju badam", "spoken_phrase_en": "a few cashews and almonds",
             "estimated_amount": "~2 tbsp, chopped", "source": "visual", "timestamp_sec": t[6], "confidence": "low"},
            {"item": "Cardamom powder", "spoken_phrase": "ek chutki elaichi", "spoken_phrase_en": "a pinch of cardamom",
             "estimated_amount": "~1/4 tsp", "source": "both", "timestamp_sec": t[6], "confidence": "medium"},
        ],
        "steps": [
            {"step_number": 1, "timestamp_sec": t[1], "instruction": "Heat about 2 tbsp ghee in a heavy kadhai on medium heat.",
             "spoken_cue": "kadhai mein thoda sa ghee daalo, bas itna", "spoken_cue_en": "put a little ghee in the kadhai, just this much",
             "visual_state": "Ghee covers the base of the pan in a thin shimmering layer.", "frame_keys": fk(0),
             "source": "visual", "confidence": "medium"},
            {"step_number": 2, "timestamp_sec": t[3], "instruction": "Add 1 kg grated carrots and stir often for 12-15 minutes until the raw moisture evaporates and the colour deepens.",
             "spoken_cue": "jab tak gajar ka rang badal na jaaye", "spoken_cue_en": "until the carrots change colour",
             "visual_state": "Carrots turn from pale to deep orange, look soft and glossy, no water pooling at the edges.",
             "frame_keys": fk(1), "source": "both", "confidence": "high"},
            {"step_number": 3, "timestamp_sec": t[4], "instruction": "Pour in 500 ml milk and simmer, stirring, until the milk is fully absorbed (20-25 minutes).",
             "spoken_cue": "jab gajar aise ho jaaye tab doodh daalna", "spoken_cue_en": "add milk when the carrots look like this",
             "visual_state": "Before milk: carrots reduced in volume, slightly sticking to the pan.", "frame_keys": fk(2),
             "source": "both", "confidence": "high", "safety_note": "Hot milk can splatter: lower the heat before pouring."},
            {"step_number": 4, "timestamp_sec": t[5], "instruction": "Add about 3/4 cup sugar and cook until the halwa thickens and leaves the sides of the pan.",
             "spoken_cue": "cheeni daalo, apne andaaz se, lagbhag itni", "spoken_cue_en": "add sugar by your judgement, about this much",
             "visual_state": "Sugar heap roughly fills a small katori.", "frame_keys": fk(3), "source": "visual", "confidence": "medium"},
            {"step_number": 5, "timestamp_sec": t[6], "instruction": "Finish with chopped cashews, almonds and a pinch of cardamom powder. Serve warm.",
             "spoken_cue": "upar se thode kaju badam aur ek chutki elaichi", "spoken_cue_en": "top with some cashews, almonds and a pinch of cardamom",
             "visual_state": "A small handful of nuts scattered over the top.", "frame_keys": fk(4), "source": "visual", "confidence": "low"},
        ],
        "warnings": ["Demo mode: this recipe is a prepared sample. Turn DEMO off to analyse your own video."],
    }
