#!/usr/bin/env python3
"""
FGEN2 Demo Script
=================

Bu script tüm sistemi baştan sona test eder:
1. CAD dosyası yükle
2. Sınıflandırma yap
3. Benzer parça ara
4. Sonuçları göster
"""

import sys
import json
from pathlib import Path
import numpy as np
import torch
import faiss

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
CHECKPOINT_PATH = Path("/home/sirac/CAD/checkpoints/best_model_fgen2.pt")
INDEX_PATH = Path("/home/sirac/CAD/index/faiss_fgen2.index")
METADATA_PATH = Path("/home/sirac/CAD/index/faiss_fgen2_metadata.json")


def load_model():
    """Model yükle"""
    checkpoint = torch.load(CHECKPOINT_PATH, map_location='cpu')
    config = BRepGNNConfig(**checkpoint['config'])
    model = BRepGNN(config)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    return model, checkpoint['label_map']


    def load_faiss():
        """FAISS indeksi yükle"""
        index = faiss.read_index(str(INDEX_PATH))
        with open(METADATA_PATH) as f:
            metadata = json.load(f)
            return index, metadata


            def analyze_cad(filepath: Path, model, label_map, faiss_index, faiss_metadata):
                """CAD dosyasını analiz et"""
                print(f"\n{'='*60}")
                print(f" Dosya: {filepath.name}")
                print(f"{'='*60}")

                # CAD oku
                reader = STEPControl_Reader()
                status = reader.ReadFile(str(filepath))

                if status != IFSelect_RetDone:
                    print(" Dosya okunamadı!")
                    return

                    reader.TransferRoots()
                    shape = reader.OneShape()

                    if shape is None or shape.IsNull():
                        print(" Shape boş!")
                        return

                        # Yüzey say
                        exp = TopExp_Explorer(shape, TopAbs_FACE)
                        face_count = 0
                        while exp.More():
                            face_count += 1
                            exp.Next()

                            print(f" Yüzey sayısı: {face_count}")
                            print(f" Dosya boyutu: {filepath.stat().st_size / 1024:.1f} KB")

                            # Özellik çıkar
                            extractor = BRepFeatureExtractor(shape)
                            extractor.extract_all()
                            node_features = extractor.to_feature_matrix()

                            # Graf oluştur
                            builder = GraphBuilder(shape)
                            pyg_data = builder.build_pyg_data(node_features)

                            # === 1. SINIFLANDIRMA ===
                            print(f"\n SINIFLANDIRMA")
                            print("-" * 40)

                            with torch.no_grad():
                                logits = model(pyg_data.x, pyg_data.edge_index, None)
                                probs = torch.softmax(logits, dim=1)
                                pred = logits.argmax(dim=1).item()
                                confidence = probs.max().item()

                                predicted_class = label_map.get(pred, 'unknown')

                                print(f" Tahmin: {predicted_class.upper()}")
                                print(f" Güven: {confidence:.1%}")
                                print(f"\n Tüm olasılıklar:")
                                for i, cat in label_map.items():
                                    bar = "" * int(probs[0][i].item() * 20)
                                    print(f" {cat:18}: {probs[0][i].item():5.1%} {bar}")

                                    # === 2. BENZERLİK ARAMASI ===
                                    print(f"\n BENZERLİK ARAMASI")
                                    print("-" * 40)

                                    # Embedding al
                                    with torch.no_grad():
                                        x = pyg_data.x
                                        edge_index = pyg_data.edge_index

                                        for conv, bn in zip(model.convs, model.batch_norms):
                                            x = conv(x, edge_index)
                                            x = bn(x)
                                            x = torch.relu(x)

                                            embedding = x.mean(dim=0).numpy().astype('float32').reshape(1, -1)
                                            faiss.normalize_L2(embedding)

                                            # FAISS arama
                                            D, I = faiss_index.search(embedding, 5)

                                            print(" En benzer 5 parça:")
                                            for j, (idx, score) in enumerate(zip(I[0], D[0])):
                                                similar_file = faiss_metadata[idx]['filename']
                                                print(f" {j+1}. {similar_file[:45]:45} ({score:.1%})")

                                                print(f"\n{'='*60}\n")


                                                def main():
                                                    print("\n" + "="*60)
                                                    print(" FGEN2 CAD ANALİZ DEMİ")
                                                    print("="*60)

                                                    # Load
                                                    print("\n Yükleniyor...")
                                                    model, label_map = load_model()
                                                    print(f" Model (5 sınıf: {', '.join(label_map.values())})")

                                                    faiss_index, faiss_metadata = load_faiss()
                                                    print(f" FAISS ({faiss_index.ntotal} parça)")

                                                    # Test dosyaları
                                                    test_files = [
                                                        Path("/home/sirac/CAD/data/FGEN2_/CAPTAIN_CHAIR_LOCKING_BAR_STUDY_4_200820.stp"),
                                                        Path("/home/sirac/CAD/data/FGEN2_/M120BC101_00E_CAPTAIN_CHAIR_BRACKET_BOLT_270121.stp"),
                                                        Path("/home/sirac/CAD/data/FGEN2_/CAPTAIN_CHAIR_DAMPER_RING_310220.stp"),
                                                        ]

                                                    for filepath in test_files:
                                                        if filepath.exists():
                                                            analyze_cad(filepath, model, label_map, faiss_index, faiss_metadata)

                                                            print("\n Demo tamamlandı!")
                                                            print(f" Streamlit: http://localhost:8505")
                                                            print(f" API: http://localhost:8000 (uvicorn api:app)")


                                                            if __name__ == "__main__":
                                                                main()
