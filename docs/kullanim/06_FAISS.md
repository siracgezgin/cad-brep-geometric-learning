# 06 - Benzerlik Arama (FAISS)

## FAISS Nedir?

**FAISS** (Facebook AI Similarity Search), milyonlarca vektör arasında hızlı benzerlik araması yapan bir kütüphanedir.

### Neden FAISS?

| Özellik | Açıklama |
|---------|----------|
| **Hız** | Milisaniyeler içinde arama |
| **Ölçeklenebilirlik** | Milyonlarca vektör |
| **Bellek Optimizasyonu** | Sıkıştırılmış indeksler |
| **Kolay Kullanım** | Python API |

---

## Sistem Mimarisi

```

 Benzerlik Arama Sistemi



 CAD Dosya
 (Query)




 BRepGNN → Embedding [64]
 (Encoder)




 L2 Normalize FAISS Search




 FAISS Index (IndexFlatIP)
 100 vektör × 64 boyut




 Benzerlik Top-K
 Skorları Sonuçlar



```

---

## İndeks Dosyaları

### Konum
```
/home/sirac/CAD/index/
 faiss_fgen2.index # FAISS indeks dosyası
 faiss_fgen2_metadata.json # Dosya metadata
```

### İndeks Özellikleri

| Özellik | Değer |
|---------|-------|
| Tip | IndexFlatIP |
| Boyut | 64 |
| Eleman | 100 |
| Metrik | Cosine Similarity |

---

## İndeks Oluşturma

### Script
```bash
cd /home/sirac/CAD
python scripts/build_faiss_index.py
```

### Manuel Oluşturma

```python
import faiss
import numpy as np
import json

# Embedding'leri topla
embeddings = [] # [N, 64] numpy array
metadata = [] # Dosya bilgileri

# N tane CAD dosyasından embedding çıkar
for filepath in cad_files:
 emb = get_embedding(model, filepath)
 embeddings.append(emb)
 metadata.append({
 "filename": filepath.name,
 "path": str(filepath),
 "size": filepath.stat().st_size
 })

# NumPy array'e çevir
embeddings_np = np.array(embeddings).astype('float32')

# L2 normalize (cosine similarity için zorunlu)
faiss.normalize_L2(embeddings_np)

# İndeks oluştur
index = faiss.IndexFlatIP(64) # Inner Product = Cosine (normalize sonrası)
index.add(embeddings_np)

# Kaydet
faiss.write_index(index, "index/faiss_fgen2.index")
with open("index/faiss_fgen2_metadata.json", "w") as f:
 json.dump(metadata, f, indent=2)
```

---

## Arama Yapma

### Basit Arama

```python
import faiss
import json
import numpy as np

# İndeks ve metadata yükle
index = faiss.read_index("index/faiss_fgen2.index")
with open("index/faiss_fgen2_metadata.json") as f:
 metadata = json.load(f)

# Query embedding hazırla
query_embedding = get_embedding(model, query_file)
query = np.array([query_embedding]).astype('float32')
faiss.normalize_L2(query) # Normalize!

# Ara (Top 5)
k = 5
D, I = index.search(query, k)

# Sonuçları göster
print("Benzer Parçalar:")
for i, (idx, score) in enumerate(zip(I[0], D[0])):
 print(f"{i+1}. {metadata[idx]['filename']}: {score:.2%}")
```

### Çıktı Örneği

```
Benzer Parçalar:
1. CAPTAIN_CHAIR_LOCKING_BAR_STUDY_4_200820.stp: 100.00%
2. M120SP101_03E.stp: 99.30%
3. M120SP101_04EOA.stp: 99.30%
4. M120SP101_02E.stp: 99.30%
5. M120SP101.stp: 99.00%
```

---

## Benzerlik Skorları

### Skor Yorumlama

| Skor | Anlamı | Karar |
|------|--------|-------|
| **100%** | Aynı parça | Duplikasyon |
| **95-100%** | Çok benzer | Varyant olabilir |
| **80-95%** | Benzer geometri | İlgili parça |
| **60-80%** | Kısmen benzer | Farklı ama bazı ortak özellikler |
| **<60%** | Farklı | Alakasız |

### Cosine Similarity Formülü

```
similarity = dot(A, B) / (||A|| × ||B||)
```

L2 normalize sonrası:
```
similarity = dot(A, B) # İç çarpım yeterli
```

---

## Performans İpuçları

### 1. Batch Arama

```python
# Tek sorguda birden fazla arama
queries = np.array([emb1, emb2, emb3]).astype('float32')
faiss.normalize_L2(queries)
D, I = index.search(queries, k=5) # [3, 5] sonuç
```

### 2. Bellek Optimizasyonu

Büyük indeksler için:
```python
# IVF indeks (approximate search, daha az bellek)
quantizer = faiss.IndexFlatIP(64)
index = faiss.IndexIVFFlat(quantizer, 64, 100)
index.train(embeddings_np)
index.add(embeddings_np)
```

### 3. GPU Kullanımı

```python
# CUDA backend
res = faiss.StandardGpuResources()
index_gpu = faiss.index_cpu_to_gpu(res, 0, index)
D, I = index_gpu.search(query, k)
```

---

## İndeks Güncelleme

### Yeni Parça Ekleme

```python
# Mevcut indeksi yükle
index = faiss.read_index("index/faiss_fgen2.index")

# Yeni embedding
new_emb = np.array([...]).astype('float32')
faiss.normalize_L2(new_emb)

# Ekle
index.add(new_emb)

# Kaydet
faiss.write_index(index, "index/faiss_fgen2.index")
```

### Tam Yeniden Oluşturma

Önerilen: Model güncellendiğinde tüm indeksi yeniden oluşturun.

```bash
python scripts/build_faiss_index.py
```

---

## API Kullanımı

### REST Endpoint

```bash
curl -X POST "http://localhost:8000/search" \
 -F "file=@part.stp" \
 -F "k=5"
```

### Python Client

```python
import requests

with open("part.stp", "rb") as f:
 response = requests.post(
 "http://localhost:8000/search",
 files={"file": f},
 data={"k": 5}
 )

results = response.json()
for r in results["similar"]:
 print(f"{r['filename']}: {r['score']:.2%}")
```

---

## Önceki: [05 - AI Model](05_AI_MODEL.md)
## Sonraki: [07 - API](07_API.md)
