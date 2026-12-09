import os
from datetime import datetime
from PIL import Image
import streamlit as st

from decision import (
    DOGAL_DUSMAN_ETKISI,
    EVRE_HASSASIYETI,
    FORM_AGIRLIGI,
    karar_hesapla,
    ornekleme_ortalamasi,
)
from storage import (
    kayit_sil,
    kayitlari_csv_bayt,
    kayitlari_kaydet,
    kayitlari_yukle,
    parsel_gecmisi,
)
import tema
from vision import dogrulama_farki, goruntu_analiz_et

st.set_page_config(
    page_title="EurySense – Süne (Eurygaster integriceps) Karar Sistemi",
    page_icon="🌾",
    layout="wide",
)
tema.uygula()

# Varsayılan: kayıtlar sadece ziyaretçinin kendi oturumunda tutulur (başkası göremez).
# Kendi bilgisayarında kalıcı dosya kaydı istersen: EURYSENSE_KALICI=1 ortam değişkenini ayarla.
KALICI = os.environ.get("EURYSENSE_KALICI") == "1"


def _kaydet(kayitlar):
    if KALICI:
        kayitlari_kaydet(kayitlar)



DEMO_SENARYOLAR = {
    "Özel Giriş (Manuel)": None,
    "Senaryo 1 — Kışlak Çıkışı Düşük Yoğunluk (İzle)": {
        "parsel": "Parsel 1 (Kenar)",
        "evce": "Kardeşlenme",
        "form": "Kışlak çıkışı ergin süne",
        "nokta": 8,
        "birey": 3.0,
        "yayilim": "Tarla kenarları / kışlak sınırında yoğun",
        "dusman": "Görülmedi / bilinmiyor",
        "sicaklik": 16.5,
        "nem": 55.0,
        "yagis": 2.0,
    },
    "Senaryo 2 — Süt-Sarı Olum Yüksek Baskı (Yüksek Risk)": {
        "parsel": "Parsel 2 (Genel)",
        "evce": "Süt - Sarı Olum (Dane Dolumu)",
        "form": "Danede emgi lekesi / büzülme",
        "nokta": 10,
        "birey": 24.0,
        "yayilim": "Tarla içine doğru yayılmış / genel",
        "dusman": "Görülmedi / bilinmiyor",
        "sicaklik": 27.5,
        "nem": 32.0,
        "yagis": 0.0,
    },
    "Senaryo 3 — Hasat Olgunluğu (Müdahale Yok)": {
        "parsel": "Parsel 3",
        "evce": "Hasat Olgunluğu",
        "form": "Yeni nesil ergin süne",
        "nokta": 6,
        "birey": 10.0,
        "yayilim": "Tarla içine doğru yayılmış / genel",
        "dusman": "Görülmedi / bilinmiyor",
        "sicaklik": 29.0,
        "nem": 38.0,
        "yagis": 0.0,
    },
}

ORNEK_GECMIS_KAYITLAR = [
    {
        "Tarih_Saat": "2026-04-10 09:15",
        "Parsel": "Parsel 1 (Kenar)",
        "Evre": "Kardeşlenme",
        "Form": "Kışlak çıkışı ergin süne",
        "Nokta": 8,
        "Toplam_Birey": 2.0,
        "Ortalama_Birim": 0.25,
        "Yayilim": "Tarla kenarları / kışlak sınırında yoğun",
        "Dogal_Dusman": "Görülmedi / bilinmiyor",
        "Sicaklik_C": 15.0,
        "Nem_Pct": 60.0,
        "Yagis_Mm": 1.5,
        "Risk_Skoru": 18,
        "Karar": "ERKEN İZLEME — ACELE MÜDAHALE YAPMA",
        "Sari_Soluk_Pct": "-",
        "Agarma_Pct": "-",
        "Foto": "Yok",
        "Not": "Kenar sınırında ilk ergin kontrolü",
        "Dogrulama": "-",
    },
    {
        "Tarih_Saat": "2026-04-17 10:05",
        "Parsel": "Parsel 1 (Kenar)",
        "Evre": "Sapa Kalkma",
        "Form": "Nimf (yavru süne)",
        "Nokta": 8,
        "Toplam_Birey": 10.0,
        "Ortalama_Birim": 1.25,
        "Yayilim": "Tarla kenarları / kışlak sınırında yoğun",
        "Dogal_Dusman": "Az / tek tük (parazitlenmiş yumurta veya faydalı böcek)",
        "Sicaklik_C": 21.0,
        "Nem_Pct": 50.0,
        "Yagis_Mm": 0.0,
        "Risk_Skoru": 39,
        "Karar": "DÜŞÜK RİSK — DOĞAL DENGEDEYİ KORU",
        "Sari_Soluk_Pct": "-",
        "Agarma_Pct": "-",
        "Foto": "Yok",
        "Not": "Nimf çıkışı izleniyor",
        "Dogrulama": "-",
    },
]

