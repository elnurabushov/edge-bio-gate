import sys
sys.path.append('/app/app')

import urllib.request
import base64
import xml.etree.ElementTree as ET
import os
import time
import threading
import shutil
import smtplib
from email.mime.text import MIMEText
import cv2
from fastapi.responses import StreamingResponse, FileResponse
import io
from openpyxl import Workbook, load_workbook
from audit import log_system_action
from openpyxl.styles import Font, PatternFill, Alignment
from typing import Optional
import numpy as np
import json
from anti_spoof import check_liveness
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import bcrypt
import jwt
from datetime import datetime, timedelta


from database import get_db_connection, init_db
from ai_engine import face_app
from routers import esp32

SECRET_KEY = os.getenv("JWT_SECRET", "FaceSystem_Token_Secret_2026_!@#")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_HOURS = 12

security = HTTPBearer()

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Tokenin vaxtı bitib, yenidən giriş edin.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Saxta və ya etibarsız token!")

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except:
        return False

app = FastAPI(
    title="AKS API", 
    root_path="/api", 
    docs_url=None, 
    redoc_url=None, 
    openapi_url=None
)

# Təhlükəsiz CORS Siyasəti
origins = [
    "http://localhost",
    "http://localhost",
    "http://127.0.0.1",
    "http://localhost",
    "http://localhost",
    "http://localhost",
    "http://localhost"
]

app.add_middleware(
    CORSMiddleware, 
    allow_origins=origins, 
    allow_credentials=True, 
    allow_methods=["GET", "POST", "PUT", "DELETE"], 
    allow_headers=["*"]
)

import urllib.parse
os.makedirs("/app/storage/faces", exist_ok=True)

@app.get("/faces/{filename}")
@app.get("/api/faces/{filename}")
def serve_face_image(filename: str):
    decoded_name = urllib.parse.unquote(filename)
    safe_filename = os.path.basename(decoded_name)
    file_path = f"/app/storage/faces/{safe_filename}"
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Şəkil Tapılmadı")

app.include_router(esp32.router)

SETTINGS_FILE = "/app/storage/settings.json"

@app.on_event("startup")
def startup_event():
    init_db()
    if not os.path.exists(SETTINGS_FILE):
        default_text = (
            "Ağıllı Keçid Sisteminə (AKS) xoş gəlmisiniz.\n\n"
            "Bu panel Dövlət Gömrük Komitəsinin struktur bölmələrində fiziki keçidlərin real vaxt rejimində izlənməsi, "
            "personalın Süni İntellekt əsaslı biometrik (üz) tanınması və yük nəqliyyatının təhlükəsiz şəkildə idarə "
            "olunması üçün nəzərdə tutulmuş mərkəzi idarəetmə moduludur.\n\n"
            "Sistem tam avtomatlaşdırılmış təhlükəsizlik alqoritmləri ilə təchiz edilmişdir. Sistemlə işləyərkən aşağıdakı qaydalara qətiyyətlə riayət edilməlidir:\n\n"
            "1. Fəaliyyətin İzlənməsi və Audit: Panel daxilindəki bütün əməliyyatlar (istifadəçi və cihaz qeydiyyatı, rol dəyişiklikləri, yaddaş və sinxronizasiya tənzimləmələri) kimliyi, vaxtı və IP adresi ilə birlikdə dəyişdirilə bilməz şəkildə \"Sistem Jurnalı\"nda qeydə alınır.\n"
            "2. Məlumat Məxfiliyi və Biometriya: Bazaya daxil edilən hər bir fərdi məlumat və biometrik üz cizgiləri (512-ölçülü vektorlar) yüksək səviyyədə şifrələnir. Bu məlumatların kopyalanması və ya kənar şəxslərə ötürülməsi qəti qadağandır.\n"
            "3. Süni İntellekt və Saxtakarlığın Qarşısının Alınması (Liveness): Yeni şəxsləri sistemə daxil edərkən əlavə olunan fotoşəkilin aydın, kəsintisiz və yalnız bir nəfərə aid olduğundan əmin olun. Kameraya şəkil və ya ekran göstərilərək edilən saxta keçid cəhdləri (Spoofing) sistem tərəfindən avtomatik aşkarlanır və qadağan edilir.\n"
            "4. Mərkəzi API və Məlumat Bütövlüyü: Sistem Mərkəzi API vasitəsilə avtomatik olaraq işçi bazasını yeniləyir və yalnız tam, dəqiq məlumatları (üz vektorlarını) aktiv saxlayır. Mövcud və ya Mərkəzdən gələn məlumatların bütövlüyünə kənar müdaxilə yolverilməzdir.\n"
            "5. Cihaz (İP) və Şəbəkə Təhlükəsizliyi: Yalnız təsdiqlənmiş, regional qeydiyyatdan keçmiş və xüsusi açara (API Key) malik cihazlardan gələn keçid sorğuları qəbul edilir. Kənar şəbəkələrdən qoşulma cəhdləri dərhal bloklanır.\n"
            "6. Avtomatik Monitorinq və Bildirişlər: Sistem resursların (disk həcmi) tükənməməsi və çökməməsi üçün öz-özünə nəzarət edir. Kritik hədlərə çatdıqda və ya ehtiyat nüsxə (Backup) alındıqda məsul şəxslərə avtomatik E-poçt xəbərdarlıqları göndərilir.\n\n"
            "Sistemin kəsintisiz və təhlükəsiz işləməsi üçün yuxarıdakı təlimatlara ciddi riayət etməyiniz tələb olunur. İstənilən icazəsiz müdaxilə cəhdi kibertəhlükəsizlik insidenti kimi qeydə alınacaqdır. Texniki nasazlıq və ya şübhəli hərəkət müşahidə etdikdə dərhal Baş Administratora məlumat verin."
        )
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump({"dashboard_text": default_text}, f, ensure_ascii=False)
            
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, password FROM admin_users")
    admins = cur.fetchall()
    for admin in admins:
        pw = str(admin['password'])
        if not pw.startswith('$2'):
            safe_pw = pw[:72]
            hashed_pw = hash_password(safe_pw)
            cur.execute("UPDATE admin_users SET password = %s WHERE id = %s", (hashed_pw, admin['id']))
    cur.execute("ALTER TABLE ip_regions ADD COLUMN IF NOT EXISTS allow_all_regions BOOLEAN DEFAULT FALSE;")
    conn.commit()
    cur.close()
    conn.close()
    start_auto_sync_scheduler()
    start_storage_monitor()

# Təhlükəsizlik üçün statik cihaz açarı (ESP32 kodlarına da bunu yazacaqsınız)
HARDWARE_API_KEY = os.getenv("HARDWARE_API_KEY")

def verify_ip_access(request: Request):
    # 1. API Key Yoxlanışı (Cihazın kimliyi)
    api_key = request.headers.get("X-API-Key")
    if api_key != HARDWARE_API_KEY:
        log_system_action(None, "Təhlükəsizlik Xəbərdarlığı", f"Cihazdan yanlış API Key ilə müraciət cəhdi. İP: {request.headers.get('X-Real-IP')}", request.headers.get("X-Real-IP", "Bilinmir"))
        raise HTTPException(status_code=401, detail="TƏHLÜKƏSİZLİK XƏTASI: API Key yanlışdır və ya yoxdur!")

    # 2. İP Adres Yoxlanışı (Cihazın yeri)
    client_ip = request.headers.get("X-Real-IP", request.client.host)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM ip_regions WHERE ip_address = %s", (client_ip,))
    allowed = cur.fetchone()
    cur.close()
    conn.close()
    
    if not allowed:
        raise HTTPException(status_code=403, detail=f"TƏHLÜKƏSİZLİK XƏTASI: {client_ip} İP ünvanından giriş qadağandır. Cihaz qeydiyyatdan keçməyib!")
    
    return client_ip

@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.id, a.username, a.password, a.role, a.region_id, r.name as region_name, a.permissions 
        FROM admin_users a 
        LEFT JOIN regions r ON a.region_id = r.id 
        WHERE a.username = %s
    """, (username,))
    admin = cur.fetchone()
    cur.close()
    conn.close()
    
    safe_password = password[:72]
    
    if admin and verify_password(safe_password, admin['password']):
        log_system_action(admin['id'], "Sistemə Giriş", "Admin panelinə uğurla daxil oldu.", request.headers.get("X-Real-IP"))
        del admin['password']
        token_data = {
            "sub": admin['username'], "id": admin['id'], "role": admin['role'],
            "region_id": admin['region_id'], "permissions": admin['permissions']
        }
        access_token = create_access_token(token_data)
        return {"status": "success", "user": admin, "token": access_token}
    else:
        raise HTTPException(status_code=401, detail="İstifadəçi adı və parol yanlışdır!")

@app.get("/admins", dependencies=[Depends(verify_token)])
@app.get("/admins")
def get_admins(token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: Bu əməliyyat üçün səlahiyyətiniz yoxdur!")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.id, a.username, a.role, r.name as region_name 
        FROM admin_users a LEFT JOIN regions r ON a.region_id = r.id ORDER BY a.id DESC
    """)
    admins = cur.fetchall()
    cur.close()
    conn.close()
    return admins

