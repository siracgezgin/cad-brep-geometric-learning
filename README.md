# CAD B-Rep Geometric Learning

STEP / B-Rep tabanlı CAD dosyalarını **mesh'e dönüştürmeden**, topolojik ve geometrik
yapısını koruyarak analiz etmeye yönelik geometrik derin öğrenme prototipi.

## Proje Amacı

CAD dosyalarını (STEP, IGES) mesh'e dönüştürmeden, **B-Rep (Boundary Representation)**
yapısını koruyarak analiz eden bir yapay zeka sistemi.

### Temel Özellikler
- Topoloji korunur (Face-Edge-Vertex ilişkileri)
- Ölçüler korunur (birimler, boyutlar)
- Yüzey tipi bilgisi korunur (plane, cylinder, NURBS)
- Graph Neural Networks ile öğrenme

## Proje Yapısı

```
cad-brep-geometric-learning/
├── api.py                 # Servis/araç API katmanı
├── app.py                 # Streamlit arayüzü
├── pages/                 # Streamlit alt sayfaları
├── src/
│   ├── step_reader.py     # STEP dosya okuyucu
│   ├── feature_extractor.py  # B-Rep feature extraction
│   ├── graph_builder.py   # Adjacency graph oluşturucu
│   ├── uv_sampler.py      # UV-Net için yüzey örnekleme
│   └── models/            # GNN / UV-Net modelleri
├── scripts/               # Yardımcı betikler
├── examples/
│   └── sample_cad/        # Küçük örnek STEP dosyaları
├── tests/                 # Testler
└── docs/                  # Dokümantasyon
```

> **Veri notu:** Büyük CAD veri seti repoya dahil **edilmemiştir**. Yalnızca küçük
> temsili örnekler `examples/sample_cad/` altındadır. Ayrıntı için
> [`data/README.md`](data/README.md) dosyasına bakın.

## Kurulum

### 1. Conda Ortamı (Önerilen)

```bash
conda create -n cad-ai python=3.10 -y
conda activate cad-ai

# PythonOCC
conda install -c conda-forge pythonocc-core -y

# PyTorch ve PyG
pip install torch torchvision
pip install torch-geometric

# Diğer bağımlılıklar
pip install -r requirements.txt
```

### 2. Ortam Kontrolü

```python
python -c "from OCC.Core.STEPControl import STEPControl_Reader; print('PythonOCC OK!')"
python -c "import torch_geometric; print('PyTorch Geometric OK!')"
```

## Temel Kullanım

```python
from src.step_reader import STEPReader
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder

# STEP dosyasını oku
reader = STEPReader("examples/sample_cad/cylinder_00.step")
shape = reader.read()

# Feature'ları çıkar
extractor = BRepFeatureExtractor(shape)
features = extractor.extract_all()

# Graph yapısını oluştur
builder = GraphBuilder(shape)
graph_data = builder.build_pyg_data(features)

print(f"Nodes (Faces): {graph_data.num_nodes}")
print(f"Edges: {graph_data.num_edges}")
```

## Temel Kavramlar

### B-Rep Hiyerarşisi
```
Solid
 └ Shell
    └ Face (Yüzey) ← GNN Düğümü
       └ Wire (Çevrim)
          └ Edge (Kenar) ← GNN Bağlantı
             └ Vertex (Köşe)
```

### Pipeline
```
STEP → (PythonOCC) → B-Rep Parse → Feature Extraction → Graph Data → GNN
```

## Kaynaklar

- [PythonOCC Documentation](https://github.com/tpaviot/pythonocc-core)
- [PyTorch Geometric](https://pytorch-geometric.readthedocs.io/)
- [UV-Net Paper (CVPR 2021)](https://openaccess.thecvf.com/content/CVPR2021/papers/Jayaraman_UV-Net_Learning_From_Boundary_Representations_CVPR_2021_paper.pdf)
- [BRepNet (Autodesk)](https://github.com/AutodeskAILab/BRepNet)

## Durum

Deneysel prototip / araştırma amaçlıdır.