if "kayitlar" not in st.session_state:
    st.session_state.kayitlar = kayitlari_yukle() if KALICI else []
if "gorsel_analiz" not in st.session_state:
    st.session_state.gorsel_analiz = None
if "foto_adi" not in st.session_state:
    st.session_state.foto_adi = None
if "foto_notu" not in st.session_state:
    st.session_state.foto_notu = ""
if "dogrulama_notu" not in st.session_state:
    st.session_state.dogrulama_notu = "-"

tema.hero()

if not st.session_state.get("rehber_gizle"):
    st.markdown("#### 👩‍🌾 3 adımda nasıl kullanılır?")
    tema.nasil_kullanilir()
    if st.button("✅ Anladım, başlayalım"):
        st.session_state.rehber_gizle = True
        st.rerun()

with st.sidebar:
    st.header("Kullanım Modu")
    mod = st.radio(
        "Arayüz görünümünü seç:",
        ["👨‍🌾 Çiftçi Modu (Sade)", "🏛️ Bakanlık / Uzman Teknik Modu"]
    )
    st.divider()
    st.markdown("**Kurumsal & Saha Uyumu:** Çiftçi saha gözlemleri ile Tarım ve Orman Bakanlığı il/ilçe müdürlükleri ve ziraat mühendislerinin teknik izleme süreçlerine entegre edilebilir düşük maliyetli altyapı sunar.")
    st.info("Demo sürümüdür: gerçek tarla verisi girmeden önce kayıtların oturuma özel tutulduğunu unutma.") if not KALICI else None
    st.caption("Not: Kimyasal müdahale kararlarında resmi mücadele talimatları ve ziraat mühendisi görüşü esas alınmalıdır.")

sekme_karar, sekme_foto, sekme_rehber, sekme_kayit = st.tabs([
    "📋 Tarla Kararı",
    "📷 Fotoğraf & Doğrulama",
    "🧭 Saha Örnekleme Rehberi",
    "📊 Kayıtlar & Trendler",
])

