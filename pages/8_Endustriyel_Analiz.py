"""
Endüstriyel Analiz Sayfası
==========================

Mühendislik odaklı CAD analiz sayfası:
- Geometri onarımı
- Maliyet/ağırlık tahmini
- Unsur tanıma
- Sınıflandırma
"""

import streamlit as st
import sys
import tempfile
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="Endüstriyel Analiz",
    page_icon="",
    layout="wide"
)

st.markdown("# Endüstriyel Analiz")
st.markdown("Mühendislik odaklı CAD parça analizi")

import torch
from src.step_reader import read_cad_file
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN
from src.geometry_sanitizer import sanitize_geometry, RepairLevel
from src.cost_estimator import CostEstimator, Material, estimate_cost
from src.feature_detector import detect_features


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


def full_analysis(file_path: str, material: Material, model, categories):
    """Tam endüstriyel analiz."""
    results = {
        "success": False,
        "stages": []
    }

    try:
        # 1. Geometriyi yükle
        results["stages"].append((" Dosya Okuma", "başlatıldı"))
        shape = read_cad_file(file_path)
        results["stages"][-1] = (" Dosya Okuma", " tamamlandı")

        # 2. Geometri onarımı
        results["stages"].append((" Geometri Onarımı", "başlatıldı"))
        repaired_shape, repair_report = sanitize_geometry(shape, level=RepairLevel.STANDARD)
        results["repair"] = {
            "original_valid": repair_report.original_valid,
            "repaired_valid": repair_report.repaired_valid,
            "issues_found": repair_report.issues_found,
            "issues_fixed": repair_report.issues_fixed,
            "summary": repair_report.summary()
        }
        results["stages"][-1] = (" Geometri Onarımı", repair_report.summary())

        # 3. Maliyet/ağırlık tahmini
        results["stages"].append((" Maliyet Tahmini", "başlatıldı"))
        cost_estimate = estimate_cost(repaired_shape, material)
        results["cost"] = cost_estimate.to_dict()
        results["cost"]["summary"] = cost_estimate.summary()
        results["cost"]["notes"] = cost_estimate.notes
        results["stages"][-1] = (" Maliyet Tahmini", cost_estimate.summary())

        # 4. Unsur tanıma
        results["stages"].append((" Unsur Tanıma", "başlatıldı"))
        feature_result = detect_features(repaired_shape)
        results["features"] = feature_result
        results["stages"][-1] = (" Unsur Tanıma", f"{feature_result['total_count']} unsur tespit edildi")

        # 5. AI Sınıflandırma
        if model is not None:
            results["stages"].append((" AI Sınıflandırma", "başlatıldı"))

            extractor = BRepFeatureExtractor(repaired_shape)
            extractor.extract_all()
            features = extractor.to_feature_matrix()
            summary = extractor.summary()

            builder = GraphBuilder(repaired_shape)
            data = builder.build_pyg_data(features)

            with torch.no_grad():
                out = model(data.x, data.edge_index)
                probs = torch.softmax(out, dim=1)
                pred_idx = out.argmax(dim=1).item()
                confidence = probs[0, pred_idx].item()

            results["classification"] = {
                "prediction": categories[pred_idx],
                "confidence": confidence,
                "probabilities": {cat: probs[0, i].item() for i, cat in enumerate(categories)}
            }
            results["topology"] = {
                "num_faces": summary["num_faces"],
                "surface_types": summary["surface_type_distribution"],
                "total_area": summary["area_stats"]["total"]
            }
            results["stages"][-1] = (" AI Sınıflandırma", f"{categories[pred_idx]} ({confidence:.1%})")

        results["success"] = True

    except Exception as e:
        results["error"] = str(e)
        results["stages"].append((" Hata", str(e)))

    return results


# UI
model, categories = load_model()

st.sidebar.markdown("## Analiz Ayarları")

# Malzeme seçimi
material_options = {m.display_name: m for m in Material}
selected_material_name = st.sidebar.selectbox(
    "Malzeme Türü",
    list(material_options.keys()),
    index=0 # Çelik varsayılan
)
selected_material = material_options[selected_material_name]

st.sidebar.markdown(f"""
**Seçili Malzeme:**
- Yoğunluk: {selected_material.density} g/cm³
- Birim Fiyat: €{selected_material.unit_cost}/kg
""")

st.sidebar.markdown("---")
st.sidebar.markdown("### Sistem Durumu")

if model:
    st.sidebar.success(f" Model hazır ({len(categories)} kategori)")
else:
    st.sidebar.error(" Model yüklenemedi")

# Dosya yükleme
st.markdown("### CAD Dosyası Yükle")

uploaded_file = st.file_uploader(
    "STEP veya IGES dosyası seçin",
    type=['step', 'stp', 'iges', 'igs'],
    help="Endüstriyel kalitede analiz için CAD dosyanızı yükleyin"
)

