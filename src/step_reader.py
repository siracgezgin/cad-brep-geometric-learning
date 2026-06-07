# Source Generated with Decompyle++
# File: step_reader.cpython-310.pyc (Python 3.10)

__doc__ = '\nSTEP Dosya Okuyucu\n==================\n\nSTEP (ISO 10303-21) dosyalarını okuyup B-Rep yapısına dönüştüren modül.\n\nKullanım:\n    from src.step_reader import STEPReader\n    \n    reader = STEPReader("part.step")\n    shape = reader.read()\n    \n    # Temel istatistikler\n    stats = reader.get_statistics()\n    print(f"Yüzey sayısı: {stats[\'num_faces\']}")\n'
from typing import Optional, Dict, Any, List
from pathlib import Path
# WARNING: Decompyle incomplete
