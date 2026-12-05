import streamlit as st

RENKLER = {
    "success": ("#3DDC84", "🟢", "Rahat ol, şimdilik ilaçlamaya gerek yok"),
    "warning": ("#F5B83D", "🟡", "Dikkat! Tarlayı yakından izle"),
    "error": ("#FF5A5F", "🔴", "Acil! Ziraat mühendisine danış"),
    "info": ("#5AB0FF", "🔵", "Hasat zamanı, yeni ilaç gerekmez"),
}

CSS = """
<style>
.stApp{background:radial-gradient(1200px 600px at 10% -10%,#17301f 0%,#0B1510 55%) fixed;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#10231a,#0B1510);border-right:1px solid #24402e;}
.block-container{padding-top:1.5rem;max-width:1200px;}
.hero{background:linear-gradient(120deg,#1f5a34 0%,#2f7d46 45%,#c9972b 100%);border-radius:22px;padding:28px 32px;
box-shadow:0 12px 40px rgba(0,0,0,.45);margin-bottom:18px;position:relative;overflow:hidden;}
.hero:after{content:"🌾";position:absolute;right:24px;bottom:-24px;font-size:150px;opacity:.18;}
.hero h1{margin:0;font-size:2.2rem;color:#fff;line-height:1.15;}
.hero p{margin:8px 0 14px;color:#f3ecd0;font-size:1.05rem;}
.chip{display:inline-block;background:rgba(0,0,0,.28);border:1px solid rgba(255,255,255,.25);color:#fff;
border-radius:999px;padding:5px 14px;margin:3px 6px 3px 0;font-size:.88rem;}
.stTabs [data-baseweb="tab-list"]{gap:8px;}
.stTabs [data-baseweb="tab"]{background:#13241A;border-radius:12px;padding:10px 18px;border:1px solid #24402e;}
.stTabs [aria-selected="true"]{background:#1f5a34;border-color:#F5B83D;}
.stTabs [data-baseweb="tab-highlight"]{display:none;}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,#2f9e55,#F5B83D);color:#0B1510;font-weight:800;
font-size:1.1rem;border:none;border-radius:14px;padding:.8rem 1rem;box-shadow:0 8px 24px rgba(245,184,61,.25);}
.stButton>button[kind="primary"]:hover{transform:translateY(-2px);filter:brightness(1.08);}
.sonuc{display:flex;gap:26px;align-items:center;flex-wrap:wrap;background:#13241A;border:2px solid var(--c);
border-radius:22px;padding:22px 26px;margin:14px 0;box-shadow:0 0 36px color-mix(in srgb,var(--c) 30%,transparent);}
.sonuc .gauge{flex:0 0 230px;text-align:center;}
.sonuc .metin{flex:1;min-width:240px;}
.kolay{font-size:1.6rem;font-weight:800;color:var(--c);line-height:1.25;}
.baslik{font-size:.85rem;letter-spacing:.06em;color:#9db5a5;margin:6px 0 10px;}
.sonuc p{font-size:1.05rem;margin:0 0 12px;}
.cip{display:inline-block;background:#0B1510;border:1px solid #24402e;border-radius:10px;padding:5px 12px;margin:3px 6px 3px 0;font-size:.9rem;}
@media(max-width:640px){.hero h1{font-size:1.5rem;}.hero:after{font-size:90px;}.kolay{font-size:1.3rem;}}
</style>
"""

EK_CSS = """
<style>
.adimlar{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:6px 0 12px;}
.adim{background:#13241A;border:1px solid #24402e;border-radius:18px;padding:16px 18px;}
.adim .no{display:inline-block;background:#F5B83D;color:#0B1510;font-weight:800;border-radius:50%;width:30px;height:30px;line-height:30px;text-align:center;margin-bottom:8px;}
.adim b{display:block;font-size:1.05rem;margin-bottom:4px;}
.adim span{color:#b8cbbd;font-size:.93rem;}
.cubuk{display:flex;align-items:center;gap:12px;margin:8px 0;}
.cubuk .et{flex:0 0 190px;font-size:.92rem;}
.cubuk .iz{flex:1;background:#0B1510;border-radius:999px;height:14px;overflow:hidden;border:1px solid #24402e;}
.cubuk .dl{height:100%;border-radius:999px;}
.cubuk .sy{flex:0 0 78px;text-align:right;font-weight:700;font-size:.92rem;}
.panobas{display:flex;gap:12px;flex-wrap:wrap;margin:6px 0 14px;}
.panobas div{background:#13241A;border:1px solid #24402e;border-radius:14px;padding:10px 18px;font-size:.95rem;}
.pano{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px;margin-bottom:16px;}
.parsel{border-radius:18px;padding:16px 18px;background:#13241A;border:2px solid var(--c);
box-shadow:0 0 22px color-mix(in srgb,var(--c) 25%,transparent);}
.parsel .ad{font-weight:800;font-size:1.05rem;}
.parsel .sk{font-size:2.2rem;font-weight:800;color:var(--c);line-height:1.1;}
.parsel .alt{color:#9db5a5;font-size:.82rem;}
@media(max-width:640px){.cubuk .et{flex-basis:120px;}}
</style>
"""


