#!/usr/bin/env python3
"""
UV-Net Eğitim Scripti
=====================

UV-Net modelini eğitir. Bu model yüzey detaylarını
CNN ile, topolojiyi GNN ile birlikte öğrenir.

Kullanım:
 python scripts/train_uvnet.py --data_dir data/training --epochs 100
"""

import argparse
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.optim import Adam
from torch.optim.lr_scheduler import CosineAnnealingLR
from torch_geometric.loader import DataLoader
from torch_geometric.data import Data

from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.panel import Panel

from src.step_reader import STEPReader
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.uv_sampler import UVSampler
from src.models.uv_net import UVNetModel, UVNetConfig

console = Console()


class UVNetDataset:
    """UV-Net için özel dataset."""

    def __init__(self, data_dir: str, grid_size: int = 32):
        self.data_dir = Path(data_dir)
        self.grid_size = grid_size
        self.data_list: List[Dict] = []
        self.categories: List[str] = []
        self._category_to_idx: Dict[str, int] = {}

        self._load_data()

    def _get_category(self, filename: str) -> str:
        name = Path(filename).stem
        parts = name.rsplit('_', 1)
        if len(parts) == 2 and parts[1].isdigit():
            return parts[0]
        return name

    def _load_data(self):
        files = list(self.data_dir.glob("*.step")) + list(self.data_dir.glob("*.stp"))

        # Kategorileri bul
        all_cats = set()
        for f in files:
            all_cats.add(self._get_category(f.name))
        self.categories = sorted(list(all_cats))
        self._category_to_idx = {c: i for i, c in enumerate(self.categories)}

        console.print(f"Veri yükleniyor: {len(files)} dosya, {len(self.categories)} kategori")

        for filepath in files:
            cat = self._get_category(filepath.name)
            label = self._category_to_idx[cat]

            try:
                # STEP oku
                reader = STEPReader(str(filepath))
                shape = reader.read()

                # UV sampling
                sampler = UVSampler(shape, grid_size=self.grid_size)
                uv_grids = sampler.sample_all_faces()

                # Tensor'a dönüştür [num_faces, 7, N, N]
                grids_list = []
                for idx in range(len(sampler.faces)):
                    grid = uv_grids[idx].to_tensor() # [N, N, 7]
                    # [7, N, N] formatına çevir (CNN için)
                    grid = torch.tensor(grid, dtype=torch.float32).permute(2, 0, 1)
                    grids_list.append(grid)

                uv_tensor = torch.stack(grids_list) # [num_faces, 7, N, N]

                # Graph
                builder = GraphBuilder(shape)
                edge_index = torch.tensor(builder.build_edge_index(), dtype=torch.long)

                # Feature extraction (ek özellikler için)
                extractor = BRepFeatureExtractor(shape)
                extractor.extract_all()
                features = torch.tensor(extractor.to_feature_matrix(), dtype=torch.float32)

                self.data_list.append({
                    'uv_grids': uv_tensor,
                    'edge_index': edge_index,
                    'features': features,
                    'y': torch.tensor([label], dtype=torch.long),
                    'filename': filepath.name,
                    'num_faces': len(sampler.faces)
                })

                console.print(f"  {filepath.name} ({len(sampler.faces)} faces)")

            except Exception as e:
                console.print(f"  {filepath.name}: {e}")

        console.print(f"  {len(self.data_list)} parça yüklendi")

    def __len__(self):
        return len(self.data_list)

    def __getitem__(self, idx):
        return self.data_list[idx]

    def train_test_split(self, test_ratio: float = 0.2, seed: int = 42):
        import random
        random.seed(seed)
        indices = list(range(len(self.data_list)))
        random.shuffle(indices)
        split = int(len(indices) * (1 - test_ratio))
        train_idx = indices[:split]
        test_idx = indices[split:]
        return (
            [self.data_list[i] for i in train_idx],
            [self.data_list[i] for i in test_idx]
        )


def collate_fn(batch):
    """Custom collate function for variable-size UV grids."""
    # Batch içindeki her item'ı ayrı tut
    return batch


def train_epoch(model, train_data, optimizer, device):
    model.train()
    total_loss = 0
    correct = 0
    total = 0

    for item in train_data:
        optimizer.zero_grad()

        uv_grids = item['uv_grids'].to(device)
        edge_index = item['edge_index'].to(device)
        y = item['y'].to(device)

        out = model(uv_grids, edge_index)
        loss = F.cross_entropy(out, y.view(-1))

        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        pred = out.argmax(dim=1)
        correct += (pred == y.view(-1)).sum().item()
        total += 1

    return total_loss / total, correct / total


