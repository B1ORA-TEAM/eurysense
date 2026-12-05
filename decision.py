from dataclasses import dataclass, field

EVRE_HASSASIYETI: dict[str, float] = {
    "Kardeşlenme": 0.85,
    "Sapa Kalkma": 1.00,
    "Başaklanma / Çiçeklenme": 1.25,
    "Süt - Sarı Olum (Dane Dolumu)": 1.40,
    "Hasat Olgunluğu": 0.45,
}

FORM_AGIRLIGI: dict[str, float] = {
    "Kışlak çıkışı ergin süne": 1.00,
    "Yumurta paketi": 0.90,
    "Nimf (yavru süne)": 1.25,
    "Yeni nesil ergin süne": 1.05,
    "Yaprakta / başakta emgi belirtisi": 1.20,
    "Danede emgi lekesi / büzülme": 1.45,
}

DOGAL_DUSMAN_ETKISI: dict[str, float] = {
    "Görülmedi / bilinmiyor": 1.00,
    "Az / tek tük (parazitlenmiş yumurta veya faydalı böcek)": 0.90,
    "Belirgin / yaygın doğal baskı var": 0.75,
}


@dataclass
class KararCiktisi:
    risk_skoru: int
    seviye: str
    baslik: str
    onerilen_eylem: str
    fenoloji_notu: str
    esik_notu: str
    guven_notu: str
    gerekceler: list[str]
    katkilar: dict[str, float] = field(default_factory=dict)


def ornekleme_ortalamasi(toplam_birey: float, nokta_sayisi: int) -> float:
    if nokta_sayisi <= 0:
        return 0.0
    return round(max(0.0, toplam_birey) / nokta_sayisi, 2)


def _guven_notu_uret(nokta_sayisi: int, sari_soluk_oran: float | None, agarma_oran: float | None) -> str:
    if nokta_sayisi < 5:
        temel = f"Düşük örnekleme güveni ({nokta_sayisi} nokta): tarla içi varyasyonu kaçırmamak için nokta sayısını en az 5–10'a çıkar."
    elif nokta_sayisi < 8:
        temel = f"Orta örnekleme güveni ({nokta_sayisi} nokta): kenar ve iç kesimden dengeli sayım yapılmış."
    else:
        temel = f"Yüksek örnekleme güveni ({nokta_sayisi} nokta): nokta sayısı saha taraması için yeterli."

    if sari_soluk_oran is not None or agarma_oran is not None:
        return f"{temel} Görsel renk/doku ön analizi karar girdisine eklendi."
    return temel


def _fenoloji_notu_uret(evce: str) -> str:
    notlar = {
        "Kardeşlenme": "Kardeşlenme döneminde erken uyarı ve kenar takibi önemlidir; düşük yoğunlukta acele müdahale yerine izleme önerilir.",
        "Sapa Kalkma": "Sapa kalkma döneminde bitki gelişimi hızlanır; örnekleme noktalarını artırarak popülasyon artışını takip et.",
        "Başaklanma / Çiçeklenme": "Başaklanma/çiçeklenme kritik eşiğe yaklaşılan dönemdir; başak ve gövde çevresinde yoğunluk ve emgi izlerini dikkatle değerlendir.",
        "Süt - Sarı Olum (Dane Dolumu)": "Süt-sarı olum (dane dolumu) en hassas dönemlerden biridir; dane dolumu ve kalite kaybı riskine karşı dikkatli ol.",
        "Hasat Olgunluğu": "Hasat olgunluğu aşamasında yeni kimyasal müdahale genellikle verim/kalite faydası sağlamaz; hasat planına odaklan.",
    }
    return notlar.get(evce, "Gelişim evresine göre saha gözlemlerini sürdür.")


