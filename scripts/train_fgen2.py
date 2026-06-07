#!/usr/bin/env python3
"""
FGEN2 veri seti ile BRepGNN Model Eğitimi
=========================================

Bu script kategorize edilmiş FGEN2 verilerini kullanarak
BRepGNN modelini eğitir.

Kullanım:
    python scripts/train_fgen2.py --epochs 50 --batch_size 8
"""

import os
import sys
import json
import random
import argparse
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from collections import defaultdict

import numpy as np

# PyTorch
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.optim import Adam
from torch.optim.lr_scheduler import ReduceLROnPlateau

# PyTorch Geometric
from torch_geometric.data import Data, Batch
from torch_geometric.loader import DataLoader

# Local modules
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.step_reader import STEPReader
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN, BRepGNNConfig

# Paths
TRAINING_DATA_DIR = Path("/home/sirac/CAD/data/training_fgen2")
CHECKPOINT_DIR = Path("/home/sirac/CAD/checkpoints")
CHECKPOINT_DIR.mkdir(exist_ok=True)


def set_seed(seed: int = 42):
    """Reproducibility için seed ayarla"""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def load_dataset(data_dir: Path,
                 min_samples: int = 5,
                 max_files_per_category: int = 50,
                 test_ratio: float = 0.2) -> Tuple[List[Data], List[Data], Dict[int, str]]:
    """
    Kategorize edilmiş STEP dosyalarından PyG dataset oluştur.

    Args:
        data_dir: Eğitim verisi dizini
        min_samples: Minimum örnek sayısı olan kategoriler dahil edilir
        max_files_per_category: Her kategoriden maksimum dosya
        test_ratio: Test seti oranı

    Returns:
        train_data, test_data, label_map
    """
    print("\n Veri seti yükleniyor...")

    # Kategorileri bul
    categories = []
    for cat_dir in data_dir.iterdir():
        if cat_dir.is_dir() and not cat_dir.name.startswith('.'):
            files = list(cat_dir.glob("*.stp"))
            if len(files) >= min_samples:
                categories.append((cat_dir.name, files))

    # Sırala ve etiket haritası oluştur
    categories.sort(key=lambda x: len(x[1]), reverse=True)
    label_map = {i: name for i, (name, _) in enumerate(categories)}

    print(f" {len(categories)} kategori bulundu:")
    for i, (name, files) in enumerate(categories):
        print(f"  {i:2}: {name:25} ({len(files)} dosya)")

    # Veriyi yükle
    all_data = []
    success_count = 0
    error_count = 0

    for label_idx, (cat_name, files) in enumerate(categories):
        # Rastgele seç
        selected_files = random.sample(files, min(len(files), max_files_per_category))
        cat_success = 0

        for filepath in selected_files:
            try:
                # Symlink ise orijinal dosyayı takip et
                actual_path = filepath
                if filepath.is_symlink():
                    actual_path = Path(os.readlink(filepath))
                    if not actual_path.is_absolute():
                        actual_path = filepath.parent / actual_path

                if not actual_path.exists():
                    error_count += 1
                    continue

                # CAD oku - doğrudan dosya yolundan
                from OCC.Core.STEPControl import STEPControl_Reader
                from OCC.Core.IFSelect import IFSelect_RetDone

                step_reader = STEPControl_Reader()
                status = step_reader.ReadFile(str(actual_path))

                if status != IFSelect_RetDone:
                    error_count += 1
                    continue

                step_reader.TransferRoots()
                shape = step_reader.OneShape()

                if shape is None or shape.IsNull():
                    error_count += 1
                    continue

                # Özellik çıkar
                extractor = BRepFeatureExtractor(shape)
                extractor.extract_all()

                # Graf oluştur
                builder = GraphBuilder(shape)
                node_features = extractor.to_feature_matrix()

                if node_features is None or len(node_features) < 4:
                    error_count += 1
                    continue

                pyg_data = builder.build_pyg_data(node_features)

                if pyg_data is None:
                    error_count += 1
                    continue

                # Etiket ekle
                pyg_data.y = torch.tensor([label_idx], dtype=torch.long)
                pyg_data.filename = filepath.name
                pyg_data.category = cat_name

                all_data.append(pyg_data)
                success_count += 1
                cat_success += 1

            except Exception as e:
                error_count += 1
                continue

        if cat_success > 0:
            print(f"  {cat_name}: {cat_success} örnek yüklendi")

    print(f"\n Toplam {success_count} örnek yüklendi (hata: {error_count})")

    # Train/test split
    random.shuffle(all_data)
    split_idx = int(len(all_data) * (1 - test_ratio))
    train_data = all_data[:split_idx]
    test_data = all_data[split_idx:]

    print(f" Train: {len(train_data)}, Test: {len(test_data)}")

    return train_data, test_data, label_map


def train_epoch(model: nn.Module,
                loader: DataLoader,
                optimizer: torch.optim.Optimizer,
                device: torch.device) -> float:
    """Tek epoch eğitimi"""
    model.train()
    total_loss = 0

    for batch in loader:
        batch = batch.to(device)
        optimizer.zero_grad()

        # Forward
        logits, _ = model(batch.x, batch.edge_index, batch.batch)

        # Loss
        loss = F.cross_entropy(logits, batch.y)

        # Backward
        loss.backward()
        optimizer.step()

        total_loss += loss.item() * batch.num_graphs

    return total_loss / len(loader.dataset)


