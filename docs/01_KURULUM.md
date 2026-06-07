# 01 - Kurulum

## Sistem Gereksinimleri

### Donanım

| Bileşen | Minimum | Önerilen |
|---------|---------|----------|
| RAM | 8 GB | 16 GB |
| Disk | 10 GB boş alan | 50 GB SSD |
| CPU | 4 çekirdek | 8+ çekirdek |
| GPU | Gerekli değil | NVIDIA (CUDA) |

### İşletim Sistemi

- **Linux** (Ubuntu 20.04+, CentOS 7+) Test edildi
- **Windows** (10/11 + WSL2) WSL gerekli
- **macOS** (12+) ARM desteği sınırlı

---

## Kurulum Adımları

### Adım 1: Miniconda Kurulumu

```bash
# Miniconda indir
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh

# Kurulumu başlat
bash Miniconda3-latest-Linux-x86_64.sh

# Terminal'i yeniden başlat veya
source ~/.bashrc
```

### Adım 2: Conda Ortamı Oluşturma

```bash
# cad-ai ortamını oluştur
conda create -n cad-ai python=3.10 -y

# Ortamı aktive et
conda activate cad-ai
```

### Adım 3: PythonOCC Kurulumu

PythonOCC, OpenCASCADE CAD kernel'inin Python sarmalayıcısıdır.

```bash
# conda-forge kanalından kur
conda install -c conda-forge pythonocc-core=7.7.0 -y
```

> **Önemli:** PythonOCC'u pip ile kurmaya çalışmayın, conda kullanın.

### Adım 4: PyTorch Kurulumu

```bash
# CPU sürümü (GPU yoksa)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# VEYA GPU sürümü (NVIDIA CUDA)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Adım 5: PyTorch Geometric Kurulumu

```bash
# PyG ve bağımlılıkları
pip install torch_geometric
pip install pyg_lib torch_scatter torch_sparse torch_cluster torch_spline_conv -f https://data.pyg.org/whl/torch-2.0.0+cpu.html
```

### Adım 6: Diğer Bağımlılıklar

```bash
pip install streamlit fastapi uvicorn
pip install faiss-cpu numpy pandas scikit-learn
pip install pyvista stpyvista
pip install matplotlib plotly
```

### Adım 7: Proje Dosyalarını İndir

```bash
# Proje dizinine git
cd /home/sirac/CAD

# (Eğer Git reposu ise)
# git clone <repo-url> .
```

---

## Kurulum Doğrulama

### Test 1: PythonOCC

```bash
python -c "from OCC.Core.TopoDS import TopoDS_Shape; print(' PythonOCC OK')"
```

### Test 2: PyTorch

```bash
python -c "import torch; print(f' PyTorch {torch.__version__}')"
```

### Test 3: PyTorch Geometric

```bash
python -c "import torch_geometric; print(' PyG OK')"
```

### Test 4: Proje Modülleri

```bash
cd /home/sirac/CAD
python -c "from src.step_reader import STEPReader; print(' Step Reader OK')"
python -c "from src.feature_extractor import BRepFeatureExtractor; print(' Feature Extractor OK')"
python -c "from src.models.brep_gnn import BRepGNN; print(' BRepGNN OK')"
```

### Test 5: Streamlit

```bash
streamlit hello
# Tarayıcıda açılmalı
```

---

## Bağımlılık Listesi (requirements.txt)

```
# Core
numpy>=1.21.0
pandas>=1.3.0
scikit-learn>=1.0.0

# PyTorch
torch>=2.0.0
torchvision>=0.15.0

# PyTorch Geometric
torch_geometric>=2.3.0

# CAD
# pythonocc-core>=7.7.0 # conda install gerekli

# Web
streamlit>=1.20.0
fastapi>=0.95.0
uvicorn>=0.21.0

# Visualization
pyvista>=0.38.0
stpyvista>=0.0.5
matplotlib>=3.5.0
plotly>=5.10.0

# Search
faiss-cpu>=1.7.0

# Utils
tqdm>=4.64.0
requests>=2.28.0
```

---

## Hızlı Kurulum (Tek Komut)

Tüm bağımlılıkları tek seferde kurmak için:

```bash
# Ortam oluştur ve aktive et
conda create -n cad-ai python=3.10 -y
conda activate cad-ai

# PythonOCC
conda install -c conda-forge pythonocc-core=7.7.0 -y

# Diğer tüm paketler
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install torch_geometric pyg_lib torch_scatter torch_sparse -f https://data.pyg.org/whl/torch-2.0.0+cpu.html
pip install streamlit fastapi uvicorn faiss-cpu numpy pandas scikit-learn pyvista stpyvista matplotlib plotly tqdm requests
```

---

## Uygulamayı Başlatma

### Streamlit Web Arayüzü

```bash
cd /home/sirac/CAD
conda activate cad-ai
streamlit run app.py --server.port 8505
```

Tarayıcıda: http://localhost:8505

### FastAPI REST API

```bash
cd /home/sirac/CAD
conda activate cad-ai
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

API Dokümantasyonu: http://localhost:8000/docs

---

## Yaygın Kurulum Sorunları

### Sorun 1: PythonOCC bulunamadı

```
ModuleNotFoundError: No module named 'OCC'
```

**Çözüm:**
```bash
conda install -c conda-forge pythonocc-core=7.7.0 -y
```

### Sorun 2: PyG kurulum hatası

```
ERROR: Could not find a version that satisfies the requirement torch_scatter
```

**Çözüm:**
```bash
pip install pyg_lib torch_scatter torch_sparse torch_cluster -f https://data.pyg.org/whl/torch-2.0.0+cpu.html
```

### Sorun 3: CUDA hatası (GPU)

```
CUDA error: no kernel image is available for execution
```

**Çözüm:** PyTorch'u CUDA versiyonunuza uygun kurun:
```bash
# CUDA versiyonunu kontrol et
nvidia-smi

# Uygun PyTorch kur (örn. CUDA 11.8)
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

---

## Sonraki Adım

Sistem mimarisi için: [02_MIMARI.md](02_MIMARI.md)