@app.post("/admins")
def create_admin(request: Request, username: str = Form(...), password: str = Form(...), role: str = Form(...), region_name: str = Form(""), permissions: str = Form("{}"), creator_id: int = Form(...), token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="Admin yaratmağa icazəniz yoxdur!")
        
    # BEYNƏLXALQ PAROL STANDARTI (NIST & OWASP)
    if len(password) < 8 or not any(c.isupper() for c in password) or not any(c.islower() for c in password) or not any(c.isdigit() for c in password) or not any(not c.isalnum() for c in password):
        raise HTTPException(status_code=400, detail="Zəif Parol: Ən az 8 simvol, böyük/kiçik hərf, rəqəm və xüsusi simvol olmalıdır!")
    if username.lower() in password.lower():
        raise HTTPException(status_code=400, detail="Zəif Parol: Parolun içində istifadəçi adı (login) ola bilməz!")
    if any(password[i] == password[i+1] == password[i+2] for i in range(len(password)-2)):
        raise HTTPException(status_code=400, detail="Zəif Parol: Eyni simvol ardıcıl 3 dəfə təkrarlana bilməz (məs: aaa, 111)!")

    conn = get_db_connection()
    cur = conn.cursor()
    region_id = None
    if role in ['subadmin', 'manual'] and region_name.strip() != "":
        rn = region_name.strip().title()
        cur.execute("SELECT id FROM regions WHERE name = %s", (rn,))
        match = cur.fetchone()
        if not match: raise HTTPException(status_code=400, detail="Xəta: Belə bir zona yoxdur!")
        region_id = match['id']
    try:
        safe_password = password[:72]
        hashed_password = hash_password(safe_password)
        cur.execute("INSERT INTO admin_users (username, password, role, region_id, permissions) VALUES (%s, %s, %s, %s, %s)", (username, hashed_password, role, region_id, permissions))
        conn.commit()
        log_system_action(token_data['id'], "Admin Yaradıldı", f"Yeni admin yaradıldı: {username} (Rol: {role})", request.headers.get("X-Real-IP"))
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Bu istifadəçi adı onsuz da var!")
    finally:
        cur.close()
        conn.close()
    return {"status": "success"}

