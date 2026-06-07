#!/usr/bin/env python3
"""
FGEN2 Veri Kalite Kontrolü
Bozuk STEP dosyalarını tespit eder
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, List, Tuple
import traceback

# PythonOCC import
try:
    from OCC.Core.STEPControl import STEPControl_Reader
    from OCC.Core.IFSelect import IFSelect_RetDone
    from OCC.Core.TopExp import TopExp_Explorer
    from OCC.Core.TopAbs import TopAbs_FACE, TopAbs_SOLID
except ImportError:
    print(" PythonOCC bulunamadı. Lütfen 'conda activate cad-ai' ile ortamı aktive edin.")
    sys.exit(1)

# Kaynak dizin
SOURCE_DIR = Path("/home/sirac/CAD/data/FGEN2_")
REPORT_PATH = Path("/home/sirac/CAD/data/training_fgen2/quality_report.json")


def check_step_file(filepath: Path) -> Dict:
    """STEP dosyasını kontrol et"""
    result = {
        "filename": filepath.name,
        "size_mb": filepath.stat().st_size / (1024 * 1024),
        "status": "unknown",
        "num_faces": 0,
        "num_solids": 0,
        "error": None,
    }

    try:
        reader = STEPControl_Reader()
        status = reader.ReadFile(str(filepath))

        if status != IFSelect_RetDone:
            result["status"] = "read_error"
            result["error"] = "STEP dosyası okunamadı"
            return result

        reader.TransferRoots()
        shape = reader.OneShape()

        if shape.IsNull():
            result["status"] = "empty"
            result["error"] = "Shape boş"
            return result

        # Yüzey sayısı
        face_exp = TopExp_Explorer(shape, TopAbs_FACE)
        while face_exp.More():
            result["num_faces"] += 1
            face_exp.Next()

        # Solid sayısı
        solid_exp = TopExp_Explorer(shape, TopAbs_SOLID)
        while solid_exp.More():
            result["num_solids"] += 1
            solid_exp.Next()

        if result["num_faces"] == 0:
            result["status"] = "no_faces"
            result["error"] = "Yüzey bulunamadı"
        elif result["num_faces"] < 4:
            result["status"] = "minimal"
            result["error"] = f"Çok az yüzey ({result['num_faces']})"
        else:
            result["status"] = "ok"

    except Exception as e:
        result["status"] = "exception"
        result["error"] = str(e)

    return result


def main():
    print("=" * 60)
    print("FGEN2 Veri Kalite Kontrolü")
    print("=" * 60)

    files = list(SOURCE_DIR.glob("*.stp"))
    total = len(files)
    print(f"\n Toplam {total} dosya kontrol edilecek...\n")

    results = {
        "ok": [],
        "read_error": [],
        "empty": [],
        "no_faces": [],
        "minimal": [],
        "exception": [],
        "unknown": [],
    }

    # Sadece ilk 50 dosyayı kontrol et (hızlı test)
    sample_size = min(50, total)
    print(f"⏱ Hızlı test: İlk {sample_size} dosya kontrol ediliyor...\n")

    for i, filepath in enumerate(files[:sample_size]):
        result = check_step_file(filepath)
        results[result["status"]].append(result)

        status_icon = "" if result["status"] == "ok" else "" if result["status"] == "minimal" else ""
        print(f" [{i+1:3}/{sample_size}] {status_icon} {filepath.name[:50]}... ({result['num_faces']} faces)")

    # Özet
    print("\n" + "=" * 60)
    print(" Kalite Raporu Özeti")
    print("=" * 60)

    print(f"\n Başarılı (OK): {len(results['ok'])}")
    print(f" Minimal yüzey: {len(results['minimal'])}")
    print(f" Okuma hatası: {len(results['read_error'])}")
    print(f" Boş shape: {len(results['empty'])}")
    print(f" Yüzey yok: {len(results['no_faces'])}")
    print(f" Exception: {len(results['exception'])}")

    # Başarı oranı
    ok_count = len(results['ok']) + len(results['minimal'])
    success_rate = (ok_count / sample_size) * 100
    print(f"\n Başarı oranı: {success_rate:.1f}%")

    # Sonuçları kaydet
    report = {
        "total_checked": sample_size,
        "total_files": total,
        "success_rate": success_rate,
        "summary": {k: len(v) for k, v in results.items()},
        "problematic_files": results["read_error"] + results["empty"] + results["no_faces"] + results["exception"],
    }

    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\n Rapor kaydedildi: {REPORT_PATH}")

    if results["exception"]:
        print("\n Exception alan dosyalar:")
        for r in results["exception"][:5]:
            print(f" - {r['filename']}: {r['error']}")

    print("\n" + "=" * 60)
    print(" Kalite kontrolü tamamlandı!")
    print("=" * 60)


if __name__ == "__main__":
    main()
