# 05 - Sorun Giderme

## Yaygın Hatalar ve Çözümleri

### 1. PythonOCC Hataları

#### Hata: ModuleNotFoundError: No module named 'OCC'

**Neden:** PythonOCC kurulu değil veya pip ile kurulmuş.

**Çözüm:**
```bash
# Conda ortamını kontrol et
conda list | grep pythonocc

#Eğer yoksa, conda ile kur
conda install -c conda-forge pythonocc-core=7.7.0 -y
```

#### Hata: Segmentation fault on import

**Neden:** Sürüm uyumsuzluğu veya bozuk kurulum.

**Çözüm:**
```bash
# Ortamı sıfırla
conda deactivate
conda remove -n cad-ai --all -y
conda create -n cad-ai python=3.10 -y
conda activate cad-ai
conda install -c conda-forge pythonocc-core=7.7.0 -y
```

---

### 2. PyTorch / PyG Hataları

#### Hata: torch_scatter not found

**Neden:** PyTorch Geometric eklentileri eksik.

**Çözüm:**
```bash
# PyTorch versiyonunu öğren
python -c "import torch; print(torch.__version__)"

# Uygun PyG eklentilerini kur
pip install pyg_lib torch_scatter torch_sparse torch_cluster \
 -f https://data.pyg.org/whl/torch-2.0.0+cpu.html
```

#### Hata: CUDA out of memory

**Neden:** GPU belleği yetersiz.

**Çözüm:**
```python
# CPU'ya geç
device = torch.device("cpu")
model = model.to(device)

# Veya batch size küçült
BATCH_SIZE = 4 # 16 yerine
```

---

### 3. Streamlit Hataları

#### Hata: DuplicateWidgetID

**Neden:** Aynı key ile birden fazla widget.

**Çözüm:**
```python
# Her widget'a benzersiz key ver
st.button("Buton 1", key="btn_1")
st.button("Buton 2", key="btn_2")
```

#### Hata: Dosya yükleme limiti aşıldı

**Neden:** Varsayılan 200MB limit.

**Çözüm:** `.streamlit/config.toml`:
```toml
[server]
maxUploadSize = 500
```

#### Hata: Session state kayboldu

**Neden:** Sayfa yenilendi veya navigasyon.

**Çözüm:**
```python
# Session state'i başlat
if "my_var" not in st.session_state:
 st.session_state.my_var = None
```

---

### 4. CAD Dosya Hataları

#### Hata: CAD dosyası okunamadı

**Neden:** Bozuk dosya veya desteklenmeyen format.

**Çözüm:**
```python
from src.geometry_sanitizer import GeometrySanitizer

sanitizer = GeometrySanitizer()
result = sanitizer.sanitize(shape, level="aggressive")

if result["success"]:
 fixed_shape = result["shape"]
```

#### Hata: Empty shape / No faces

**Neden:** Dosya boş veya sadece wire/edge içeriyor.

**Çözüm:**
- CAD yazılımında dosyayı kontrol edin
- Solid/shell olduğundan emin olun
- Farklı bir export ayarı deneyin

---

### 5. FAISS Hataları

#### Hata: Index file not found

**Neden:** FAISS indeksi oluşturulmamış.

**Çözüm:**
```bash
# İndeks dosyasını kontrol et
ls -la index/

# Yoksa yeniden oluştur
python -c "from src.faiss_index import FAISSIndex; idx = FAISSIndex(); idx.build()"
```

#### Hata: Dimension mismatch

**Neden:** Model embedding boyutu değişmiş.

**Çözüm:**
```bash
# İndeksi sil ve yeniden oluştur
rm -rf index/*
# Veri Yönetimi sayfasından yeniden indeksle
```

---

### 6. API Hataları

#### Hata: 422 Unprocessable Entity

**Neden:** Yanlış parametre tipi veya eksik alan.

**Çözüm:**
```python
# Doğru format
files = {"file": open("part.step", "rb")}
data = {"top_k": 5} # int, string değil

response = requests.post(url, files=files, data=data)
```

#### Hata: Connection refused

**Neden:** API çalışmıyor.

**Çözüm:**
```bash
# API'yi başlat
uvicorn api:app --host 0.0.0.0 --port 8000

# Port kontrolü
lsof -i :8000
```

---

## Debug Modu

### Streamlit

```bash
streamlit run app.py --logger.level=debug
```

### FastAPI

```bash
uvicorn api:app --reload --log-level debug
```

### Python Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug("Shape yüklendi: %s", shape)
```

---

## Önbellek Temizleme

```python
# Streamlit önbelleği
import streamlit as st
st.cache_resource.clear()
st.cache_data.clear()

# veya terminal'den
rm -rf ~/.streamlit/cache
```

---

## Destek

Sorun devam ederse:

1. Hata mesajının tam metnini kopyalayın
2. `conda list` çıktısını alın
3. CAD dosyası formatını belirtin
4. Geliştirici ile iletişime geçin

---

## Sonraki Adım

Ana sayfaya dön: [README.md](README.md)
