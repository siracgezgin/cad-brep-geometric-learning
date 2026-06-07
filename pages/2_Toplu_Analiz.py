"""
Toplu Analiz Sayfası
====================

Birden fazla CAD dosyasının (STEP/IGES) toplu analizi.
"""

import streamlit as st
import sys
import os
import tempfile
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="Toplu Analiz",
    page_icon="",
    layout="wide"
)

st.markdown("# Toplu Analiz")
st.markdown("Birden fazla CAD dosyasını (STEP/IGES) aynı anda analiz edin")

import torch
from src.step_reader import read_cad_file
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN


@st.cache_resource
def load_model():
    model_path = PROJECT_ROOT / "checkpoints" / "best_model.pt"
    if not model_path.exists():
        return None, None
    checkpoint = torch.load(model_path, weights_only=False, map_location='cpu')
    config = checkpoint['config']
    categories = checkpoint['categories']
    model = BRepGNN(config)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    return model, categories


def analyze_file(file_path, model, categories):
    """Tek dosya analizi."""
    try:
        shape = read_cad_file(file_path)

        # İstatistikler
        from OCC.Core.TopExp import TopExp_Explorer
        from OCC.Core.TopAbs import TopAbs_FACE, TopAbs_EDGE
        stats = {"num_faces": 0, "num_edges": 0}
        for topo, key in [(TopAbs_FACE, "num_faces"), (TopAbs_EDGE, "num_edges")]:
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

        return {
            "success": True,
            "prediction": categories[pred_idx],
            "confidence": confidence,
            "num_faces": stats["num_faces"],
            "num_edges": stats["num_edges"],
            "surface_types": summary["surface_type_distribution"]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


model, categories = load_model()

if model is None:
    st.error(" Model yüklenemedi!")
else:
    st.markdown("### Dosyaları Yükle")

    uploaded_files = st.file_uploader(
        "Birden fazla CAD dosyası seçin (STEP/IGES)",
        type=['step', 'stp', 'iges', 'igs'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.markdown(f"**{len(uploaded_files)}** dosya yüklendi")

        if st.button(" Tümünü Analiz Et", type="primary"):

            results = []
            progress = st.progress(0)
            status = st.empty()

            for i, file in enumerate(uploaded_files):
                status.text(f"Analiz ediliyor: {file.name}")

                # Geçici dosyaya kaydet (uzantıyı koru)
                ext = Path(file.name).suffix.lower()
                with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
                    tmp.write(file.getvalue())
                    tmp_path = tmp.name

                try:
                    result = analyze_file(tmp_path, model, categories)
                    result["filename"] = file.name
                    result["size_kb"] = len(file.getvalue()) / 1024
                    results.append(result)
                finally:
                    os.unlink(tmp_path)

                progress.progress((i + 1) / len(uploaded_files))

            status.text(" Tamamlandı!")

            # Sonuçları göster
            st.markdown("---")
            st.markdown("### Sonuçlar")

            # Başarılı sonuçlar
            success_results = [r for r in results if r.get("success")]
            failed_results = [r for r in results if not r.get("success")]

            if success_results:
                df = pd.DataFrame([{
                    "Dosya": r["filename"],
                    "Tahmin": r["prediction"],
                    "Güven": f"{r['confidence']:.1%}",
                    "Yüzey": r["num_faces"],
                    "Kenar": r["num_edges"],
                    "Boyut (KB)": f"{r['size_kb']:.1f}"
                } for r in success_results])

                st.dataframe(df, use_container_width=True, hide_index=True)

                # Kategori özeti
                st.markdown("### Kategori Dağılımı")

                cat_counts = {}
                for r in success_results:
                    cat = r["prediction"]
                    cat_counts[cat] = cat_counts.get(cat, 0) + 1

                cat_df = pd.DataFrame(list(cat_counts.items()),
                    columns=["Kategori", "Sayı"])
                st.bar_chart(cat_df.set_index("Kategori"))

                # CSV indirme
                csv = df.to_csv(index=False)
                st.download_button(
                    " Sonuçları İndir (CSV)",
                    csv,
                    "analiz_sonuclari.csv",
                    "text/csv"
                )

            if failed_results:
                st.markdown("### Başarısız Dosyalar")
                for r in failed_results:
                    st.error(f"{r['filename']}: {r.get('error', 'Bilinmeyen hata')}")

    else:
        st.info(" Bir veya daha fazla CAD dosyası yükleyin (STEP veya IGES)")

    # Örnek kullanım
    st.markdown("---")
    st.markdown("### Örnek Kullanım")
    st.markdown("""
    1. Birden fazla CAD dosyası seçin (STEP veya IGES)
    2. "Tümünü Analiz Et" butonuna tıklayın
    3. Sonuçları inceleyin ve CSV olarak indirin
    """)
