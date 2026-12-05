import csv
import io
import json
from pathlib import Path

VARSAYILAN_DOSYA = Path("sune_kayitlari.json")


def kayitlari_yukle(dosya: Path = VARSAYILAN_DOSYA) -> list[dict]:
    dosya = Path(dosya)
    if not dosya.exists():
        return []
    try:
        veri = json.loads(dosya.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    return veri if isinstance(veri, list) else []


def kayitlari_kaydet(kayitlar: list[dict], dosya: Path = VARSAYILAN_DOSYA) -> None:
    dosya = Path(dosya)
    dosya.write_text(json.dumps(kayitlar, ensure_ascii=False, indent=2), encoding="utf-8")


def parsel_gecmisi(kayitlar: list[dict], parsel: str) -> list[dict]:
    return [k for k in kayitlar if str(k.get("Parsel", "")) == str(parsel)]


def kayit_sil(kayitlar: list[dict], indeks: int) -> list[dict]:
    if 0 <= indeks < len(kayitlar):
        return kayitlar[:indeks] + kayitlar[indeks + 1:]
    return list(kayitlar)


def kayitlari_csv_bayt(kayitlar: list[dict]) -> bytes:
    if not kayitlar:
        return b""
    alanlar: list[str] = []
    for k in kayitlar:
        for anahtar in k:
            if anahtar not in alanlar:
                alanlar.append(anahtar)
    tampon = io.StringIO()
    yazici = csv.DictWriter(tampon, fieldnames=alanlar, extrasaction="ignore")
    yazici.writeheader()
    yazici.writerows(kayitlar)
    # utf-8-sig: Excel'de Türkçe karakterler doğru açılsın
    return tampon.getvalue().encode("utf-8-sig")
