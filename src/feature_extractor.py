# Source Generated with Decompyle++
# File: feature_extractor.cpython-310.pyc (Python 3.10)

__doc__ = '\nB-Rep Feature Extractor\n========================\n\nCAD geometrisinden GNN için özellik vektörleri çıkaran modül.\n\nHer yüzey (Face) için:\n- Yüzey tipi (plane, cylinder, cone, sphere, torus, nurbs)\n- Geometrik özellikler (alan, eğrilik, normal)\n- Parametrik bilgiler (yarıçap, eksen)\n\nKullanım:\n    from src.feature_extractor import BRepFeatureExtractor\n    \n    extractor = BRepFeatureExtractor(shape)\n    features = extractor.extract_all()\n'
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
# WARNING: Decompyle incomplete
