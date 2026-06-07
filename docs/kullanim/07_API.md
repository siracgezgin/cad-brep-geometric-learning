# 07 - API Kullanımı

## API Başlatma

```bash
conda activate cad-ai
cd /home/sirac/CAD
uvicorn api:app --host 0.0.0.0 --port 8000
```

**API Docs:** http://localhost:8000/docs

---

## Endpoint Listesi

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| GET | `/` | API durumu |
| GET | `/health` | Sağlık kontrolü |
| POST | `/analyze` | CAD analizi |
| POST | `/classify` | Sınıflandırma |
| POST | `/search` | Benzerlik arama |
| POST | `/features` | Özellik çıkarma |
| GET | `/model/info` | Model bilgisi |

---

## Endpoint Detayları

### 1. API Durumu

```bash
GET /
```

**Yanıt:**
```json
{
 "status": "ok",
 "service": "CAD Analiz API",
 "version": "1.0.0"
}
```

---

### 2. Sağlık Kontrolü

```bash
GET /health
```

**Yanıt:**
```json
{
 "status": "healthy",
 "model_loaded": true,
 "faiss_loaded": true,
 "occ_available": true
}
```

---

### 3. CAD Analizi

Kapsamlı analiz - sınıflandırma, özellikler, benzerlik.

```bash
POST /analyze
Content-Type: multipart/form-data
```

**Parametreler:**
| Alan | Tip | Zorunlu | Açıklama |
|------|-----|---------|----------|
| file | File | | STEP dosyası |
| include_features | bool | | Özellik detayları |
| include_similar | bool | | Benzer parçalar |
| k | int | | Kaç benzer (varsayılan: 5) |

**Örnek:**
```bash
curl -X POST "http://localhost:8000/analyze" \
 -F "file=@part.stp" \
 -F "include_features=true" \
 -F "include_similar=true" \
 -F "k=5"
```

**Yanıt:**
```json
{
 "filename": "part.stp",
 "classification": {
 "label": "spring",
 "confidence": 0.78,
 "all_probabilities": {
 "damper": 0.05,
 "fastener": 0.10,
 "other": 0.03,
 "plastic_bushing": 0.04,
 "spring": 0.78
 }
 },
 "statistics": {
 "num_faces": 45,
 "num_edges": 120,
 "num_vertices": 80,
 "num_solids": 1
 },
 "surface_distribution": {
 "PLANE": 15,
 "CYLINDER": 20,
 "BSPLINE": 10
 },
 "features": [...], // include_features=true ise
 "similar": [...] // include_similar=true ise
}
```

---

### 4. Sınıflandırma

Sadece sınıflandırma sonucu.

```bash
POST /classify
Content-Type: multipart/form-data
```

**Parametreler:**
| Alan | Tip | Zorunlu |
|------|-----|---------|
| file | File | |

**Örnek:**
```bash
curl -X POST "http://localhost:8000/classify" \
 -F "file=@part.stp"
```

**Yanıt:**
```json
{
 "label": "fastener",
 "confidence": 0.85,
 "all_probabilities": {
 "damper": 0.02,
 "fastener": 0.85,
 "other": 0.05,
 "plastic_bushing": 0.03,
 "spring": 0.05
 }
}
```

---

### 5. Benzerlik Arama

```bash
POST /search
Content-Type: multipart/form-data
```

**Parametreler:**
| Alan | Tip | Zorunlu | Varsayılan |
|------|-----|---------|------------|
| file | File | | - |
| k | int | | 5 |

**Örnek:**
```bash
curl -X POST "http://localhost:8000/search" \
 -F "file=@query.stp" \
 -F "k=10"
```

**Yanıt:**
```json
{
 "query": "query.stp",
 "results": [
 {
 "rank": 1,
 "filename": "M120SP101_03E.stp",
 "score": 0.993,
 "path": "/home/sirac/CAD/data/FGEN2_/..."
 },
 {
 "rank": 2,
 "filename": "M120SP101_04EOA.stp",
 "score": 0.991,
 "path": "..."
 }
 ]
}
```

---

### 6. Özellik Çıkarma

```bash
POST /features
Content-Type: multipart/form-data
```

**Yanıt:**
```json
{
 "filename": "part.stp",
 "num_faces": 45,
 "features": [
 {
 "face_id": 0,
 "surface_type": "CYLINDER",
 "area": 150.5,
 "mean_curvature": 0.01,
 "gaussian_curvature": 0.0001,
 "normal": [0.0, 0.0, 1.0],
 "radius": 10.5
 },
 ...
 ],
 "summary": {
 "surface_type_distribution": {"CYLINDER": 20, "PLANE": 15},
 "area_stats": {"total": 5000, "mean": 111.1}
 }
}
```

---

### 7. Model Bilgisi

```bash
GET /model/info
```

**Yanıt:**
```json
{
 "model_path": "checkpoints/best_model_fgen2.pt",
 "num_classes": 5,
 "classes": ["damper", "fastener", "other", "plastic_bushing", "spring"],
 "accuracy": 0.5833,
 "config": {
 "in_channels": 25,
 "hidden_channels": 64,
 "num_layers": 3,
 "conv_type": "sage"
 },
 "faiss_index_size": 100
}
```

---

## Python Client

### Kurulum

```bash
pip install requests
```

### Kullanım

```python
import requests

BASE_URL = "http://localhost:8000"

class CADAnalysisClient:
 def __init__(self, base_url=BASE_URL):
 self.base_url = base_url

 def classify(self, filepath):
 """CAD dosyasını sınıflandır."""
 with open(filepath, "rb") as f:
 response = requests.post(
 f"{self.base_url}/classify",
 files={"file": f}
 )
 return response.json()

 def search(self, filepath, k=5):
 """Benzer parçaları ara."""
 with open(filepath, "rb") as f:
 response = requests.post(
 f"{self.base_url}/search",
 files={"file": f},
 data={"k": k}
 )
 return response.json()

 def analyze(self, filepath, include_features=True, include_similar=True):
 """Kapsamlı analiz."""
 with open(filepath, "rb") as f:
 response = requests.post(
 f"{self.base_url}/analyze",
 files={"file": f},
 data={
 "include_features": include_features,
 "include_similar": include_similar
 }
 )
 return response.json()

# Kullanım
client = CADAnalysisClient()

# Sınıflandırma
result = client.classify("part.stp")
print(f"Sınıf: {result['label']} ({result['confidence']:.1%})")

# Benzerlik
similar = client.search("query.stp", k=5)
for r in similar['results']:
 print(f"{r['rank']}. {r['filename']}: {r['score']:.1%}")
```

---

## Hata Kodları

| Kod | Anlamı |
|-----|--------|
| 200 | Başarılı |
| 400 | Geçersiz istek (dosya eksik/bozuk) |
| 415 | Desteklenmeyen format |
| 500 | Sunucu hatası |
| 503 | Model yüklenmedi |

### Hata Yanıtı Formatı

```json
{
 "detail": "Hata açıklaması",
 "error_type": "ValueError",
 "suggestion": "STEP formatında dosya yükleyin"
}
```

---

## Önceki: [06 - FAISS](06_FAISS.md)
## Sonraki: [08 - Eğitim](08_EGITIM.md)