def _iklim_katkisi_hesapla(
    sicaklik_c: float | None,
    nem_pct: float | None,
    yagis_mm: float | None,
) -> tuple[float, list[str]]:
    katki = 0.0
    notlar: list[str] = []

    if sicaklik_c is not None:
        if sicaklik_c >= 25.0:
            katki += 6.0
            notlar.append(f"Yüksek sıcaklık ({sicaklik_c:.1f} °C) süne aktivitesi ve gelişim hızını destekleyebilir (+6 puan).")
        elif sicaklik_c >= 18.0:
            katki += 2.0
            notlar.append(f"Ilıman/sıcak seyir ({sicaklik_c:.1f} °C) saha aktivitesi için elverişli aralıkta (+2 puan).")
        elif sicaklik_c < 14.0:
            katki -= 4.0
            notlar.append(f"Serin sıcaklık ({sicaklik_c:.1f} °C) zararlı hareketliliğini yavaşlatabilir (-4 puan).")
        else:
            notlar.append(f"Sıcaklık ({sicaklik_c:.1f} °C) baz aktivite aralığında.")

    if nem_pct is not None:
        if nem_pct < 35.0:
            katki += 2.0
            notlar.append(f"Düşük bağıl nem (%{nem_pct:.0f}) bitki/saha kuraklık stresini artırabilir (+2 puan).")
        elif nem_pct > 80.0:
            katki -= 2.0
            notlar.append(f"Yüksek bağıl nem (%{nem_pct:.0f}) saha koşullarını serin/nemli tutabilir (-2 puan).")
        else:
            notlar.append(f"Bağıl nem (%{nem_pct:.0f}) normal aralıkta.")

    if yagis_mm is not None:
        if yagis_mm >= 10.0:
            katki -= 3.0
            notlar.append(f"Son yağış ({yagis_mm:.1f} mm) saha aktivitesini ve uygulama penceresini etkileyebilir (-3 puan).")
        elif yagis_mm > 0.0:
            notlar.append(f"Hafif yağış ({yagis_mm:.1f} mm) kaydedildi.")
        else:
            notlar.append("Yağış kaydı 0 mm (kuru zemin/koşul).")

    return round(katki, 1), notlar


