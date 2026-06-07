#!/usr/bin/env python3
"""
Embedding Görselleştirme
========================

t-SNE veya PCA ile embedding vektörlerini 2D'de görselleştirir.

Kullanım:
 python scripts/visualize_embeddings.py --index index/parts --output embeddings.png
"""

import argparse
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import numpy as np
import matplotlib.pyplot as plt
from sklearn.manifold import TSNE
from sklearn.decomposition import PCA

from rich.console import Console
from rich.panel import Panel

from src.embedding_search import EmbeddingIndex

console = Console()


def main():
    parser = argparse.ArgumentParser(description="Embedding Görselleştirme")
    parser.add_argument("--index", type=str, required=True, help="İndeks yolu")
    parser.add_argument("--output", type=str, default="embeddings.png",
        help="Çıktı dosyası")
    parser.add_argument("--method", type=str, default="tsne",
        choices=["tsne", "pca"], help="Boyut indirgeme")
    parser.add_argument("--perplexity", type=int, default=5,
        help="t-SNE perplexity")
    args = parser.parse_args()

    console.print(Panel.fit(
        "[bold blue]Embedding Görselleştirme[/bold blue]",
        border_style="blue"
        ))

    # Index yükle
    index = EmbeddingIndex.load(args.index)
    console.print(f"İndeks: {len(index)} parça")

    if index.embeddings is None:
        console.print("[red]Embeddings bulunamadı[/red]")
        return

        embeddings = index.embeddings
        console.print(f"Embedding boyutu: {embeddings.shape}")

        # Kategorileri al
        categories = [m.get('category', 'unknown') for m in index.metadata]
        unique_cats = sorted(list(set(categories)))
        cat_to_idx = {c: i for i, c in enumerate(unique_cats)}
        labels = [cat_to_idx[c] for c in categories]

        # Boyut indirgeme
        console.print(f"\n{args.method.upper()} hesaplanıyor...")

        if args.method == "tsne":
            perp = min(args.perplexity, len(embeddings) - 1)
            reducer = TSNE(n_components=2, perplexity=perp, random_state=42)
        else:
            reducer = PCA(n_components=2)

            coords_2d = reducer.fit_transform(embeddings)

            # Görselleştir
            console.print("Grafik oluşturuluyor...")

            plt.figure(figsize=(12, 10))

            # Renk paleti
            colors = plt.cm.tab10(np.linspace(0, 1, len(unique_cats)))

            for i, cat in enumerate(unique_cats):
                mask = np.array(labels) == i
                plt.scatter(
                    coords_2d[mask, 0],
                    coords_2d[mask, 1],
                    c=[colors[i]],
                    label=cat,
                    s=100,
                    alpha=0.7,
                    edgecolors='white',
                    linewidths=1
                    )

                # Etiketler
                for j, (x, y) in enumerate(coords_2d[mask]):
                    fname = index.filenames[np.where(mask)[0][j]]
                    plt.annotate(
                        fname.replace('.step', ''),
                        (x, y),
                        fontsize=7,
                        alpha=0.6,
                        xytext=(5, 5),
                        textcoords='offset points'
                        )

                    plt.xlabel(f'{args.method.upper()} Dimension 1')
                    plt.ylabel(f'{args.method.upper()} Dimension 2')
                    plt.title('CAD Parça Embedding Haritası')
                    plt.legend(loc='best', title='Kategori')
                    plt.grid(True, alpha=0.3)
                    plt.tight_layout()

                    # Kaydet
                    plt.savefig(args.output, dpi=150, bbox_inches='tight')
                    console.print(f"\n Görselleştirme kaydedildi: {args.output}")

                    # İstatistikler
                    console.print("\n Kümeleme Kalitesi:")

                    # Silhouette score
                    try:
                        from sklearn.metrics import silhouette_score
                        score = silhouette_score(embeddings, labels)
                        console.print(f" Silhouette Score: {score:.3f} (1.0 ideal)")
                    except:
                        pass


                        if __name__ == "__main__":
                            main()
