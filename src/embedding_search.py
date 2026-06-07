# Source Generated with Decompyle++
# File: embedding_search.cpython-310.pyc (Python 3.10)

__doc__ = '\nEmbedding ve Benzerlik Arama Sistemi\n====================================\n\nCAD parçaları için vektör embedding çıkarma ve FAISS ile\nbenzerlik araması yapan modül.\n\nKullanım:\n    from src.embedding_search import EmbeddingIndex\n    \n    # Index oluştur\n    index = EmbeddingIndex(model, dimension=128)\n    index.add_from_directory("data/parts")\n    \n    # Benzer parça ara\n    results = index.search("query.step", k=5)\n'
import os
import json
import pickle
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Union
from dataclasses import dataclass
import numpy as np
# WARNING: Decompyle incomplete
