# 02 - Mimari

## Genel Sistem Mimarisi

```

 KULLANICI ARAYÜZÜ

 Streamlit Web App FastAPI REST API
 (app.py + pages/) (api.py)




 İŞ MANTIĞI KATMANI

 Geometri Maliyet Özellik
 Sanitizer Estimator Detector




 CORE ENGINE

 STEP/IGES B-Rep Feature GNN Model
 Reader Extractor (BRepGNN)




 VERİ KATMANI

 CAD Files FAISS Index Model Checkpoint
 (data/) (index/) (checkpoints/)

```

---

## Dizin Yapısı

```
/home/sirac/CAD/

 app.py # Ana Streamlit uygulaması
 api.py # FastAPI REST API

 pages/ # Streamlit alt sayfaları
 1__Benzer_Arama.py # Benzerlik arama
 2__Toplu_Analiz.py # Toplu dosya analizi
 3__Model_Egitimi.py # Model eğitimi arayüzü
 4__Demo.py # İnteraktif demo
 5__Karsilastirma.py # Parça karşılaştırma
 6__Veri_Yonetimi.py # Veri yönetimi
 7_ℹ_Hakkinda.py # Proje bilgileri
 8__Endustriyel_Analiz.py # Endüstriyel pipeline
 9__Unsur_Gorsellestirme.py # 3D özellik görselleştirme
 10__Maliyet_Merkezi.py # Maliyet ve onarım kararı

 src/ # Python modülleri
 step_reader.py # CAD dosya okuyucu
 feature_extractor.py # B-Rep özellik çıkarma
 graph_builder.py # Graf yapısı oluşturma
 geometry_sanitizer.py # Geometri onarım
 cost_estimator.py # Maliyet tahmin
 feature_detector.py # Unsur tanıma
 labeled_mesh.py # ID korumalı mesh
 market_prices.py # Piyasa fiyatları
 repair_decision.py # Onar/Hurda kararı
 advanced_heatmap.py # Isı haritası
 models/
 brep_gnn.py # GNN model tanımı
 classifier.py # Sınıflandırıcı

 data/ # Veri dosyaları
 training/ # Eğitim CAD dosyaları
 test/ # Test dosyaları
 demo/ # Demo dosyaları

 checkpoints/ # Eğitilmiş model ağırlıkları
 index/ # FAISS vektör indeksi

 docs/ # Bu dokümantasyon
 .streamlit/
 config.toml # Streamlit yapılandırması
```

---

## Core Modüller

### 1. step_reader.py - CAD Okuyucu

```python
from src.step_reader import STEPReader, read_cad_file

# STEP dosyası oku
reader = STEPReader("part.step")
shape = reader.shape
faces = reader.faces

# Genel fonksiyon (STEP + IGES)
shape, faces = read_cad_file("part.iges")
```

**Sorumluluklar:**
- STEP/IGES dosya okuma (OpenCASCADE)
- Geometri onarım (`ShapeFix`)
- Yüzey listesi çıkarma

### 2. feature_extractor.py - Özellik Çıkarıcı

```python
from src.feature_extractor import BRepFeatureExtractor

extractor = BRepFeatureExtractor(shape)
extractor.extract_all()
summary = extractor.summary()
# {'num_faces': 24, 'surface_type_distribution': {...}}
```

**Sorumluluklar:**
- Yüzey tipi analizi (düzlem, silindir, konik...)
- Alan, eğrilik hesaplama
- Komşuluk ilişkileri

### 3. graph_builder.py - Graf Oluşturucu

```python
from src.graph_builder import build_graph

graph_data = build_graph(shape)
# PyTorch Geometric Data objesi
```

**Sorumluluklar:**
- B-Rep'i graf yapısına dönüştürme
- Düğüm özellikleri: yüzey tipi, alan, eğrilik
- Kenar bağlantıları: komşuluk ilişkileri

### 4. models/brep_gnn.py - GNN Model

```python
from src.models.brep_gnn import BRepGNN

model = BRepGNN(
 input_dim=7,
 hidden_dim=128,
 output_dim=5, # Sınıf sayısı
 num_layers=3
)
```

**Mimari:**
```
Input (7 özellik)


GCNConv Layer 1 (128 dim)


GCNConv Layer 2 (128 dim)


GCNConv Layer 3 (128 dim)


Global Mean Pooling


Output (5 sınıf)
```

---

## Endüstriyel Modüller

### geometry_sanitizer.py

Üç seviyeli onarım:
1. **Quick:** Temel hata düzeltme
2. **Standard:** Tolerans ayarı + kenar onarımı
3. **Aggressive:** Yüzey yeniden oluşturma

### cost_estimator.py

```python
from src.cost_estimator import CostEstimator

estimator = CostEstimator()
result = estimator.estimate(shape, material="steel_hrc")
# {'weight_kg': 2.5, 'cost_try': 47.50}
```

### feature_detector.py

Tespit edilen unsurlar:
- Delikler (Hole)
- Bükümler (Bend)
- Pahlar (Chamfer)
- Radyuslar (Fillet)
- Montaj noktaları

---

## Veri Akışı

```
CAD Dosyası (.step/.iges)



 STEP Reader → TopoDS_Shape





 Feature Extractor Geometry Sanitizer




 Graph Builder Cost Estimator




 BRepGNN Feature Detector
 (Sınıflandırma) (Unsur Tanıma)




 SONUÇ
 - Parça Tipi: "L-Bracket"
 - Güven: %95
 - Ağırlık: 2.5 kg
 - Maliyet: ₺47.50
 - Tespit edilen unsurlar: 3 delik, 2 büküm

```

---

## API Mimarisi

### FastAPI Endpoints

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| POST | `/analyze` | CAD dosyası analizi |
| POST | `/search` | Benzerlik araması |
| POST | `/batch` | Toplu analiz |
| GET | `/health` | Sistem durumu |

### Request/Response Örneği

```python
# POST /analyze
# Request: multipart/form-data
{
 "file": "part.step"
}

# Response
{
 "filename": "part.step",
 "predicted_class": "L-Bracket",
 "confidence": 0.95,
 "embedding": [0.123, -0.456, ...],
 "geometry_summary": {
 "num_faces": 24,
 "surface_types": {...}
 }
}
```

---

## Sonraki Adım

Kullanım kılavuzu için: [03_KULLANIM.md](03_KULLANIM.md)
