#!/usr/bin/env python3
"""
FGEN2 Veri Seti Kategorizasyon Script'i
Bu script FGEN2 dosyalarını analiz edip kategorilere ayırır
"""

import os
import re
import json
import shutil
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Tuple

# Kaynak dizin
SOURCE_DIR = Path("/home/sirac/CAD/data/FGEN2_")
# Hedef dizin (eğitim verileri)
TARGET_DIR = Path("/home/sirac/CAD/data/training_fgen2")

# Kategori tanımları - dosya isimlerindeki pattern'lere göre
CATEGORY_PATTERNS = {
    # Ana parça tipleri
    "plastic_main": [
        r"MAIN.*PLASTIC",
        r"M120PL10[17]", # Main plastic (RH/LH)
    ],
    "plastic_bushing": [
        r"BUSHING",
        r"M120PL10[345]", # Bushing parçaları
    ],
    "plastic_control_disc": [
        r"CONTROL.*DISC",
        r"M120PL10[68]", # Control disc (RH/LH)
    ],
    "plastic_cap": [
        r"PLASTIC.*CAP",
        r"M120PL102.*00E",
    ],
    "foam": [
        r"FOAM",
        r"M120SU",
    ],
    "cover": [
        r"COVER",
        r"M120KL",
    ],
    "headrest": [
        r"HEADREST",
        r"M120BK",
        r"M120BR", # Headrest tube
    ],
    "armrest": [
        r"ARMREST",
        r"M120KC",
    ],
    "spring": [
        r"SPRING",
        r"LOCKING.*BAR",
        r"M120SP",
        r"M120YY",
    ],
    "fastener": [
        r"BOLT",
        r"SCREW",
        r"SPEEDNUT",
        r"NUT",
        r"PIN",
        r"M120BC",
        r"M120BP",
        r"W[0-9]{6}", # Ford fastener kodları
    ],
    "damper": [
        r"DAMPER",
        r"RING",
    ],
    "seat_frame": [
        r"PZ31-V621",
        r"PZ31-V622",
        r"PZ31-V62[89]",
    ],
    "seat_back": [
        r"PZ31-B61",
        r"PZ31-B64",
        r"PZ31-K61",
        r"PZ31-K64",
    ],
    "seat_cushion": [
        r"PZ31-U64",
        r"CSHN",
        r"CUSHION",
    ],
    "wiring": [
        r"WIR",
        r"WIRE",
        r"14[A-D]",
        r"JX6T.*WIR",
    ],
    "assembly": [
        r"ASM",
        r"ASY",
        r"COMPLETE",
        r"S617[01]",
        r"S608",
    ],
    "heating_element": [
        r"HT.*BACK",
        r"HT.*CSHN",
        r"HEATING",
        r"ELEM.*HT",
    ],
}


def categorize_file(filename: str) -> str:
    """Dosya adına göre kategori belirle"""
    upper_name = filename.upper()

    for category, patterns in CATEGORY_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, upper_name):
                return category

    # Bilinmeyen kategoriler için ek kontroller
    if upper_name.startswith("DI-V710"):
        return "di_component" # Digital component
    elif upper_name.startswith("JU5A") or upper_name.startswith("JX7"):
        return "jx_component"
    elif upper_name.startswith("HU5A") or upper_name.startswith("H1BB"):
        return "hu_component"
    elif upper_name.startswith("LV4B") or upper_name.startswith("LM2A"):
        return "lv_component"
    elif upper_name.startswith("PZ31"):
        return "pz_component"
    elif upper_name.startswith("PU5A"):
        return "pu_component"
    elif upper_name.startswith("V710"):
        return "v710_component"
    elif upper_name.startswith("MRK") or upper_name.startswith("MK4"):
        return "mrk_component"
    else:
        return "other"


def analyze_dataset() -> Dict[str, List[str]]:
    """Veri setini analiz et ve kategorilere ayır"""
    categories = defaultdict(list)

    for file in SOURCE_DIR.glob("*.stp"):
        category = categorize_file(file.name)
        categories[category].append(file.name)

    return dict(categories)


def create_training_structure(categories: Dict[str, List[str]],
                              min_samples: int = 3) -> Dict[str, int]:
    """Eğitim dizin yapısını oluştur (yeterli örneği olan kategoriler için)"""

    # Hedef dizini oluştur
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    stats = {}

    for category, files in categories.items():
        if len(files) >= min_samples:
            # Kategori dizini oluştur
            cat_dir = TARGET_DIR / category
            cat_dir.mkdir(exist_ok=True)

            # Dosyaları kopyala (sembolik link olarak - disk tasarrufu)
            copied = 0
            for filename in files:
                src = SOURCE_DIR / filename
                dst = cat_dir / filename
                if src.exists() and not dst.exists():
                    try:
                        # Sembolik link oluştur
                        dst.symlink_to(src)
                        copied += 1
                    except Exception as e:
                        print(f"Hata: {filename} - {e}")

            stats[category] = len(files)
            print(f"  {category}: {len(files)} dosya")
        else:
            print(f"  {category}: {len(files)} dosya (yetersiz, atlanıyor)")

    return stats


def generate_report(categories: Dict[str, List[str]]) -> str:
    """Kategorizasyon raporu oluştur"""
    report = []
    report.append("# FGEN2 Veri Seti Kategorizasyon Raporu\n")
    report.append(f"**Toplam Dosya:** {sum(len(f) for f in categories.values())}\n")
    report.append(f"**Kategori Sayısı:** {len(categories)}\n\n")

    report.append("## Kategori Dağılımı\n")
    report.append("| Kategori | Dosya Sayısı |")
    report.append("|----------|--------------|")

    sorted_cats = sorted(categories.items(), key=lambda x: len(x[1]), reverse=True)
    for cat, files in sorted_cats:
        report.append(f"| {cat} | {len(files)} |")

    report.append("\n## Örnek Dosyalar\n")
    for cat, files in sorted_cats[:10]:
        report.append(f"\n### {cat}")
        for f in files[:3]:
            report.append(f"- `{f}`")

    return "\n".join(report)


def main():
    print("=" * 60)
    print("FGEN2 Veri Seti Kategorizasyonu")
    print("=" * 60)

    # Analiz
    print("\n Veri seti analiz ediliyor...")
    categories = analyze_dataset()

    # Rapor
    print(f"\n {len(categories)} kategori bulundu:\n")
    for cat, files in sorted(categories.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"  {cat:25} : {len(files):4} dosya")

    # Eğitim yapısı oluştur
    print("\n" + "=" * 60)
    print(" Eğitim dizin yapısı oluşturuluyor...")
    print("=" * 60 + "\n")

    stats = create_training_structure(categories, min_samples=3)

    # Rapor kaydet
    report = generate_report(categories)
    report_path = TARGET_DIR / "category_report.md"
    report_path.write_text(report)
    print(f"\n Rapor kaydedildi: {report_path}")

    # Özet JSON kaydet
    summary = {
        "total_files": sum(len(f) for f in categories.values()),
        "categories": {k: len(v) for k, v in categories.items()},
        "training_categories": stats,
    }
    summary_path = TARGET_DIR / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2))
    print(f"  Özet kaydedildi: {summary_path}")

    print("\n" + "=" * 60)
    print(" Kategorizasyon tamamlandı!")
    print("=" * 60)


if __name__ == "__main__":
    main()