def nasil_kullanilir() -> None:
    st.markdown(
        '<div class="adimlar">'
        '<div class="adim"><div class="no">1</div><b>Tarlada say</b><span>Tarlanın kenarından ve içinden en az 5 noktaya bak, gördüğün süneleri say.</span></div>'
        '<div class="adim"><div class="no">2</div><b>Bilgileri gir</b><span>Buğdayın evresini seç, nokta sayısını ve toplam gördüğün adedi yaz.</span></div>'
        '<div class="adim"><div class="no">3</div><b>Önerini al</b><span>Renkli gösterge ne yapman gerektiğini söyler. Kırmızıysa mühendise danış.</span></div>'
        "</div>",
        unsafe_allow_html=True,
    )


def katki_cubuklari(katkilar: dict) -> None:
    if not katkilar:
        return
    en_buyuk = max(max(abs(v) for v in katkilar.values()), 1.0)
    satirlar = ""
    for ad, v in katkilar.items():
        renk = "#FF8A5B" if v > 0 else ("#3DDC84" if v < 0 else "#5b7565")
        genislik = max(2.0, abs(v) / en_buyuk * 100)
        satirlar += (
            f'<div class="cubuk"><div class="et">{ad}</div><div class="iz"><div class="dl" '
            f'style="width:{genislik:.0f}%;background:{renk}"></div></div><div class="sy" style="color:{renk}">{v:+.1f}</div></div>'
        )
    st.markdown(
        "<b>🔎 Skoru ne etkiledi?</b> <span style='color:#9db5a5;font-size:.85rem'>(turuncu: riski artırır, yeşil: azaltır)</span>" + satirlar,
        unsafe_allow_html=True,
    )


def parsel_panosu(kayitlar: list) -> None:
    son: dict[str, list] = {}
    for k in kayitlar:
        son.setdefault(str(k.get("Parsel", "Parsel")), []).append(k)
    kartlar, sayac = "", {"success": 0, "warning": 0, "error": 0}
    for ad, gecmis in son.items():
        k = gecmis[-1]
        r = k.get("Risk_Skoru")
        r = r if isinstance(r, (int, float)) else 0
        seviye = "success" if r < 35 else ("warning" if r < 70 else "error")
        sayac[seviye] += 1
        ok = ""
        onceki = gecmis[-2].get("Risk_Skoru") if len(gecmis) > 1 else None
        if isinstance(onceki, (int, float)):
            ok = " ↗" if r > onceki else (" ↘" if r < onceki else " →")
        kartlar += (
            f'<div class="parsel" style="--c:{RENKLER[seviye][0]}"><div class="ad">{RENKLER[seviye][1]} {ad}</div>'
            f'<div class="sk">{int(r)}<small style="font-size:.9rem"> /100{ok}</small></div>'
            f'<div class="alt">{k.get("Tarih_Saat", "-")} · {len(gecmis)} kayıt</div></div>'
        )
    ozet = (
        f'<div class="panobas"><div>🌾 <b>{len(son)}</b> parsel</div><div>🟢 <b>{sayac["success"]}</b> rahat</div>'
        f'<div>🟡 <b>{sayac["warning"]}</b> izlenmeli</div><div>🔴 <b>{sayac["error"]}</b> acil</div></div>'
    )
    st.markdown("### 🗺️ Parsel Durum Panosu" + ozet + f'<div class="pano">{kartlar}</div>', unsafe_allow_html=True)


def uygula() -> None:
    st.markdown(CSS + EK_CSS, unsafe_allow_html=True)


def hero() -> None:
    st.markdown(
        '<div class="hero"><h1>EurySense</h1>'
        "<p>Buğdayda süne için akıllı karar asistanı: tarlandaki sayımı gir, ne yapacağını saniyeler içinde öğren.</p>"
        '<span class="chip">📱 Telefon uyumlu</span><span class="chip">🌱 Gelişim evresine duyarlı</span>'
        '<span class="chip">🌡️ İklim destekli</span><span class="chip">📷 Fotoğraf analizi</span>'
        '<span class="chip">👩‍🌾 Çiftçi dostu</span></div>',
        unsafe_allow_html=True,
    )


def _kadran(skor: int, renk: str) -> str:
    uzunluk = 251.3
    dolu = max(0, min(100, skor)) / 100 * uzunluk
    return (
        '<svg viewBox="0 0 200 125" width="100%">'
        '<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#24402e" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="{renk}" stroke-width="16" stroke-linecap="round" '
        f'stroke-dasharray="{dolu:.1f} {uzunluk}"/>'
        f'<text x="100" y="92" text-anchor="middle" font-size="40" font-weight="800" fill="{renk}">{skor}</text>'
        '<text x="100" y="114" text-anchor="middle" font-size="11" fill="#9db5a5">RİSK SKORU / 100</text></svg>'
    )


def sonuc_karti(cikti, ort: float, degisim: int | None = None) -> None:
    renk, ikon, kolay = RENKLER.get(cikti.seviye, RENKLER["info"])
    cipler = f'<span class="cip">📍 Nokta başına ortalama: <b>{ort}</b></span>'
    if degisim is not None:
        cipler += f'<span class="cip">📈 Önceki kayda göre: <b>{degisim:+d} puan</b></span>'
    st.markdown(
        f'<div class="sonuc" style="--c:{renk}"><div class="gauge">{_kadran(cikti.risk_skoru, renk)}</div>'
        f'<div class="metin"><div class="kolay">{ikon} {kolay}</div><div class="baslik">{cikti.baslik}</div>'
        f"<p>👉 <b>Ne yapmalı?</b> {cikti.onerilen_eylem}</p>{cipler}</div></div>",
        unsafe_allow_html=True,
    )
