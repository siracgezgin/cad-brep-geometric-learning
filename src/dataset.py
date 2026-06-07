# Source Generated with Decompyle++
# File: dataset.cpython-310.pyc (Python 3.10)

__doc__ = '\nCAD Dataset\n===========\n\nSTEP dosyalarından PyTorch Geometric Dataset oluşturan modül.\n\nKullanım:\n    from src.dataset import CADDataset\n    \n    dataset = CADDataset(\n        root="data/training",\n        categories=["box", "cylinder", "sphere"]\n    )\n'
from pathlib import Path
from typing import List, Dict, Optional, Callable, Tuple
import os
import json
import numpy as np
# WARNING: Decompyle incomplete
