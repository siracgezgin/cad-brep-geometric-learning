# Source Generated with Decompyle++
# File: graph_builder.cpython-310.pyc (Python 3.10)

__doc__ = '\nGraph Builder (Adjancency Graph)\n=================================\n\nB-Rep topolojisinden GNN için çizge (graph) yapısı oluşturan modül.\n\nFace Adjacency Graph (FAG):\n- Düğümler (Nodes): Her bir yüzey (TopoDS_Face)\n- Kenarlar (Edges): Ortak kenar (TopoDS_Edge) paylaşan yüzeyler arasında\n\nKullanım:\n    from src.graph_builder import GraphBuilder\n    \n    builder = GraphBuilder(shape)\n    graph_data = builder.build_pyg_data(features)\n'
from typing import Dict, List, Tuple, Any, Optional, Set
from dataclasses import dataclass
import numpy as np
# WARNING: Decompyle incomplete
