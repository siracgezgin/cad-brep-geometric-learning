#!/usr/bin/env python3
"""
BRepGNN Eğitim Scripti
======================

STEP dosyalarından yüklenen CAD parçalarını sınıflandırmak için
BRepGNN modelini eğitir.

Kullanım:
 python scripts/train.py --data_dir data/training --epochs 50

 # Tensorboard ile takip:
 tensorboard --logdir logs/
"""

import argparse
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.optim import Adam
from torch.optim.lr_scheduler import ReduceLROnPlateau
from torch_geometric.loader import DataLoader

from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.panel import Panel

from src.dataset import CADDatasetSimple
from src.models.brep_gnn import BRepGNN, BRepGNNConfig

console = Console()


def parse_args():
    parser = argparse.ArgumentParser(description="BRepGNN Eğitim")
    parser.add_argument("--data_dir", type=str, default="data/training",
        help="Eğitim verisi dizini")
    parser.add_argument("--epochs", type=int, default=100,
        help="Epoch sayısı")
    parser.add_argument("--batch_size", type=int, default=4,
        help="Batch boyutu")
    parser.add_argument("--lr", type=float, default=0.001,
        help="Learning rate")
    parser.add_argument("--hidden_dim", type=int, default=64,
        help="Gizli katman boyutu")
    parser.add_argument("--num_layers", type=int, default=3,
        help="GNN katman sayısı")
    parser.add_argument("--dropout", type=float, default=0.3,
        help="Dropout oranı")
    parser.add_argument("--test_ratio", type=float, default=0.2,
        help="Test oranı")
    parser.add_argument("--save_dir", type=str, default="checkpoints",
        help="Model kayıt dizini")
    parser.add_argument("--seed", type=int, default=42,
        help="Random seed")
    return parser.parse_args()


def train_epoch(
    model: nn.Module,
    loader: DataLoader,
    optimizer: torch.optim.Optimizer,
    device: torch.device
) -> Tuple[float, float]:
    """Bir epoch eğitim."""
    model.train()
    total_loss = 0
    correct = 0
    total = 0

    for batch in loader:
        batch = batch.to(device)
        optimizer.zero_grad()

        out = model(batch.x, batch.edge_index, batch.batch)
        loss = F.cross_entropy(out, batch.y.view(-1))

        loss.backward()
        optimizer.step()

        total_loss += loss.item() * batch.num_graphs
        pred = out.argmax(dim=1)
        correct += (pred == batch.y.view(-1)).sum().item()
        total += batch.num_graphs

    return total_loss / total, correct / total


@torch.no_grad()
def evaluate(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device
) -> Tuple[float, float]:
    """Model değerlendirme."""
    model.eval()
    total_loss = 0
    correct = 0
    total = 0

    for batch in loader:
        batch = batch.to(device)
        out = model(batch.x, batch.edge_index, batch.batch)
        loss = F.cross_entropy(out, batch.y.view(-1))

        total_loss += loss.item() * batch.num_graphs
        pred = out.argmax(dim=1)
        correct += (pred == batch.y.view(-1)).sum().item()
        total += batch.num_graphs

    return total_loss / total, correct / total


