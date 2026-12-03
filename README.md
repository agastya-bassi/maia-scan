# Maia Scan

MVP demo for Maia: phone scan to 3D room model with property-quality flags (cracks, water stains, outlets, worn floors).

## What is here
- `app/index.html` - the whole demo, one file (three.js r128 from cdnjs). Sample room (simulated capture, furnished, scan sweep, Play tour, Measure, Points view) and Your room (4 wall photos, Claude vision estimates size/features/defects, optional detector pins).
- `detector/export_room.py` - runs the YOLO11n crack model on wall photos and writes the JSON the page loads via "Load detector file". Usage: `python3 -I detector/export_room.py detector/weights/best.pt out.json 0.25 wall1.jpg wall2.jpg wall3.jpg wall4.jpg` (wall order: north, east, south, west; imgsz 512).
- `detector/weights/best.pt` - Jessica's crack model (precision 0.93, recall 0.948, mAP50 0.97, mAP50-95 0.746 on 27 positive-only images, so false-positive rate is untested).
- `tests/` - Playwright scripts (need `three@0.128.0` in `t3/node_modules` and Chromium) and the test copy with a `window.__t` debug hook; `tests/photos` are synthetic wall photos.
- `tools/gen_test_photos` - renders those synthetic photos.

## Notes
- The page runs as a Claude artifact: the sandbox blocks other hosts and wasm, so it cannot call a backend or run YOLO in-browser. Detections come in through the exported JSON.
- Your-room mode is 4 flat textured walls from photos. Real depth needs a scan import (GLB/PLY from Scaniverse/Polycam) or LiDAR/RoomPlan. Not built yet.
- Published demo: https://claude.ai/artifact/KEehEZeCZDv9V5LT3uB5oQ (v7)