with sekme_foto:
    st.subheader("Saha Fotoğrafı Ön Analizi ve Manuel Doğrulama")
    yuklenen_foto = st.file_uploader(
        "Yaprak, başak, dane veya saha fotoğrafı yükle (JPG, JPEG, PNG)",
        type=["jpg", "jpeg", "png"],
    )

    if yuklenen_foto is not None:
        pil_img = Image.open(yuklenen_foto)
        gorsel_sonuc = goruntu_analiz_et(pil_img)
        st.session_state.gorsel_analiz = gorsel_sonuc
        st.session_state.foto_adi = yuklenen_foto.name

        for uyari in gorsel_sonuc["kalite_uyarilari"]:
            st.warning(uyari)

        col1, col2 = st.columns(2)
        with col1:
            st.image(pil_img, caption="Orijinal Fotoğraf", use_container_width=True)
        with col2:
            st.image(
                gorsel_sonuc["onizleme"],
                caption="Kırmızı: Sarı/Soluk | Sarı-Turuncu: Ağarma/Saman",
                use_container_width=True,
            )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Sarı/Soluk Alan", f"%{gorsel_sonuc['sari_soluk_oran']}")
        m2.metric("Ağarma/Saman Alan", f"%{gorsel_sonuc['agarma_oran']}")
        m3.metric("Canlı Yeşil Alan", f"%{gorsel_sonuc['yesil_oran']}")
        m4.metric("Keskinlik / Boyut", f"{gorsel_sonuc['keskinlik']} ({gorsel_sonuc['boyut']})")

        st.session_state.foto_notu = st.text_input(
            "Gözlem Notu (Örn: başakta ağarma, danede emgi lekesi, nimf yoğunluğu)",
            value=st.session_state.foto_notu,
            placeholder="Kısa not ekle...",
        )

        if mod == "🏛️ Bakanlık / Uzman Teknik Modu":
            with st.expander("Doğrulama / Hata Payı Testi (Manuel Gözlem Karşılaştırma)"):
                manuel_oran = st.slider(
                    "Uzman / manuel gözlemle sarı-soluk veya hasarlı alan tahmini (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(gorsel_sonuc["sari_soluk_oran"]),
                    step=0.5,
                )
                fark_bilgi = dogrulama_farki(gorsel_sonuc["sari_soluk_oran"], manuel_oran)
                st.write(
                    f"Model tahmini: **%{gorsel_sonuc['sari_soluk_oran']}** | "
                    f"Manuel tahmin: **%{manuel_oran:.1f}** | "
                    f"Mutlak fark: **{fark_bilgi['mutlak_hata']} puan** (Yönlü fark: {fark_bilgi['yonlu_fark']:+.1f})"
                )
                st.session_state.dogrulama_notu = f"Manuel:%{manuel_oran:.1f}|Fark:{fark_bilgi['mutlak_hata']}"
    else:
        st.info("İsteğe bağlı olarak fotoğraf yükleyebilir veya doğrudan Tarla Kararı sekmesinden devam edebilirsin.")