def karar_hesapla(
    evce: str,
    form: str,
    toplam_birey: float,
    nokta_sayisi: int,
    yayilim: str,
    dogal_dusman: str,
    sicaklik_c: float | None = None,
    sari_soluk_oran: float | None = None,
    agarma_oran: float | None = None,
    nem_pct: float | None = None,
    yagis_mm: float | None = None,
) -> KararCiktisi:
    ort = ornekleme_ortalamasi(toplam_birey, nokta_sayisi)
    evre_katsayi = EVRE_HASSASIYETI.get(evce, 1.0)
    form_agirlik = FORM_AGIRLIGI.get(form, 1.0)
    dusman_carpan = DOGAL_DUSMAN_ETKISI.get(dogal_dusman, 1.0)

    yogunluk_puani = min(55.0, ort * 18.0)
    ham_puan = (yogunluk_puani * 0.65 + form_agirlik * 16.0) * evre_katsayi

    kat_yogunluk = yogunluk_puani * 0.65 * evre_katsayi
    kat_form = ham_puan - kat_yogunluk
    puan_once_dagilim = ham_puan

    gerekceler: list[str] = [
        f"Nokta başına ortalama yoğunluk: {ort} ({toplam_birey:g} birey/belirti / {max(1, nokta_sayisi)} nokta).",
        f"Fenolojik hassasiyet ({evce}): {evre_katsayi:.2f}x | Dönem/belirti ağırlığı ({form}): {form_agirlik:.2f}x.",
    ]

    if "kenar" in yayilim.lower() or "kışlak" in yayilim.lower():
        ham_puan *= 0.90
        gerekceler.append("Yayılım tarla kenarı/kışlak sınırında yoğun; kenar kontrolü ve lokal değerlendirme öne çıkar (0.90x).")
    else:
        ham_puan *= 1.12
        gerekceler.append("Yayılım tarla içine doğru yayılmış/genel; parsel genelinde risk artışı dikkate alındı (1.12x).")

    ham_puan *= dusman_carpan
    kat_dagilim = ham_puan - puan_once_dagilim
    if dusman_carpan < 1.0:
        gerekceler.append(f"Doğal düşman etkisi ({dogal_dusman}): risk çarpanı {dusman_carpan:.2f}x ile dengelendi.")

    iklim_puan, iklim_notlari = _iklim_katkisi_hesapla(sicaklik_c, nem_pct, yagis_mm)
    ham_puan += iklim_puan
    gerekceler.extend(iklim_notlari)

    puan_once_gorsel = ham_puan
    if sari_soluk_oran is not None and sari_soluk_oran >= 25.0:
        ham_puan += 5.0
        gerekceler.append(f"Görüntü analizinde sarı/soluk alan %{sari_soluk_oran:.1f} (>= %25); doku stresine karşı +5 puan eklendi.")

    if agarma_oran is not None and agarma_oran >= 15.0:
        ham_puan += 6.0
        gerekceler.append(f"Görüntü analizinde ağarma/saman tonu %{agarma_oran:.1f} (>= %15); başak/doku değişimine karşı +6 puan eklendi.")

    katkilar = {
        "Süne yoğunluğu": round(kat_yogunluk, 1),
        "Süne dönemi / belirti": round(kat_form, 1),
        "Tarla dağılımı ve doğal denge": round(kat_dagilim, 1),
        "İklim koşulları": round(iklim_puan, 1),
        "Fotoğraf analizi": round(ham_puan - puan_once_gorsel, 1),
    }

    if evce == "Hasat Olgunluğu":
        risk_skoru = int(max(5, min(20, round(ham_puan * 0.35))))
    else:
        risk_skoru = int(max(0, min(100, round(ham_puan))))

    fenoloji_notu = _fenoloji_notu_uret(evce)
    guven_notu = _guven_notu_uret(nokta_sayisi, sari_soluk_oran, agarma_oran)
    esik_notu = (
        "Bu skor karar destek amaçlı bir etkileşim endeksidir; kesin mücadele kararı için bölgesel/resmi "
        "ekonomik zarar eşikleri, iklim seyri ve ziraat mühendisi değerlendirmesi birlikte kullanılmalıdır."
    )

    if evce == "Hasat Olgunluğu":
        return KararCiktisi(
            risk_skoru=risk_skoru,
            seviye="info",
            baslik="HASAT DÖNEMİ — YENİ MÜDAHALE ÖNERİLMEZ",
            onerilen_eylem="Ürün hasat olgunluğuna ulaştığından yeni ilaçlama yerine hasat zamanlaması ve tane kalitesi takibine odaklan.",
            fenoloji_notu=fenoloji_notu,
            esik_notu=esik_notu,
            guven_notu=guven_notu,
            gerekceler=gerekceler,
            katkilar=katkilar,
        )

    if evce == "Kardeşlenme" and ort < 1.0 and risk_skoru < 45:
        return KararCiktisi(
            risk_skoru=risk_skoru,
            seviye="success",
            baslik="ERKEN İZLEME — ACELE MÜDAHALE YAPMA",
            onerilen_eylem="Kardeşlenme döneminde yoğunluk düşük; tarla kenarlarını ve gelişim seyrini düzenli aralıklarla izlemeye devam et.",
            fenoloji_notu=fenoloji_notu,
            esik_notu=esik_notu,
            guven_notu=guven_notu,
            gerekceler=gerekceler,
            katkilar=katkilar,
        )

    if risk_skoru < 35:
        return KararCiktisi(
            risk_skoru=risk_skoru,
            seviye="success",
            baslik="DÜŞÜK RİSK — DOĞAL DENGEDEYİ KORU",
            onerilen_eylem="Mevcut bulgular acil müdahale gerektirmiyor; periyodik örnekleme ve doğal düşman gözlemine devam et.",
            fenoloji_notu=fenoloji_notu,
            esik_notu=esik_notu,
            guven_notu=guven_notu,
            gerekceler=gerekceler,
            katkilar=katkilar,
        )

    if risk_skoru < 70:
        return KararCiktisi(
            risk_skoru=risk_skoru,
            seviye="warning",
            baslik="ORTA RİSK — SIK TAKİP VE UZMAN KONTROLÜ",
            onerilen_eylem="Örnekleme nokta sayısını artır, yoğun bölgeleri işaretle ve resmi eşiklere göre ziraat mühendisi görüşü al.",
            fenoloji_notu=fenoloji_notu,
            esik_notu=esik_notu,
            guven_notu=guven_notu,
            gerekceler=gerekceler,
            katkilar=katkilar,
        )

    return KararCiktisi(
        risk_skoru=risk_skoru,
        seviye="error",
        baslik="YÜKSEK RİSK — ÖNCELİKLİ DEĞERLENDİRME GEREKLİ",
        onerilen_eylem="Kritik dönemde yüksek risk sinyali var; tarla genelinde doğrulama sayımı yap ve yetkili birim/mühendis onayıyla mücadele adımını değerlendir.",
        fenoloji_notu=fenoloji_notu,
        esik_notu=esik_notu,
        guven_notu=guven_notu,
        gerekceler=gerekceler,
        katkilar=katkilar,
    )
