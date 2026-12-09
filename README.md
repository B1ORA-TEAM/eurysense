# 🌾 EurySense — Buğday–Süne Karar Sistemi

Buğdayda süne (*Eurygaster integriceps*) mücadelesi için geliştirilmiş; düşük maliyetli, akıllı telefon uyumlu, fenoloji, iklim ve örnekleme tabanlı **karar destek** uygulamasıdır. Çiftçi için sade, uzman için teknik iki kullanım modu sunar.

## Özellikler

- **Çiftçi Modu:** Trafik ışığı mantığıyla (🟢 🟡 🔴 🔵) sade öneri ve "Ne yapmalı?" cümlesi.
- **Bakanlık / Uzman Modu:** Doğal düşman, iklim verileri (sıcaklık, nem, yağış), hazır demo senaryoları, model gerekçeleri ve doğrulama/hata payı testi.
- **Risk kadranı:** 0–100 arası skor, renkli yarım daire gösterge.
- **"Skoru ne etkiledi?" çubukları:** Yoğunluk, dönem, dağılım, iklim ve fotoğraf analizinin puana katkısı.
- **Fotoğraf ön analizi:** Kalite kontrolü (çözünürlük, parlaklık, bulanıklık), sarı/soluk alan, ağarma ve yeşil alan oranları.
- **Parsel Durum Panosu:** Parsellerin son durumu, önceki kayda göre trend oku, CSV dışa aktarma.

## Dosya Yapısı

| Dosya | Görevi |
|---|---|
| `app.py` | Streamlit arayüzü |
| `tema.py` | Görsel tema, risk kadranı, çubuklar, parsel panosu |
| `decision.py` | Karar motoru ve risk skoru hesabı |
| `vision.py` | Fotoğraf kalite ve renk analizi |
| `storage.py` | Kayıt tutma (`sune_kayitlari.json`), silme, CSV |
| `test_all.py` | Birim testleri |
| `.streamlit/config.toml` | Renk teması |
| `requirements.txt` | Bağımlılıklar |

## Yerelde Çalıştırma

```bash
pip install -r requirements.txt
python test_all.py
python -m streamlit run app.py
```

## Streamlit Community Cloud ile Yayınlama

1. https://share.streamlit.io adresinde GitHub ile giriş yap.
2. **Create app** → bu repoyu seç → **Main file path:** `app.py` → **Deploy**.
3. Python sürümü sorulursa 3.11 seç.

Kayıtlar varsayılan olarak ziyaretçinin kendi oturumunda tutulur, başka kullanıcılar göremez; sayfa kapanınca silinir (CSV olarak indirilebilir). Kendi bilgisayarında kalıcı dosya kaydı için `EURYSENSE_KALICI=1` ortam değişkenini ayarla.

## Sorumluluk Notu

Üretilen skor karar destek amaçlı bir etkileşim endeksidir. Kimyasal mücadele kararlarında resmi mücadele talimatları, bölgesel ekonomik zarar eşikleri ve ziraat mühendisi görüşü esas alınmalıdır.
