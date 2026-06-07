"""
Rapor Oluşturma Sayfası
=======================

Analiz sonuçlarını HTML/PDF olarak dışa aktarır.
"""

import streamlit as st
import sys
import tempfile
import os
from pathlib import Path
from datetime import datetime
import base64

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="Rapor Oluştur",
    page_icon="",
    layout="wide"
)

st.markdown("# Rapor Oluştur")
st.markdown("Analiz sonuçlarını rapor olarak dışa aktarın")

import torch
from src.step_reader import STEPReader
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
    categories = checkpoint.get('categories', [])
    model = BRepGNN(config)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    return model, categories


def analyze_for_report(file_path: str, filename: str, model, categories):
    """Rapor için analiz yap."""
    reader = STEPReader(file_path)
    shape = reader.read()
    stats = reader.get_statistics()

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

    # Tüm olasılıklar
    all_probs = {cat: probs[0, i].item() for i, cat in enumerate(categories)}

    # Area stats are nested under area_stats key
    area_stats = summary.get("area_stats", {})

    return {
        "filename": filename,
        "prediction": categories[pred_idx],
        "confidence": confidence,
        "all_probs": all_probs,
        "num_faces": stats.get("num_faces", 0),
        "num_edges": stats.get("num_edges", 0),
        "num_vertices": stats.get("num_vertices", 0),
        "num_shells": stats.get("num_shells", 0),
        "num_solids": stats.get("num_solids", 0),
        "surface_types": summary.get("surface_type_distribution", {}),
        "avg_area": area_stats.get("mean", 0),
        "total_area": area_stats.get("total", 0)
    }


def generate_html_report(results: list, report_title: str) -> str:
    """HTML rapor oluştur."""

    html = f"""
<!DOCTYPE html>
<html>
<head>
 <meta charset="UTF-8">
 <title>{report_title}</title>
 <style>
 body {{
 font-family: 'Segoe UI', Tahoma, sans-serif;
 margin: 40px;
 background: #f5f5f5;
 }}
 .container {{
 max-width: 1000px;
 margin: 0 auto;
 background: white;
 padding: 40px;
 border-radius: 10px;
 box-shadow: 0 2px 10px rgba(0,0,0,0.1);
 }}
 h1 {{
 color: #1a1a2e;
 border-bottom: 3px solid #4361ee;
 padding-bottom: 10px;
 }}
 h2 {{
 color: #4361ee;
 margin-top: 30px;
 }}
 .meta {{
 color: #666;
 font-size: 14px;
 margin-bottom: 30px;
 }}
 .part-card {{
 background: #f8f9fa;
 border-left: 4px solid #4361ee;
 padding: 20px;
 margin: 20px 0;
 border-radius: 5px;
 }}
 .part-title {{
 font-size: 18px;
 font-weight: bold;
 color: #1a1a2e;
 }}
 .prediction {{
 display: inline-block;
 background: #4361ee;
 color: white;
 padding: 5px 15px;
 border-radius: 20px;
 margin: 10px 0;
 }}
 .confidence {{
 color: #28a745;
 font-weight: bold;
 }}
 table {{
 width: 100%;
 border-collapse: collapse;
 margin: 15px 0;
 }}
 th, td {{
 border: 1px solid #ddd;
 padding: 10px;
 text-align: left;
 }}
 th {{
 background: #4361ee;
 color: white;
 }}
 tr:nth-child(even) {{
 background: #f8f9fa;
 }}
 .footer {{
 margin-top: 40px;
 padding-top: 20px;
 border-top: 1px solid #ddd;
 color: #666;
 font-size: 12px;
 text-align: center;
 }}
 .summary-box {{
 background: linear-gradient(135deg, #4361ee, #3a0ca3);
 color: white;
 padding: 20px;
 border-radius: 10px;
 margin: 20px 0;
 }}
 .summary-item {{
 display: inline-block;
 margin: 10px 20px;
 text-align: center;
 }}
 .summary-value {{
 font-size: 28px;
 font-weight: bold;
 }}
 .summary-label {{
 font-size: 12px;
 opacity: 0.8;
 }}
 </style>
</head>
<body>
 <div class="container">
 <h1> {report_title}</h1>
 <div class="meta">
 Oluşturulma Tarihi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
 Toplam Parça: {len(results)}
 </div>

 <div class="summary-box">
 <div class="summary-item">
 <div class="summary-value">{len(results)}</div>
 <div class="summary-label">Toplam Parça</div>
 </div>
 <div class="summary-item">
 <div class="summary-value">{len(set(r['prediction'] for r in results))}</div>
 <div class="summary-label">Farklı Kategori</div>
 </div>
 <div class="summary-item">
 <div class="summary-value">{sum(r['num_faces'] for r in results)}</div>
 <div class="summary-label">Toplam Yüzey</div>
 </div>
 </div>

 <h2> Parça Analizleri</h2>
"""

    for i, r in enumerate(results, 1):
        html += f"""
 <div class="part-card">
 <div class="part-title">#{i} {r['filename']}</div>
 <div class="prediction">{r['prediction']}</div>
 <span class="confidence">({r['confidence']:.1%} güven)</span>

 <table>
 <tr>
 <th>Özellik</th>
 <th>Değer</th>
 </tr>
 <tr><td>Yüzey Sayısı</td><td>{r['num_faces']}</td></tr>
 <tr><td>Kenar Sayısı</td><td>{r['num_edges']}</td></tr>
 <tr><td>Köşe Sayısı</td><td>{r['num_vertices']}</td></tr>
 <tr><td>Toplam Alan</td><td>{r['total_area']:.2f} mm²</td></tr>
 <tr><td>Ortalama Yüzey Alanı</td><td>{r['avg_area']:.2f} mm²</td></tr>
 </table>

 <strong>Yüzey Tipleri:</strong> {', '.join(f'{k}: {v}' for k, v in r['surface_types'].items())}
 </div>
"""

    html += f"""
 <div class="footer">
 CAD Analiz Sistemi | B-Rep GNN v1.0<br>
 © 2026 ARGE
 </div>
 </div>
</body>
</html>
"""
    return html


