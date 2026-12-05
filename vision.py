import numpy as np
from PIL import Image, ImageFilter

MIN_GENISLIK = 640
MIN_YUKSEKLIK = 480
KARANLIK_ESIK = 60.0
AYDINLIK_ESIK = 200.0
KESKINLIK_ESIK = 15.0


def _hsv_dizisi(img: Image.Image) -> np.ndarray:
    """PIL HSV: H 0-255, S 0-255, V 0-255 -> H derece (0-360), S ve V 0-1."""
    hsv = np.asarray(img.convert("HSV"), dtype=np.float32)
    h = hsv[:, :, 0] * (360.0 / 255.0)
    s = hsv[:, :, 1] / 255.0
    v = hsv[:, :, 2] / 255.0
    return np.stack([h, s, v], axis=-1)


def _keskinlik_hesapla(img: Image.Image) -> float:
    gri = img.convert("L")
    kenar = np.asarray(gri.filter(ImageFilter.FIND_EDGES), dtype=np.float32)
    return round(float(kenar.var()), 2)


def goruntu_analiz_et(img: Image.Image) -> dict:
    img = img.convert("RGB")
    genislik, yukseklik = img.size

    # Hızlı analiz için büyük görselleri küçült
    analiz_img = img.copy()
    analiz_img.thumbnail((800, 800))

    hsv = _hsv_dizisi(analiz_img)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    toplam = h.size

    yesil = (h >= 70) & (h <= 160) & (s >= 0.25) & (v >= 0.20)
    sari_soluk = (h >= 40) & (h < 70) & (s >= 0.25) & (v >= 0.35)
    agarma = (h >= 20) & (h < 50) & (s < 0.35) & (v >= 0.60)
    agarma = agarma & ~sari_soluk

    yesil_oran = round(float(yesil.sum()) / toplam * 100.0, 1)
    sari_oran = round(float(sari_soluk.sum()) / toplam * 100.0, 1)
    agarma_oran = round(float(agarma.sum()) / toplam * 100.0, 1)

    parlaklik = float(np.asarray(analiz_img.convert("L"), dtype=np.float32).mean())
    keskinlik = _keskinlik_hesapla(analiz_img)

    uyarilar: list[str] = []
    if genislik < MIN_GENISLIK or yukseklik < MIN_YUKSEKLIK:
        uyarilar.append(
            f"Düşük çözünürlük ({genislik}x{yukseklik}): analiz güvenilirliği azalabilir, daha yakın ve yüksek çözünürlüklü çekim öner."
        )
    if parlaklik < KARANLIK_ESIK:
        uyarilar.append("Fotoğraf çok karanlık: gün ışığında tekrar çekmeyi dene.")
    elif parlaklik > AYDINLIK_ESIK:
        uyarilar.append("Fotoğraf aşırı parlak/yanık: gölgede veya yumuşak ışıkta tekrar çekmeyi dene.")
    if keskinlik < KESKINLIK_ESIK:
        uyarilar.append("Fotoğraf bulanık görünüyor: telefonu sabit tutup odaklanarak tekrar çek.")

    # Önizleme: sarı/soluk kırmızı, ağarma sarı-turuncu
    onizleme_dizi = np.asarray(analiz_img, dtype=np.uint8).copy()
    onizleme_dizi[sari_soluk] = (230, 40, 40)
    onizleme_dizi[agarma] = (255, 170, 0)
    onizleme = Image.fromarray(onizleme_dizi)

    return {
        "sari_soluk_oran": sari_oran,
        "agarma_oran": agarma_oran,
        "yesil_oran": yesil_oran,
        "keskinlik": keskinlik,
        "parlaklik": round(parlaklik, 1),
        "boyut": f"{genislik}x{yukseklik}",
        "kalite_uyarilari": uyarilar,
        "onizleme": onizleme,
    }


def dogrulama_farki(model_orani: float, manuel_oran: float) -> dict:
    yonlu = round(float(model_orani) - float(manuel_oran), 1)
    return {"mutlak_hata": round(abs(yonlu), 1), "yonlu_fark": yonlu}
