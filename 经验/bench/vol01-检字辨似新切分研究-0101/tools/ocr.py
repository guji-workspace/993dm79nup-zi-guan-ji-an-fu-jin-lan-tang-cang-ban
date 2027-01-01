import os, cv2, numpy as np
os.environ.setdefault('PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK','True')
_m=None
def model():
    global _m
    if _m is None:
        from paddleocr import TextRecognition
        _m=TextRecognition(model_name='PP-OCRv5_server_rec')
    return _m
def read(im, boxes, pad=6):
    """boxes: list of (x0,y0,x1,y1) page coords -> list of (text,score). Vertical crops rotated? single chars fine."""
    crops=[]
    H,W=im.shape[:2]
    for x0,y0,x1,y1 in boxes:
        c=im[max(0,y0-pad):min(H,y1+pad),max(0,x0-pad):min(W,x1+pad)]
        crops.append(c)
    if not crops: return []
    res=model().predict(crops, batch_size=16)
    return [(r['rec_text'], float(r['rec_score'])) for r in res]