@torch.no_grad()
def evaluate(model: nn.Module,
             loader: DataLoader,
             device: torch.device) -> Tuple[float, float]:
    """Model değerlendirmesi"""
    model.eval()
    total_loss = 0
    correct = 0
    total = 0

    for batch in loader:
        batch = batch.to(device)

        logits, _ = model(batch.x, batch.edge_index, batch.batch)
        loss = F.cross_entropy(logits, batch.y)

        total_loss += loss.item() * batch.num_graphs
        pred = logits.argmax(dim=1)
        correct += (pred == batch.y).sum().item()
        total += batch.num_graphs

    accuracy = correct / total if total > 0 else 0
    avg_loss = total_loss / len(loader.dataset)

    return avg_loss, accuracy


def main():
    parser = argparse.ArgumentParser(description="FGEN2 ile BRepGNN Eğitimi")
    parser.add_argument("--epochs", type=int, default=50, help="Epoch sayısı")
    parser.add_argument("--batch_size", type=int, default=8, help="Batch boyutu")
    parser.add_argument("--lr", type=float, default=0.001, help="Learning rate")
    parser.add_argument("--hidden_dim", type=int, default=64, help="Hidden boyutu")
    parser.add_argument("--min_samples", type=int, default=5, help="Min kategori örnek")
    parser.add_argument("--max_per_cat", type=int, default=30, help="Max per kategori")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    print("=" * 60)
    print(" FGEN2 BRepGNN Eğitimi")
    print("=" * 60)

    set_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f" Device: {device}")

    # Veri yükle
    train_data, test_data, label_map = load_dataset(
        TRAINING_DATA_DIR,
        min_samples=args.min_samples,
        max_files_per_category=args.max_per_cat
    )

    if len(train_data) < 10:
        print(" Yeterli eğitim verisi yok!")
        return

    # Feature boyutunu al
    in_channels = train_data[0].x.shape[1]
    num_classes = len(label_map)

    print(f"\n Model konfigürasyonu:")
    print(f"  Input channels: {in_channels}")
    print(f"  Hidden channels: {args.hidden_dim}")
    print(f"  Num classes: {num_classes}")

    # DataLoader
    train_loader = DataLoader(train_data, batch_size=args.batch_size, shuffle=True)
    test_loader = DataLoader(test_data, batch_size=args.batch_size, shuffle=False)

    # Model
    config = BRepGNNConfig(
        in_channels=in_channels,
        hidden_channels=args.hidden_dim,
        num_classes=num_classes,
        embedding_dim=128,
        num_layers=3,
        conv_type="sage",
        dropout=0.3,
        task="classification"
    )
    model = BRepGNN(config).to(device)

    # Optimizer & Scheduler
    optimizer = Adam(model.parameters(), lr=args.lr)
    scheduler = ReduceLROnPlateau(optimizer, mode='max', factor=0.5, patience=5)

    # Eğitim
    print(f"\n Eğitim başlıyor ({args.epochs} epoch)...")
    print("-" * 60)

    best_acc = 0
    best_epoch = 0
    history = {"train_loss": [], "test_loss": [], "test_acc": []}

    for epoch in range(1, args.epochs + 1):
        train_loss = train_epoch(model, train_loader, optimizer, device)
        test_loss, test_acc = evaluate(model, test_loader, device)

        scheduler.step(test_acc)

        history["train_loss"].append(train_loss)
        history["test_loss"].append(test_loss)
        history["test_acc"].append(test_acc)

        # Progress
        if epoch % 5 == 0 or epoch == 1:
            print(f"Epoch {epoch:3}/{args.epochs} | "
                  f"Train Loss: {train_loss:.4f} | "
                  f"Test Loss: {test_loss:.4f} | "
                  f"Test Acc: {test_acc:.2%}")

        # Best model kaydet
        if test_acc > best_acc:
            best_acc = test_acc
            best_epoch = epoch

            checkpoint = {
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "optimizer_state_dict": optimizer.state_dict(),
                "config": config.__dict__,
                "label_map": label_map,
                "accuracy": test_acc,
                "in_channels": in_channels,
                "num_classes": num_classes,
            }
            torch.save(checkpoint, CHECKPOINT_DIR / "best_model_fgen2.pt")

    print("-" * 60)
    print(f"\n Eğitim tamamlandı!")
    print(f" En iyi doğruluk: {best_acc:.2%} (epoch {best_epoch})")
    print(f" Model kaydedildi: {CHECKPOINT_DIR / 'best_model_fgen2.pt'}")

    # Sonuçları kaydet
    results = {
        "timestamp": datetime.now().isoformat(),
        "epochs": args.epochs,
        "best_epoch": best_epoch,
        "best_accuracy": best_acc,
        "num_classes": num_classes,
        "label_map": label_map,
        "train_samples": len(train_data),
        "test_samples": len(test_data),
        "history": history,
    }

    results_path = CHECKPOINT_DIR / "training_results_fgen2.json"
    with open(results_path, "w") as f:
        json.dump(results, f, indent=2, default=str)

    print(f" Sonuçlar kaydedildi: {results_path}")


if __name__ == "__main__":
    main()
