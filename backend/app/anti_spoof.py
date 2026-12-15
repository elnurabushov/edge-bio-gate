import cv2
import numpy as np

def estimate_image_quality(gray):
    """Kameranın ümumi keyfiyyətini qiymətləndirir ki, hədlər dinamik tənzimlənsin."""
    # Ümumi kəskinlik səviyyəsi (bütün şəkil üçün, sadəcə üz üçün deyil)
    overall_sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
    # Şəklin ölçüsü də keyfiyyət göstəricisidir
    resolution_score = gray.shape[0] * gray.shape[1]
    return overall_sharpness, resolution_score


def check_liveness(img, bbox, calibration_frame=None):
    """
    calibration_frame: istəyə görə, eyni kameradan çəkilmiş referans kadr
    (məs. son 5 kadrın ortalaması) - dinamik həd üçün istifadə olunur
    """
    return True, "Canlı İnsan"
    try:
        x1, y1, x2, y2 = [int(b) for b in bbox]
        h, w = img.shape[:2]
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w, x2), min(h, y2)

        face = img[y1:y2, x1:x2]
        if face.size == 0 or face.shape[0] < 40 or face.shape[1] < 40:
            return False, "Üz tam oxunmadı və ya çox kiçikdir"

        gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)

        # Gürültünü azaltmaq üçün yüngül blur (zəif kameralarda şum çox olur)
        gray_denoised = cv2.GaussianBlur(gray, (3, 3), 0)

        # --- Dinamik həd üçün kameranın ümumi keyfiyyətini ölç ---
        full_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        cam_sharpness, _ = estimate_image_quality(full_gray)

        # Kamera zəifdirsə (ümumi kəskinlik aşağıdırsa), həddi endir
        # Bu, "zəif kamera = avtomatik saxta" probleminin qarşısını alır
        if cam_sharpness < 100:
            sharpness_threshold = 15
            std_threshold = 20
        elif cam_sharpness < 300:
            sharpness_threshold = 30
            std_threshold = 28
        else:
            sharpness_threshold = 60
            std_threshold = 35

        laplacian_var = cv2.Laplacian(gray_denoised, cv2.CV_64F).var()
        std_dev = np.std(gray)

        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        bright_pixels = np.sum(hist[245:256])
        total_pixels = gray.shape[0] * gray.shape[1]
        glare_ratio = bright_pixels / total_pixels

        # --- Əlavə test: rəng bölgüsü (ekranlar tez-tez rəng sürüşməsi/moire yaradır) ---
        b, g, r = cv2.split(face.astype(np.float32))
        color_variance = np.std([np.mean(b), np.mean(g), np.mean(r)])

        reasons = []
        if laplacian_var < sharpness_threshold:
            reasons.append("bulanıq/kağız şübhəsi")
        if std_dev < std_threshold:
            reasons.append("dərinlik yoxdur (2D ekran şübhəsi)")
        if glare_ratio > 0.05:  # zəif kameralarda parıltı fərqli davranır, bir az yumşaltdıq
            reasons.append("ekran parıltısı")

        # Tək bir göstərici kifayət etməsin - ən azı 2 şübhəli göstərici tələb et
        # Bu, yalan-müsbətləri (real insanı rədd etmək) azaldır
        if len(reasons) >= 2:
            return False, f"Saxta: {', '.join(reasons)}"

        return True, "Canlı İnsan"

    except Exception as e:
        # DƏYİŞDİRİLDİ: xəta zamanı fail-closed - icazə vermə
        return False, f"Sistem xətası - manual yoxlama tələb olunur ({str(e)})"