with sekme_karar:
    st.subheader("Süne – Buğday Etkileşim Değerlendirmesi")

    varsayilan = None
    if mod == "🏛️ Bakanlık / Uzman Teknik Modu":
        secilen_demo = st.selectbox("Hazır Demo / Test Senaryosu Seç", list(DEMO_SENARYOLAR.keys()))
        varsayilan = DEMO_SENARYOLAR[secilen_demo]

    col_sol, col_sag = st.columns(2)
    with col_sol:
        parsel = st.text_input(
            "Tarla / Parsel Adı",
            value=varsayilan["parsel"] if varsayilan else "Parsel 1",
        )
        evce_liste = list(EVRE_HASSASIYETI.keys())
        evce_idx = evce_liste.index(varsayilan["evce"]) if varsayilan else 0
        evce = st.selectbox("1. Buğday hangi gelişim evresinde?", evce_liste, index=evce_idx)

        form_liste = list(FORM_AGIRLIGI.keys())
        form_idx = form_liste.index(varsayilan["form"]) if varsayilan else 0
        form = st.selectbox("2. Öne çıkan süne dönemi veya emgi belirtisi", form_liste, index=form_idx)

    with col_sag:
        nokta_sayisi = st.number_input(
            "3. Kontrol edilen örnek/sayım noktası sayısı",
            min_value=1,
            max_value=100,
            value=int(varsayilan["nokta"]) if varsayilan else 5,
            step=1,
        )
        toplam_birey = st.number_input(
            "4. Noktalarda toplam görülen birey / belirti adedi",
            min_value=0.0,
            max_value=5000.0,
            value=float(varsayilan["birey"]) if varsayilan else 2.0,
            step=1.0,
        )
        yayilim_liste = [
            "Tarla kenarları / kışlak sınırında yoğun",
            "Tarla içine doğru yayılmış / genel",
        ]
        yayilim_idx = yayilim_liste.index(varsayilan["yayilim"]) if varsayilan else 0
        yayilim = st.selectbox("5. Tarla içi dağılım durumu", yayilim_liste, index=yayilim_idx)

    dogal_dusman = "Görülmedi / bilinmiyor"
    sicaklik_c = None
    nem_pct = None
    yagis_mm = None

    if mod == "🏛️ Bakanlık / Uzman Teknik Modu":
        c_ek1, c_ek2 = st.columns(2)
        with c_ek1:
            dusman_liste = list(DOGAL_DUSMAN_ETKISI.keys())
            dusman_idx = dusman_liste.index(varsayilan["dusman"]) if varsayilan else 0
            dogal_dusman = st.selectbox("6. Doğal düşman / biyolojik baskı durumu", dusman_liste, index=dusman_idx)
        with c_ek2:
            iklim_aktif = st.checkbox("İklim verilerini (sıcaklık, nem, yağış) modele dahil et", value=bool(varsayilan))
            if iklim_aktif:
                sicaklik_c = st.number_input(
                    "Ortalama hava sıcaklığı (°C)",
                    min_value=-10.0,
                    max_value=50.0,
                    value=float(varsayilan["sicaklik"]) if varsayilan else 22.0,
                    step=0.5,
                )
                nem_pct = st.number_input(
                    "Bağıl nem (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(varsayilan["nem"]) if varsayilan else 50.0,
                    step=1.0,
                )
                yagis_mm = st.number_input(
                    "Son 24-48 saat yağış (mm)",
                    min_value=0.0,
                    max_value=300.0,
                    value=float(varsayilan["yagis"]) if varsayilan else 0.0,
                    step=0.5,
                )

    gecmis = parsel_gecmisi(st.session_state.kayitlar, parsel)
    onceki = gecmis[-1] if gecmis else None
    if onceki is not None:
        st.caption(
            f"Önceki kayıt ({onceki.get('Tarih_Saat', '-')}): "
            f"Risk {onceki.get('Risk_Skoru', '-')}/100 | Ortalama {onceki.get('Ortalama_Birim', '-')}"
        )

    aktif_gorsel = st.session_state.gorsel_analiz
    sari_deger = aktif_gorsel["sari_soluk_oran"] if aktif_gorsel else None
    agarma_deger = aktif_gorsel["agarma_oran"] if aktif_gorsel else None

    if st.button("Karar Önerisi Oluştur", type="primary", use_container_width=True):
        cikti = karar_hesapla(
            evce=evce,
            form=form,
            toplam_birey=float(toplam_birey),
            nokta_sayisi=int(nokta_sayisi),
            yayilim=yayilim,
            dogal_dusman=dogal_dusman,
            sicaklik_c=sicaklik_c,
            sari_soluk_oran=sari_deger,
            agarma_oran=agarma_deger,
            nem_pct=nem_pct,
            yagis_mm=yagis_mm,
        )
        ort_deger = ornekleme_ortalamasi(float(toplam_birey), int(nokta_sayisi))

        fark_degeri = None
        if onceki is not None and isinstance(onceki.get("Risk_Skoru"), int):
            fark_degeri = cikti.risk_skoru - onceki["Risk_Skoru"]
        tema.sonuc_karti(cikti, ort_deger, fark_degeri)
        if cikti.seviye != "info":
            tema.katki_cubuklari(cikti.katkilar)

        st.caption(cikti.fenoloji_notu)
        st.caption(cikti.guven_notu)

        if mod == "🏛️ Bakanlık / Uzman Teknik Modu":
            with st.expander("Model Gerekçeleri ve Eşik Bilgisi"):
                st.write(f"**Eşik Notu:** {cikti.esik_notu}")
                for g in cikti.gerekceler:
                    st.write(f"• {g}")

        yeni_kayit = {
            "Tarih_Saat": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Parsel": parsel,
            "Evre": evce,
            "Form": form,
            "Nokta": int(nokta_sayisi),
            "Toplam_Birey": float(toplam_birey),
            "Ortalama_Birim": ort_deger,
            "Yayilim": yayilim,
            "Dogal_Dusman": dogal_dusman,
            "Sicaklik_C": sicaklik_c if sicaklik_c is not None else "-",
            "Nem_Pct": nem_pct if nem_pct is not None else "-",
            "Yagis_Mm": yagis_mm if yagis_mm is not None else "-",
            "Risk_Skoru": cikti.risk_skoru,
            "Karar": cikti.baslik,
            "Sari_Soluk_Pct": sari_deger if sari_deger is not None else "-",
            "Agarma_Pct": agarma_deger if agarma_deger is not None else "-",
            "Foto": st.session_state.foto_adi if st.session_state.foto_adi else "Yok",
            "Not": st.session_state.foto_notu if st.session_state.foto_notu else "-",
            "Dogrulama": st.session_state.dogrulama_notu,
        }
        st.session_state.kayitlar.append(yeni_kayit)
        _kaydet(st.session_state.kayitlar)
        st.caption("Kayıt eklendi (Kayıtlar sekmesinde görebilirsin)." if not KALICI else "Kayıt `sune_kayitlari.json` dosyasına eklendi.")