if uploaded_file:
    # Geçici dosyaya kaydet
    ext = Path(uploaded_file.name).suffix.lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(uploaded_file.getvalue())
        tmp_path = tmp.name

    st.info(f" **{uploaded_file.name}** ({len(uploaded_file.getvalue())/1024:.1f} KB)")

    if st.button(" Endüstriyel Analiz Başlat", type="primary"):
        # Analiz aşamalarını göster
        progress_container = st.container()

        with st.spinner(" Analiz yapılıyor..."):
            results = full_analysis(tmp_path, selected_material, model, categories)

        # Aşamaları göster
        with progress_container:
            for stage_name, stage_status in results["stages"]:
                st.write(f"{stage_name}: {stage_status}")

        st.markdown("---")

        if results["success"]:
            # Sonuçları göster
            st.markdown("## Analiz Sonuçları")

            # Üst metrikler
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                if "classification" in results:
                    st.metric(
                        " Sınıflandırma",
                        results["classification"]["prediction"],
                        f"{results['classification']['confidence']:.0%} güven"
                    )

            with col2:
                if "cost" in results:
                    st.metric(
                        " Ağırlık",
                        f"{results['cost']['weight_kg']:.3f} kg"
                    )

            with col3:
                if "cost" in results:
                    st.metric(
                        " Tahmini Maliyet",
                        f"€{results['cost']['estimated_total_euro']:.2f}"
                    )

            with col4:
                if "features" in results:
                    st.metric(
                        " Unsur Sayısı",
                        results["features"]["total_count"]
                    )

            # Detaylar
            st.markdown("---")

            tab1, tab2, tab3, tab4 = st.tabs([
                " Maliyet Detayları",
                " Tespit Edilen Unsurlar",
                " Onarım Raporu",
                " AI Detayları"
            ])

            with tab1:
                if "cost" in results:
                    cost = results["cost"]

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("### Geometrik Veriler")
                        st.write(f"- **Hacim:** {cost['volume_cm3']:.2f} cm³")
                        st.write(f"- **Yüzey Alanı:** {cost['surface_area_m2']:.4f} m²")
                        st.write(f"- **Bounding Box:**")
                        bb = cost["bounding_box"]
                        st.write(f" - Boy: {bb['length_mm']:.1f} mm")
                        st.write(f" - En: {bb['width_mm']:.1f} mm")
                        st.write(f" - Yükseklik: {bb['height_mm']:.1f} mm")

                    with col2:
                        st.markdown("### Maliyet Detayları")
                        st.write(f"- **Malzeme:** {cost['material']}")
                        st.write(f"- **Ağırlık:** {cost['weight_kg']:.3f} kg")
                        st.write(f"- **Malzeme Maliyeti:** €{cost['material_cost_euro']:.2f}")
                        st.write(f"- **Toplam Tahmin:** €{cost['estimated_total_euro']:.2f}")
                        st.write(f"- **Güven Seviyesi:** {cost['confidence']}")

                    st.markdown("### Notlar")
                    for note in cost["notes"]:
                        st.write(f"- {note}")

            with tab2:
                if "features" in results:
                    features = results["features"]

                    st.markdown("### Unsur Özeti")
                    summary = features["summary"]

                    if summary:
                        import pandas as pd
                        df = pd.DataFrame([
                            {"Unsur Tipi": k, "Adet": v}
                            for k, v in summary.items()
                        ])
                        st.dataframe(df, use_container_width=True, hide_index=True)

                        # Görsel
                        st.bar_chart(df.set_index("Unsur Tipi"))
                    else:
                        st.info("Mühendislik unsuru tespit edilmedi")

                    st.markdown("### Detaylı Liste")
                    for i, feat in enumerate(features["features"][:10]): # İlk 10
                        with st.expander(f"{feat['type']} #{i+1}"):
                            st.json(feat)

            with tab3:
                if "repair" in results:
                    repair = results["repair"]

                    col1, col2 = st.columns(2)

                    with col1:
                        if repair["original_valid"]:
                            st.success(" Orijinal geometri geçerli")
                        else:
                            st.warning(" Orijinal geometri sorunlu")

                    with col2:
                        if repair["repaired_valid"]:
                            st.success(" Onarım sonrası geçerli")
                        else:
                            st.error(" Onarım başarısız")

                    if repair["issues_found"]:
                        st.markdown("### Bulunan Sorunlar")
                        for issue in repair["issues_found"]:
                            st.write(f"- {issue}")

                    if repair["issues_fixed"]:
                        st.markdown("### Düzeltilen Sorunlar")
                        for fix in repair["issues_fixed"]:
                            st.write(f"- {fix}")

            with tab4:
                if "classification" in results:
                    cls = results["classification"]

                    st.markdown("### Kategori Olasılıkları")

                    import pandas as pd
                    probs = cls["probabilities"]
                    df = pd.DataFrame([
                        {"Kategori": k, "Olasılık": v}
                        for k, v in sorted(probs.items(), key=lambda x: -x[1])
                    ])

                    for _, row in df.iterrows():
                        st.progress(row["Olasılık"], text=f"{row['Kategori']}: {row['Olasılık']:.1%}")

                if "topology" in results:
                    st.markdown("### Topoloji")
                    st.write(f"- **Yüzey Sayısı:** {results['topology']['num_faces']}")
                    st.write("- **Yüzey Tipleri:**")
                    for surf, count in results['topology']['surface_types'].items():
                        st.write(f" - {surf}: {count}")
        else:
            st.error(f" Analiz hatası: {results.get('error', 'Bilinmeyen hata')}")

    # Temizlik
    try:
        os.unlink(tmp_path)
    except:
        pass

else:
    st.info(" Başlamak için bir CAD dosyası yükleyin")

    # Örnek çıktı göster
    st.markdown("---")
    st.markdown("### Bu Sayfa Ne Yapar?")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
 ** Geometri Onarımı**
 - Bozuk dosyaları otomatik onarır
 - Açık yüzeyleri kapatır
 - Ters normalleri düzeltir
 """)

    with col2:
        st.markdown("""
 ** Maliyet Tahmini**
 - Hacim/ağırlık hesaplar
 - Malzemeye göre fiyat
 - Geometrik hassasiyet
 """)

    with col3:
        st.markdown("""
 ** Unsur Tanıma**
 - Delikler ve yuvalar
 - Bükümler
 - Montaj noktaları
 """)

st.markdown("---")
st.caption(" Maliyet ve unsur tahminleri geometrik kurallara dayanır. AI eğitimi sonrası hassaslaşacaktır.")
