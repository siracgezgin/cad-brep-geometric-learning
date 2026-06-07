"""
Parça Veritabanı Sayfası
========================

İndekslenmiş tüm parçaları görüntüler ve filtreler.
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="Parça Veritabanı",
    page_icon="",
    layout="wide"
)

st.markdown("# Parça Veritabanı")
st.markdown("İndekslenmiş tüm CAD parçalarını görüntüleyin")

# Index yükle
@st.cache_resource
def load_index():
    try:
        from src.embedding_search import EmbeddingIndex
        index_path = PROJECT_ROOT / "index" / "parts"
        if not (PROJECT_ROOT / "index" / "parts.faiss").exists():
            return None
        return EmbeddingIndex.load(str(index_path))
    except Exception as e:
        st.error(f"Index yükleme hatası: {e}")
        return None

index = load_index()

if index is None:
    st.warning(" Henüz indekslenmiş parça yok")
    st.code("python scripts/similarity_search.py build --model checkpoints/best_model.pt --data_dir data/training --output index/parts")
else:
    # Özet istatistikler
    summary = index.summary()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(" Toplam Parça", summary["total_parts"])
    with col2:
        st.metric(" Embedding Boyutu", summary["dimension"])
    with col3:
        st.metric(" Kategori Sayısı", len(summary["categories"]))

    st.markdown("---")

    # Kategori filtresi
    st.markdown("### Filtrele")

    categories = list(summary["categories"].keys())
    selected_cats = st.multiselect(
        "Kategori seçin",
        options=categories,
        default=categories
    )

    # Parça listesi
    st.markdown("### Parça Listesi")

    # DataFrame oluştur
    data = []
    for i, (filename, filepath, meta) in enumerate(zip(
        index.filenames, index.filepaths, index.metadata
    )):
        cat = meta.get("category", "unknown")
        if cat in selected_cats:
            data.append({
                "ID": i + 1,
                "Dosya": filename,
                "Kategori": cat,
                "Yüzey Sayısı": meta.get("num_faces", "-"),
                "Kenar Sayısı": meta.get("num_edges", "-"),
                "Yol": filepath
            })

    if data:
        df = pd.DataFrame(data)

        # Tablo
        st.dataframe(
            df,
            column_config={
                "ID": st.column_config.NumberColumn("ID", width="small"),
                "Dosya": st.column_config.TextColumn("Dosya Adı"),
                "Kategori": st.column_config.TextColumn("Kategori"),
                "Yüzey Sayısı": st.column_config.NumberColumn("Yüzey"),
                "Kenar Sayısı": st.column_config.NumberColumn("Kenar"),
                "Yol": st.column_config.TextColumn("Dosya Yolu", width="large")
            },
            use_container_width=True,
            hide_index=True
        )

        # Kategori dağılımı
        st.markdown("### Kategori Dağılımı")

        cat_df = pd.DataFrame(list(summary["categories"].items()),
            columns=["Kategori", "Sayı"])
        st.bar_chart(cat_df.set_index("Kategori"))

        # Embedding görselleştirme
        if st.checkbox(" Embedding Haritası (t-SNE)"):
            with st.spinner("t-SNE hesaplanıyor..."):
                from sklearn.manifold import TSNE

                embeddings = index.embeddings
                perp = min(5, len(embeddings) - 1)
                tsne = TSNE(n_components=2, perplexity=perp, random_state=42)
                coords = tsne.fit_transform(embeddings)

                # Görselleştir
                import matplotlib.pyplot as plt

                fig, ax = plt.subplots(figsize=(10, 8))

                categories_list = [m.get("category", "unknown") for m in index.metadata]
                unique_cats = list(set(categories_list))
                colors = plt.cm.tab10(np.linspace(0, 1, len(unique_cats)))

                for i, cat in enumerate(unique_cats):
                    mask = np.array(categories_list) == cat
                    ax.scatter(
                        coords[mask, 0],
                        coords[mask, 1],
                        c=[colors[i]],
                        label=cat,
                        s=100,
                        alpha=0.7
                    )

                ax.legend()
                ax.set_title("CAD Parça Embedding Haritası")
                ax.set_xlabel("t-SNE 1")
                ax.set_ylabel("t-SNE 2")
                ax.grid(True, alpha=0.3)

                st.pyplot(fig)
    else:
        st.info("Seçilen kategorilerde parça bulunamadı")
