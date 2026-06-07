"""
İstatistikler Sayfası
=====================

Model ve sistem performans istatistikleri.
"""

import streamlit as st
import sys
from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="İstatistikler",
    page_icon="",
    layout="wide"
    )

st.markdown("# Sistem İstatistikleri")

# Model bilgileri
st.markdown("## Model Bilgileri")

import torch
model_path = PROJECT_ROOT / "checkpoints" / "best_model.pt"

if model_path.exists():
    checkpoint = torch.load(model_path, weights_only=False, map_location='cpu')

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Model Yapılandırması")
        config = checkpoint['config']
        st.json({
    "Giriş Kanalları": config.in_channels,
    "Gizli Kanallar": config.hidden_channels,
    "Katman Sayısı": config.num_layers,
    "Sınıf Sayısı": config.num_classes,
    "Görev": config.task
    })

        with col2:
            st.markdown("### Eğitim Metrikleri")

            final_acc = checkpoint.get('accuracy', None)
            if final_acc:
                st.metric("Test Doğruluğu", f"{final_acc:.1%}")

                categories = checkpoint.get('categories', [])
                st.markdown(f"**Kategoriler:** {', '.join(categories)}")

                # Parametre sayısı
                from src.models.brep_gnn import BRepGNN
                model = BRepGNN(config)
                num_params = sum(p.numel() for p in model.parameters())
                st.metric("Parametre Sayısı", f"{num_params:,}")
else:
    st.warning("Model bulunamadı")

# Index bilgileri
st.markdown("---")
st.markdown("## Index Bilgileri")

try:
    from src.embedding_search import EmbeddingIndex
    index_path = PROJECT_ROOT / "index" / "parts"

    if (PROJECT_ROOT / "index" / "parts.faiss").exists():
        index = EmbeddingIndex.load(str(index_path))
        summary = index.summary()

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Toplam Parça", summary["total_parts"])
            with col2:
                st.metric("Embedding Boyutu", summary["dimension"])
                with col3:
                    st.metric("Index Tipi", summary["index_type"])

                    # Kategori dağılımı
                    import pandas as pd
                    cat_data = summary["categories"]
                    if cat_data:
                        df = pd.DataFrame(list(cat_data.items()), columns=["Kategori", "Sayı"])
                        st.bar_chart(df.set_index("Kategori"))
                    else:
                        st.warning("Index bulunamadı")
except Exception as e:
    st.error(f"Index yüklenirken hata: {e}")

# Veri seti bilgileri
st.markdown("---")
st.markdown("## Veri Seti Bilgileri")

data_dirs = [
    PROJECT_ROOT / "data" / "training",
    PROJECT_ROOT / "data" / "martur"
    ]

for data_dir in data_dirs:
    if data_dir.exists():
        step_files = list(data_dir.glob("*.step")) + list(data_dir.glob("*.stp"))

        st.markdown(f"### {data_dir.name}/")

        if step_files:
            # Kategori sayımı
            categories = {}
            for f in step_files:
                cat = f.stem.rsplit("_", 1)[0] # box_1 -> box
                categories[cat] = categories.get(cat, 0) + 1

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Toplam Dosya", len(step_files))
                    with col2:
                        st.metric("Kategori Sayısı", len(categories))

                        # Dosya listesi
                        with st.expander("Dosya Listesi"):
                            for cat, count in sorted(categories.items()):
                                st.write(f"- **{cat}**: {count} dosya")
                            else:
                                st.info("Henüz STEP dosyası yok")

# Sistem bilgileri
st.markdown("---")
st.markdown("## Sistem Bilgileri")

import platform

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Python Ortamı")
    st.write(f"- **Python**: {platform.python_version()}")
    st.write(f"- **PyTorch**: {torch.__version__}")

    try:
        import torch_geometric
        st.write(f"- **PyG**: {torch_geometric.__version__}")
    except:
        st.write("- **PyG**: Yüklü değil")

        try:
            import OCC
            st.write(f"- **PythonOCC**: Yüklü")
        except:
            st.write("- **PythonOCC**: Yüklü değil")

with col2:
    st.markdown("### Donanım")
    st.write(f"- **İşletim Sistemi**: {platform.system()} {platform.release()}")
    st.write(f"- **Makine**: {platform.machine()}")

    if torch.cuda.is_available():
        st.write(f"- **CUDA**: {torch.version.cuda}")
        st.write(f"- **GPU**: {torch.cuda.get_device_name(0)}")
    else:
        st.write("- **GPU**: Kullanılmıyor (CPU)")
