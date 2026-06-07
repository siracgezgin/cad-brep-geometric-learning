"""
Hakkında Sayfası
================

Sistem ve proje bilgileri.
"""

import streamlit as st
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="Hakkında",
    page_icon="ℹ",
    layout="wide"
    )

st.markdown("# ℹ Hakkında")

st.markdown("""
    ## CAD Analiz Sistemi

    B-Rep (Boundary Representation) tabanlı geometrik derin öğrenme sistemi.

    ### Sistem Özellikleri

    | Özellik | Açıklama |
    |---------|----------|
    | **Dosya Formatı** | STEP (.step, .stp) |
    | **Analiz Yöntemi** | B-Rep Graph Neural Network |
    | **Embedding Boyutu** | 64 boyutlu vektör |
    | **Benzerlik Arama** | FAISS (Cosine Similarity) |

    ### Teknik Detaylar

    #### B-Rep Analizi
    - Doğrudan CAD geometrisini analiz eder
    - Mesh veya voxel dönüşümüne gerek yok
    - Topoloji ve parametrik bilgi korunur

    #### Özellik Çıkarma (25 boyut/yüzey)
    - Yüzey tipi (plane, cylinder, cone, sphere, torus, bspline)
    - Geometrik özellikler (alan, çevre, eğrilik)
    - Konum bilgisi (centroid, normal vektör)
    - Topolojik istatistikler

    #### Graf Sinir Ağı (GNN)
    - Face Adjacency Graph yapısı
    - Node features: Yüzey özellikleri
    - Edge: Ortak kenar paylaşan yüzeyler
    - Global pooling ile parça embedding'i

    ### Mevcut Veri Seti

    | Kategori | Parça Sayısı |
    |----------|--------------|
    | box | 5 |
    | cylinder | 5 |
    | sphere | 5 |
    | cone | 5 |
    | box_with_hole | 5 |
    | torus | 5 |
    | pipe | 5 |
    | wedge | 5 |
    | cylinder_with_hole | 5 |
    | stepped_cylinder | 5 |
    | l_bracket | 5 |
    | **Toplam** | **55** |

    ### Teknoloji Stack

    """)

col1, col2, col3 = st.columns(3)

with col1:
 st.markdown("""
**Core**
- Python 3.10
- PyTorch
- PyTorch Geometric
""")

with col2:
 st.markdown("""
**CAD**
- PythonOCC-Core
- OpenCASCADE
- STEP Protocol
""")

with col3:
 st.markdown("""
**Web & Search**
- Streamlit
- FastAPI
- FAISS
""")

st.markdown("---")

st.markdown("""
### Referanslar

- [UV-Net: Learning from Boundary Representations](https://openaccess.thecvf.com/content/CVPR2021/papers/Jayaraman_UV-Net_Learning_From_Boundary_Representations_CVPR_2021_paper.pdf) (CVPR 2021)
- [BRepNet: A Topological Message Passing System](https://github.com/AutodeskAILab/BRepNet) (Autodesk Research)
- [PyTorch Geometric Documentation](https://pytorch-geometric.readthedocs.io/)

### Geliştirici

**Siraç Gezgin**
ARGE
2026

---

*Bu sistem Core Engineering ekibi için geliştirilmiştir.*
""")

# Sürüm bilgisi
st.sidebar.markdown("---")
st.sidebar.markdown("**Versiyon:** 1.0.0")
st.sidebar.markdown("**Son Güncelleme:** 2026-01-23")
