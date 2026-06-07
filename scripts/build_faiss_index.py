#!/usr/bin/env python3
"""
FGEN2 verisi ile FAISS indeksi oluştur
Benzerlik araması için embedding vektörlerini indeksle
"""

import sys
import json
from pathlib import Path
from typing import List, Dict
import numpy as np

# PyTorch
import torch

# FAISS
try:
    import faiss
except ImportError:
    print(" FAISS yüklü değil: pip install faiss-cpu")
    sys.exit(1)

# OCC
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.IFSelect import IFSelect_RetDone
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopAbs import TopAbs_FACE

# Local
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN, BRepGNNConfig

# Paths
FGEN2_DIR = Path("/home/sirac/CAD/data/FGEN2_")
CHECKPOINT_PATH = Path("/home/sirac/CAD/checkpoints/best_model_fgen2.pt")
INDEX_DIR = Path("/home/sirac/CAD/index")
INDEX_DIR.mkdir(exist_ok=True)


def load_model():
    """Model yükle"""
    checkpoint = torch.load(CHECKPOINT_PATH, map_location='cpu')
    config = BRepGNNConfig(**checkpoint['config'])
    model = BRepGNN(config)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    return model, checkpoint['label_map']


def get_embedding(model, filepath: Path) -> np.ndarray:
    """CAD dosyasından embedding çıkar"""
    # CAD oku
    reader = STEPControl_Reader()
    status = reader.ReadFile(str(filepath))

    if status != IFSelect_RetDone:
        return None

    reader.TransferRoots()
    shape = reader.OneShape()

    if shape is None or shape.IsNull():
        return None

    # Yüzey say
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    count = 0
    while exp.More():
        count += 1
        exp.Next()

    if count < 4 or count > 500:
        return None

    # Özellik çıkar
    extractor = BRepFeatureExtractor(shape)
    extractor.extract_all()
    node_features = extractor.to_feature_matrix()

    if node_features is None or len(node_features) < 4:
        return None

    # Graf oluştur
    builder = GraphBuilder(shape)
    pyg_data = builder.build_pyg_data(node_features)

    if pyg_data is None:
        return None

    # Embedding al (model'dan son FC öncesi çıkış)
    with torch.no_grad():
        # Forward pass
        x = pyg_data.x
        edge_index = pyg_data.edge_index

        # GNN katmanları
        for conv, bn in zip(model.convs, model.batch_norms):
            x = conv(x, edge_index)
            x = bn(x)
            x = torch.relu(x)

        # Global pooling
        x = x.mean(dim=0) # [hidden_dim]

    return x.numpy()


def main():
    print("=" * 60)
    print(" FAISS İndeks Oluşturma")
    print("=" * 60)

    # Model yükle
    print("\n Model yükleniyor...")
    model, label_map = load_model()
    print(f" Model yüklendi ({len(label_map)} sınıf)")

    # Embedding boyutu
    hidden_dim = model.config.hidden_channels
    print(f" Embedding boyutu: {hidden_dim}")

    # Dosyaları işle
    print("\n CAD dosyaları işleniyor...")

    embeddings = []
    metadata = []

    # Küçük dosyaları al
    all_files = list(FGEN2_DIR.glob("*.stp"))
    all_files.sort(key=lambda f: f.stat().st_size)
    small_files = [f for f in all_files if f.stat().st_size < 1_000_000]

    print(f" {len(small_files)} dosya işlenecek...")

    for i, filepath in enumerate(small_files[:100]):
        try:
            emb = get_embedding(model, filepath)

            if emb is not None:
                embeddings.append(emb)
                metadata.append({
                    "filename": filepath.name,
                    "path": str(filepath),
                    "size": filepath.stat().st_size
                })

                if len(embeddings) % 10 == 0:
                    print(f"   [{len(embeddings)}] {filepath.name[:40]}...")

        except Exception as e:
            continue

    print(f"\n {len(embeddings)} embedding oluşturuldu")

    if len(embeddings) < 5:
        print(" Yeterli embedding yok!")
        return

    # FAISS indeksi oluştur
    print("\n FAISS indeksi oluşturuluyor...")

    embeddings_np = np.array(embeddings).astype('float32')

    # L2 normalize (cosine similarity için)
    faiss.normalize_L2(embeddings_np)

    # IndexFlatIP (Inner Product = Cosine Similarity for normalized vectors)
    index = faiss.IndexFlatIP(hidden_dim)
    index.add(embeddings_np)

    print(f" İndeks boyutu: {index.ntotal}")

    # Kaydet
    faiss.write_index(index, str(INDEX_DIR / "faiss_fgen2.index"))

    with open(INDEX_DIR / "faiss_fgen2_metadata.json", "w") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(f"\n İndeks kaydedildi: {INDEX_DIR}")
    print(f" - faiss_fgen2.index")
    print(f" - faiss_fgen2_metadata.json")

    # Test: benzerlik araması
    print("\n Test: Benzerlik araması...")

    query = embeddings_np[0:1] # İlk dosya query
    D, I = index.search(query, 5) # Top 5

    print(f" Query: {metadata[0]['filename']}")
    print(f" Benzer dosyalar:")
    for j, (idx, score) in enumerate(zip(I[0], D[0])):
        print(f"   {j+1}. {metadata[idx]['filename'][:40]}... (skor: {score:.3f})")

    print("\n" + "=" * 60)
    print(" FAISS indeksi hazır!")
    print("=" * 60)


if __name__ == "__main__":
    main()
