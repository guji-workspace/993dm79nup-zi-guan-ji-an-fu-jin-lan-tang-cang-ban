"""vlm: 每栏列图送 Claude 粗标大字头纵向范围与圈字框 → pages/<pg>/c<k>_vlm.json（已有则跳过）"""
import json, sys, os, math, base64, glob, cv2, anthropic, numpy as np
from concurrent.futures import ThreadPoolExecutor
client = anthropic.Anthropic(api_key=os.environ["GUJI_ANTHROPIC_API_KEY"])
def resized_size(width, height, max_edge=2576, max_tokens=4784):
    def fits(w, h):
        return (math.ceil(w/28)*28 <= max_edge and math.ceil(h/28)*28 <= max_edge
                and math.ceil(w/28)*math.ceil(h/28) <= max_tokens)
    if fits(width, height): return width, height
    if height > width:
        h, w = resized_size(height, width, max_edge, max_tokens); return w, h
    aspect = width/height; lo, hi = 1, width
    while lo+1 < hi:
        mid = (lo+hi)//2
        if fits(mid, max(round(mid/aspect), 1)): lo = mid
        else: hi = mid
    return lo, max(round(lo/aspect), 1)
PROMPT = """This image is a vertical strip (rows y={y0}..{y1}) of ONE column of a page from a Qing-dynasty Chinese character dictionary (字貫), read top to bottom. A ruler on the left edge marks ABSOLUTE y coordinates (labels every 100, ticks every 50); give every y in those ruler units. x is measured from the left edge of the text area right of the ruler (the ruler is 70 px wide; subtract it).
Layout: large HEADWORD characters fill (almost) the full column width. Between headwords are explanatory notes in small print, usually as two narrow sub-lines side by side, sometimes a single line. Some small characters are enclosed in a circle or rounded box (RING marks, e.g. tone marks like 平/上/去/入 or cross-reference characters).
Tasks:
1. List EVERY large headword character in the column, top to bottom: its top and bottom y in absolute pixels of this image, and the character if you can read it ("" if unsure). A headword is clearly larger than the note characters (roughly 2x their height and width). Do not list small note characters, even if they are bold. Skip a headword only partly visible at the top or bottom edge of the strip unless at least half of it is visible.
2. List every RING (circled small character): its box x_left, y_top, x_right, y_bottom in absolute pixels, and the character inside if readable.
Return only the JSON."""
SCHEMA = {"type":"object","properties":{
  "heads":{"type":"array","items":{"type":"object","properties":{"y_top":{"type":"integer"},"y_bottom":{"type":"integer"},"char":{"type":"string"}},"required":["y_top","y_bottom","char"],"additionalProperties":False}},
  "rings":{"type":"array","items":{"type":"object","properties":{"x_left":{"type":"integer"},"y_top":{"type":"integer"},"x_right":{"type":"integer"},"y_bottom":{"type":"integer"},"char":{"type":"string"}},"required":["x_left","y_top","x_right","y_bottom","char"],"additionalProperties":False}}},
  "required":["heads","rings"],"additionalProperties":False}
SEG, OV, PAD = 1000, 150, 70
def ruled(img, y0):
    """左侧加刻度尺：每 50px 短刻度、每 100px 标绝对 y（列图坐标）"""
    h, w = img.shape
    out = np.full((h, w + PAD), 255, np.uint8); out[:, PAD:] = img
    for y in range(0, h):
        Y = y + y0
        if Y % 50 == 0:
            cv2.line(out, (PAD - (25 if Y % 100 == 0 else 12), y), (PAD - 1, y), 0, 2)
            if Y % 100 == 0: cv2.putText(out, str(Y), (0, y + 14 if y < 10 else y - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, 0, 1)
    return out
def run1(img, y0, y1):
    seg = ruled(img[y0:y1], y0); h, w = seg.shape
    data = base64.standard_b64encode(cv2.imencode('.png', seg)[1].tobytes()).decode()
    r = client.beta.messages.create(
        model="claude-opus-5-5", max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        thinking={"type": "adaptive"},
        output_config={"effort": "high", "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}},
            {"type": "text", "text": PROMPT.format(w=w, h=h, y0=y0, y1=y1)}]}])
    if r.stop_reason != "end_turn": raise RuntimeError(f'stop={r.stop_reason}')
    res = json.loads(next(b.text for b in r.content if b.type == "text"))
    for e in res["rings"]: e["x_left"] -= PAD; e["x_right"] -= PAD
    return res
def run(png):
    out = png.replace('.png', '_vlm.json')
    if os.path.exists(out): return out, 'cached'
    img = cv2.imread(png, cv2.IMREAD_GRAYSCALE); H, W = img.shape
    res = {"heads": [], "rings": []}; y0 = 0
    while y0 < H:
        y1 = min(H, y0 + SEG); r = run1(img, y0, y1)
        for kind in ("heads", "rings"):
            for e in r[kind]:
                c = (e["y_top"] + e["y_bottom"]) / 2
                if any(abs((f["y_top"] + f["y_bottom"]) / 2 - c) < 60 for f in res[kind]): continue
                res[kind].append(e)
        if y1 >= H: break
        y0 = y1 - OV
    json.dump(res, open(out, 'w'), ensure_ascii=False)
    return out, f'heads={len(res["heads"])} rings={len(res["rings"])}'
if __name__ == '__main__':
    pngs = sorted(p for d in sys.argv[1:] for p in glob.glob(f'/tmp/bench/pages/{d}/c[0-9].png'))
    with ThreadPoolExecutor(10) as ex:
        for out, msg in ex.map(run, pngs): print(out, msg, flush=True)
