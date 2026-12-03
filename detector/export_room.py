import json, sys
from ultralytics import YOLO
# usage: export_room.py weights.pt out.json conf wall1.jpg wall2.jpg ...   (photos in wall order; wall number = position)
weights, out, conf = sys.argv[1], sys.argv[2], float(sys.argv[3])
m = YOLO(weights)
walls = []
for n, path in enumerate(sys.argv[4:], start=1):
    r = m.predict(path, conf=conf, imgsz=512, device='cpu', verbose=False)[0]
    h, w = r.orig_shape
    dets = [{"class": m.names[int(c)], "confidence": round(float(s), 4), "x1": round(float(b[0]), 1), "y1": round(float(b[1]), 1), "x2": round(float(b[2]), 1), "y2": round(float(b[3]), 1)}
            for b, s, c in zip(r.boxes.xyxy.tolist(), r.boxes.conf.tolist(), r.boxes.cls.tolist())]
    walls.append({"wall": n, "width": int(w), "height": int(h), "detections": dets})
    print(f"wall {n}: {len(dets)} detections", [d["confidence"] for d in dets])
json.dump({"model": "MAIA YOLO11n crack detector (best.pt)", "conf_threshold": conf, "walls": walls}, open(out, "w"), indent=2)
