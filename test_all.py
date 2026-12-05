import tempfile
from pathlib import Path
import numpy as np
from PIL import Image

from decision import karar_hesapla, ornekleme_ortalamasi
from storage import kayit_sil, kayitlari_csv_bayt, kayitlari_kaydet, kayitlari_yukle, parsel_gecmisi
from vision import dogrulama_farki, goruntu_analiz_et


def test_decision_ve_ornekleme():
    assert ornekleme_ortalamasi(12, 4) == 3.0
    assert ornekleme_ortalamasi(10, 0) == 0.0

    hasat = karar_hesapla(
        evce="Hasat Olgunluğu",
        form="Yeni nesil ergin süne",
        toplam_birey=30,
        nokta_sayisi=6,
        yayilim="Tarla içine doğru yayılmış / genel",
        dogal_dusman="Görülmedi / bilinmiyor",
    )
    assert hasat.seviye == "info"
    assert hasat.risk_skoru <= 20

    dane_risk = karar_hesapla(
        evce="Süt - Sarı Olum (Dane Dolumu)",
        form="Danede emgi lekesi / büzülme",
        toplam_birey=20,
        nokta_sayisi=10,
        yayilim="Tarla içine doğru yayılmış / genel",
        dogal_dusman="Görülmedi / bilinmiyor",
        sicaklik_c=26.0,
        nem_pct=30.0,
        yagis_mm=0.0,
    )
    assert dane_risk.seviye == "error"
    assert dane_risk.risk_skoru >= 76
    assert len(dane_risk.fenoloji_notu) > 0


def test_vision_ve_dogrulama():
    img_arr = np.zeros((300, 300, 3), dtype=np.uint8)
    img_arr[:, :, 1] = 160
    img = Image.fromarray(img_arr)

    sonuc = goruntu_analiz_et(img)
    assert sonuc["boyut"] == "300x300"
    assert sonuc["yesil_oran"] > 50.0
    assert len(sonuc["kalite_uyarilari"]) >= 1

    fark = dogrulama_farki(18.4, 15.0)
    assert fark["mutlak_hata"] == 3.4
    assert fark["yonlu_fark"] == 3.4


def test_storage_kayit_ve_silme():
    with tempfile.TemporaryDirectory() as tmp:
        dosya = Path(tmp) / "test_kayit.json"
        veriler = [
            {"Parsel": "A1", "Risk_Skoru": 30},
            {"Parsel": "A1", "Risk_Skoru": 55},
            {"Parsel": "B2", "Risk_Skoru": 20},
        ]
        kayitlari_kaydet(veriler, dosya)
        yuklenen = kayitlari_yukle(dosya)
        assert len(yuklenen) == 3
        assert len(parsel_gecmisi(yuklenen, "A1")) == 2

        silinmis = kayit_sil(yuklenen, 1)
        assert len(silinmis) == 2
        assert len(parsel_gecmisi(silinmis, "A1")) == 1

        csv_bayt = kayitlari_csv_bayt(silinmis)
        assert b"Parsel" in csv_bayt
        assert b"B2" in csv_bayt


if __name__ == "__main__":
    test_decision_ve_ornekleme()
    test_vision_ve_dogrulama()
    test_storage_kayit_ve_silme()
    print("Tüm modül testleri başarıyla geçti.")
