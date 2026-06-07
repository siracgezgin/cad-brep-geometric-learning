# 09 - Sorun Giderme

## Yaygın Hatalar ve Çözümleri

---

### 1. ModuleNotFoundError: No module named 'OCC'

**Hata:**
```
ModuleNotFoundError: No module named 'OCC'
```

**Sebep:** PythonOCC kurulu değil veya yanlış ortamda.

**Çözüm:**
```bash
conda activate cad-ai
conda install -c conda-forge pythonocc-core -y
```

> PythonOCC **sadece conda ile** kurulabilir, pip ile olmaz!

---

### 2. STEP Dosyası Okunamıyor

**Hata:**
```
RuntimeError: Dosya okunamadı: invalid STEP file
```

**Olası Sebepler:**
- Bozuk dosya
- STEP AP203/AP214/AP242 uyumsuzluğu
- Dosya boş

**Çözümler:**
1. Dosyayı CAD programında açıp yeniden kaydet
2. Farklı bir STEP sürümü dene (AP214)
3. `check_quality.py` ile test et:
 ```bash
 python scripts/check_quality.py
 ```

---

### 3. num_shells KeyError

**Hata:**
```
KeyError: 'num_shells'
```

**Sebep:** Eski kodu yeni versiyon ile çalıştırma.

**Çözüm:**
```python
# Eski:
stats["num_shells"]

# Yeni:
stats.get("num_shells", 0)
```

---

### 4. CUDA Out of Memory

**Hata:**
```
RuntimeError: CUDA out of memory
```

**Çözümler:**
1. CPU'da çalıştır:
 ```bash
 export CUDA_VISIBLE_DEVICES=""
 ```
2. Batch size küçült:
 ```bash
 python train.py --batch_size 2
 ```
3. Daha küçük model:
 ```python
 hidden_channels=32 # 64 yerine
 ```

---

### 5. torch-scatter Build Failed

**Hata:**
```
error: command 'gcc' failed with exit status 1
```

**Çözüm:** Önceden derlenmiş wheel kullan:
```bash
pip install torch-scatter -f https://data.pyg.org/whl/torch-2.0.0+cpu.html
```

---

### 6. Streamlit Port Kullanımda

**Hata:**
```
OSError: [Errno 98] Address already in use
```

**Çözüm:**
```bash
# Mevcut Streamlit'i kapat
pkill -f "streamlit run"

# Veya farklı port kullan
streamlit run app.py --server.port 8510
```

---

### 7. FAISS İndeksi Yüklenemiyor

**Hata:**
```
RuntimeError: Error loading faiss index
```

**Olası Sebepler:**
- İndeks dosyası bozuk
- Boyut uyumsuzluğu (model değişti)

**Çözüm:**
```bash
# İndeksi yeniden oluştur
python scripts/build_faiss_index.py
```

---

### 8. Model Checkpoint Yüklenemiyor

**Hata:**
```
RuntimeError: Error(s) in loading state_dict
```

**Sebep:** Model yapısı değişti.

**Çözüm:**
```python
# strict=False ile yükle
model.load_state_dict(checkpoint['model_state_dict'], strict=False)
```

---

### 9. Eğitim Sırasında NaN Loss

**Hata:**
```
Loss: nan
```

**Olası Sebepler:**
- Learning rate çok yüksek
- Özellik değerlerinde sonsuz/NaN

**Çözümler:**
1. LR düşür:
 ```python
 lr = 0.0001 # 0.001 yerine
 ```
2. Gradient clipping:
 ```python
 torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
 ```
3. Veri normalizasyonu kontrol et

---

### 10. "Model yüklenemedi" Uyarısı

**Hata:**
```
Model yüklenemedi: checkpoints/best_model.pt
```

**Çözümler:**
1. Dosya varlığını kontrol et:
 ```bash
 ls -la checkpoints/
 ```
2. İzinleri kontrol et:
 ```bash
 chmod 644 checkpoints/*.pt
 ```
3. Doğru modeli işaret et (best_model_fgen2.pt)

---

## Debug İpuçları

### 1. Verbose Loglama

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 2. PythonOCC Test

```bash
python -c "from OCC.Core.STEPControl import STEPControl_Reader; print('OK')"
```

### 3. PyTorch Geometric Test

```bash
python -c "
import torch
from torch_geometric.data import Data
x = torch.randn(10, 5)
edge_index = torch.randint(0, 10, (2, 20))
data = Data(x=x, edge_index=edge_index)
print(f'Nodes: {data.num_nodes}, Edges: {data.num_edges}')
"
```

### 4. Memory Profiling

```python
import torch
print(f"Allocated: {torch.cuda.memory_allocated() / 1e9:.2f} GB")
print(f"Cached: {torch.cuda.memory_reserved() / 1e9:.2f} GB")
```

---

## Performans Sorunları

### Yavaş CAD Okuma

**Sebep:** Büyük dosya veya karmaşık geometri.

**Çözümler:**
1. Paralel işleme:
 ```python
 from concurrent.futures import ThreadPoolExecutor
 ```
2. Önbellek kullan:
 ```python
 @st.cache_resource
 def load_shape(path):
 ...
 ```

### Yavaş Tahmin

**Sebep:** Model çok büyük veya çok yüzey.

**Çözümler:**
1. Yüzey sayısını limit:
 ```python
 if num_faces > 500:
 # Basitleştir veya atla
 ```
2. Batch inference:
 ```python
 batch = Batch.from_data_list(data_list)
 ```

---

## Yardım Alma

### Log Dosyaları

```bash
# Streamlit logları
~/.streamlit/logs/

# Python hataları
python script.py 2>&1 | tee error.log
```

### Sistem Bilgisi

```bash
python -c "
import torch
import sys
print(f'Python: {sys.version}')
print(f'PyTorch: {torch.__version__}')
print(f'CUDA: {torch.cuda.is_available()}')
"
```

---

## Önceki: [08 - Eğitim](08_EGITIM.md)
## Sonraki: [10 - Geliştirici](10_GELISTIRICI.md)