@app.delete("/admins/{admin_id}")
def delete_admin(admin_id: int, request: Request, token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: Bu əməliyyat üçün səlahiyyətiniz yoxdur!")
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Loq üçün adminin adını götürürük
    cur.execute("SELECT username FROM admin_users WHERE id = %s", (admin_id,))
    target_admin = cur.fetchone()
    target_name = target_admin['username'] if target_admin else f"ID:{admin_id}"
    
    if target_name == 'admin':
        raise HTTPException(status_code=403, detail="Əsas 'admin' istifadəçisi silinə bilməz!")

    cur.execute("DELETE FROM admin_users WHERE id = %s", (admin_id,))
    conn.commit()
    cur.close()
    conn.close()
    log_system_action(token_data['id'], "Admin Silindi", f"'{target_name}' adlı admin sistemdən silindi.", request.headers.get("X-Real-IP"))
    return {"status": "success"}

@app.put("/admins/{admin_id}")
def edit_admin(admin_id: int, request: Request, role: str = Form(...), region_name: str = Form(""), permissions: str = Form("{}"), token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: Bu əməliyyat üçün səlahiyyətiniz yoxdur!")
    conn = get_db_connection()
    cur = conn.cursor()
    region_id = None
    if role in ['subadmin', 'manual'] and region_name.strip() != "":
        rn = region_name.strip().title()
        cur.execute("SELECT id FROM regions WHERE name = %s", (rn,))
        match = cur.fetchone()
        if not match: raise HTTPException(status_code=400, detail="Xəta: Belə bir zona yoxdur!")
        region_id = match['id']
    
    # Loq üçün adminin adını götürürük
    cur.execute("SELECT username FROM admin_users WHERE id = %s", (admin_id,))
    target_admin = cur.fetchone()
    target_name = target_admin['username'] if target_admin else f"ID:{admin_id}"

    cur.execute("UPDATE admin_users SET role = %s, region_id = %s, permissions = %s WHERE id = %s", (role, region_id, permissions, admin_id))
    conn.commit()
    cur.close()
    conn.close()
    log_system_action(token_data['id'], "Admin Redaktə Edildi", f"'{target_name}' adlı adminin məlumatları və ya rolu yeniləndi.", request.headers.get("X-Real-IP"))
    return {"status": "success"}

@app.put("/admins/{admin_id}/password")
def change_password(admin_id: int, request: Request, old_password: str = Form(...), new_password: str = Form(...), token_data: dict = Depends(verify_token)):
    if token_data.get('id') != admin_id and token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: Siz yalnız öz parolunuzu dəyişə bilərsiniz!")
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Parolun içində istifadəçi adını yoxlamaq üçün bazadan 'username' də çəkilir
    cur.execute("SELECT id, username, password FROM admin_users WHERE id = %s", (admin_id,))
    admin = cur.fetchone()
    
    safe_old_password = old_password[:72]
    if not admin or not verify_password(safe_old_password, admin['password']):
        cur.close()
        conn.close()
        raise HTTPException(status_code=400, detail="Köhnə parol yanlışdır!")

    # BEYNƏLXALQ PAROL STANDARTI (NIST & OWASP)
    if len(new_password) < 8 or not any(c.isupper() for c in new_password) or not any(c.islower() for c in new_password) or not any(c.isdigit() for c in new_password) or not any(not c.isalnum() for c in new_password):
        cur.close()
        conn.close()
        raise HTTPException(status_code=400, detail="Zəif Parol: Ən az 8 simvol, böyük/kiçik hərf, rəqəm və xüsusi simvol olmalıdır!")
    if admin['username'].lower() in new_password.lower():
        cur.close()
        conn.close()
        raise HTTPException(status_code=400, detail="Zəif Parol: Parolun içində istifadəçi adı (login) ola bilməz!")
    if any(new_password[i] == new_password[i+1] == new_password[i+2] for i in range(len(new_password)-2)):
        cur.close()
        conn.close()
        raise HTTPException(status_code=400, detail="Zəif Parol: Eyni simvol ardıcıl 3 dəfə təkrarlana bilməz (məs: aaa, 111)!")
        
    safe_new_password = new_password[:72]
    hashed_new_password = hash_password(safe_new_password)
    cur.execute("UPDATE admin_users SET password = %s WHERE id = %s", (hashed_new_password, admin_id))
    conn.commit()
    cur.close()
    conn.close()
    log_system_action(token_data['id'], "Parol Yeniləndi", "Admin panelinə giriş parolu dəyişdirildi.", request.headers.get("X-Real-IP"))
    return {"status": "success"}

@app.get("/settings/dashboard", dependencies=[Depends(verify_token)])
def get_dash_text():
    try:
        with open(SETTINGS_FILE, "r") as f: return json.load(f)
    except:
        return {"dashboard_text": ""}

@app.post("/settings/dashboard")
def set_dash_text(request: Request, text: str = Form(...), token_data: dict = Depends(verify_token)):
    with open(SETTINGS_FILE, "w") as f: json.dump({"dashboard_text": text}, f)
    log_system_action(token_data['id'], "Məlumat Yeniləndi", "Ana səhifədəki sistem təlimatları dəyişdirildi.", request.headers.get("X-Real-IP"))
    return {"status": "success"}

@app.get("/stats", dependencies=[Depends(verify_token)])
def get_stats():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) as count FROM users")
    users_count = cur.fetchone()['count']
    cur.execute("SELECT COUNT(*) as count FROM access_logs")
    logs_count = cur.fetchone()['count']
    cur.close()
    conn.close()
    return {"users": users_count, "logs": logs_count}

@app.get("/regions", dependencies=[Depends(verify_token)])
def get_regions():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM regions ORDER BY name")
    regions = cur.fetchall()
    cur.close()
    conn.close()
    return regions

@app.get("/users")
def get_users(token_data: dict = Depends(verify_token)):
    conn = get_db_connection()
    cur = conn.cursor()
    role = token_data.get('role')
    perms = token_data.get('permissions', {})
    if isinstance(perms, str):
        try: perms = json.loads(perms)
        except: perms = {}
        
    base_query = """
        SELECT u.id, u.first_name, u.last_name, u.father_name, u.qr_id, u.region_id, r.name as region_name,
        TO_CHAR(u.created_at + INTERVAL '4 hours', 'DD Mon YYYY, HH24:MI') as date, f.image_path
        FROM users u 
        LEFT JOIN face_embeddings f ON u.id = f.user_id 
        LEFT JOIN regions r ON u.region_id = r.id
    """
    if role == 'superadmin' or (role == 'manual' and perms.get('view_all_regions')):
        cur.execute(base_query + " ORDER BY u.id DESC")
    else:
        cur.execute(base_query + " WHERE u.region_id = %s ORDER BY u.id DESC", (token_data.get('region_id'),))
    users = cur.fetchall()
    cur.close()
    conn.close()
    for u in users:
        if u['image_path']: u['image_url'] = f"/faces/{u['image_path'].split('/')[-1]}"
    return users

@app.delete("/users/{user_id}")
def delete_user(user_id: int, request: Request, token_data: dict = Depends(verify_token)):
    role = token_data.get('role')
    perms = token_data.get('permissions', {})
    if isinstance(perms, str):
        try: perms = json.loads(perms)
        except: perms = {}
    if role != 'superadmin' and not (role == 'manual' and perms.get('delete_data')):
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: İstifadəçini silmək hüququnuz yoxdur!")
        
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM face_embeddings WHERE user_id = %s", (user_id,))
    cur.execute("DELETE FROM access_logs WHERE user_id = %s", (user_id,))
    cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
    conn.commit()
    cur.close()
    conn.close()
    log_system_action(token_data['id'], "İstifadəçi Silindi", f"İstifadəçi bazadan silindi (ID: {user_id}).", request.headers.get("X-Real-IP"))
    return {"status": "success"}

@app.put("/users/{user_id}")
async def edit_user(
    user_id: int, request: Request, first_name: str = Form(""), last_name: str = Form(""),
    father_name: str = Form(""), qr_id: str = Form(""), region_name: str = Form(""),
    file: Optional[UploadFile] = File(None),
    token_data: dict = Depends(verify_token)
):
    role = token_data.get('role')
    perms = token_data.get('permissions', {})
    if isinstance(perms, str):
        try: perms = json.loads(perms)
        except: perms = {}
    if role == 'manual' and not perms.get('manage_users'):
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: İstifadəçi redaktə etmək hüququnuz yoxdur!")
        
    conn = get_db_connection()
    cur = conn.cursor()
    region_id = None
    
    # Subadmin yalnız öz regionuna aid düzəliş edə bilər
    if role == 'subadmin':
        region_id = token_data.get('region_id')
    elif region_name.strip() != "":
        rn = region_name.strip().title()
        cur.execute("SELECT id FROM regions WHERE name = %s", (rn,))
        match = cur.fetchone()
        if not match: raise HTTPException(status_code=400, detail="Xəta: Belə bir zona yoxdur!")
        region_id = match['id']
        
    # Əgər redaktə zamanı yeni şəkil yüklənibsə
    if file and file.filename:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        faces = face_app.get(img)
        
        if len(faces) == 0:
            raise HTTPException(status_code=400, detail="Üz tapılmadı! Zəhmət olmasa içində aydın üz olan şəkil yükləyin.")
        if len(faces) > 1:
            raise HTTPException(status_code=400, detail="Şəkildə yalnız 1 üz olmalıdır!")
            
        embedding = faces[0].embedding.tolist()
        file_path = f"/app/storage/faces/{first_name}_{int(time.time())}.jpg"
        cv2.imwrite(file_path, img)
        
        # Yoxlayırıq: Bu adamın əvvəldən bazada şəkli vardımı?
        cur.execute("SELECT id FROM face_embeddings WHERE user_id = %s", (user_id,))
        if cur.fetchone():
            # Vardısa, köhnə xəritəni yeniləyirik
            cur.execute("UPDATE face_embeddings SET embedding = %s, image_path = %s WHERE user_id = %s", 
                        (embedding, file_path, user_id))
        else:
            # Yox idisə (məsələn Mərkəzi API-dən şəkilsiz gəlibsə), yeni sətir yaradırıq
            cur.execute("INSERT INTO face_embeddings (user_id, embedding, image_path) VALUES (%s, %s, %s)", 
                        (user_id, embedding, file_path))

    actual_qr = qr_id if qr_id.strip() != "" else None
    cur.execute("UPDATE users SET first_name = %s, last_name = %s, father_name = %s, qr_id = %s, region_id = %s WHERE id = %s",
        (first_name, last_name, father_name, actual_qr, region_id, user_id))
        
    conn.commit()
    cur.close()
    conn.close()
    log_system_action(token_data['id'], "İstifadəçi Redaktə Edildi", f"{first_name} {last_name} məlumatları yeniləndi.", request.headers.get("X-Real-IP"))
    return {"status": "success"}

@app.get("/logs")
def get_logs(token_data: dict = Depends(verify_token)):
    conn = get_db_connection()
    cur = conn.cursor()
    role = token_data.get('role')
    perms = token_data.get('permissions', {})
    if isinstance(perms, str):
        try: perms = json.loads(perms)
        except: perms = {}

    base_query = """
       SELECT l.id, l.status, TO_CHAR(l.created_at + INTERVAL '4 hours', 'HH24:MI (DD Mon)') as time,
               u.first_name, u.last_name, u.qr_id, l.captured_image, r.name as region_name, l.cargo_barcode
        FROM access_logs l 
        JOIN users u ON l.user_id = u.id 
        LEFT JOIN regions r ON u.region_id = r.id
    """
    if role == 'superadmin' or (role == 'manual' and perms.get('view_all_regions')):
        cur.execute(base_query + " ORDER BY l.id DESC LIMIT 100")
    else:
        cur.execute(base_query + " WHERE u.region_id = %s ORDER BY l.id DESC LIMIT 100", (token_data.get('region_id'),))
    logs = cur.fetchall()
    cur.close()
    conn.close()
    for l in logs:
        if l['captured_image']: l['image_url'] = f"/faces/{l['captured_image'].split('/')[-1]}"
        else: l['image_url'] = None
    return logs

@app.post("/register")
async def register_user(
    request: Request,
    first_name: str = Form(""), last_name: str = Form(""), father_name: str = Form(""),
    qr_id: str = Form(""), region_name: str = Form(""), file: UploadFile = File(...),
    token_data: dict = Depends(verify_token)
):
    role = token_data.get('role')
    perms = token_data.get('permissions', {})
    if isinstance(perms, str):
        try: perms = json.loads(perms)
        except: perms = {}
    if role == 'manual' and not perms.get('manage_users'):
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: İstifadəçi yaratmaq hüququnuz yoxdur!")
        
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    faces = face_app.get(img)
    if len(faces) == 0: raise HTTPException(status_code=400, detail="Üz tapılmadı!")
    if len(faces) > 1: raise HTTPException(status_code=400, detail="Şəkildə yalnız 1 üz olmalıdır!")
    embedding = faces[0].embedding.tolist()
    file_path = f"/app/storage/faces/{first_name}_{int(time.time())}.jpg"
    cv2.imwrite(file_path, img)

    conn = get_db_connection()
    cur = conn.cursor()
    region_id = None
    
    # Subadmin yalnız öz regionuna qeydiyyat edə bilər
    if role == 'subadmin':
        region_id = token_data.get('region_id')
    elif region_name.strip() != "":
        rn = region_name.strip().title()
        cur.execute("SELECT id FROM regions WHERE name = %s", (rn,))
        match = cur.fetchone()
        if not match: raise HTTPException(status_code=400, detail="Xəta: Belə bir zona yoxdur!")
        region_id = match['id']
        
    actual_qr = qr_id if qr_id.strip() != "" else None
    cur.execute("INSERT INTO users (first_name, last_name, father_name, qr_id, region_id) VALUES (%s, %s, %s, %s, %s) RETURNING id", 
        (first_name, last_name, father_name, actual_qr, region_id))
    user_id = cur.fetchone()['id']
    cur.execute("INSERT INTO face_embeddings (user_id, embedding, image_path) VALUES (%s, %s, %s)", (user_id, embedding, file_path))
    conn.commit()
    cur.close()
    conn.close()
    log_system_action(token_data['id'], "İstifadəçi Yaradıldı", f"Yeni üz profili əlavə edildi: {first_name} {last_name}.", request.headers.get("X-Real-IP"))
    return {"status": "success"}

@app.post("/recognize")
async def recognize_face(request: Request, file: UploadFile = File(...)):
    client_ip = verify_ip_access(request)

    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    log_filename = f"log_{int(time.time())}.jpg"
    log_filepath = f"/app/storage/faces/{log_filename}"
    cv2.imwrite(log_filepath, img)

    faces = face_app.get(img)
    if len(faces) == 0: 
        return {"status": "success", "faces": []}
        
    # --- NÖQTƏ ATIŞI: Kadrda çox adam olsa da, yalnız sahəsi ən böyük (kameraya ən yaxın) olanı saxlayırıq ---
    main_face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
    faces = [main_face]  # Siyahını 1 nəfərə endirdik. Aşağıdakı "for" dövrü yalnız bu adamı görəcək!
    
    conn = get_db_connection()
    cur = conn.cursor()

    # CİHAZIN HANSI REGİONA AİD OLDUĞUNU VƏ TEST (BÜTÜN REGİONLAR) İCAZƏSİNİ TAPIRIQ
    cur.execute("SELECT region_id, COALESCE(allow_all_regions, FALSE) as allow_all FROM ip_regions WHERE ip_address = %s", (client_ip,))
    device_region_row = cur.fetchone()
    device_region_id = device_region_row['region_id'] if device_region_row else None
    allow_all_regions = device_region_row['allow_all'] if device_region_row else False
    
    results = []
    
    # --- Kadrda çox adam varsa, kameraya ən yaxın (sahəsi ən böyük) olan üzü seçirik ---
    main_face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
    
    embedding = main_face.embedding.tolist()
    bbox = [int(b) for b in main_face.bbox]
    
    is_live, spoof_reason = check_liveness(img, bbox)
    
    # ƏGƏR İP-DƏ "BÜTÜN REGİONLAR" QUŞU VARSA HAMISINI, YOXDURSA YALNIZ ÖZ ZONASINI AXTARIRIQ
    if allow_all_regions:
        cur.execute("""
            SELECT u.id, u.first_name, u.last_name, u.qr_id, (1 - (fe.embedding <=> %s::vector)) as similarity
            FROM face_embeddings fe JOIN users u ON fe.user_id = u.id
            WHERE (1 - (fe.embedding <=> %s::vector)) > 0.4
            ORDER BY similarity DESC LIMIT 1
        """, (embedding, embedding))
    else:
        cur.execute("""
            SELECT u.id, u.first_name, u.last_name, u.qr_id, (1 - (fe.embedding <=> %s::vector)) as similarity
            FROM face_embeddings fe JOIN users u ON fe.user_id = u.id
            WHERE (1 - (fe.embedding <=> %s::vector)) > 0.4 AND u.region_id = %s
            ORDER BY similarity DESC LIMIT 1
        """, (embedding, embedding, device_region_id))
    
    match = cur.fetchone()
    
    if match:
        # 500 XƏTASININ HƏLLİ: DB obyektini JSON-un anlaya biləcəyi normal dict formasına çeviririk
        user_data = dict(match)
        similarity = round(user_data['similarity'] * 100)
        
        if not is_live:
            cur.execute("INSERT INTO access_logs (user_id, status, captured_image) VALUES (%s, %s, %s) RETURNING id", (user_data['id'], f'Qadağan ({spoof_reason})', log_filepath))
            log_id = cur.fetchone()['id']
            conn.commit()
            results.append({"match": False, "bbox": bbox, "message": f"SAXTA ÜZ! ({spoof_reason})", "user": user_data, "log_id": log_id, "similarity": similarity})
        else:
            cur.execute("INSERT INTO access_logs (user_id, status, captured_image) VALUES (%s, %s, %s) RETURNING id", (user_data['id'], 'Üz Təsdiqləndi - Yük Gözlənilir', log_filepath))
            log_id = cur.fetchone()['id']
            conn.commit()
            results.append({"match": True, "user": user_data, "bbox": bbox, "log_id": log_id, "similarity": similarity})
    else:
        # Tanınmayan şəxs üçün bazaya loq atırıq ki, UI-da (Canlı İzləmədə) görünsün
        cur.execute("INSERT INTO access_logs (user_id, status, captured_image) VALUES (NULL, %s, %s) RETURNING id", ('Tanınmadı', log_filepath))
        conn.commit()
        results.append({"match": False, "bbox": bbox, "message": "Tanınmadı"})
            
    cur.close()
    conn.close()
    return {"status": "success", "faces": results}

@app.post("/log_cargo")
def log_cargo(request: Request, log_id: int = Form(...), cargo_barcode: str = Form(...)):
    # 1. Əsl İP-ni alırıq və təhlükəsizliyi yoxlayırıq
    client_ip = verify_ip_access(request)
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 2. İP-yə uyğun regionu tapırıq
    cur.execute("SELECT region_id FROM ip_regions WHERE ip_address = %s", (client_ip,))
    region_match = cur.fetchone()
    region_id = region_match['region_id'] if region_match else None
    
    # 3. Yük məlumatını və regionu loqa yazırıq (::integer SQL xətasının qarşısını alır)
    cur.execute("""
        UPDATE access_logs 
        SET cargo_barcode = %s, status = %s, region_id = COALESCE(region_id, %s::integer)
        WHERE id = %s
    """, (cargo_barcode, 'Yük Keçidi Uğurlu', region_id, log_id))
    
    conn.commit()
    cur.close()
    conn.close()
    
    return {"status": "success", "message": "Barkod şəkilli loqa əlavə edildi", "ip": client_ip}

@app.get("/ip_regions")
def get_ip_regions(token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT i.id, i.ip_address, i.region_id, COALESCE(r.name, 'Təyin edilməyib') as region_name, COALESCE(i.allow_all_regions, FALSE) as allow_all_regions FROM ip_regions i LEFT JOIN regions r ON i.region_id = r.id ORDER BY i.id DESC")
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

@app.post("/ip_regions")
def add_ip_region(request: Request, ip_address: str = Form(...), region_id: int = Form(...), allow_all_regions: bool = Form(False), token_data: dict = Depends(verify_token)):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO ip_regions (ip_address, region_id, allow_all_regions) VALUES (%s, %s, %s)", (ip_address, region_id, allow_all_regions))
        conn.commit()
        log_system_action(token_data['id'], "Cihaz Əlavə Edildi", f"Sistemə yeni cihaz IP ünvanı ({ip_address}) qoşuldu.", request.headers.get("X-Real-IP"))
    except:
        conn.rollback()
    finally:
        cur.close()
        conn.close()
    return {"status": "success"}

@app.put("/ip_regions/{ip_id}/toggle_all")
def toggle_ip_all_regions(ip_id: int, request: Request, allow_all: bool = Form(...), token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE ip_regions SET allow_all_regions = %s WHERE id = %s", (allow_all, ip_id))
    conn.commit()
    cur.close()
    conn.close()
    return {"status": "success"}

@app.put("/ip_regions/{ip_id}/region")
def update_ip_region(ip_id: int, request: Request, region_id: int = Form(...), token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE ip_regions SET region_id = %s WHERE id = %s", (region_id, ip_id))
    conn.commit()
    cur.close()
    conn.close()
    log_system_action(token_data['id'], "Cihaz Regionu Yeniləndi", f"İP ID: {ip_id} yeni Region ID: {region_id} ilə bağlandı.", request.headers.get("X-Real-IP"))
    return {"status": "success"}

@app.delete("/ip_regions/{ip_id}")
def delete_ip_region(ip_id: int, request: Request, token_data: dict = Depends(verify_token)):
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Loq üçün IP adresini götürürük
    cur.execute("SELECT ip_address FROM ip_regions WHERE id = %s", (ip_id,))
    target_ip = cur.fetchone()
    ip_name = target_ip['ip_address'] if target_ip else f"ID:{ip_id}"

    cur.execute("DELETE FROM ip_regions WHERE id = %s", (ip_id,))
    conn.commit()
    cur.close()
    conn.close()
    log_system_action(token_data['id'], "Cihaz Silindi", f"'{ip_name}' IP ünvanlı cihaz şəbəkədən uzaqlaşdırıldı.", request.headers.get("X-Real-IP"))
    return {"status": "success"}

@app.get("/export/logs")
def export_logs(
    request: Request, 
    start_date: Optional[str] = None, 
    end_date: Optional[str] = None, 
    search: Optional[str] = None,
    token: Optional[str] = None
):
    admin_id = None
    
    # 1. Əvvəlcə URL-dən gələn tokeni yoxlayırıq (?token=...)
    if token:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            admin_id = payload.get("id")
        except:
            pass
            
    # 2. Əgər URL-də yoxdursa, Header-dəki Bearer tokeni yoxlayırıq
    if not admin_id:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            try:
                t = auth_header.split(" ")[1]
                payload = jwt.decode(t, SECRET_KEY, algorithms=[ALGORITHM])
                admin_id = payload.get("id")
            except:
                pass

    if not admin_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
        
    role = payload.get("role")
    perms = payload.get("permissions", {})
    if isinstance(perms, str):
        try: perms = json.loads(perms)
        except: perms = {}
    if role != 'superadmin' and not (role == 'manual' and perms.get('export_excel')):
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: Excel hesabatı yükləmək hüququnuz yoxdur!")

    conn = get_db_connection()
    cur = conn.cursor()
    
    query = """
        SELECT l.id, u.first_name, u.last_name, u.qr_id, r.name as region_name, l.status, l.cargo_barcode,
               TO_CHAR(l.created_at + INTERVAL '4 hours', 'YYYY-MM-DD HH24:MI') as date
        FROM access_logs l 
        JOIN users u ON l.user_id = u.id 
        LEFT JOIN regions r ON l.region_id = r.id
        WHERE 1=1
    """
    params = []
    
    if start_date:
        query += " AND l.created_at >= %s"
        params.append(start_date)
    if end_date:
        query += " AND l.created_at <= %s"
        params.append(end_date + " 23:59:59")
    if search:
        query += " AND (u.first_name ILIKE %s OR u.last_name ILIKE %s OR u.qr_id ILIKE %s OR l.cargo_barcode ILIKE %s)"
        s_term = f"%{search}%"
        params.extend([s_term, s_term, s_term, s_term])
        
    query += " ORDER BY l.id DESC"
    
    cur.execute(query, tuple(params))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    wb = Workbook()
    ws = wb.active
    ws.title = "Keçid Loqları"
    
    headers = ["Sıra Nömrəsi", "İşçi ID (QR)", "Ad", "Soyad", "Region", "Status", "Yük Barkodu", "Tarix və Saat"]
    ws.append(headers)
    
    header_fill = PatternFill(start_color="1E40AF", end_color="1E40AF", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
        ws.column_dimensions[cell.column_letter].width = 22

    for r in rows:
        ws.append([r['id'], r['qr_id'], r['first_name'], r['last_name'], r['region_name'], r['status'], r['cargo_barcode'], r['date']])
        
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    # Audit loquna yazırıq
    log_system_action(admin_id, "Hesabat Çıxarıldı", "Sistemdən keçid loqlarının Excel hesabatı yükləndi.", request.headers.get("X-Real-IP"))
    
    response_headers = {"Content-Disposition": "attachment; filename=kecidler_hesabat.xlsx"}
    return StreamingResponse(output, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers=response_headers)

@app.delete("/cleanup/logs")
def cleanup_old_logs(
    request: Request, 
    start_date: Optional[str] = None, 
    end_date: Optional[str] = None, 
    token_data: dict = Depends(verify_token)
):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: Yalnız Superadminlər edə bilər!")
        
    conn = get_db_connection()
    cur = conn.cursor()
    
    query_conditions = []
    params = []
    
    if start_date:
        query_conditions.append("created_at >= %s")
        params.append(start_date)
    if end_date:
        query_conditions.append("created_at <= %s")
        params.append(end_date + " 23:59:59")
        
    where_clause = " AND ".join(query_conditions) if query_conditions else "1=1"
    
    # 1. Əvvəlcə silinəcək fiziki şəkillərin yollarını bazadan tapırıq
    cur.execute(f"SELECT captured_image FROM access_logs WHERE {where_clause} AND captured_image IS NOT NULL", tuple(params))
    images_to_delete = cur.fetchall()
    
    # 2. Bazadan keçid qeydlərini silirik
    cur.execute(f"DELETE FROM access_logs WHERE {where_clause}", tuple(params))
    deleted_count = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    
    # 3. Tapılan şəkilləri serverin Hard Diskindən fiziki olaraq silirik (yaddaş boşalsın deyə)
    for img in images_to_delete:
        file_path = img['captured_image']
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass
                
    log_msg = f"{start_date or 'Əvvəldən'} - {end_date or 'İndiyədək'} aralığındakı {deleted_count} keçid və şəkil silindi."
    log_system_action(token_data['id'], "Loqlar Təmizləndi", log_msg, request.headers.get("X-Real-IP"))
    
    return {"status": "success", "message": log_msg}
    
@app.get("/audit_logs")
def get_audit_logs(token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.id, a.username as admin_name, s.action, s.details, s.ip_address, 
               TO_CHAR(s.created_at + INTERVAL '4 hours', 'DD Mon YYYY, HH24:MI') as time
        FROM system_audit_logs s
        LEFT JOIN admin_users a ON s.admin_id = a.id
        ORDER BY s.id DESC LIMIT 200
    """)
    logs = cur.fetchall()
    cur.close()
    conn.close()
    return logs

@app.get("/export/audit_logs")
def export_audit_logs(
    request: Request, 
    start_date: Optional[str] = None, 
    end_date: Optional[str] = None, 
    search: Optional[str] = None,
    token: Optional[str] = None
):
    admin_id = None
    if token:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            admin_id = payload.get("id")
        except: pass
    if not admin_id:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            try:
                t = auth_header.split(" ")[1]
                payload = jwt.decode(t, SECRET_KEY, algorithms=[ALGORITHM])
                admin_id = payload.get("id")
            except: pass

    if not admin_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
        
    role = payload.get("role")
    if role != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: Yalnız Superadminlər edə bilər!")

    conn = get_db_connection()
    cur = conn.cursor()
    
    query = """
        SELECT s.id, a.username as admin_name, s.action, s.details, s.ip_address, 
               TO_CHAR(s.created_at + INTERVAL '4 hours', 'YYYY-MM-DD HH24:MI') as time
        FROM system_audit_logs s
        LEFT JOIN admin_users a ON s.admin_id = a.id
        WHERE 1=1
    """
    params = []
    
    if start_date:
        query += " AND s.created_at >= %s"
        params.append(start_date)
    if end_date:
        query += " AND s.created_at <= %s"
        params.append(end_date + " 23:59:59")
    if search:
        query += " AND (a.username ILIKE %s OR s.action ILIKE %s OR s.details ILIKE %s OR s.ip_address ILIKE %s)"
        s_term = f"%{search}%"
        params.extend([s_term, s_term, s_term, s_term])
        
    query += " ORDER BY s.id DESC"
    cur.execute(query, tuple(params))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    wb = Workbook()
    ws = wb.active
    ws.title = "Sistem Jurnalı"
    headers = ["Sıra Nömrəsi", "Tarix və Saat", "Admin", "Əməliyyat", "Detallar", "IP Adres"]
    ws.append(headers)
    
    header_fill = PatternFill(start_color="1E40AF", end_color="1E40AF", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
        ws.column_dimensions[cell.column_letter].width = 25

    for r in rows:
        ws.append([r['id'], r['time'], r['admin_name'] or "Sistem", r['action'], r['details'], r['ip_address']])
        
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    log_system_action(admin_id, "Hesabat Çıxarıldı", "Sistem jurnalının (Audit) Excel hesabatı yükləndi.", request.headers.get("X-Real-IP"))
    response_headers = {"Content-Disposition": "attachment; filename=audit_jurnali.xlsx"}
    return StreamingResponse(output, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers=response_headers)

@app.post("/regions")
def add_region(request: Request, name: str = Form(...), region_id: Optional[str] = Form(None), token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: Bu əməliyyat üçün səlahiyyətiniz yoxdur!")
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        if region_id and region_id.strip():
            cur.execute("INSERT INTO regions (id, name) VALUES (%s, %s) ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name", (int(region_id), name.strip().title()))
            cur.execute("SELECT setval(pg_get_serial_sequence('regions', 'id'), coalesce(max(id), 1), max(id) IS NOT null) FROM regions;")
        else:
            cur.execute("INSERT INTO regions (name) VALUES (%s) ON CONFLICT DO NOTHING", (name.strip().title(),))
        conn.commit()
        log_system_action(token_data['id'], "Zona Əlavə Edildi", f"Yeni zona: {name}", request.headers.get("X-Real-IP"))
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Xəta: Bu ad artıq başqa ID altında mövcuddur!")
    finally:
        cur.close()
        conn.close()
    return {"status": "success"}

@app.post("/regions/excel")
async def upload_regions_excel(request: Request, file: UploadFile = File(...), token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    
    contents = await file.read()
    try:
        wb = load_workbook(filename=io.BytesIO(contents), data_only=True)
        ws = wb.active
    except Exception:
        raise HTTPException(status_code=400, detail="Fayl düzgün Excel formatında deyil!")

    conn = get_db_connection()
    cur = conn.cursor()
    count = 0
    skipped = 0
    try:
        # Excel-də 2-ci sətirdən başlayaraq oxuyur
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row[0] or not row[1]: continue
            
            region_id = int(row[0])
            region_name = str(row[1]).strip().title()
            
            try:
                # Hər bir sətir üçün xüsusi yaddaş nöqtəsi (Savepoint) yaradırıq
                cur.execute("SAVEPOINT excel_row")
                
                # Eyni ID varsa adını yeniləyir, yoxdursa yenisini yaradır
                cur.execute("""
                    INSERT INTO regions (id, name) VALUES (%s, %s)
                    ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name
                """, (region_id, region_name))
                
                # Problem olmadısa yaddaş nöqtəsini təsdiqləyib növbəti sətrə keçirik
                cur.execute("RELEASE SAVEPOINT excel_row")
                count += 1
            except Exception as e:
                # Əgər ad təkrarlanması (unique constraint) və ya başqa xəta olarsa,
                # BÜTÜN EXCELİ LƏĞV ETMİRİK! Yalnız bu xətalı sətri ötürürük.
                cur.execute("ROLLBACK TO SAVEPOINT excel_row")
                skipped += 1
                continue
        
        # ƏN KRİTİK HİSSƏ: Gələcəkdə "əllə" əlavə edərkən ID toqquşmaması üçün bazanın yaddaşını son nömrəyə çəkirik
        cur.execute("SELECT setval(pg_get_serial_sequence('regions', 'id'), coalesce(max(id), 1), max(id) IS NOT null) FROM regions;")
        conn.commit()
        log_system_action(token_data['id'], "Regionlar Excel-dən Yükləndi", f"{count} zona yükləndi, {skipped} toqquşan zona ötürüldü.", request.headers.get("X-Real-IP"))
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Sistem xətası baş verdi: {str(e)}")
    finally:
        cur.close()
        conn.close()
        
    return {"status": "success", "message": f"{count} zona uğurla yükləndi! ({skipped} ədəd təkrarlanan/toqquşan zona isə avtomatik ötürüldü)"}

@app.put("/regions/{region_id}")
def edit_region(region_id: int, request: Request, name: str = Form(...), new_id: Optional[str] = Form(None), token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        if new_id and new_id.strip() and int(new_id) != region_id:
            cur.execute("UPDATE regions SET id = %s, name = %s WHERE id = %s", (int(new_id), name.strip().title(), region_id))
        else:
            cur.execute("UPDATE regions SET name = %s WHERE id = %s", (name.strip().title(), region_id))
        conn.commit()
        log_system_action(token_data['id'], "Zona Redaktə Edildi", f"Zona yeniləndi: {name}", request.headers.get("X-Real-IP"))
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Xəta: Bu ad və ya ID artıq başqa zonada istifadə olunur, yaxud bu zona istifadədə olduğu üçün ID-si dəyişdirilə bilməz!")
    finally:
        cur.close()
        conn.close()
    return {"status": "success"}

@app.delete("/regions/all")
def delete_all_regions(request: Request, token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # İstifadəçi, admin, loq və İP-ləri silmədən köhnə zona bağlarını ayırırıq
        cur.execute("UPDATE users SET region_id = NULL")
        cur.execute("UPDATE admin_users SET region_id = NULL")
        cur.execute("UPDATE access_logs SET region_id = NULL")
        cur.execute("UPDATE ip_regions SET region_id = NULL")
        cur.execute("DELETE FROM regions")
        deleted_count = cur.rowcount
        conn.commit()
        log_system_action(token_data['id'], "Bütün Zonalar Silindi", f"Cəmi {deleted_count} zona toplu şəkildə silindi.", request.headers.get("X-Real-IP"))
        return {"status": "success", "message": f"Bütün zonalar ({deleted_count} ədəd) uğurla silindi!"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Silinmə xətası: {str(e)}")
    finally:
        cur.close()
        conn.close()

@app.post("/regions/xml")
async def upload_regions_xml(request: Request, file: UploadFile = File(...), token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    contents = await file.read()
    try:
        root = ET.fromstring(contents)
    except Exception:
        raise HTTPException(status_code=400, detail="Fayl düzgün XML formatında deyil!")

    conn = get_db_connection()
    cur = conn.cursor()
    count = 0
    try:
        for elem in root.findall("element"):
            code_el = elem.find("code")
            name_el = elem.find("name")
            if code_el is None or name_el is None or not code_el.text or not name_el.text:
                continue

            code_str = code_el.text.strip()
            region_id = int(code_str)
            region_name = name_el.text.strip()

            try:
                cur.execute("SAVEPOINT xml_row")
                cur.execute("""
                    INSERT INTO regions (id, name) VALUES (%s, %s)
                    ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name
                """, (region_id, region_name))
                cur.execute("RELEASE SAVEPOINT xml_row")
                count += 1
            except Exception:
                # Eyni ad başqa kodda varsa (məs: 17004, 14010), sonuna kodu artırıb yazırıq
                cur.execute("ROLLBACK TO SAVEPOINT xml_row")
                cur.execute("SAVEPOINT xml_row_alt")
                cur.execute("""
                    INSERT INTO regions (id, name) VALUES (%s, %s)
                    ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name
                """, (region_id, f"{region_name} ({code_str})"))
                cur.execute("RELEASE SAVEPOINT xml_row_alt")
                count += 1

        cur.execute("SELECT setval(pg_get_serial_sequence('regions', 'id'), coalesce(max(id), 1), max(id) IS NOT null) FROM regions;")
        conn.commit()
        log_system_action(token_data['id'], "Regionlar XML-dən Yükləndi", f"XML faylından {count} zona yükləndi.", request.headers.get("X-Real-IP"))
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"XML yükləmə xətası: {str(e)}")
    finally:
        cur.close()
        conn.close()

    return {"status": "success", "message": f"XML-dən {count} zona uğurla yükləndi!"}

@app.delete("/regions/{region_id}")
def delete_region(region_id: int, request: Request, token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi: Bu əməliyyat üçün səlahiyyətiniz yoxdur!")
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM regions WHERE id = %s", (region_id,))
        conn.commit()
        log_system_action(token_data['id'], "Zona Silindi", f"ID: {region_id} olan zona silindi.", request.headers.get("X-Real-IP"))
    except Exception:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Bu zona istifadədədir! Əvvəlcə ona bağlı olan istifadəçi və cihazları silin.")
    finally:
        cur.close()
        conn.close()
    return {"status": "success"}

SYNC_STATUS_FILE = "/app/storage/sync_status.json"
SYNC_CONFIG_FILE = "/app/storage/sync_config.json"

sync_progress = {
    "is_running": False,
    "total_regions": 0,
    "completed_regions": 0,
    "percent": 0,
    "current_region": "",
    "added": 0,
    "updated_images": 0,
    "skipped": 0,
    "no_image_count": 0,
    "logs": [],
    "completed_region_ids": [],
    "last_run": "Hələ işləməyib"
}

def load_sync_files():
    global sync_progress
    if os.path.exists(SYNC_STATUS_FILE):
        try:
            with open(SYNC_STATUS_FILE, "r") as f:
                saved = json.load(f)
                saved["is_running"] = False
                sync_progress.update(saved)
        except: pass

def save_sync_status():
    try:
        with open(SYNC_STATUS_FILE, "w") as f:
            json.dump(sync_progress, f)
    except: pass

def get_sync_config():
    default_cfg = {"enabled": False, "time": "04:00", "interval_days": 1, "last_auto_date": ""}
    if os.path.exists(SYNC_CONFIG_FILE):
        try:
            with open(SYNC_CONFIG_FILE, "r") as f:
                default_cfg.update(json.load(f))
        except: pass
    return default_cfg

def save_sync_config_file(cfg):
    with open(SYNC_CONFIG_FILE, "w") as f:
        json.dump(cfg, f)

def add_sync_log(msg: str):
    now_str = (datetime.utcnow() + timedelta(hours=4)).strftime("%H:%M:%S")
    sync_progress["logs"].insert(0, f"[{now_str}] {msg}")
    sync_progress["logs"] = sync_progress["logs"][:60]
    save_sync_status()

def run_sync_background(admin_id: int, ip_addr: str, reset_completed: bool = False):
    global sync_progress
    if sync_progress["is_running"]:
        return
    sync_progress["is_running"] = True
    sync_progress["added"] = 0
    sync_progress["updated_images"] = 0
    sync_progress["skipped"] = 0
    sync_progress["no_image_count"] = 0
    sync_progress["logs"] = []

    if reset_completed:
        sync_progress["completed_region_ids"] = []

    url = "http://localhost:8080/DataExchange.asmx"
    headers = {
        "Content-Type": "text/xml; charset=utf-8",
        "SOAPAction": '"www.rts.com/GetInspectorsData"'
    }

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name FROM regions ORDER BY id")
        all_regions = cur.fetchall()

        sync_progress["total_regions"] = len(all_regions)
        completed_ids = set(sync_progress.get("completed_region_ids", []))
        
        if len(completed_ids) >= len(all_regions):
            completed_ids = set()
            sync_progress["completed_region_ids"] = []

        sync_progress["completed_regions"] = len(completed_ids)
        processed_emp_ids = set()
        add_sync_log(f"🚀 Sinxronizasiya başladı. Cəmi {len(all_regions)} region yoxlanılacaq.")

        for region in all_regions:
            r_id = region['id']
            r_name = region['name']

            if r_id in completed_ids:
                continue

            sync_progress["current_region"] = f"{r_name} (ID: {r_id})"
            sync_progress["percent"] = int((sync_progress["completed_regions"] / max(1, len(all_regions))) * 100)
            save_sync_status()

            body = f"""<?xml version="1.0" encoding="utf-8"?>
            <soap:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
                <soap:Body>
                    <GetInspectorsData xmlns="www.rts.com">
                        <Firm>{r_id}</Firm>
                    </GetInspectorsData>
                </soap:Body>
            </soap:Envelope>"""

            success_fetch = False
            for attempt in range(1, 4):
                try:
                    req = urllib.request.Request(url, data=body.encode('utf-8'), headers=headers)
                    response = urllib.request.urlopen(req, timeout=90)
                    context = ET.iterparse(response, events=("end",))

                    reg_added = 0
                    reg_updated = 0

                    for event, elem in context:
                        if elem.tag.endswith('Table'):
                            emp_id = ""
                            surname = ""
                            name = ""
                            image_b64 = ""
                            firm_main = ""

                            for child in elem:
                                if child.tag.endswith('ID') and child.text: emp_id = child.text.strip()
                                elif child.tag.endswith('SURNAME') and child.text: surname = child.text.strip()
                                elif child.tag.endswith('NAME') and child.text: name = child.text.strip()
                                elif child.tag.endswith('IMAGE') and child.text: image_b64 = child.text.strip()
                                elif child.tag.endswith('FIRM_MAIN') and child.text: firm_main = child.text.strip()

                            if not emp_id or emp_id in processed_emp_ids:
                                elem.clear()
                                continue
                            processed_emp_ids.add(emp_id)

                            actual_region_id = int(firm_main) if firm_main.isdigit() else r_id

                            # Yoxlayırıq: İşçi bazada varmı və mövcud şəklinin yolu nədir?
                            cur.execute("""
                                SELECT u.id, fe.id as emb_id, fe.image_path 
                                FROM users u 
                                LEFT JOIN face_embeddings fe ON u.id = fe.user_id 
                                WHERE u.qr_id = %s
                            """, (emp_id,))
                            existing_user = cur.fetchone()

                            try:
                                if not existing_user:
                                    cur.execute("INSERT INTO users (first_name, last_name, qr_id, region_id) VALUES (%s, %s, %s, %s) RETURNING id",
                                                (name, surname, emp_id, actual_region_id))
                                    user_id = cur.fetchone()['id']
                                    is_new_user = True
                                    has_existing_emb = False
                                    is_already_api_img = False
                                else:
                                    user_id = existing_user['id']
                                    # Ad, soyad və regionu hər zaman Mərkəzi API ilə sinxron saxlayırıq
                                    cur.execute("UPDATE users SET first_name = %s, last_name = %s, region_id = %s WHERE id = %s",
                                                (name, surname, actual_region_id, user_id))
                                    is_new_user = False
                                    has_existing_emb = existing_user['emb_id'] is not None
                                    img_p = existing_user['image_path'] or ""
                                    # Əgər şəkil artıq Mərkəzi API-dən gəlibsə (adında api_user_ varsa)
                                    is_already_api_img = "api_user_" in img_p

                                # 1-Cİ HAL: Mərkəzi API-də bu işçinin şəkli YOXDUR
                                if not image_b64:
                                    # Əl ilə qoyulmuş şəkil varsa, QƏTİYYƏN TOXUNMURUQ (silmirik)!
                                    if is_new_user:
                                        sync_progress["no_image_count"] += 1
                                        reg_added += 1
                                        sync_progress["added"] += 1
                                    else:
                                        sync_progress["skipped"] += 1
                                
                                # 2-Cİ HAL: Mərkəzi API-də şəkil VAR (Üstün olan budur)
                                else:
                                    # Əgər artıq API şəkli varsa və sıfırdan yoxlama deyilsə, vaxt itirməmək üçün ötürürük
                                    if has_existing_emb and is_already_api_img and not reset_completed:
                                        sync_progress["skipped"] += 1
                                    else:
                                        # Şəkli yoxdursa VƏ YA əllə (web-dən) qoyulubsa -> API şəkli üstündür, yeniləyirik!
                                        img_data = base64.b64decode(image_b64)
                                        nparr = np.frombuffer(img_data, np.uint8)
                                        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

                                        if img is not None:
                                            faces = face_app.get(img)
                                            if len(faces) >= 1:
                                                main_face = max(faces, key=lambda f: (f.bbox[2]-f.bbox[0])*(f.bbox[3]-f.bbox[1]))
                                                embedding = main_face.embedding.tolist()
                                                file_path = f"/app/storage/faces/api_user_{emp_id}.jpg"
                                                cv2.imwrite(file_path, img)

                                                cur.execute("DELETE FROM face_embeddings WHERE user_id = %s", (user_id,))
                                                cur.execute("INSERT INTO face_embeddings (user_id, embedding, image_path) VALUES (%s, %s, %s)",
                                                            (user_id, embedding, file_path))
                                                if is_new_user:
                                                    reg_added += 1
                                                    sync_progress["added"] += 1
                                                else:
                                                    reg_updated += 1
                                                    sync_progress["updated_images"] += 1
                                            else:
                                                # API-dəki şəkildə üz tapılmadısa, mövcud əl şəklinə toxunmuruq!
                                                if is_new_user:
                                                    sync_progress["no_image_count"] += 1
                                                    reg_added += 1
                                                    sync_progress["added"] += 1
                                                else:
                                                    sync_progress["skipped"] += 1
                                        else:
                                            if is_new_user:
                                                sync_progress["no_image_count"] += 1
                                                reg_added += 1
                                                sync_progress["added"] += 1
                                            else:
                                                sync_progress["skipped"] += 1

                                conn.commit()
                            except Exception:
                                conn.rollback()
                                sync_progress["skipped"] += 1

                            elem.clear()

                    success_fetch = True
                    completed_ids.add(r_id)
                    sync_progress["completed_region_ids"] = list(completed_ids)
                    sync_progress["completed_regions"] = len(completed_ids)
                    sync_progress["percent"] = int((sync_progress["completed_regions"] / max(1, len(all_regions))) * 100)
                    if reg_added > 0 or reg_updated > 0:
                        add_sync_log(f"✅ {r_name}: +{reg_added} yeni, 📸 +{reg_updated} şəkil/vektor bərpa edildi.")
                    else:
                        add_sync_log(f"✅ {r_name}: Tam yoxlanıldı (dəyişiklik yoxdur).")
                    break
                except Exception as ex:
                    add_sync_log(f"⚠️ {r_name} əlaqə kəsildi (Cəhd {attempt}/3). Yenidən qoşulur...")
                    time.sleep(3)

            if not success_fetch:
                add_sync_log(f"❌ {r_name} (ID: {r_id}) 3 cəhddən sonra cavab vermədi, ötürüldü.")

        cur.execute("SELECT COUNT(*) as c FROM users")
        total_db_users = cur.fetchone()['c']
        cur.execute("SELECT COUNT(DISTINCT user_id) as c FROM face_embeddings")
        total_with_img = cur.fetchone()['c']
        sync_progress["no_image_count"] = total_db_users - total_with_img
        sync_progress["skipped"] = total_with_img

        sync_progress["percent"] = 100
        sync_progress["current_region"] = "Tamamlandı"
        sync_progress["last_run"] = (datetime.utcnow() + timedelta(hours=4)).strftime("%d.%m.%Y %H:%M")
        add_sync_log(f"🎉 Bütün proses bitdi! Bazada cəmi: {total_db_users} işçi (Şəkilli: {total_with_img}, Şəkilsiz: {sync_progress['no_image_count']}).")
        safe_admin_id = admin_id if admin_id and admin_id > 0 else None
        log_system_action(safe_admin_id, "SOAP API Sinxronizasiya", f"Tamamlandı! Bazada cəmi: {total_db_users} işçi (Yeni: +{sync_progress['added']}, Şəkil bərpa: +{sync_progress['updated_images']})", ip_addr)
        cur.close()
        conn.close()
    except Exception as e:
        add_sync_log(f"❌ Kritik xəta: {str(e)}")
    finally:
        sync_progress["is_running"] = False
        save_sync_status()

def auto_sync_loop():
    load_sync_files()
    while True:
        try:
            cfg = get_sync_config()
            if cfg.get("enabled") and not sync_progress["is_running"]:
                now = datetime.utcnow() + timedelta(hours=4)
                target_time = cfg.get("time", "04:00")
                current_hm = now.strftime("%H:%M")
                today_str = now.strftime("%Y-%m-%d")

                if current_hm == target_time and cfg.get("last_auto_date") != today_str:
                    last_date_str = cfg.get("last_auto_date", "")
                    should_run = True
                    if last_date_str:
                        try:
                            last_dt = datetime.strptime(last_date_str, "%Y-%m-%d")
                            diff_days = (now.date() - last_dt.date()).days
                            if diff_days < int(cfg.get("interval_days", 1)):
                                should_run = False
                        except: pass

                    if should_run:
                        cfg["last_auto_date"] = today_str
                        save_sync_config_file(cfg)
                        log_system_action(None, "Avto-Sinxronizasiya Başladı", f"Plan üzrə ({target_time}) avtomatik sinxronizasiya işə düşdü.", "Avto-Planlayıcı")
                        threading.Thread(target=run_sync_background, args=(None, "Avto-Planlayıcı", True), daemon=True).start()
        except: pass
        time.sleep(30)

def start_auto_sync_scheduler():
    threading.Thread(target=auto_sync_loop, daemon=True).start()

@app.post("/sync/inspectors")
def sync_inspectors(request: Request, reset: Optional[bool] = False, token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    if sync_progress["is_running"]:
        return {"status": "running", "message": "Sinxronizasiya artıq arxa fonda işləyir!"}
    
    ip_addr = request.headers.get("X-Real-IP", "Bilinmir")
    threading.Thread(target=run_sync_background, args=(token_data['id'], ip_addr, bool(reset)), daemon=True).start()
    return {"status": "started", "message": "Sinxronizasiya arxa fonda başladıldı!"}

@app.get("/sync/status")
def get_sync_status_api(token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    return {
        "progress": sync_progress,
        "config": get_sync_config()
    }

@app.post("/sync/config")
def update_sync_config_api(
    request: Request,
    enabled: bool = Form(...),
    sync_time: str = Form("04:00"),
    interval_days: int = Form(1),
    token_data: dict = Depends(verify_token)
):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    cfg = get_sync_config()
    cfg["enabled"] = enabled
    cfg["time"] = sync_time
    cfg["interval_days"] = max(1, int(interval_days))
    # Yeni saat qoyulanda həmin gün dərhal test edilə bilməsi üçün son tarixi sıfırlayırıq
    cfg["last_auto_date"] = ""
    save_sync_config_file(cfg)
    log_system_action(token_data['id'], "Avto-Sinxronizasiya Cədvəli", f"Avto-yeniləmə: {'Aktiv' if enabled else 'Deaktiv'}, Saat: {sync_time}, Gün: {interval_days}", request.headers.get("X-Real-IP"))
    return {"status": "success", "config": cfg}
STORAGE_CONFIG_FILE = "/app/storage/storage_config.json"

def get_storage_config():
    default_cfg = {
        "auto_cleanup_enabled": True,
        "max_disk_percent": 85,
        "retention_days": 90,
        "email_enabled": True,
        "smtp_server": "smtp.example.local",
        "smtp_port": 25,
        "smtp_user": "",
        "smtp_pass": "",
        "sender_email": "alerts@example.local",
        "receiver_emails": "admin@example.local",
        "alert_threshold_percent": 80,
        "last_alert_date": "",
        "last_cleanup_info": "Hələ avtomatik təmizləmə olmayıb"
    }
    if os.path.exists(STORAGE_CONFIG_FILE):
        try:
            with open(STORAGE_CONFIG_FILE, "r") as f:
                default_cfg.update(json.load(f))
        except: pass
    return default_cfg

def save_storage_config_file(cfg):
    with open(STORAGE_CONFIG_FILE, "w") as f:
        json.dump(cfg, f)

def get_disk_metrics():
    total, used, free = shutil.disk_usage("/app/storage")
    faces_dir = "/app/storage/faces"
    log_files_count = 0
    log_files_bytes = 0
    user_files_count = 0
    user_files_bytes = 0
    if os.path.exists(faces_dir):
        for fname in os.listdir(faces_dir):
            fpath = os.path.join(faces_dir, fname)
            if os.path.isfile(fpath):
                sz = os.path.getsize(fpath)
                if fname.startswith("log_"):
                    log_files_count += 1
                    log_files_bytes += sz
                else:
                    user_files_count += 1
                    user_files_bytes += sz
    return {
        "total_gb": round(total / (1024**3), 2),
        "used_gb": round(used / (1024**3), 2),
        "free_gb": round(free / (1024**3), 2),
        "percent": round((used / total) * 100, 1),
        "log_images_count": log_files_count,
        "log_images_mb": round(log_files_bytes / (1024**2), 2),
        "user_images_count": user_files_count,
        "user_images_mb": round(user_files_bytes / (1024**2), 2)
    }

def send_system_email(subject: str, body_text: str, cfg: dict = None):
    if cfg is None:
        cfg = get_storage_config()
    smtp_server = cfg.get("smtp_server", "smtp.example.local").strip()
    smtp_port = int(cfg.get("smtp_port", 25))
    sender = cfg.get("sender_email", "alerts@example.local").strip()
    receivers = [r.strip() for r in cfg.get("receiver_emails", "").split(",") if r.strip()]
    if not smtp_server or not sender or not receivers:
        raise Exception("SMTP server, göndərən və ya qəbul edən email boşdur!")

    msg = MIMEText(body_text, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(receivers)

    if smtp_port == 465:
        server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=12)
    else:
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=12)
        try: server.starttls()
        except: pass

    if cfg.get("smtp_user") and cfg.get("smtp_pass"):
        server.login(cfg["smtp_user"].strip(), cfg["smtp_pass"])

    server.sendmail(sender, receivers, msg.as_string())
    server.quit()

def execute_auto_storage_protection():
    cfg = get_storage_config()
    metrics = get_disk_metrics()
    now = datetime.utcnow() + timedelta(hours=4)
    today_str = now.strftime("%Y-%m-%d")

    deleted_total = 0
    reasons = []

    # 1. Avtomatik Təmizləmə (Aktivdirsə)
    if cfg.get("auto_cleanup_enabled"):
        conn = get_db_connection()
        cur = conn.cursor()

        # A) Gün limitinə görə köhnə keçid loqlarının silinməsi
        ret_days = int(cfg.get("retention_days", 90))
        if ret_days > 0:
            cur.execute("SELECT id, captured_image FROM access_logs WHERE created_at < NOW() - INTERVAL '%s days'", (ret_days,))
            old_rows = cur.fetchall()
            if old_rows:
                old_ids = [r['id'] for r in old_rows]
                for r in old_rows:
                    p = r['captured_image']
                    if p and os.path.exists(p) and "log_" in os.path.basename(p):
                        try: os.remove(p)
                        except: pass
                cur.execute("DELETE FROM access_logs WHERE id = ANY(%s)", (old_ids,))
                conn.commit()
                deleted_total += len(old_ids)
                reasons.append(f"{ret_days} gündən köhnə {len(old_ids)} keçid qeydi")

        # B) Disk faizi kritik həddi keçibsə ən köhnə 500 keçid loqunun silinməsi
        metrics = get_disk_metrics()
        max_pct = float(cfg.get("max_disk_percent", 85))
        if metrics["percent"] >= max_pct:
            cur.execute("SELECT id, captured_image FROM access_logs ORDER BY id ASC LIMIT 500")
            oldest_rows = cur.fetchall()
            if oldest_rows:
                oldest_ids = [r['id'] for r in oldest_rows]
                for r in oldest_rows:
                    p = r['captured_image']
                    if p and os.path.exists(p) and "log_" in os.path.basename(p):
                        try: os.remove(p)
                        except: pass
                cur.execute("DELETE FROM access_logs WHERE id = ANY(%s)", (oldest_ids,))
                conn.commit()
                deleted_total += len(oldest_ids)
                reasons.append(f"Disk {metrics['percent']}% olduğu üçün ən köhnə {len(oldest_ids)} keçid qeydi")

        cur.close()
        conn.close()

    if deleted_total > 0:
        new_metrics = get_disk_metrics()
        info_str = f"{now.strftime('%d.%m.%Y %H:%M')} -> {deleted_total} köhnə loq silindi ({', '.join(reasons)}). Cari disk: {new_metrics['percent']}%"
        cfg["last_cleanup_info"] = info_str
        save_storage_config_file(cfg)
        log_system_action(None, "Avto-Yaddaş Təmizləmə", info_str, "Yaddaş-Qoruyucu")
        if cfg.get("email_enabled"):
            try:
                send_system_email(
                    "AKS Server - Avtomatik Yaddaş Təmizlənməsi İcra Edildi",
                    f"Hörmətli Administrator,\n\nAKS serverində sistemin çökməməsi üçün avtomatik təmizləmə icra olundu:\n- Silinən keçid sayı: {deleted_total}\n- Səbəb: {', '.join(reasons)}\n- Cari Disk Doluluğu: {new_metrics['percent']}% (Boş yer: {new_metrics['free_gb']} GB)\n\nQeyd: İşçilərin baza şəkillərinə toxunulmayıb.",
                    cfg
                )
            except: pass

    # 2. Disk xəbərdarlıq həddini keçibsə gündə 1 dəfə xəbərdarlıq maili at
    metrics = get_disk_metrics()
    alert_pct = float(cfg.get("alert_threshold_percent", 80))
    if cfg.get("email_enabled") and metrics["percent"] >= alert_pct and cfg.get("last_alert_date") != today_str:
        try:
            send_system_email(
                f"DİQQƏT: AKS Server Disk Yaddaşı {metrics['percent']}% Dolub!",
                f"Hörmətli Administrator,\n\nAKS (Ağıllı Keçid Sistemi) serverində disk doluluğu təyin edilmiş xəbərdarlıq həddini ({alert_pct}%) keçmişdir!\n\n- Ümumi Disk: {metrics['total_gb']} GB\n- İstifadə olunan: {metrics['used_gb']} GB ({metrics['percent']}%)\n- Boş qalan: {metrics['free_gb']} GB\n- Keçid şəkilləri: {metrics['log_images_count']} ədəd ({metrics['log_images_mb']} MB)\n\nZəhmət olmasa Admin Paneldən yaddaş tənzimləmələrini nəzərdən keçirin.",
                cfg
            )
            cfg["last_alert_date"] = today_str
            save_storage_config_file(cfg)
            log_system_action(None, "Disk Xəbərdarlığı (Email)", f"Disk {metrics['percent']}% olduğu üçün xəbərdarlıq emaili göndərildi.", "Yaddaş-Qoruyucu")
        except: pass

def storage_monitor_loop():
    while True:
        try:
            execute_auto_storage_protection()
        except: pass
        time.sleep(600)  # Hər 10 dəqiqədən bir yoxlayır

def start_storage_monitor():
    threading.Thread(target=storage_monitor_loop, daemon=True).start()

@app.get("/storage/status")
def get_storage_status_api(token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    return {
        "metrics": get_disk_metrics(),
        "config": get_storage_config()
    }

@app.post("/storage/config")
def save_storage_config_api(
    request: Request,
    auto_cleanup_enabled: bool = Form(...),
    max_disk_percent: int = Form(85),
    retention_days: int = Form(90),
    email_enabled: bool = Form(...),
    smtp_server: str = Form("smtp.example.local"),
    smtp_port: int = Form(25),
    smtp_user: str = Form(""),
    smtp_pass: str = Form(""),
    sender_email: str = Form("alerts@example.local"),
    receiver_emails: str = Form(""),
    alert_threshold_percent: int = Form(80),
    token_data: dict = Depends(verify_token)
):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    cfg = get_storage_config()
    cfg.update({
        "auto_cleanup_enabled": auto_cleanup_enabled,
        "max_disk_percent": max(50, min(98, int(max_disk_percent))),
        "retention_days": max(1, int(retention_days)),
        "email_enabled": email_enabled,
        "smtp_server": smtp_server.strip(),
        "smtp_port": int(smtp_port),
        "smtp_user": smtp_user.strip(),
        "smtp_pass": smtp_pass,
        "sender_email": sender_email.strip(),
        "receiver_emails": receiver_emails.strip(),
        "alert_threshold_percent": max(50, min(98, int(alert_threshold_percent))),
        "last_alert_date": ""
    })
    save_storage_config_file(cfg)
    log_system_action(token_data['id'], "Yaddaş və Email Tənzimləmələri", f"Avto-Təmizləmə: {auto_cleanup_enabled} (Limit: {max_disk_percent}%, {retention_days} gün), Email: {receiver_emails}", request.headers.get("X-Real-IP"))
    return {"status": "success", "config": cfg}

@app.post("/storage/test_email")
def test_storage_email_api(request: Request, token_data: dict = Depends(verify_token)):
    if token_data.get('role') != 'superadmin':
        raise HTTPException(status_code=403, detail="İcazə rədd edildi!")
    cfg = get_storage_config()
    metrics = get_disk_metrics()
    try:
        send_system_email(
            "AKS Server - Yaddaş Nəzarəti və Email Testi",
            f"Salam!\n\nBu məktub Ağıllı Keçid Sisteminin (AKS) Admin Panelindən test məqsədilə göndərilmişdir.\n\nCari Disk Statistikası:\n- Ümumi Həcm: {metrics['total_gb']} GB\n- İstifadə Olunan: {metrics['used_gb']} GB ({metrics['percent']}%)\n- Boş Qalan Yaddaş: {metrics['free_gb']} GB\n- Keçid Şəkilləri: {metrics['log_images_count']} ədəd ({metrics['log_images_mb']} MB)\n- İşçi Bazası Şəkilləri: {metrics['user_images_count']} ədəd ({metrics['user_images_mb']} MB)",
            cfg
        )
        log_system_action(token_data['id'], "Test Email Göndərildi", f"Alıcı: {cfg.get('receiver_emails')}", request.headers.get("X-Real-IP"))
        return {"status": "success", "message": f"Test məktubu '{cfg.get('receiver_emails')}' ünvanına uğurla göndərildi!"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Email göndərilə bilmədi: {str(e)}")