def main():
    args = parse_args()

    # Banner
    console.print(Panel.fit(
        "[bold blue]BRepGNN Model Eğitimi[/bold blue]\n"
        "CAD B-Rep Geometric Learning - CAD Sınıflandırma",
        border_style="blue"
    ))

    # Seed
    torch.manual_seed(args.seed)

    # Device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    console.print(f"Device: {device}")

    # Veri yükle
    console.print(f"\n[bold]1. Veri Yükleme[/bold]")
    dataset = CADDatasetSimple(args.data_dir)

    if len(dataset) == 0:
        console.print("[red] Veri bulunamadı![/red]")
        return

    # Train/Test split
    train_data, test_data = dataset.train_test_split(
        test_ratio=args.test_ratio,
        seed=args.seed
    )

    console.print(f" Train: {len(train_data)}, Test: {len(test_data)}")
    console.print(f" Kategoriler: {dataset.categories}")

    # DataLoader
    train_loader = DataLoader(train_data, batch_size=args.batch_size, shuffle=True)
    test_loader = DataLoader(test_data, batch_size=args.batch_size)

    # Model
    console.print(f"\n[bold]2. Model Oluşturma[/bold]")

    # Feature boyutunu ilk örnekten al
    in_channels = train_data[0].x.shape[1]
    num_classes = len(dataset.categories)

    config = BRepGNNConfig(
        in_channels=in_channels,
        hidden_channels=args.hidden_dim,
        num_classes=num_classes,
        num_layers=args.num_layers,
        dropout=args.dropout,
        conv_type="sage"
    )

    model = BRepGNN(config).to(device)

    num_params = sum(p.numel() for p in model.parameters())
    console.print(f" Input: {in_channels}, Hidden: {args.hidden_dim}, Classes: {num_classes}")
    console.print(f" Parametreler: {num_params:,}")

    # Optimizer & Scheduler
    optimizer = Adam(model.parameters(), lr=args.lr)
    scheduler = ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=10)

    # Eğitim
    console.print(f"\n[bold]3. Eğitim[/bold]")

    best_acc = 0
    best_epoch = 0
    history = {"train_loss": [], "train_acc": [], "test_loss": [], "test_acc": []}

    os.makedirs(args.save_dir, exist_ok=True)

    # Progress bar
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:

        task = progress.add_task("[green]Eğitim...", total=args.epochs)

        for epoch in range(1, args.epochs + 1):
            # Train
            train_loss, train_acc = train_epoch(model, train_loader, optimizer, device)

            # Evaluate
            test_loss, test_acc = evaluate(model, test_loader, device)

            # Scheduler
            scheduler.step(test_loss)

            # History
            history["train_loss"].append(train_loss)
            history["train_acc"].append(train_acc)
            history["test_loss"].append(test_loss)
            history["test_acc"].append(test_acc)

            # Best model
            if test_acc > best_acc:
                best_acc = test_acc
                best_epoch = epoch
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': model.state_dict(),
                    'optimizer_state_dict': optimizer.state_dict(),
                    'config': config,
                    'categories': dataset.categories,
                    'accuracy': test_acc
                }, os.path.join(args.save_dir, 'best_model.pt'))

            # Progress update
            progress.update(
                task,
                advance=1,
                description=f"[green]Epoch {epoch}/{args.epochs} | "
                    f"Loss: {train_loss:.4f} | "
                    f"Acc: {test_acc:.2%}"
            )

            # Her 10 epoch'ta rapor
            if epoch % 10 == 0:
                console.print(f" Epoch {epoch:3d}: Train Loss={train_loss:.4f}, "
                    f"Train Acc={train_acc:.2%}, Test Acc={test_acc:.2%}")

    # Sonuçlar
    console.print(f"\n[bold]4. Sonuçlar[/bold]")

    table = Table(title="Eğitim Sonuçları")
    table.add_column("Metrik", style="cyan")
    table.add_column("Değer", style="green")

    table.add_row("En İyi Test Accuracy", f"{best_acc:.2%}")
    table.add_row("En İyi Epoch", str(best_epoch))
    table.add_row("Son Train Loss", f"{history['train_loss'][-1]:.4f}")
    table.add_row("Son Test Loss", f"{history['test_loss'][-1]:.4f}")

    console.print(table)

    # Model kaydet
    final_path = os.path.join(args.save_dir, 'final_model.pt')
    torch.save({
        'epoch': args.epochs,
        'model_state_dict': model.state_dict(),
        'config': config,
        'categories': dataset.categories,
        'history': history
    }, final_path)

    console.print(f"\n Model kaydedildi: {args.save_dir}/")
    console.print(f" - best_model.pt (Acc: {best_acc:.2%})")
    console.print(f" - final_model.pt")


if __name__ == "__main__":
    main()
