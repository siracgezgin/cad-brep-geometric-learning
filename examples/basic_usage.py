#!/usr/bin/env python3
"""
Temel Kullanım Örneği
=====================

Bu script, STEP dosyasından PyTorch Geometric Data objesine
kadar olan tam pipeline'ı gösterir.

Kullanım:
 python examples/basic_usage.py sample_parts/bracket.step

Veya örnek veri ile:
 python examples/basic_usage.py --demo
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

# Proje kök dizinini path'e ekle
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Rich console (varsa)
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    console = Console()
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    class Console:
        def print(self, *args, **kwargs): print(*args)
    console = Console()


def run_demo():
    """Yapay veri ile demo çalıştır."""
    console.print("[bold yellow] Demo modu - gerçek CAD verisi yok[/bold yellow]" if RICH_AVAILABLE else " Demo modu")
    console.print("\nYapay veri ile pipeline gösterimi yapılıyor.\nGerçek STEP dosyası için: python basic_usage.py dosya.step\n")

    import numpy as np

    # Yapay özellik verisi
    num_faces = 12
    feature_dim = 25

    # Rastgele özellikler
    features = np.random.randn(num_faces, feature_dim).astype(np.float32)

    # Yapay adjacency (donut topology)
    edges = []
    for i in range(num_faces):
        edges.append((i, (i + 1) % num_faces))

    # Bazı ek bağlantılar
    edges.extend([(0, 6), (3, 9), (2, 8)])

    edge_index = np.array(edges, dtype=np.int64).T
    # Çift yönlü yap
    edge_index = np.concatenate([edge_index, edge_index[::-1]], axis=1)

    console.print(f"[green][/green] Yapay veri oluşturuldu:" if RICH_AVAILABLE else " Yapay veri oluşturuldu:")
    console.print(f" - Yüzey sayısı: {num_faces}")
    console.print(f" - Özellik boyutu: {feature_dim}")
    console.print(f" - Kenar sayısı: {edge_index.shape[1] // 2}")

    # PyTorch Geometric
    try:
        import torch
        from torch_geometric.data import Data

        data = Data(
            x=torch.tensor(features),
            edge_index=torch.tensor(edge_index)
        )

        console.print(f"\n[green][/green] PyTorch Geometric Data objesi:" if RICH_AVAILABLE else "\n PyTorch Geometric Data:")
        console.print(f" - x: {data.x.shape}")
        console.print(f" - edge_index: {data.edge_index.shape}")

        # Model testi
        from src.models.brep_gnn import BRepGNN, BRepGNNConfig

        config = BRepGNNConfig(
            in_channels=feature_dim,
            hidden_channels=64,
            num_classes=5
        )
        model = BRepGNN(config)

        output = model(data.x, data.edge_index)
        console.print(f"\n[green][/green] Model çıktısı: {output.shape}" if RICH_AVAILABLE else f"\n Model çıktısı: {output.shape}")
        console.print(f" - Tahmin: Sınıf {output.argmax().item()}")

    except ImportError as e:
        console.print(f"[yellow]PyTorch Geometric yüklenmeli: {e}[/yellow]" if RICH_AVAILABLE else f"PyTorch Geometric yüklenmeli: {e}")


def process_step_file(filepath: str):
    """Gerçek STEP dosyasını işle."""
    console.print(f"\n[bold] Dosya: {filepath}[/bold]" if RICH_AVAILABLE else f"\n Dosya: {filepath}")

    try:
        from src.step_reader import STEPReader
        from src.feature_extractor import BRepFeatureExtractor
        from src.graph_builder import GraphBuilder
    except ImportError as e:
        console.print(f"[red]Modül yüklenemedi: {e}[/red]" if RICH_AVAILABLE else f"Modül yüklenemedi: {e}")
        return

    # 1. STEP Dosyasını Oku
    console.print("\n[bold cyan]1. STEP Okuma[/bold cyan]" if RICH_AVAILABLE else "\n1. STEP Okuma")

    try:
        reader = STEPReader(filepath)
        shape = reader.read()
        stats = reader.get_statistics()

        if RICH_AVAILABLE:
            table = Table(title="Topoloji İstatistikleri")
            table.add_column("Metrik", style="cyan")
            table.add_column("Değer", style="green")

            table.add_row("Katı (Solid)", str(stats["num_solids"]))
            table.add_row("Yüzey (Face)", str(stats["num_faces"]))
            table.add_row("Kenar (Edge)", str(stats["num_edges"]))
            table.add_row("Köşe (Vertex)", str(stats["num_vertices"]))

            console.print(table)
        else:
            for k, v in stats.items():
                console.print(f" {k}: {v}")

        # Validasyon
        validation = reader.validate()
        status = " Geçerli" if validation["is_valid"] else " Hatalı"
        console.print(f"\nGeometri durumu: {status}")

    except Exception as e:
        console.print(f"[red]STEP okuma hatası: {e}[/red]" if RICH_AVAILABLE else f"STEP okuma hatası: {e}")
        return

    # 2. Feature Extraction
    console.print("\n[bold cyan]2. Feature Extraction[/bold cyan]" if RICH_AVAILABLE else "\n2. Feature Extraction")

    extractor = BRepFeatureExtractor(shape)
    features = extractor.extract_all()
    feature_matrix = extractor.to_feature_matrix()
    summary = extractor.summary()

    console.print(f"Özellik matrisi: {feature_matrix.shape}")

    if RICH_AVAILABLE:
        table = Table(title="Yüzey Tipi Dağılımı")
        table.add_column("Tip", style="cyan")
        table.add_column("Sayı", style="green")

        for typ, count in summary["surface_type_distribution"].items():
            table.add_row(typ, str(count))

        console.print(table)
    else:
        console.print("Yüzey Dağılımı:", summary["surface_type_distribution"])

    # 3. Graph Oluşturma
    console.print("\n[bold cyan]3. Graph Oluşturma[/bold cyan]" if RICH_AVAILABLE else "\n3. Graph Oluşturma")

    builder = GraphBuilder(shape)
    graph_summary = builder.summary()

    console.print(f"Düğüm sayısı: {graph_summary['num_nodes']}")
    console.print(f"Kenar sayısı: {graph_summary['num_edges']}")
    console.print(f"Yoğunluk: {graph_summary['density']:.4f}")

    # 4. PyTorch Geometric Data
    console.print("\n[bold cyan]4. PyTorch Geometric[/bold cyan]" if RICH_AVAILABLE else "\n4. PyTorch Geometric")

    try:
        data = builder.build_pyg_data(feature_matrix)

        console.print(f"Data objesi oluşturuldu:")
        console.print(f" - x: {data.x.shape}")
        console.print(f" - edge_index: {data.edge_index.shape}")
        console.print(f" - num_nodes: {data.num_nodes}")

        # Model testi
        from src.models.brep_gnn import BRepGNN, BRepGNNConfig

        config = BRepGNNConfig(
            in_channels=feature_matrix.shape[1],
            hidden_channels=64,
            num_classes=5
        )
        model = BRepGNN(config)

        output = model(data.x, data.edge_index)
        console.print(f"\n[green] Model başarıyla çalıştı![/green]" if RICH_AVAILABLE else "\n Model başarıyla çalıştı!")
        console.print(f" Çıktı: {output.shape}")

    except ImportError:
        console.print("[yellow]PyTorch Geometric yüklenmeli[/yellow]" if RICH_AVAILABLE else "PyTorch Geometric yüklenmeli")


def main():
    parser = argparse.ArgumentParser(
        description="B-Rep Geometri Analizi - Temel Kullanım"
    )
    parser.add_argument(
        "step_file",
        nargs="?",
        help="STEP dosya yolu"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Demo modu (yapay veri ile)"
    )

    args = parser.parse_args()

    # Banner
    if RICH_AVAILABLE:
        console.print(Panel.fit(
            "[bold blue]B-Rep Geometrik Derin Öğrenme[/bold blue]\n"
            "CAD B-Rep Geometric Learning - CAD Analiz Pipeline",
            border_style="blue"
        ))
    else:
        console.print("=" * 50)
        console.print("B-Rep Geometrik Derin Öğrenme")
        console.print("CAD B-Rep Geometric Learning - CAD Analiz Pipeline")
        console.print("=" * 50)

    if args.demo:
        run_demo()
    elif args.step_file:
        process_step_file(args.step_file)
    else:
        console.print("\nKullanım:")
        console.print(" python basic_usage.py <dosya.step>")
        console.print(" python basic_usage.py --demo")
        console.print("\nÖrnek:")
        console.print(" python basic_usage.py sample_parts/bracket.step")


if __name__ == "__main__":
    main()
