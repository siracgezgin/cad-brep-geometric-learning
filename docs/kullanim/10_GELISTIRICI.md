# 10 - Geliştirici Rehberi

## Proje Yapısı

```
/home/sirac/CAD/
 app.py # Ana Streamlit uygulaması
 api.py # FastAPI REST API
 requirements.txt # Python bağımlılıkları
 README.md # Proje açıklaması

 src/ # KAYNAK KODLAR
 __init__.py
 step_reader.py # CAD dosya okuyucu
 feature_extractor.py # B-Rep özellik çıkarma
 graph_builder.py # Graf oluşturma
 geometry_sanitizer.py # Geometri onarımı
 feature_recognizer.py # Unsur tanıma
 models/
 __init__.py
 brep_gnn.py # AI modelleri

 pages/ # STREAMLIT SAYFALARI
 1__Ana_Sayfa.py
 2__Toplu_Analiz.py
 ...

 scripts/ # YARDIMCI SCRIPTLER
 train_fgen2_v2.py # Eğitim
 build_faiss_index.py # İndeksleme
 demo_fgen2.py # Demo

 checkpoints/ # EĞİTİLMİŞ MODELLER
 index/ # FAISS İNDEKSLERİ
 data/ # VERİLER
 docs/ # DOKÜMANTASYON
```

---

## Geliştirme Ortamı

### Kurulum

```bash
# Repo klonla
cd /home/sirac
git clone <repo-url> CAD

# Ortam oluştur
conda create -n cad-ai-dev python=3.10 -y
conda activate cad-ai-dev

# Bağımlılıklar
conda install -c conda-forge pythonocc-core -y
pip install -r requirements.txt

# Geliştirme araçları
pip install black isort pylint pytest
```

### IDE Ayarları (VSCode)

```json
// .vscode/settings.json
{
 "python.defaultInterpreterPath": "~/miniconda3/envs/cad-ai-dev/bin/python",
 "python.formatting.provider": "black",
 "python.linting.enabled": true,
 "python.linting.pylintEnabled": true
}
```

---

## Kod Stilleri

### Python Style Guide

```python
# Dosya başı
"""
Modül açıklaması.

Detaylı açıklama buraya.
"""

from typing import Dict, List, Optional
import numpy as np

# Sınıf tanımı
class MyClass:
 """Sınıf açıklaması."""

 def __init__(self, param: str):
 """
 Constructor.

 Args:
 param: Parametre açıklaması
 """
 self.param = param

 def method(self, value: int) -> Dict[str, float]:
 """
 Metod açıklaması.

 Args:
 value: Giriş değeri

 Returns:
 Sonuç dictionary
 """
 return {"result": float(value)}
```

### Formatlama

```bash
# Black ile formatlama
black src/ pages/ scripts/

# Import sıralama
isort src/ pages/ scripts/

# Lint kontrolü
pylint src/
```

---

## Test Yazma

### Test Yapısı

```
tests/
 __init__.py
 test_step_reader.py
 test_feature_extractor.py
 test_graph_builder.py
 test_models.py
```

### Örnek Test

```python
# tests/test_step_reader.py
import pytest
from pathlib import Path
from src.step_reader import STEPReader

@pytest.fixture
def sample_file():
 return Path("data/FGEN2_/M120BC101_00E.stp")

def test_read_step_file(sample_file):
 """STEP dosyası okunabilmeli."""
 reader = STEPReader(str(sample_file))
 shape = reader.read()
 assert shape is not None
 assert not shape.IsNull()

def test_get_statistics(sample_file):
 """İstatistikler doğru dönmeli."""
 reader = STEPReader(str(sample_file))
 reader.read()
 stats = reader.get_statistics()
 assert "num_faces" in stats
 assert stats["num_faces"] > 0
```

### Test Çalıştırma

```bash
# Tüm testler
pytest tests/

# Belirli test
pytest tests/test_step_reader.py -v

# Coverage
pytest --cov=src tests/
```

---

## Yeni Modül Ekleme

### 1. Yeni Özellik Çıkarıcı

```python
# src/my_extractor.py
from typing import Dict, Any
from OCC.Core.TopoDS import TopoDS_Shape

class MyExtractor:
 """Özel özellik çıkarıcı."""

 def __init__(self, shape: TopoDS_Shape):
 self.shape = shape
 self.features = {}

 def extract(self) -> Dict[str, Any]:
 """Özellikleri çıkar."""
 # ... implementasyon
 return self.features
```

### 2. Yeni Streamlit Sayfası

```python
# pages/99__Yeni_Sayfa.py
import streamlit as st
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
 page_title="Yeni Sayfa",
 page_icon="",
 layout="wide"
)

st.markdown("# Yeni Sayfa")
st.markdown("Açıklama")

# ... sayfa içeriği
```

### 3. Yeni API Endpoint

```python
# api.py'a ekle
@app.post("/my_endpoint")
async def my_endpoint(file: UploadFile = File(...)):
 """Yeni endpoint."""
 # ... implementasyon
 return {"result": "ok"}
```

---

## Git Workflow

### Branch Stratejisi

```
main ← Production
 develop ← Development
 feature/new-extractor
 fix/step-reader-bug
 docs/update-readme
```

### Commit Mesajları

```
feat: Add foam category classifier
fix: Resolve num_shells KeyError
docs: Update installation guide
refactor: Simplify feature extraction
test: Add graph builder tests
```

### Pull Request

1. Feature branch oluştur
2. Değişiklikleri yap
3. Testleri çalıştır
4. PR aç
5. Review sonrası merge

---

## Performans Profiling

### CPU Profiling

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Kod
result = process_cad_file("part.stp")

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(20)
```

### Memory Profiling

```bash
pip install memory_profiler

python -m memory_profiler script.py
```

### GPU Profiling

```python
with torch.profiler.profile(
 activities=[
 torch.profiler.ProfilerActivity.CPU,
 torch.profiler.ProfilerActivity.CUDA
 ]
) as prof:
 model(data.x, data.edge_index)

print(prof.key_averages().table(sort_by="cuda_time_total"))
```

---

## Deployment

### Docker

```dockerfile
# Dockerfile
FROM python:3.10

RUN apt-get update && apt-get install -y ...

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . /app
WORKDIR /app

CMD ["streamlit", "run", "app.py", "--server.port", "8505"]
```

### Build & Run

```bash
docker build -t martur-cad .
docker run -p 8505:8505 martur-cad
```

---

## Ek Kaynaklar

### Dokümantasyon

- [PythonOCC](https://github.com/tpaviot/pythonocc-core)
- [PyTorch Geometric](https://pytorch-geometric.readthedocs.io/)
- [FAISS](https://faiss.ai/)
- [Streamlit](https://docs.streamlit.io/)
- [FastAPI](https://fastapi.tiangolo.com/)

### Akademik Referanslar

- **UV-Net**: Learning from Boundary Representations
- **BRepNet**: A Topological Message Passing System
- **Graph Neural Networks**: A Review of Methods and Applications

---

## Önceki: [09 - Sorun Giderme](09_SORUN_GIDERME.md)
## [Ana Sayfa](README.md)