with sekme_rehber:
    st.subheader("Tarlada Düşük Maliyetli Örnekleme ve Gözlem Adımları")
    st.markdown(
        "* **Kenar ve kışlak yönü kontrolü:** Süne hareketi çoğu zaman tarla kenarlarından ve kışlak/çalı/ağaçlık sınırlarından başlar; ilk bakışı bu sınırlardan yap.\n"
        "* **En az 5–10 farklı noktadan sayım:** Tek bir noktaya bakıp karar verme; tarlanın kenarından ve içinden farklı noktalarda sayım yap.\n"
        "* **Fenolojik evreyi ve iklimi birlikte oku:** Kardeşlenme, sapa kalkma, başaklanma ve süt-sarı olum dönemlerinde sıcaklık, nem ve yağış koşulları karar bağlamını değiştirir.\n"
        "* **Doğal dengeyi göz ardı etme:** Düşük yoğunlukta erken müdahale maliyet artırır ve faydalı böcekleri baskılayabilir."
    )

with sekme_kayit:
    st.subheader("Kayıt Geçmişi, Parsel Trendi ve Dışa Aktarma")
    if not KALICI:
        st.caption("🔒 Kayıtlar sadece sana ait bu oturumda tutulur, başka kimse göremez. Sayfayı kapatınca silinir; saklamak için CSV olarak indir.")
    if st.session_state.kayitlar:
        tema.parsel_panosu(st.session_state.kayitlar)
        parsel_listesi = sorted({str(k.get("Parsel", "Parsel 1")) for k in st.session_state.kayitlar})
        secili_parsel = st.selectbox("Trend grafiği için parsel seç:", parsel_listesi)
        secili_gecmis = parsel_gecmisi(st.session_state.kayitlar, secili_parsel)

        if len(secili_gecmis) >= 2:
            st.line_chart(
                {
                    "Risk Skoru": [k.get("Risk_Skoru", 0) for k in secili_gecmis],
                    "Ortalama Yoğunluk": [k.get("Ortalama_Birim", 0) for k in secili_gecmis],
                }
            )
        else:
            st.caption("Zaman serisi grafiği için seçili parselde en az 2 kayıt gerekir.")

        st.dataframe(st.session_state.kayitlar, use_container_width=True)

        with st.expander("Tek Bir Kaydı Sil"):
            secenekler = [
                f"#{i} | {k.get('Tarih_Saat', '-')} | {k.get('Parsel', '-')} | Risk: {k.get('Risk_Skoru', '-')}"
                for i, k in enumerate(st.session_state.kayitlar)
            ]
            silinecek_secim = st.selectbox("Silinecek kaydı seç:", secenekler)
            if st.button("Seçili Kaydı Sil"):
                sil_indeks = int(silinecek_secim.split("|")[0].replace("#", "").strip())
                st.session_state.kayitlar = kayit_sil(st.session_state.kayitlar, sil_indeks)
                _kaydet(st.session_state.kayitlar)
                st.rerun()

        st.download_button(
            label="📥 Tüm Kayıtları CSV Olarak İndir",
            data=kayitlari_csv_bayt(st.session_state.kayitlar),
            file_name="eurysense_sune_karar_kayitlari.csv",
            mime="text/csv",
            use_container_width=True,
        )

        if st.button("Tüm Kayıtları Temizle"):
            st.session_state.kayitlar = []
            _kaydet([])
            st.rerun()
    else:
        st.info("Henüz kaydedilmiş tarla kontrolü bulunmuyor.")
        if st.button("Örnek Parsel Geçmişi Yükle (Demo/Test)"):
            st.session_state.kayitlar = list(ORNEK_GECMIS_KAYITLAR)
            _kaydet(st.session_state.kayitlar)
            st.rerun()
