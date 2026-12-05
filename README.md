# EurySense — Buğday–Süne (*Eurygaster integriceps*) Karar Sistemi

Buğdayda süne (*Eurygaster integriceps*) – buğday etkileşimine yönelik; düşük maliyetli, akıllı telefon uyumlu, fenoloji, iklim ve örnekleme tabanlı karar destek prototipidir.

## Sistem Mimarisi

- `app.py`: **Çiftçi Modu (Sade)** ve **Bakanlık / Uzman Teknik Modu** sunan Streamlit arayüzü.
- `decision.py`: Buğday fenolojik evresi, süne dönemi/hasar belirtisi, çok noktalı örnekleme ortalaması, tarla içi yayılım, doğal düşman (*Trissolcus* vb.) etkisi, iklim girdileri (sıcaklık, bağıl nem, yağış) ve örnekleme güven notu üreten karar motoru.
- `vision.py`: Yüklenen saha fotoğraflarında çözünürlük, parlaklık ve keskinlik/bulanıklık kalite kontrolü ile canlı yeşil, sarı/soluk doku ve başak ağarması/saman tonu ön analizi ve manuel doğrulama fark hesabı.
- `storage.py`: Parsel bazlı kayıt yönetimi (`sune_kayitlari.json`), tekil kayıt silme, parsel geçmişi filtreleme ve CSV dışa aktarma modülü.
- `test_all.py`: Karar motoru, görüntü ön analizi ve kayıt/silme/CSV işlemlerini doğrulayan birim testleri.
- `requirements.txt`: Çalışma ortamı bağımlılıkları.

## Yerelde Çalıştırma ve Test

```bash
python test_all.py
python -m streamlit run app.py
```
