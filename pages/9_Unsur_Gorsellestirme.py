"""
Unsur Görselleştirme Sayfası (Feature Highlighting)
====================================================

CAD parçasında tespit edilen unsurları 3D olarak vurgular.
- Delikler, bükümler, montaj noktaları
- Maliyet ısı haritası
- Onarım gereken bölgeler
"""

import streamlit as st
import sys
import tempfile
import os
from pathlib import Path
import numpy as np

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="Unsur Görselleştirme",
    page_icon="",
    layout="wide"
)

st.markdown("# Unsur Görselleştirme")
st.markdown("CAD parçasındaki mühendislik unsurlarını 3D olarak vurgulayın")

# Import kontrolü
try:
    import pyvista as pv
    from stpyvista import stpyvista
    PYVISTA_OK = True
except ImportError as e:
    PYVISTA_OK = False
    st.error(f"PyVista/stpyvista yüklenemedi: {e}")
    st.code("pip install pyvista stpyvista", language="bash")

if PYVISTA_OK:
    from src.labeled_mesh import load_step_with_face_ids, cad_to_labeled_mesh, read_cad_shape
    from src.feature_detector import detect_features, FeatureType

    # Session state başlatma
    if "last_file" not in st.session_state:
        st.session_state.last_file = None
    if "cached_mesh" not in st.session_state:
        st.session_state.cached_mesh = None
    if "cached_features" not in st.session_state:
        st.session_state.cached_features = None

    # Demo dosyaları için cache
    @st.cache_data
    def get_demo_files():
        return list((PROJECT_ROOT / "data" / "training").glob("*.step"))[:10]

    # CAD işleme için cache
    @st.cache_resource
    def process_cad_file(_shape, deflection):
        """Labeled mesh ve unsur tespiti - cached."""
        labeled = cad_to_labeled_mesh(_shape, deflection=deflection)
        features = detect_features(_shape)
        return labeled, features

    # Sidebar
    st.sidebar.markdown("## Görselleştirme Ayarları")

    deflection = st.sidebar.slider(
        "Mesh Hassasiyeti",
        min_value=0.01,
        max_value=1.0,
        value=0.1,
        help="Düşük değer = daha pürüzsüz ama yavaş"
    )

    highlight_color = st.sidebar.color_picker("Vurgu Rengi", "#FF4B4B")
    base_opacity = st.sidebar.slider("Temel Opaklık", 0.1, 1.0, 0.3)
    show_edges = st.sidebar.checkbox("Kenarları Göster", value=True)

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Görünüm Modu")
    view_mode = st.sidebar.radio(
        "Mod Seçin",
        ["Unsur Vurgulama", "Maliyet Isı Haritası", "Tüm Yüzeyler"],
        index=0
    )

    # Ana içerik
    st.markdown("### CAD Dosyası Yükle")

    uploaded_file = st.file_uploader(
        "STEP veya IGES dosyası seçin",
        type=['step', 'stp', 'iges', 'igs']
    )

    # Demo modu
    demo_mode = st.checkbox(" Demo: Örnek parça kullan")

    file_to_process = None

    if demo_mode:
        demo_files = list((PROJECT_ROOT / "data" / "training").glob("*.step"))[:5]
        if demo_files:
            selected_demo = st.selectbox(
                "Demo parça seçin",
                demo_files,
                format_func=lambda x: x.name
            )
            file_to_process = str(selected_demo)
    elif uploaded_file:
        ext = Path(uploaded_file.name).suffix.lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(uploaded_file.getvalue())
            file_to_process = tmp.name

    if file_to_process:
        try:
            with st.spinner(" CAD dosyası işleniyor..."):
                # Shape'i oku
                shape = read_cad_shape(file_to_process)

                # Labeled mesh oluştur
                labeled = cad_to_labeled_mesh(shape, deflection=deflection)
                mesh = labeled.mesh
                total_faces = labeled.total_faces

                # Unsur tespiti
                features = detect_features(shape)

                st.success(f" {total_faces} yüzey, {features['total_count']} unsur tespit edildi")

                # Sonuçları göster
                col1, col2 = st.columns([1, 2])

                with col1:
                    st.markdown("### Tespit Edilen Unsurlar")

                    summary = features["summary"]
                    if summary:
                        for feat_type, count in summary.items():
                            st.write(f"• **{count}x** {feat_type}")
                    else:
                        st.info("Unsur tespit edilmedi")

                    st.markdown("---")

                    if view_mode == "Unsur Vurgulama":
                        st.markdown("### Vurgulanacak Unsurlar")

                        # Unsur tipine göre filtrele
                        available_types = list(summary.keys()) if summary else []

                        if available_types:
                            selected_types = st.multiselect(
                                "Unsur Tipleri",
                                available_types,
                                default=available_types[:1] if available_types else []
                            )

                            # Seçilen tiplere ait yüzey ID'lerini al
                            highlight_face_ids = []
                            for feat in features["features"]:
                                if feat["type"] in selected_types:
                                    highlight_face_ids.append(feat.get("face_index", -1))

                            highlight_face_ids = [fid for fid in highlight_face_ids if fid >= 0]

                            st.info(f" {len(highlight_face_ids)} yüzey vurgulanacak")
                        else:
                            highlight_face_ids = []

                    elif view_mode == "Maliyet Isı Haritası":
                        st.markdown("### Maliyet Analizi")
                        if labeled.face_areas:
                            total_area = sum(labeled.face_areas)
                            max_area = max(labeled.face_areas)
                            st.metric("Toplam Alan", f"{total_area:.1f} mm²")
                            st.metric("En Büyük Yüzey", f"{max_area:.1f} mm²")

                    else:
                        st.markdown("### Yüzey Seçimi")

                        selected_faces = st.multiselect(
                            "Vurgulanacak Yüzeyler",
                            list(range(total_faces)),
                            default=[0, 1, 2] if total_faces > 2 else list(range(total_faces)),
                            help="Yüzey ID'lerini seçin"
                        )
                        highlight_face_ids = selected_faces

                with col2:
                    st.markdown("### 3D Görselleştirme")

                    # PyVista Plotter oluştur
                    plotter = pv.Plotter(window_size=[800, 600])

                    if view_mode == "Maliyet Isı Haritası":
                        # Isı haritası modu
                        if "FaceArea" in mesh.cell_data:
                            plotter.add_mesh(
                                mesh,
                                scalars="FaceArea",
                                cmap="coolwarm",
                                show_edges=show_edges,
                                edge_color="grey",
                                line_width=0.5,
                                scalar_bar_args={"title": "Alan (mm²)"}
                            )
                        else:
                            plotter.add_mesh(mesh, color="steelblue", show_edges=show_edges)

                    else:
                        # Vurgulama modu
                        # Temel görünüm
                        plotter.add_mesh(
                            mesh,
                            color="lightgrey",
                            opacity=base_opacity,
                            show_edges=False
                        )

                        # Vurgulanan yüzeyler
                        if highlight_face_ids and "FaceID" in mesh.cell_data:
                            mask = np.isin(mesh.cell_data["FaceID"], highlight_face_ids)

                            if mask.any():
                                selection = mesh.extract_cells(np.where(mask)[0])

                                if selection.n_cells > 0:
                                    plotter.add_mesh(
                                        selection,
                                        color=highlight_color,
                                        show_edges=show_edges,
                                        edge_color="black",
                                        line_width=1
                                    )

                                    # Siluet
                                    try:
                                        edges = selection.extract_feature_edges(
                                            boundary_edges=True,
                                            feature_edges=True,
                                            manifold_edges=False
                                        )
                                        plotter.add_mesh(edges, color="black", line_width=3)
                                    except:
                                        pass

                    # Kamera ayarları
                    plotter.view_isometric()
                    plotter.background_color = "white"

                    # Streamlit'e göm
                    stpyvista(plotter, key="feature_viz")

                # Detaylı unsur listesi
                st.markdown("---")
                st.markdown("### Unsur Detayları")

                if features["features"]:
                    import pandas as pd

                    df_data = []
                    for i, feat in enumerate(features["features"][:20]):  # İlk 20
                        df_data.append({
                            "ID": i,
                            "Tip": feat["type"],
                            "Güven": f"{feat['confidence']:.0%}",
                            "Yüzey": feat.get("face_index", "-"),
                            "Not": feat.get("notes", "-")
                        })

                    df = pd.DataFrame(df_data)
                    st.dataframe(df, use_container_width=True, hide_index=True)

                    if len(features["features"]) > 20:
                        st.caption(f"... ve {len(features['features']) - 20} unsur daha")

        except Exception as e:
            st.error(f" Hata: {e}")
            import traceback
            st.code(traceback.format_exc())

        finally:
            # Geçici dosyayı temizle
            if uploaded_file and file_to_process:
                try:
                    os.unlink(file_to_process)
                except:
                    pass

    else:
        st.info(" Başlamak için bir CAD dosyası yükleyin veya demo modunu açın")

    st.markdown("---")
    st.markdown("### Bu Sayfa Ne Yapar?")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        ** Unsur Tespiti**
        - Delikler ve yuvalar
        - Bükümler
        - Montaj noktaları
        - Pah ve radyuslar
        """)

    with col2:
        st.markdown("""
        ** 3D Vurgulama**
        - Seçilen unsurları renklendir
        - Siluet ile vurgula
        - Etkileşimli 3D görünüm
        """)

    with col3:
        st.markdown("""
        ** Maliyet Haritası**
        - Yüzey alanı görselleştirme
        - Maliyetli bölgeleri göster
        - Isı haritası
        """)

st.markdown("---")
st.caption(" Unsur Görselleştirme - Operatörlerin hataları doğrudan 3D model üzerinde görmesini sağlar")
