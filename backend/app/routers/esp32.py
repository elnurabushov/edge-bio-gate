import sys
sys.path.append('/app/app')

import os
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Request
import cv2
import numpy as np
import time
from database import get_db_connection
from ai_engine import face_app

HARDWARE_API_KEY = os.getenv("HARDWARE_API_KEY")

# ESP32 API-lÉ™ri Ã¼Ã§Ã¼n xÃ¼susi Ã¼nvanlar (/esp/...)
router = APIRouter(prefix="/esp", tags=["ESP32 Hardware"])

@router.post("/register")
async def esp_register(request: Request, qr_data: str = Form(...), file: UploadFile = File(...)):
    # 0. TÉ™hlÃ¼kÉ™sizlik yoxlanÄ±ÅŸÄ± (CihazÄ±n kimliyi)
    if request.headers.get("X-API-Key") != HARDWARE_API_KEY:
        raise HTTPException(status_code=401, detail="TÆHLÃœKÆSÄ°ZLÄ°K XÆTASI: API Key yanlÄ±ÅŸdÄ±r vÉ™ ya yoxdur!")

    # 1. ESP32-dÉ™n gÉ™lÉ™n QR mÉ™lumatÄ±nÄ± parÃ§alayÄ±rÄ±q (MÉ™s: "Branch-01 4569 Sample User")
    parts = qr_data.split(" ")
    if len(parts) < 4:
        raise HTTPException(status_code=400, detail="QR mÉ™lumatÄ±nÄ±n formatÄ± sÉ™hvdir!")
        
    region_name = parts[0]
    qr_id = parts[1]
    first_name = parts[2]
    last_name = parts[3]
    father_name = parts[4] if len(parts) > 4 else ""

    # 2. ÅžÉ™kli AI ilÉ™ yoxlayÄ±rÄ±q
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    faces = face_app.get(img)
    if len(faces) == 0: raise HTTPException(status_code=400, detail="ÅžÉ™kildÉ™ Ã¼z tapÄ±lmadÄ±!")
    if len(faces) > 1: raise HTTPException(status_code=400, detail="ÅžÉ™kildÉ™ yalnÄ±z 1 Ã¼z olmalÄ±dÄ±r!")

    embedding = faces[0].embedding.tolist()
    file_path = f"/app/storage/faces/esp_{qr_id}_{int(time.time())}.jpg"
    cv2.imwrite(file_path, img)

    # 3. VerilÉ™nlÉ™r BazasÄ±na Yazmaq
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # TÆHLÃœKÆSÄ°ZLÄ°K YENÄ°LÆNMÆSÄ°: KÉ™nar cihaz artÄ±q Ã¶zbaÅŸÄ±ndan baza yarada bilmÉ™z!
        cur.execute("SELECT id FROM regions WHERE name = %s", (region_name,))
        match = cur.fetchone()
        if not match:
            raise HTTPException(status_code=400, detail="XÆTA: BelÉ™ bir zona yoxdur!")
        region_id = match['id']

        # Ä°stifadÉ™Ã§ini vÉ™ onun AI vektorunu (embedding) yazÄ±rÄ±q
        cur.execute(
            "INSERT INTO users (first_name, last_name, father_name, qr_id, region_id) VALUES (%s, %s, %s, %s, %s) RETURNING id", 
            (first_name, last_name, father_name, qr_id, region_id)
        )
        user_id = cur.fetchone()['id']
        cur.execute("INSERT INTO face_embeddings (user_id, embedding, image_path) VALUES (%s, %s, %s)", (user_id, embedding, file_path))
        conn.commit()
    except HTTPException as he:
        conn.rollback()
        raise he
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"XÉ™ta oldu vÉ™ ya bu QR ID onsuz da var: {e}")
    finally:
        cur.close()
        conn.close()

    return {"status": "success", "message": f"{first_name} {last_name} ESP32 vasitÉ™silÉ™ sistemÉ™ tanÄ±dÄ±ldÄ±!"}

