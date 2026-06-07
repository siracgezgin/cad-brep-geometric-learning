# Source Generated with Decompyle++
# File: brep_gnn.cpython-310.pyc (Python 3.10)

__doc__ = '\nB-Rep GNN Model\n===============\n\nB-Rep topolojisi üzerinde çalışan Graph Neural Network modeli.\n\nMimari:\n1. Node features: Yüzey özellikleri (tip, alan, eğrilik, vb.)\n2. Edge index: Yüzey bitişiklik grafiği\n3. GNN Layers: Graph Convolution\n4. Pooling: Global mean/max pooling\n5. Output: Sınıflandırma veya embedding\n\nGörevler:\n- Parça sınıflandırma\n- Benzer parça arama (embedding)\n- Yüzey segmentasyonu\n\nKullanım:\n    from src.models.brep_gnn import BRepGNN, BRepGNNConfig\n    \n    config = BRepGNNConfig(\n        in_channels=25,\n        hidden_channels=64,\n        num_classes=10\n    )\n    model = BRepGNN(config)\n'
from dataclasses import dataclass
from typing import Optional, Tuple, Union
# WARNING: Decompyle incomplete
