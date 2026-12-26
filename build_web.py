"""
build_web.py — bygger Billig Protein-siden (én selvstændig HTML-fil).

Læser output/full_matrix_pdcaas.json, udvælger varer med kurator.py og
indsætter data i web/template.html. Al layout og JavaScript ligger i
skabelonen, så denne fil indeholder kun data-logik.

Brug:
  python build_web.py                    → web/index.html
  python build_web.py --out docs/index.html
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

from kurator import KATEGORIER, kurater

ROD = Path(__file__).resolve().parent
INPUT_FILE = ROD / "output" / "full_matrix_pdcaas.json"
TEMPLATE_FILE = ROD / "web" / "template.html"
FONT_FILE = ROD / "web" / "archivo.woff2"  # Archivo, SIL Open Font License
STANDARD_OUT = ROD / "web" / "index.html"
LOGO_MAPPE = ROD / "web" / "butikker"
LOGOER = {
    "Rema 1000": "rema", "Netto": "netto", "føtex": "foetex", "Bilka": "bilka", "Lidl": "lidl", "MENY": "meny", "SPAR": "spar",
    "Min Købmand": "minkobmand", "Kvickly": "kvickly", "SuperBrugsen": "superbrugsen", "Brugsen": "brugsen", "Coop 365": "coop365",
    "ABC Lavpris": "abc",
}
REPO_URL = "https://github.com/KielCode/billig-protein"

# Typiske værdier pr. 100 g rå vare (vises under "Næringsreference").
# PDCAAS-værdierne svarer til dem der bruges i pdcaas_lookup.py.
REFERENCE = [
    ("Fjerkræ", [
        ("Kyllingebrystfilet", 23.0, 1.5, 105, 0.91),
        ("Hel kylling (spiselig del)", 20.0, 9.0, 157, 0.91),
        ("Kyllingelår (spiselig del)", 18.0, 12.0, 180, 0.91),
        ("Kalkunbryst", 24.0, 1.5, 110, 0.91),
    ]),
    ("Okse", [
        ("Hakket oksekød 8–12 %", 20.0, 10.0, 170, 0.92),
        ("Oksebøf", 21.0, 6.0, 145, 0.92),
    ]),
    ("Svin", [
        ("Svinemørbrad", 21.0, 3.0, 115, 0.88),
        ("Hakket svinekød 8–12 %", 19.0, 10.0, 170, 0.88),
        ("Nakkefilet", 18.0, 15.0, 210, 0.88),
    ]),
    ("Fisk & skaldyr", [
        ("Tun i vand (dåse)", 26.0, 1.0, 115, 0.90),
        ("Laks", 20.0, 13.0, 200, 0.90),
        ("Torsk", 17.0, 0.7, 76, 0.90),
        ("Rejer", 16.0, 1.0, 72, 0.90),
    ]),
    ("Mejeri & æg", [
        ("Æg (1 stk. ≈ 60 g)", 12.5, 10.0, 140, 1.00),
        ("Skyr naturel", 11.0, 0.2, 63, 1.00),
        ("Skyr med smag", 8.0, 0.5, 75, 1.00),
        ("Hytteost 1,5 %", 13.0, 1.5, 75, 1.00),
        ("Skummetmælk", 3.5, 0.1, 35, 1.00),
        ("Skæreost 30+", 26.0, 16.0, 250, 1.00),
        ("Valleproteinpulver", 75.0, 6.0, 390, 1.00),
    ]),
    ("Plantebaseret", [
        ("Røde linser (tørre)", 24.0, 1.5, 340, 0.52),
        ("Kikærter (tørre)", 20.0, 6.0, 340, 0.71),
        ("Gule ærter (tørre)", 22.0, 1.5, 330, 0.69),
        ("Kidneybønner (dåse)", 8.0, 0.5, 100, 0.68),
        ("Tofu (fast)", 12.0, 7.0, 120, 0.91),
        ("Edamame", 11.0, 5.0, 120, 0.91),
    ]),
]


# Klima pr. kategori: kg CO2e pr. kg vare og g protein pr. 100 g for almindelige varer.
# Kilde: CONCITO (2024): Den Store Klimadatabase, version 1.2 (tal for Danmark, hentet 26-12-2026).
# Pålæg, proteinprodukter og færdigretter er for blandede til ét tal og er derfor ikke med.
KLIMA_KILDE = {
    "kylling": [("Kylling, hel", 3.27, 18.0), ("Kylling, bryst, rå", 5.20, 21.5), ("Kylling, lår, rå", 1.88, 18.7),
                ("Hakket kylling", 5.71, 18.0), ("Kalkun, kød, rå", 4.71, 21.3)],
    "okse": [("Oksekød, hakket, 5-10 % fedt", 50.61, 19.5), ("Oksekød, hakket, 10-15 % fedt", 48.04, 19.4),
             ("Oksekød, culotte", 67.82, 19.3), ("Oksekød, inderlår", 67.82, 22.3), ("Lammekød, kølle", 36.43, 17.9)],
    "svin": [("Grisefilet", 5.53, 22.3), ("Grisekød, hakket, 5-10 % fedt", 3.67, 18.4), ("Grisekød, nakkefilet", 4.69, 17.4),
             ("Grisemørbrad", 7.32, 21.2), ("Skinke, inderlår", 4.64, 21.4)],
    "fisk": [("Laks, opdræt, rå", 2.09, 15.8), ("Torsk, filet, rå", 2.81, 17.6), ("Tun i vand, konserves", 4.03, 23.9),
             ("Makrel, rå", 1.98, 17.8), ("Rejer, kogt, dybfrost", 8.40, 15.3)],
    "aeg": [("Æg, skrabehøns, rå", 0.97, 12.3)],
    "mejeri": [("Skyr, 0,2 % fedt", 1.03, 10.8), ("Hytteost 20+", 1.60, 13.0), ("Letmælk", 0.45, 3.4),
               ("Sødmælk", 0.50, 3.4), ("Yoghurt naturel", 0.73, 3.7)],
    "ost": [("Danbo 45+", 5.41, 23.2), ("Mozzarella 30+", 5.41, 28.3), ("Parmesan 32+", 5.41, 32.9),
            ("Feta 40+", 1.60, 19.0), ("Brie 45+", 1.60, 20.3)],
    "plante": [("Røde linser, tørrede", 3.08, 20.0), ("Kikærter, tørrede", 3.60, 20.4), ("Kidneybønner", 1.17, 5.0),
               ("Tofu", 2.09, 7.8), ("Plantefars, ærtebaseret", 0.88, 18.0)],
}


def klima() -> dict:
    """Kg CO2e pr. 100 g protein: midterværdi, laveste og højeste for hver kategori."""
    ud = {}
    for kat, varer in KLIMA_KILDE.items():
        v = [co2 / protein * 10 for _, co2, protein in varer]
        ud[kat] = {"tal": round(median(v), 1), "min": round(min(v), 1), "max": round(max(v), 1)}
    return ud


def logoer() -> dict:
    """Butikkernes egne ikoner som data-URI. Butikker uden ikon vises kun med navn."""
    return {navn: "data:image/png;base64," + base64.b64encode((LOGO_MAPPE / f"{fil}.png").read_bytes()).decode()
            for navn, fil in LOGOER.items()}


def csp(skabelon: str) -> str:
    """
    Content-Security-Policy: kun sidens eget script (genkendt på sin hash) må køre.
    Scriptet må derfor ikke bruge inline-handlers som onclick="…" eller onerror="…".
    """
    scripts = re.findall(r"<script>(.*?)</script>", skabelon, re.DOTALL)
    assert len(scripts) == 1, "Skabelonen skal indeholde præcis ét <script>"
    sha = base64.b64encode(hashlib.sha256(scripts[0].encode("utf-8")).digest()).decode()
    return "; ".join([
        "default-src 'none'",
        f"script-src 'sha256-{sha}'",
        "style-src 'unsafe-inline'",
        "img-src https: data:",
        "font-src data:",
        "base-uri 'none'",
        "form-action 'none'",
    ])


def byg(input_file: Path = INPUT_FILE, out: Path = STANDARD_OUT, meta_ekstra: dict | None = None) -> dict:
    """Bygger siden og returnerer statistik."""
    with open(input_file, encoding="utf-8") as f:
        rå = json.load(f)
    produkter, stat = kurater(rå.get("products", []))

    meta = {
        "genereret": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "antal": len(produkter),
        "repo": REPO_URL,
        **(meta_ekstra or {}),
    }
    data = {
        "meta": meta,
        "kategorier": KATEGORIER,
        "logoer": logoer(),
        "klima": klima(),
        "produkter": produkter,
        "reference": [
            {"gruppe": gruppe, "rows": [
                {"navn": n, "prot": p, "fedt": f, "kcal": k, "pdcaas": q} for n, p, f, k, q in rækker
            ]}
            for gruppe, rækker in REFERENCE
        ],
    }
    # "<" escapes, så et varenavn med fx "</script>" eller "<!--<script" aldrig kan ødelægge siden
    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

    skabelon = TEMPLATE_FILE.read_text(encoding="utf-8")
    assert skabelon.count("__DATA__") == 1, "Skabelonen skal indeholde __DATA__ præcis én gang"
    assert skabelon.count("__CSP__") == 1, "Skabelonen skal indeholde __CSP__ præcis én gang"
    font = base64.b64encode(FONT_FILE.read_bytes()).decode()
    # Data indsættes til sidst, så varenavne ikke kan ramme de andre pladsholdere
    html = skabelon.replace("__CSP__", csp(skabelon)).replace("__FONT__", font).replace("__DATA__", data_json)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")

    butikker = sorted({p["butik"] for p in produkter})
    print(f"✓ {out}  ({len(produkter)} varer, {len(butikker)} butikker, {len(html) // 1024} KB)")
    print(f"  Frasorteret: {stat}")
    return {**stat, "butikker": butikker}


def main() -> None:
    ap = argparse.ArgumentParser(description="Byg Billig Protein-siden")
    ap.add_argument("--out", type=Path, default=STANDARD_OUT, help="Hvor HTML-filen skal gemmes")
    ap.add_argument("--input", type=Path, default=INPUT_FILE)
    args = ap.parse_args()
    if not args.input.exists():
        print(f"FEJL: {args.input} ikke fundet — kør pdcaas_lookup.py først.")
        raise SystemExit(1)
    byg(args.input, args.out)


if __name__ == "__main__":
    main()
