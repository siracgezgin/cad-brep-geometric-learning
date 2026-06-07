"""
Parça Karşılaştırma Sayfası
===========================

İki CAD parçasını yan yana karşılaştırır.
"""

import streamlit as st
import sys
import tempfile
import os
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="Parça Karşılaştırma",
    page_icon="",
    layout="wide"
)

st.markdown("# Parça Karşılaştırma")
st.markdown("İki CAD parçasını yan yana karşılaştırın")

import torch
from src.step_reader import read_cad_file
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN
import torch.nn.functional as F


@st.cache_resource
def load_model():
    model_path = PROJECT_ROOT / "checkpoints" / "best_model.pt"
    if not model_path.exists():
        return None, None
    checkpoint = torch.load(model_path, weights_only=False, map_location='cpu')
    config = checkpoint['config']
    categories = checkpoint.get('categories', [])
    model = BRepGNN(config)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    return model, categories


def analyze_part(file_path, model, categories):
    """Parça analiz et."""
    shape = read_cad_file(file_path)

    # İstatistikler
    from OCC.Core.TopExp import TopExp_Explorer
    from OCC.Core.TopAbs import TopAbs_FACE, TopAbs_EDGE, TopAbs_VERTEX
    stats = {"num_faces": 0, "num_edges": 0, "num_vertices": 0}
    for topo, key in [(TopAbs_FACE, "num_faces"), (TopAbs_EDGE, "num_edges"), (TopAbs_VERTEX, "num_vertices")]:
        exp = TopExp_Explorer(shape, topo)
        while exp.More():
            stats[key] += 1
            exp.Next()

    extractor = BRepFeatureExtractor(shape)
    extractor.extract_all()
    features = extractor.to_feature_matrix()
    summary = extractor.summary()

    builder = GraphBuilder(shape)
    data = builder.build_pyg_data(features)

    with torch.no_grad():
        out = model(data.x, data.edge_index)
        probs = torch.softmax(out, dim=1)
        pred_idx = out.argmax(dim=1).item()
        confidence = probs[0, pred_idx].item()

    # Embedding al
    node_emb = model.get_node_embeddings(data.x, data.edge_index)
    from torch_geometric.nn import global_mean_pool
    batch = torch.zeros(node_emb.size(0), dtype=torch.long)
    embedding = global_mean_pool(node_emb, batch)
    embedding = F.normalize(embedding, p=2, dim=-1)

    return {
        "prediction": categories[pred_idx],
        "confidence": confidence,
        "num_faces": stats["num_faces"],
        "num_edges": stats["num_edges"],
        "num_vertices": stats["num_vertices"],
        "surface_types": summary["surface_type_distribution"],
        "embedding": embedding.numpy().flatten()
    }


model, categories = load_model()

if model is None:
    st.error("Model yüklenemedi!")
else:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Parça 1")
        file1 = st.file_uploader("Birinci CAD dosyası", type=['step', 'stp', 'iges', 'igs'], key="file1")

    with col2:
        st.markdown("### Parça 2")
        file2 = st.file_uploader("İkinci CAD dosyası", type=['step', 'stp', 'iges', 'igs'], key="file2")

    if file1 and file2:
        if st.button(" Karşılaştır", type="primary"):
            # Geçici dosyalara kaydet (uzantıyı koru)
            ext1 = Path(file1.name).suffix.lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext1) as tmp1:
                tmp1.write(file1.getvalue())
                path1 = tmp1.name

            ext2 = Path(file2.name).suffix.lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext2) as tmp2:
                tmp2.write(file2.getvalue())
                path2 = tmp2.name

            try:
                with st.spinner("Analiz ediliyor..."):
                    result1 = analyze_part(path1, model, categories)
                    result2 = analyze_part(path2, model, categories)

                st.markdown("---")

                # Sonuçları yan yana göster
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown(f"### {file1.name}")
                    st.metric("Tahmin", result1["prediction"])
                    st.metric("Güven", f"{result1['confidence']:.1%}")

                    st.markdown("**Topoloji**")
                    st.write(f"- Yüzey: {result1['num_faces']}")
                    st.write(f"- Kenar: {result1['num_edges']}")
                    st.write(f"- Köşe: {result1['num_vertices']}")

                    st.markdown("**Yüzey Tipleri**")
                    for surf, count in result1["surface_types"].items():
                        st.write(f"- {surf}: {count}")

                with col2:
                    st.markdown(f"### {file2.name}")
                    st.metric("Tahmin", result2["prediction"])
                    st.metric("Güven", f"{result2['confidence']:.1%}")

                    st.markdown("**Topoloji**")
                    st.write(f"- Yüzey: {result2['num_faces']}")
                    st.write(f"- Kenar: {result2['num_edges']}")
                    st.write(f"- Köşe: {result2['num_vertices']}")

                    st.markdown("**Yüzey Tipleri**")
                    for surf, count in result2["surface_types"].items():
                        st.write(f"- {surf}: {count}")

                # Benzerlik hesapla
                st.markdown("---")
                st.markdown("### Benzerlik Analizi")

                import numpy as np
                similarity = np.dot(result1["embedding"], result2["embedding"])

                # Benzerlik göstergesi
                if similarity > 0.9:
                    st.success(f" Çok Benzer: {similarity:.1%}")
                elif similarity > 0.7:
                    st.info(f" Benzer: {similarity:.1%}")
                elif similarity > 0.5:
                    st.warning(f"🟡 Kısmen Benzer: {similarity:.1%}")
                else:
                    st.error(f" Farklı: {similarity:.1%}")

                st.progress(float(similarity))

                # Karşılaştırma tablosu
                st.markdown("### Karşılaştırma Tablosu")

                comparison_data = {
                    "Özellik": ["Tahmin", "Güven", "Yüzey Sayısı", "Kenar Sayısı", "Köşe Sayısı"],
                    file1.name: [
                        result1["prediction"],
                        f"{result1['confidence']:.1%}",
                        result1["num_faces"],
                        result1["num_edges"],
                        result1["num_vertices"]
                    ],
                    file2.name: [
                        result2["prediction"],
                        f"{result2['confidence']:.1%}",
                        result2["num_faces"],
                        result2["num_edges"],
                        result2["num_vertices"]
                    ],
                    "Aynı?": [
                        "" if result1["prediction"] == result2["prediction"] else "",
                        "-",
                        "" if result1["num_faces"] == result2["num_faces"] else "",
                        "" if result1["num_edges"] == result2["num_edges"] else "",
                        "" if result1["num_vertices"] == result2["num_vertices"] else ""
                    ]
                }

                df = pd.DataFrame(comparison_data)
                st.dataframe(df, use_container_width=True, hide_index=True)

            except Exception as e:
                st.error(f"Hata: {e}")

            finally:
                os.unlink(path1)
                os.unlink(path2)

    elif file1 or file2:
        st.info(" Karşılaştırma için iki dosya yükleyin")
