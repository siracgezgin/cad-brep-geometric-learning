# 03 - Veri Yapısı

## Dizin Organizasyonu

```
/home/sirac/CAD/
 data/ # TÜM VERİ DOSYALARI
 FGEN2_/ # Orijinal CAD dosyaları (675 adet)
 M120PL101_00E_...stp # Captain Chair parçaları
 PZ31-V621...stp # Seat frame parçaları
 ...

 training_fgen2/ # Kategorize edilmiş eğitim verisi
 spring/ # Yay parçaları (symlink)
 fastener/ # Bağlantı elemanları
 damper/ # Sönümleyiciler
 plastic_bushing/ # Plastik burçlar
 other/ # Diğer
 category_report.md # Kategori raporu
 summary.json # Özet istatistikler

 checkpoints/ # EĞİTİLMİŞ MODELLER
 best_model_fgen2.pt # FGEN2 ile eğitilmiş (aktif)
 best_model.pt # Önceki model
 final_model.pt # Diğer denemeler

 index/ # FAISS İNDEKSLERİ
 faiss_fgen2.index # Benzerlik arama indeksi
 faiss_fgen2_metadata.json # Dosya metadata

 scripts/ # YARDIMCI SCRIPTLER
 train_fgen2_v2.py # Eğitim scripti
 build_faiss_index.py # İndeks oluşturma
 demo_fgen2.py # Demo scripti
 categorize_fgen2.py # Kategorizasyon
 check_quality.py # Kalite kontrolü
```

---

## FGEN2 Veri Seti

### Genel Bilgiler

| Metrik | Değer |
|--------|-------|
| Toplam dosya | 675 |
| Toplam boyut | 6.2 GB |
| Format | STEP (.stp) |
| Proje | Ford V710 / FGEN (Ön Koltuk) |

### Parça Kategorileri (Orijinal - 24 adet)

```
seat_frame : 114 dosya # Koltuk iskeleti
seat_back : 60 dosya # Sırtlık
di_component : 45 dosya # Digital komponentler
other : 45 dosya # Diğer
jx_component : 41 dosya # JX serisi
spring : 39 dosya # Yaylar
foam : 37 dosya # Köpük
pz_component : 36 dosya # PZ serisi
fastener : 34 dosya # Bağlantı elemanları
plastic_bushing : 30 dosya # Plastik burçlar
plastic_main : 27 dosya # Ana plastik
plastic_control : 22 dosya # Kontrol plastikleri
armrest : 21 dosya # Kolçaklar
cover : 19 dosya # Kılıflar
assembly : 19 dosya # Montaj grupları
headrest : 17 dosya # Kafa dayama
lv_component : 16 dosya # LV serisi
seat_cushion : 13 dosya # Oturma minderi
wiring : 12 dosya # Kablo tesisatı
hu_component : 10 dosya # HU serisi
v710_component : 7 dosya # V710 özel
mrk_component : 4 dosya # MRK serisi
plastic_cap : 4 dosya # Plastik kapak
damper : 3 dosya # Sönümleyici
```

### Eğitimde Kullanılan Kategoriler (5 adet)

| Kategori | Örnek Sayısı | Açıklama |
|----------|--------------|----------|
| `spring` | 15 | Yay, kilit çubuğu |
| `fastener` | 15 | Cıvata, pin, speednut |
| `other` | 15 | Sınıflanamayan parçalar |
| `plastic_bushing` | 11 | Plastik burç, bushing |
| `damper` | 3 | Sönümleyici halka |

---

## Model Checkpoint Yapısı

### best_model_fgen2.pt İçeriği

```python
{
 "epoch": 35, # Eğitim epoch'u
 "model_state_dict": {...}, # Model ağırlıkları
 "optimizer_state_dict": {...}, # Optimizer durumu
 "config": { # Model konfigürasyonu
 "in_channels": 25,
 "hidden_channels": 64,
 "num_classes": 5,
 "embedding_dim": 128,
 "num_layers": 3,
 "conv_type": "sage",
 "dropout": 0.3,
 "task": "classification"
 },
 "label_map": { # Sınıf etiketleri
 0: "damper",
 1: "fastener",
 2: "other",
 3: "plastic_bushing",
 4: "spring"
 },
 "accuracy": 0.5833 # Test doğruluğu
}
```

### Model Yükleme Örneği

```python
import torch
from src.models.brep_gnn import BRepGNN, BRepGNNConfig

# Checkpoint yükle
checkpoint = torch.load('checkpoints/best_model_fgen2.pt', map_location='cpu')

# Model oluştur
config = BRepGNNConfig(**checkpoint['config'])
model = BRepGNN(config)
model.load_state_dict(checkpoint['model_state_dict'])
model.eval()

# Label map
label_map = checkpoint['label_map']
print(f"Sınıflar: {list(label_map.values())}")
```

---

## FAISS İndeks Yapısı

### faiss_fgen2.index

- **Tip:** IndexFlatIP (Inner Product)
- **Boyut:** 64 (hidden_channels)
- **Eleman sayısı:** 100
- **Normalizasyon:** L2 normalize (cosine similarity için)

### faiss_fgen2_metadata.json

```json
[
 {
 "filename": "CAPTAIN_CHAIR_LOCKING_BAR_STUDY_4_200820.stp",
 "path": "/home/sirac/CAD/data/FGEN2_/...",
 "size": 75264
 },
 ...
]
```

### İndeks Kullanımı

```python
import faiss
import json
import numpy as np

# İndeks yükle
index = faiss.read_index("index/faiss_fgen2.index")

# Metadata yükle
with open("index/faiss_fgen2_metadata.json") as f:
 metadata = json.load(f)

# Arama yap
query_embedding = np.array([[...]]).astype('float32')
faiss.normalize_L2(query_embedding) # Normalize et!

D, I = index.search(query_embedding, k=5) # Top 5

for idx, score in zip(I[0], D[0]):
 print(f"{metadata[idx]['filename']}: {score:.2%}")
```

---

## Özellik Vektörü Yapısı (25 boyut)

Her yüzey için çıkarılan özellikler:

| İndeks | Özellik | Tip | Açıklama |
|--------|---------|-----|----------|
| 0-9 | surface_type | One-hot (10) | Yüzey tipi |
| 10 | area | Float | Yüzey alanı (mm²) |
| 11 | mean_curvature | Float | Ortalama eğrilik |
| 12 | gaussian_curvature | Float | Gaussian eğrilik |
| 13 | max_curvature | Float | Maksimum eğrilik |
| 14 | min_curvature | Float | Minimum eğrilik |
| 15-17 | normal | Float (3) | Normal vektörü (x,y,z) |
| 18-20 | centroid | Float (3) | Merkez noktası (x,y,z) |
| 21 | radius | Float | Yarıçap (silindir/küre için) |
| 22-24 | axis | Float (3) | Eksen vektörü (silindir için) |

### Yüzey Tipleri (One-Hot İndeksleri)

```python
class SurfaceType(Enum):
 PLANE = 0 # Düzlem
 CYLINDER = 1 # Silindir
 CONE = 2 # Koni
 SPHERE = 3 # Küre
 TORUS = 4 # Torus
 BSPLINE = 5 # B-Spline yüzey
 BEZIER = 6 # Bezier yüzey
 REVOLUTION = 7 # Dönme yüzeyi
 EXTRUSION = 8 # Ekstrüzyon yüzeyi
 OTHER = 9 # Diğer
```

---

## Önceki: [02 - Mimari](02_MIMARI.md)
## Sonraki: [04 - Streamlit](04_STREAMLIT.md)
