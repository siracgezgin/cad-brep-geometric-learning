#!/usr/bin/env python3
"""
FGEN2 veri seti ile BRepGNN Model Eğitimi v2
=============================================

Doğrudan FGEN2 dizininden okuma yapar.
"""

import os
import sys
import json
import random
import argparse
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime
from collections import defaultdict

import numpy as np

# PyTorch
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.optim import Adam

# PyTorch Geometric
from torch_geometric.data import Data, Batch
from torch_geometric.loader import DataLoader

# OCC
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.IFSelect import IFSelect_RetDone
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopAbs import TopAbs_FACE

# Local modules
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN, BRepGNNConfig

# Paths
FGEN2_DIR = Path("/home/sirac/CAD/data/FGEN2_")
CHECKPOINT_DIR = Path("/home/sirac/CAD/checkpoints")
CHECKPOINT_DIR.mkdir(exist_ok=True)

# Kategori eşleşmeleri - dosya adı pattern'leri
CATEGORIES = {
    "fastener": ["W5", "W7", "BOLT", "SCREW", "NUT", "PIN", "SPEEDNUT", "M120BC", "M120BP"],
    "spring": ["SPRING", "M120SP", "M120YY", "LOCKING.*BAR"],
    "foam": ["FOAM", "M120SU"],
    "cover": ["COVER", "M120KL"],
    "plastic_main": ["MAIN.*PLASTIC", "M120PL101", "M120PL107"],
    "plastic_bushing": ["BUSHING", "M120PL103", "M120PL104", "M120PL105"],
    "plastic_control": ["CONTROL.*DISC", "M120PL106", "M120PL108"],
    "armrest": ["ARMREST", "M120KC"],
    "damper": ["DAMPER", "RING"],
}


def categorize_file(filename: str) -> str:
    """Dosya adına göre kategori belirle"""
    import re
    upper = filename.upper()

    for cat, patterns in CATEGORIES.items():
        for pattern in patterns:
            if re.search(pattern, upper):
                return cat
    return "other"


def load_step_file(filepath: Path) -> Tuple[any, int]:
    """STEP dosyasını yükle ve yüzey sayısını döndür"""
    reader = STEPControl_Reader()
    status = reader.ReadFile(str(filepath))

    if status != IFSelect_RetDone:
        return None, 0

    reader.TransferRoots()
    shape = reader.OneShape()

    if shape is None or shape.IsNull():
        return None, 0

    # Yüzey sayısını say
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    count = 0
    while exp.More():
        count += 1
        exp.Next()

    return shape, count


