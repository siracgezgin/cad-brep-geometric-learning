"""
3D Görselleştirme Sayfası
=========================

STEP dosyalarını 3D olarak görselleştirir.
"""

import streamlit as st
import sys
import tempfile
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="3D Görüntüleyici",
    page_icon="",
    layout="wide"
)

st.markdown("# 3D Görüntüleyici")
st.markdown("STEP ve IGES dosyalarını 3D olarak görüntüleyin")


@st.cache_resource
def check_pyvista():
    """PyVista kullanılabilirliğini kontrol et."""
    try:
        import pyvista as pv
        return True
    except ImportError:
        return False


def cad_to_stl_mesh(cad_path: str):
    """CAD dosyasını (STEP/IGES) STL mesh'e dönüştür."""
    from OCC.Core.StlAPI import StlAPI_Writer
    from OCC.Core.BRepMesh import BRepMesh_IncrementalMesh
    from pathlib import Path

    ext = Path(cad_path).suffix.lower()

    # Format'a göre oku
    if ext in ['.step', '.stp']:
        from OCC.Core.STEPControl import STEPControl_Reader
        from OCC.Core.IFSelect import IFSelect_RetDone
        reader = STEPControl_Reader()
        status = reader.ReadFile(cad_path)
        if status != IFSelect_RetDone:
            raise ValueError("STEP dosyası okunamadı")
        reader.TransferRoots()
        shape = reader.OneShape()
    elif ext in ['.iges', '.igs']:
        from OCC.Core.IGESControl import IGESControl_Reader
        reader = IGESControl_Reader()
        reader.ReadFile(cad_path)
        reader.TransferRoots()
        shape = reader.OneShape()
    else:
        raise ValueError(f"Desteklenmeyen format: {ext}")

    # Mesh oluştur
    mesh = BRepMesh_IncrementalMesh(shape, 0.1)
    mesh.Perform()

    # STL'e yaz
    stl_path = cad_path.rsplit('.', 1)[0] + '.stl'
    writer = StlAPI_Writer()
    writer.Write(shape, stl_path)

    return stl_path


# 3D Görüntüleme modu seçimi
mode = st.radio(
    "Görselleştirme Modu",
    ["Dosya Yükle", "Veri Setinden Seç"],
    horizontal=True
)

if mode == "Dosya Yükle":
    uploaded_file = st.file_uploader(
        "CAD dosyası seçin (STEP veya IGES)",
        type=['step', 'stp', 'iges', 'igs']
    )

    if uploaded_file:
        # Geçici dosyaya kaydet (uzantıyı koru)
        ext = Path(uploaded_file.name).suffix.lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(uploaded_file.getvalue())
            cad_path = tmp.name

        st.info(f" Yüklenen dosya: {uploaded_file.name}")

        try:
            # STL'e dönüştür
            with st.spinner("3D model oluşturuluyor..."):
                stl_path = cad_to_stl_mesh(cad_path)

            # Görselleştir
            if check_pyvista():
                import pyvista as pv
                from stpyvista import stpyvista

                mesh = pv.read(stl_path)

                plotter = pv.Plotter()
                plotter.add_mesh(mesh, color='steelblue', show_edges=True)
                plotter.background_color = 'white'

                stpyvista(plotter)
            else:
                # PyVista yoksa STL'i indirme linki sun
                with open(stl_path, 'rb') as f:
                    st.download_button(
                        " STL İndir (3D Viewer'da açın)",
                        f.read(),
                        file_name=f"{uploaded_file.name.replace('.step', '.stl').replace('.stp', '.stl')}",
                        mime="model/stl"
                    )

                st.warning(" PyVista kurulu değil. STL dosyasını indirip harici bir 3D viewer'da açabilirsiniz.")
                st.code("pip install pyvista stpyvista", language="bash")

        except Exception as e:
            st.error(f"Hata: {e}")

        finally:
            # Geçici dosyaları temizle
            try:
                os.unlink(cad_path)
                if 'stl_path' in dir() and os.path.exists(stl_path):
                    os.unlink(stl_path)
            except:
                pass

else:
    # Veri setinden seç
    data_dir = PROJECT_ROOT / "data" / "training"

    if data_dir.exists():
        cad_files = sorted(list(data_dir.glob("*.step")) + list(data_dir.glob("*.stp")) + list(data_dir.glob("*.iges")) + list(data_dir.glob("*.igs")))

        if cad_files:
            # Kategori filtresi
            categories = list(set([f.stem.rsplit("_", 1)[0] for f in cad_files]))
            selected_cat = st.selectbox("Kategori", ["Tümü"] + sorted(categories))

            if selected_cat != "Tümü":
                cad_files = [f for f in cad_files if f.stem.startswith(selected_cat)]

            # Dosya seçimi
            selected_file = st.selectbox(
                "Parça seçin",
                cad_files,
                format_func=lambda x: x.name
            )

            if selected_file and st.button(" Görüntüle"):
                try:
                    with st.spinner("3D model oluşturuluyor..."):
                        stl_path = cad_to_stl_mesh(str(selected_file))

                    if check_pyvista():
                        import pyvista as pv
                        from stpyvista import stpyvista

                        mesh = pv.read(stl_path)

                        plotter = pv.Plotter()
                        plotter.add_mesh(mesh, color='steelblue', show_edges=True)
                        plotter.background_color = 'white'

                        stpyvista(plotter)
                    else:
                        with open(stl_path, 'rb') as f:
                            st.download_button(
                                " STL İndir",
                                f.read(),
                                file_name=f"{selected_file.stem}.stl",
                                mime="model/stl"
                            )
                        st.info(" Tarayıcıda 3D görüntüleme için PyVista kurulumu gerekli.")

                    # Temizle
                    os.unlink(stl_path)

                except Exception as e:
                    st.error(f"Hata: {e}")
        else:
            st.info("Veri setinde CAD dosyası bulunamadı")
    else:
        st.warning("Veri seti klasörü bulunamadı")

# Bilgi
st.markdown("---")
st.markdown("""
### İpuçları

- **STL İndirme**: Model dosyasını indirebilir ve harici 3D viewer'larda açabilirsiniz
- **Desteklenen formatlar**: STEP (.step, .stp) ve IGES (.iges, .igs)
- **Mesh kalitesi**: Varsayılan olarak 0.1 tolerans ile mesh oluşturulur
""")
