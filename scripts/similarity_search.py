#!/usr/bin/env python3
"""
Benzerlik Arama CLI
===================

CAD parçaları için benzerlik araması yapar.

Kullanım:
 # Index oluştur
 python scripts/similarity_search.py build --model checkpoints/best_model.pt --data_dir data/training

 # Benzer parça ara
 python scripts/similarity_search.py search --index index/parts --query part.step --k 5

 # Tüm parçaları karşılaştır
 python scripts/similarity_search.py compare --index index/parts
"""

import argparse
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from src.embedding_search import (
    EmbeddingExtractor,
    EmbeddingIndex,
    SimilaritySearchEngine
    )

console = Console()


def cmd_build(args):
    """Index oluştur."""
    console.print(Panel.fit(
        "[bold cyan]Benzerlik İndeksi Oluşturma[/bold cyan]",
        border_style="cyan"
        ))

    # Engine oluştur
    engine = SimilaritySearchEngine(args.model)

    console.print(f"Model: {args.model}")
    console.print(f"Veri dizini: {args.data_dir}")
    console.print()

    # Index oluştur
    count = engine.build_index(args.data_dir, recursive=args.recursive)

    console.print(f"\n {count} parça indekslendi")

    # Kaydet
    os.makedirs(os.path.dirname(args.output) or '.', exist_ok=True)
    engine.save_index(args.output)
    console.print(f" İndeks kaydedildi: {args.output}")

    # Özet
    summary = engine.index.summary()
    console.print(f"\n Özet:")
    console.print(f" Toplam: {summary['total_parts']} parça")
    console.print(f" Kategoriler: {summary['categories']}")


    def cmd_search(args):
        """Benzer parça ara."""
        console.print(Panel.fit(
            "[bold green]Benzer Parça Arama[/bold green]",
            border_style="green"
            ))

        # Index yükle
        index = EmbeddingIndex.load(args.index)
        console.print(f"İndeks: {len(index)} parça")

        # Extractor
        extractor = EmbeddingExtractor.from_checkpoint(args.model)

        # Ara
        console.print(f"\nSorgu: {args.query}")
        results = index.search_file(args.query, extractor, k=args.k)

        # Sonuçları göster
        table = Table(title=f"En Benzer {args.k} Parça")
        table.add_column("#", style="dim")
        table.add_column("Dosya", style="cyan")
        table.add_column("Benzerlik", style="green")
        table.add_column("Kategori", style="yellow")
        table.add_column("Yüzey", style="dim")

        for i, r in enumerate(results, 1):
            table.add_row(
                str(i),
                r.filename,
                f"{r.similarity:.1%}",
                r.metadata.get('category', '-'),
                str(r.metadata.get('num_faces', '-'))
                )

            console.print(table)


            def cmd_compare(args):
                """Tüm parçaları karşılaştır."""
                console.print(Panel.fit(
                    "[bold yellow]Parça Karşılaştırma Matrisi[/bold yellow]",
                    border_style="yellow"
                    ))

                # Index yükle
                index = EmbeddingIndex.load(args.index)
                console.print(f"İndeks: {len(index)} parça")

                if index.embeddings is None:
                    console.print("[red]Embeddings bulunamadı[/red]")
                    return

                    import numpy as np

                    # Cosine similarity matrisi
                    embeddings = index.embeddings
                    embeddings_norm = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
                    similarity_matrix = np.dot(embeddings_norm, embeddings_norm.T)

                    console.print(f"\n Benzerlik İstatistikleri:")

                    # Kategori bazlı analiz
                    from collections import defaultdict
                    cat_indices = defaultdict(list)
                    for i, m in enumerate(index.metadata):
                        cat = m.get('category', 'unknown')
                        cat_indices[cat].append(i)

                        table = Table(title="Kategori İçi/Arası Benzerlik")
                        table.add_column("Kategori", style="cyan")
                        table.add_column("Ortalama İçi", style="green")
                        table.add_column("Min Arası", style="yellow")

                        for cat, indices in sorted(cat_indices.items()):
                            if len(indices) < 2:
                                continue

                                # İçi benzerlik
                                intra_sim = []
                                for i in indices:
                                    for j in indices:
                                        if i != j:
                                            intra_sim.append(similarity_matrix[i, j])

                                            # Arası benzerlik (diğer kategorilerle)
                                            inter_sim = []
                                            for i in indices:
                                                for other_cat, other_indices in cat_indices.items():
                                                    if other_cat != cat:
                                                        for j in other_indices:
                                                            inter_sim.append(similarity_matrix[i, j])

                                                            avg_intra = np.mean(intra_sim) if intra_sim else 0
                                                            min_inter = np.min(inter_sim) if inter_sim else 0

                                                            table.add_row(cat, f"{avg_intra:.1%}", f"{min_inter:.1%}")

                                                            console.print(table)

                                                            # t-SNE görselleştirme önerisi
                                                            console.print("\n Görselleştirme için:")
                                                            console.print(" python scripts/visualize_embeddings.py --index " + args.index)


                                                            def main():
                                                                parser = argparse.ArgumentParser(description="CAD Benzerlik Arama")
                                                                subparsers = parser.add_subparsers(dest="command", help="Komutlar")

                                                                # Build komutu
                                                                build_parser = subparsers.add_parser("build", help="İndeks oluştur")
                                                                build_parser.add_argument("--model", type=str, required=True,
                                                                    help="Model checkpoint")
                                                                build_parser.add_argument("--data_dir", type=str, required=True,
                                                                    help="STEP dosyaları dizini")
                                                                build_parser.add_argument("--output", type=str, default="index/parts",
                                                                    help="Çıktı dizini")
                                                                build_parser.add_argument("--recursive", action="store_true",
                                                                    help="Alt dizinleri de tara")

                                                                # Search komutu
                                                                search_parser = subparsers.add_parser("search", help="Benzer parça ara")
                                                                search_parser.add_argument("--index", type=str, required=True,
                                                                    help="İndeks yolu")
                                                                search_parser.add_argument("--model", type=str, required=True,
                                                                    help="Model checkpoint")
                                                                search_parser.add_argument("--query", type=str, required=True,
                                                                    help="Sorgu STEP dosyası")
                                                                search_parser.add_argument("--k", type=int, default=5,
                                                                    help="Sonuç sayısı")

                                                                # Compare komutu
                                                                compare_parser = subparsers.add_parser("compare", help="Parçaları karşılaştır")
                                                                compare_parser.add_argument("--index", type=str, required=True,
                                                                    help="İndeks yolu")

                                                                args = parser.parse_args()

                                                                if args.command == "build":
                                                                    cmd_build(args)
                                                                elif args.command == "search":
                                                                    cmd_search(args)
                                                                elif args.command == "compare":
                                                                    cmd_compare(args)
                                                                else:
                                                                    parser.print_help()


                                                                    if __name__ == "__main__":
                                                                        main()
