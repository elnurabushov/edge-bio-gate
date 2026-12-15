import os
from insightface.app import FaceAnalysis

# AI mühərrikini burada mərkəzləşdiririk ki, bütün router-lər (API-lər) buradan istifadə edə bilsin
os.environ['INSIGHTFACE_HOME'] = '/app/models'
face_app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'])
face_app.prepare(ctx_id=-1, det_size=(640, 640))

print("✅ AI Mühərriki (InsightFace) uğurla yükləndi.")
