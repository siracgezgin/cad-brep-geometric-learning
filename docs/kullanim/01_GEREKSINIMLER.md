# 01 - Sistem Gereksinimleri ve Kurulum

## Donanım Gereksinimleri

### Minimum Gereksinimler

| Bileşen | Minimum | Önerilen |
|---------|---------|----------|
| CPU | 4 çekirdek | 8+ çekirdek |
| RAM | 8 GB | 16 GB |
| Disk | 10 GB boş | 50 GB SSD |
| GPU | - | CUDA destekli (opsiyonel) |

### Notlar
- Büyük CAD dosyaları (>50MB) için 16GB+ RAM önerilir
- GPU varsa model eğitimi 5-10x hızlanır
- SSD disk önerilir (CAD dosyası okuma hızı için)

---

## Yazılım Gereksinimleri

### 1. İşletim Sistemi
- **Linux** (Ubuntu 20.04+ önerilir)
- Windows 10+ (WSL2 ile)
- macOS 11+ (Intel/M1)

### 2. Python Ortamı
```
Python 3.10+
Conda (Miniconda veya Anaconda)
```

### 3. Temel Bağımlılıklar

| Paket | Versiyon | Açıklama |
|-------|----------|----------|
| pythonocc-core | 7.7.0+ | OpenCASCADE Python bağlantısı |
| torch | 2.0+ | PyTorch (derin öğrenme) |
| torch-geometric | 2.3+ | Graph Neural Networks |
| streamlit | 1.28+ | Web arayüzü |
| faiss-cpu | 1.7+ | Vektör benzerlik araması |
| fastapi | 0.100+ | REST API |

---

## Kurulum Adımları

### Adım 1: Conda Ortamı Oluşturma

```bash
# Conda ortamı oluştur
conda create -n cad-ai python=3.10 -y

# Ortamı aktive et
conda activate cad-ai
```

### Adım 2: PythonOCC Kurulumu

```bash
# PythonOCC conda-forge'dan kurulmalı (pip ile olmaz!)
conda install -c conda-forge pythonocc-core -y
```

> **ÖNEMLİ:** PythonOCC pip ile kurulmaz! Sadece conda kullanın.

### Adım 3: PyTorch Kurulumu

```bash
# CPU için
pip install torch torchvision

# GPU için (CUDA 11.8)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Adım 4: PyTorch Geometric Kurulumu

```bash
# PyG ve ek paketler
pip install torch-geometric
pip install torch-scatter torch-sparse torch-cluster -f https://data.pyg.org/whl/torch-2.0.0+cpu.html
```

### Adım 5: Diğer Bağımlılıklar

```bash
# requirements.txt'ten
pip install -r requirements.txt
```

Veya tek tek:
```bash
pip install streamlit>=1.28.0
pip install faiss-cpu>=1.7.0
pip install fastapi>=0.100.0
pip install uvicorn>=0.23.0
pip install numpy>=1.24.0
pip install pandas>=2.0.0
pip install plotly>=5.0.0
```

---

## Kurulum Doğrulama

### PythonOCC Test
```bash
python -c "from OCC.Core.STEPControl import STEPControl_Reader; print('PythonOCC OK')"
```

### PyTorch Test
```bash
python -c "import torch; print(f'PyTorch {torch.__version__}, CUDA: {torch.cuda.is_available()}')"
```

### PyTorch Geometric Test
```bash
python -c "import torch_geometric; print(f'PyG {torch_geometric.__version__}')"
```

### Tam Test
```bash
cd /home/sirac/CAD
python -c "
from src.step_reader import STEPReader
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder
from src.models.brep_gnn import BRepGNN
print(' Tüm modüller yüklendi!')
"
```

---

## Dizin Yapısı

Kurulum sonrası dizin yapısı:

```
/home/sirac/CAD/
 app.py # Ana Streamlit uygulaması
 api.py # FastAPI REST API
 requirements.txt # Python bağımlılıkları
 src/ # Kaynak kodlar
 step_reader.py # CAD dosya okuyucu
 feature_extractor.py # Özellik çıkarıcı
 graph_builder.py # Graf oluşturucu
 models/ # AI modelleri
 brep_gnn.py # BRepGNN modeli
 pages/ # Streamlit sayfaları
 checkpoints/ # Eğitilmiş modeller
 index/ # FAISS indeksleri
 data/ # CAD verileri
 FGEN2_/ # FGEN2 proje dosyaları
 training_fgen2/ # Kategorize eğitim verisi
 scripts/ # Yardımcı scriptler
 docs/ # Dokümantasyon
```

---

## İlk Çalıştırma

### Streamlit Başlatma
```bash
conda activate cad-ai
cd /home/sirac/CAD
streamlit run app.py --server.port 8505
```

Tarayıcıda aç: **http://localhost:8505**

### API Başlatma
```bash
conda activate cad-ai
cd /home/sirac/CAD
uvicorn api:app --host 0.0.0.0 --port 8000
```

API docs: **http://localhost:8000/docs**

---

## Sık Karşılaşılan Kurulum Hataları

### Hata: ModuleNotFoundError: No module named 'OCC'
**Çözüm:** PythonOCC conda ile kurulmalı:
```bash
conda install -c conda-forge pythonocc-core
```

### Hata: torch-scatter build failed
**Çözüm:** Önceden derlenmiş wheel kullan:
```bash
pip install torch-scatter -f https://data.pyg.org/whl/torch-2.0.0+cpu.html
```

### Hata: CUDA out of memory
**Çözüm:** CPU kullan veya batch size küçült:
```bash
export CUDA_VISIBLE_DEVICES="" # CPU'ya zorla
```

---

## Önceki: [00 - Giriş](00_GIRIS.md)
## Sonraki: [02 - Mimari](02_MIMARI.md)