model, categories = load_model()

if model is None:
    st.error("Model yüklenemedi!")
else:
    st.markdown("### Rapor için Dosya Yükle")

    uploaded_files = st.file_uploader(
        "STEP dosyaları seçin",
        type=['step', 'stp'],
        accept_multiple_files=True
    )

    report_title = st.text_input(
        "Rapor Başlığı",
        value="CAD Parça Analiz Raporu"
    )

    if uploaded_files:
        st.info(f" {len(uploaded_files)} dosya seçildi")

        if st.button(" Rapor Oluştur", type="primary"):
            results = []
            progress = st.progress(0)
            status = st.empty()

            for i, file in enumerate(uploaded_files):
                status.text(f"Analiz ediliyor: {file.name}")

                with tempfile.NamedTemporaryFile(delete=False, suffix='.step') as tmp:
                    tmp.write(file.getvalue())
                    tmp_path = tmp.name

                try:
                    result = analyze_for_report(tmp_path, file.name, model, categories)
                    results.append(result)
                except Exception as e:
                    st.warning(f" {file.name}: {e}")
                finally:
                    os.unlink(tmp_path)

                progress.progress((i + 1) / len(uploaded_files))

            status.text(" Analiz tamamlandı!")

            if results:
                # HTML rapor oluştur
                html_content = generate_html_report(results, report_title)

                # Önizleme
                st.markdown("---")
                st.markdown("### Rapor Önizleme")
                st.components.v1.html(html_content, height=600, scrolling=True)

                # İndirme butonları
                st.markdown("---")
                st.markdown("### İndir")

                col1, col2 = st.columns(2)

                with col1:
                    st.download_button(
                        " HTML İndir",
                        html_content,
                        file_name=f"cad_rapor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                        mime="text/html"
                    )

                with col2:
                    # JSON olarak da indir
                    import json
                    json_data = json.dumps(results, indent=2, default=str)
                    st.download_button(
                        " JSON İndir",
                        json_data,
                        file_name=f"cad_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
    else:
        st.info(" Rapor oluşturmak için bir veya daha fazla STEP dosyası yükleyin")
