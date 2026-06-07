#!/usr/bin/env python3
"""
Tahmin (Inference) Scripti
==========================

Eğitilmiş BRepGNN modeli ile yeni STEP dosyalarını sınıflandır.

Kullanım:
 python scripts/predict.py --model checkpoints/best_model.pt --file part.step
 python scripts/predict.py --model checkpoints/best_model.pt --dir parts/
"""

import argparse
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import torch
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from src.step_reader import STEPReader
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN

console = Console()


def load_model(model_path: str):
    """Eğitilmiş modeli yükle."""
    checkpoint = torch.load(model_path, weights_only=False)

    config = checkpoint['config']
    categories = checkpoint['categories']

    model = BRepGNN(config)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()

    return model, categories, checkpoint.get('accuracy', None)


    def predict_file(model, categories, filepath: str):
        """Tek bir STEP dosyası için tahmin yap."""
        # Dosyayı oku
        reader = STEPReader(filepath)
        shape = reader.read()
        stats = reader.get_statistics()

        # Feature extraction
        extractor = BRepFeatureExtractor(shape)
        extractor.extract_all()
        features = extractor.to_feature_matrix()
        summary = extractor.summary()

        # Graph oluştur
        builder = GraphBuilder(shape)
        data = builder.build_pyg_data(features)

        # Tahmin
        with torch.no_grad():
            out = model(data.x, data.edge_index)
            probs = torch.softmax(out, dim=1)
            pred_idx = out.argmax(dim=1).item()
            confidence = probs[0, pred_idx].item()

            return {
                "filepath": filepath,
                "prediction": categories[pred_idx],
                "confidence": confidence,
                "probabilities": {cat: probs[0, i].item() for i, cat in enumerate(categories)},
                "num_faces": stats["num_faces"],
                "surface_types": summary["surface_type_distribution"]
                }


            def main():
                parser = argparse.ArgumentParser(description="BRepGNN Tahmin")
                parser.add_argument("--model", type=str, required=True,
                    help="Model dosyası (.pt)")
                parser.add_argument("--file", type=str, default=None,
                    help="STEP dosyası")
                parser.add_argument("--dir", type=str, default=None,
                    help="STEP dosyaları dizini")

                args = parser.parse_args()

                if args.file is None and args.dir is None:
                    console.print("[red]--file veya --dir belirtilmeli[/red]")
                    return

                    # Model yükle
                    console.print(Panel.fit(
                        "[bold blue]BRepGNN Tahmin[/bold blue]\n"
                        "CAD Parça Sınıflandırma",
                        border_style="blue"
                        ))

                    model, categories, accuracy = load_model(args.model)
                    console.print(f"Model: {args.model}")
                    console.print(f"Kategoriler: {categories}")
                    if accuracy:
                        console.print(f"Model Accuracy: {accuracy:.2%}")

                        # Dosyaları topla
                        files = []
                        if args.file:
                            files.append(args.file)
                            if args.dir:
                                p = Path(args.dir)
                                files.extend([str(f) for f in p.glob("*.step")])
                                files.extend([str(f) for f in p.glob("*.stp")])

                                console.print(f"\nDosya sayısı: {len(files)}\n")

                                # Tahminler
                                results = []
                                for filepath in files:
                                    try:
                                        result = predict_file(model, categories, filepath)
                                        results.append(result)
                                    except Exception as e:
                                        console.print(f"[red]Hata ({filepath}): {e}[/red]")

                                        # Sonuçları göster
                                        table = Table(title="Tahmin Sonuçları")
                                        table.add_column("Dosya", style="cyan")
                                        table.add_column("Tahmin", style="green")
                                        table.add_column("Güven", style="yellow")
                                        table.add_column("Yüzey", style="dim")

                                        for r in results:
                                            table.add_row(
                                                Path(r["filepath"]).name,
                                                r["prediction"],
                                                f"{r['confidence']:.1%}",
                                                str(r["num_faces"])
                                                )

                                            console.print(table)

                                            # Detaylı sonuç (tek dosya için)
                                            if len(results) == 1:
                                                r = results[0]
                                                console.print("\n[bold]Detaylı Olasılıklar:[/bold]")
                                                for cat, prob in sorted(r["probabilities"].items(), key=lambda x: -x[1]):
                                                    bar = "" * int(prob * 20)
                                                    console.print(f" {cat:15s} {prob:6.1%} {bar}")

                                                    console.print(f"\n[bold]Yüzey Dağılımı:[/bold]")
                                                    for typ, count in r["surface_types"].items():
                                                        console.print(f" {typ}: {count}")


                                                        if __name__ == "__main__":
                                                            main()