@torch.no_grad()
def evaluate(model, test_data, device):
    model.eval()
    total_loss = 0
    correct = 0
    total = 0

    for item in test_data:
        uv_grids = item['uv_grids'].to(device)
        edge_index = item['edge_index'].to(device)
        y = item['y'].to(device)

        out = model(uv_grids, edge_index)
        loss = F.cross_entropy(out, y.view(-1))

        total_loss += loss.item()
        pred = out.argmax(dim=1)
        correct += (pred == y.view(-1)).sum().item()
        total += 1

    return total_loss / total, correct / total


def main():
    parser = argparse.ArgumentParser(description="UV-Net Eğitim")
    parser.add_argument("--data_dir", type=str, default="data/training")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--grid_size", type=int, default=16,
        help="UV grid boyutu (16 veya 32)")
    parser.add_argument("--lr", type=float, default=0.001)
    parser.add_argument("--hidden_dim", type=int, default=64)
    parser.add_argument("--save_dir", type=str, default="checkpoints")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    console.print(Panel.fit(
        "[bold magenta]UV-Net Model Eğitimi[/bold magenta]\n"
        "Yüzey Detayları + Topoloji Öğrenme",
        border_style="magenta"
    ))

    torch.manual_seed(args.seed)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    console.print(f"Device: {device}")

    # Veri yükle
    console.print(f"\n[bold]1. Veri Yükleme[/bold]")
    dataset = UVNetDataset(args.data_dir, grid_size=args.grid_size)

    if len(dataset) == 0:
        console.print("[red] Veri bulunamadı![/red]")
        return

    train_data, test_data = dataset.train_test_split()
    console.print(f" Train: {len(train_data)}, Test: {len(test_data)}")

    # Model
    console.print(f"\n[bold]2. Model Oluşturma[/bold]")

    config = UVNetConfig(
        grid_size=args.grid_size,
        grid_channels=7,
        face_embed_dim=args.hidden_dim,
        gnn_hidden=args.hidden_dim * 2,
        num_classes=len(dataset.categories),
        embedding_dim=128
    )

    model = UVNetModel(config).to(device)
    num_params = sum(p.numel() for p in model.parameters())
    console.print(f" Grid: {args.grid_size}x{args.grid_size}, Classes: {len(dataset.categories)}")
    console.print(f" Parametreler: {num_params:,}")

    # Training
    optimizer = Adam(model.parameters(), lr=args.lr)
    scheduler = CosineAnnealingLR(optimizer, T_max=args.epochs)

    console.print(f"\n[bold]3. Eğitim[/bold]")

    best_acc = 0
    best_epoch = 0
    os.makedirs(args.save_dir, exist_ok=True)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:

        task = progress.add_task("[magenta]Eğitim...", total=args.epochs)

        for epoch in range(1, args.epochs + 1):
            train_loss, train_acc = train_epoch(model, train_data, optimizer, device)
            test_loss, test_acc = evaluate(model, test_data, device)
            scheduler.step()

            if test_acc > best_acc:
                best_acc = test_acc
                best_epoch = epoch
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': model.state_dict(),
                    'config': config,
                    'categories': dataset.categories,
                    'accuracy': test_acc
                }, os.path.join(args.save_dir, 'best_uvnet.pt'))

            progress.update(
                task,
                advance=1,
                description=f"[magenta]Epoch {epoch}/{args.epochs} | "
                f"Loss: {train_loss:.4f} | Acc: {test_acc:.2%}"
            )

            if epoch % 20 == 0:
                console.print(f"  Epoch {epoch:3d}: Train={train_acc:.2%}, Test={test_acc:.2%}")

    # Sonuçlar
    console.print(f"\n[bold]4. Sonuçlar[/bold]")

    table = Table(title="UV-Net Eğitim Sonuçları")
    table.add_column("Metrik", style="cyan")
    table.add_column("Değer", style="green")
    table.add_row("En İyi Test Accuracy", f"{best_acc:.2%}")
    table.add_row("En İyi Epoch", str(best_epoch))
    table.add_row("Model Parametreleri", f"{num_params:,}")
    console.print(table)

    # Final model kaydet
    torch.save({
        'model_state_dict': model.state_dict(),
        'config': config,
        'categories': dataset.categories
    }, os.path.join(args.save_dir, 'final_uvnet.pt'))

    console.print(f"\n Model kaydedildi: {args.save_dir}/")


if __name__ == "__main__":
    main()
