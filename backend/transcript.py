"""Turn an Amazon Transcribe JSON result into timed sentence segments."""

def segments_from_transcribe(data, max_len=8.0):
    items = data["results"]["items"]
    segs, cur = [], None
    for it in items:
        word = it["alternatives"][0]["content"]
        if it["type"] == "punctuation":
            if cur:
                cur["text"] += word
                if word in ".?!।":
                    segs.append(cur); cur = None
            continue
        s, e = float(it["start_time"]), float(it["end_time"])
        if cur and (s - cur["end"] > 1.5 or e - cur["start"] > max_len):
            segs.append(cur); cur = None
        if not cur:
            cur = {"start": s, "end": e, "text": word}
        else:
            cur["text"] += " " + word; cur["end"] = e
    if cur:
        segs.append(cur)
    return segs