def set_seed(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def main():
    parser = argparse.ArgumentParser(description="FGEN2 Eğitim v2")
    parser.add_argument("--max_files", type=int, default=100, help="Max dosya sayısı")
    parser.add_argument("--max_faces", type=int, default=500, help="Max yüzey (büyük dosyaları atla)")
    parser.add_argument("--epochs", type=int, default=30, help="Epoch sayısı")
    parser.add_argument("--batch_size", type=int, default=4, help="Batch size")
    parser.add_argument("--lr", type=float, default=0.001, help="Learning rate")
    args = parser.parse_args()

    print("=" * 60)
    print(" FGEN2 BRepGNN Eğitimi v2")
    print("=" * 60)

    set_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f" Device: {device}")

    # Dosyaları bul ve kategorize et
    print("\n Dosyalar yükleniyor...")

    all_files = list(FGEN2_DIR.glob("*.stp"))
    print(f" Toplam: {len(all_files)} dosya")

    # Boyuta göre sırala (küçükten büyüğe)
    all_files.sort(key=lambda f: f.stat().st_size)

    # Sadece küçük dosyaları seç (hızlı eğitim için)
    small_files = [f for f in all_files if f.stat().st_size < 1_000_000] # 1MB altı
    print(f" 1MB altı: {len(small_files)} dosya")

    # Kategorilere ayır
    cat_files = defaultdict(list)
    for f in small_files[:args.max_files]:
        cat = categorize_file(f.name)
        cat_files[cat].append(f)

    # Sadece yeterli örneği olan kategorileri al
    valid_cats = {k: v for k, v in cat_files.items() if len(v) >= 3}

    print(f"\n Kategoriler:")
    for cat, files in sorted(valid_cats.items(), key=lambda x: len(x[1]), reverse=True):
        print(f" {cat:20}: {len(files)} dosya")

    # Etiket haritası
    label_map = {i: cat for i, cat in enumerate(sorted(valid_cats.keys()))}
    cat_to_label = {cat: i for i, cat in label_map.items()}
    num_classes = len(label_map)

    print(f"\n Toplam sınıf: {num_classes}")

    # Veri yükle
    print("\n CAD dosyaları işleniyor...")
    all_data = []

    for cat, files in valid_cats.items():
        label_idx = cat_to_label[cat]
        loaded = 0

        for filepath in files[:15]: # Her kategoriden max 15
            try:
                shape, face_count = load_step_file(filepath)

                if shape is None or face_count < 4 or face_count > args.max_faces:
                    continue

                # Özellik çıkar
                extractor = BRepFeatureExtractor(shape)
                extractor.extract_all()

                # Graf oluştur
                builder = GraphBuilder(shape)
                node_features = extractor.to_feature_matrix()

                if node_features is None or len(node_features) < 4:
                    continue

                pyg_data = builder.build_pyg_data(node_features)

                if pyg_data is None:
                    continue

                pyg_data.y = torch.tensor([label_idx], dtype=torch.long)
                all_data.append(pyg_data)
                loaded += 1

                print(f" {filepath.name[:40]}... ({face_count} faces)")

            except Exception as e:
                continue

        if loaded > 0:
            print(f" {cat}: {loaded} örnek yüklendi")

    print(f"\n Toplam: {len(all_data)} örnek")

    if len(all_data) < 10:
        print(" Yeterli veri yok!")
        return

    # Train/test split
    random.shuffle(all_data)
    split = int(len(all_data) * 0.8)
    train_data = all_data[:split]
    test_data = all_data[split:]

    print(f" Train: {len(train_data)}, Test: {len(test_data)}")

    # Model
    in_channels = train_data[0].x.shape[1]

    print(f"\n Model: in={in_channels}, hidden=64, classes={num_classes}")

    config = BRepGNNConfig(
        in_channels=in_channels,
        hidden_channels=64,
        num_classes=num_classes,
        embedding_dim=128,
        num_layers=3,
        conv_type="sage",
        dropout=0.3,
        task="classification"
    )
    model = BRepGNN(config).to(device)

    # Training
    train_loader = DataLoader(train_data, batch_size=args.batch_size, shuffle=True)
    test_loader = DataLoader(test_data, batch_size=args.batch_size)

    optimizer = Adam(model.parameters(), lr=args.lr)

    print(f"\n Eğitim ({args.epochs} epoch)...")
    print("-" * 60)

    best_acc = 0

    for epoch in range(1, args.epochs + 1):
        # Train
        model.train()
        total_loss = 0
        for batch in train_loader:
            batch = batch.to(device)
            optimizer.zero_grad()
            logits = model(batch.x, batch.edge_index, batch.batch)
            loss = F.cross_entropy(logits, batch.y)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        # Eval
        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for batch in test_loader:
                batch = batch.to(device)
                logits = model(batch.x, batch.edge_index, batch.batch)
                pred = logits.argmax(dim=1)
                correct += (pred == batch.y).sum().item()
                total += batch.num_graphs

        acc = correct / total if total > 0 else 0

        if epoch % 5 == 0 or epoch == 1:
            print(f"Epoch {epoch:3}/{args.epochs} | Loss: {total_loss/len(train_loader):.4f} | Acc: {acc:.2%}")

        if acc > best_acc:
            best_acc = acc
            torch.save({
                "model_state_dict": model.state_dict(),
                "config": config.__dict__,
                "label_map": label_map,
                "accuracy": acc,
            }, CHECKPOINT_DIR / "best_model_fgen2.pt")

    print("-" * 60)
    print(f" Tamamlandı! En iyi doğruluk: {best_acc:.2%}")
    print(f" Model: {CHECKPOINT_DIR / 'best_model_fgen2.pt'}")


if __name__ == "__main__":
    main()
