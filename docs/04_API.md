# 04 - API Referansı

## API'yi Başlatma

```bash
cd /home/sirac/CAD
conda activate cad-ai
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

**Base URL:** `http://localhost:8000`

**Swagger UI:** `http://localhost:8000/docs`

---

## Endpoint'ler

### POST /analyze

CAD dosyası analizi yapar.

**Request:**
```bash
curl -X POST "http://localhost:8000/analyze" \
 -H "Content-Type: multipart/form-data" \
 -F "file=@part.step"
```

**Response:**
```json
{
 "filename": "part.step",
 "predicted_class": "L-Bracket",
 "confidence": 0.95,
 "class_probabilities": {
 "L-Bracket": 0.95,
 "Cylinder": 0.03,
 "Plate": 0.02
 },
 "embedding": [0.123, -0.456, 0.789, ...],
 "geometry_summary": {
 "num_faces": 24,
 "surface_type_distribution": {
 "PLANE": 12,
 "CYLINDER": 8,
 "FILLET": 4
 },
 "area_stats": {
 "total": 1250.5,
 "mean": 52.1,
 "std": 23.4
 }
 }
}
```

**Hata Kodları:**
- `400` - Desteklenmeyen dosya formatı
- `500` - Analiz hatası

---

### POST /search

Veritabanında benzer parça arar.

**Request:**
```bash
curl -X POST "http://localhost:8000/search" \
 -H "Content-Type: multipart/form-data" \
 -F "file=@query.step" \
 -F "top_k=5" \
 -F "threshold=0.8"
```

**Parametreler:**
| Parametre | Tip | Varsayılan | Açıklama |
|-----------|-----|------------|----------|
| file | File | (zorunlu) | CAD dosyası |
| top_k | int | 5 | Maksimum sonuç sayısı |
| threshold | float | 0.8 | Minimum benzerlik |

**Response:**
```json
{
 "query_file": "query.step",
 "results": [
 {
 "filename": "bracket_001.step",
 "similarity": 0.97,
 "distance": 0.03,
 "class": "L-Bracket"
 },
 {
 "filename": "bracket_015.step",
 "similarity": 0.89,
 "distance": 0.11,
 "class": "L-Bracket"
 }
 ],
 "total_found": 2
}
```

---

### POST /batch

Birden fazla dosyayı toplu analiz eder.

**Request:**
```bash
curl -X POST "http://localhost:8000/batch" \
 -H "Content-Type: multipart/form-data" \
 -F "files=@part1.step" \
 -F "files=@part2.iges" \
 -F "files=@part3.step"
```

**Response:**
```json
{
 "total_files": 3,
 "successful": 3,
 "failed": 0,
 "results": [
 {
 "filename": "part1.step",
 "status": "success",
 "predicted_class": "Bracket",
 "confidence": 0.92
 },
 {
 "filename": "part2.iges",
 "status": "success",
 "predicted_class": "Cylinder",
 "confidence": 0.87
 },
 {
 "filename": "part3.step",
 "status": "success",
 "predicted_class": "Plate",
 "confidence": 0.91
 }
 ]
}
```

---

### GET /health

Sistem durumunu kontrol eder.

**Request:**
```bash
curl "http://localhost:8000/health"
```

**Response:**
```json
{
 "status": "healthy",
 "model_loaded": true,
 "faiss_index_loaded": true,
 "index_size": 55,
 "version": "1.0.0"
}
```

---

## Python Entegrasyonu

### requests Kütüphanesi

```python
import requests

# Dosya analizi
with open("part.step", "rb") as f:
 response = requests.post(
 "http://localhost:8000/analyze",
 files={"file": f}
 )

result = response.json()
print(f"Tahmin: {result['predicted_class']}")
print(f"Güven: {result['confidence']:.2%}")
```

### Benzerlik Araması

```python
import requests

with open("query.step", "rb") as f:
 response = requests.post(
 "http://localhost:8000/search",
 files={"file": f},
 data={"top_k": 10, "threshold": 0.7}
 )

results = response.json()["results"]
for r in results:
 print(f"{r['filename']}: {r['similarity']:.2%}")
```

### Toplu Analiz

```python
import requests
from pathlib import Path

files = list(Path("parts/").glob("*.step"))
file_tuples = [("files", open(f, "rb")) for f in files]

response = requests.post(
 "http://localhost:8000/batch",
 files=file_tuples
)

# Dosyaları kapat
for _, f in file_tuples:
 f.close()

for r in response.json()["results"]:
 print(f"{r['filename']}: {r['predicted_class']} ({r['confidence']:.0%})")
```

---

## Güvenlik Notları

### Üretim Ortamı

1. **HTTPS kullanın**
 ```bash
 uvicorn api:app --ssl-keyfile key.pem --ssl-certfile cert.pem
 ```

2. **CORS ayarları** (api.py'de)
 ```python
 from fastapi.middleware.cors import CORSMiddleware

 app.add_middleware(
 CORSMiddleware,
 allow_origins=["https://martur.com"],
 allow_methods=["POST"],
 )
 ```

3. **Rate limiting** (nginx veya FastAPI)

4. **Dosya boyutu limiti** (varsayılan: 500MB)

---

## Performans

| İşlem | Ortalama Süre |
|-------|---------------|
| /analyze (küçük parça) | ~2 saniye |
| /analyze (büyük parça) | ~5 saniye |
| /search | ~0.5 saniye |
| /batch (10 dosya) | ~15 saniye |

---

## Sonraki Adım

Sorun giderme için: [05_SORUN_GIDERME.md](05_SORUN_GIDERME.md)
