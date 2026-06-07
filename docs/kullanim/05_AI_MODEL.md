# 05 - AI Model (BRepGNN)

## Model Nedir?

**BRepGNN** (Boundary Representation Graph Neural Network), CAD parçalarını otomatik sınıflandıran bir yapay zeka modelidir.

---

## Model Mimarisi

```

 BRepGNN


 INPUT: [N, 25] node features
 [2, E] edge_index


 GraphSAGE ← GNN Katman 1
 Conv Layer (25 → 64)

 ↓

 BatchNorm
 + ReLU
 + Dropout

 ↓

 GraphSAGE ← GNN Katman 2
 Conv Layer (64 → 64)

 ↓

 BatchNorm
 + ReLU
 + Dropout

 ↓

 GraphSAGE ← GNN Katman 3
 Conv Layer (64 → 64)

 ↓

 Global ← Tüm düğümleri birleştir
 Mean Pool

 ↓

 FC Layer ← Fully Connected
 (64 → 5) 5 sınıf çıktısı


 OUTPUT: [1, 5] class logits


```

---

## Model Konfigürasyonu

```python
BRepGNNConfig(
 in_channels=25, # Giriş özellik boyutu (yüzey başına)
 hidden_channels=64, # Gizli katman boyutu
 num_classes=5, # Sınıf sayısı
 embedding_dim=128, # Embedding çıktı boyutu
 num_layers=3, # GNN katman sayısı
 conv_type="sage", # Konvolüsyon tipi (sage, gcn, gat)
 pooling="mean", # Havuzlama (mean, max, add)
 dropout=0.3, # Dropout oranı
 task="classification" # Görev tipi
)
```

---

## Neden GNN?

### Geleneksel Yöntemlerin Sorunları

| Yöntem | Sorun |
|--------|-------|
| CNN | CAD geometrisi 2D değil, 3D graf |
| MLP | Topoloji bilgisi kaybolur |
| RNN | Sıralı veri değil, bağlantılı yapı |

### GNN Avantajları

1. **Doğal Temsil** - CAD parçaları zaten graf yapısında
2. **Topoloji Öğrenme** - Yüzeyler arası ilişkileri öğrenir
3. **Permütasyon İnvaryans** - Yüzey sırası önemli değil
4. **Ölçeklenebilir** - Farklı boyutlarda parçalar için çalışır

---

## Graf Yapısı

### Düğümler (Nodes)
Her yüzey = 1 düğüm

```
Düğüm özellikleri (25 boyut):
 Yüzey tipi (one-hot, 10)
 Alan
 Eğrilik (4 değer)
 Normal vektörü (3)
 Merkez noktası (3)
 Yarıçap
 Eksen vektörü (3)
```

### Kenarlar (Edges)
İki yüzey ortak kenar paylaşıyorsa → bağlantı

```
Örnek:
Yüzey 0 Yüzey 1

 Yüzey 2

edge_index = [[0, 0, 1, 1, 2, 2],
 [1, 2, 0, 2, 0, 1]]
```

---

## Sınıflar

### Mevcut Eğitimli Sınıflar (5)

| ID | Sınıf | Açıklama | Örnek |
|----|-------|----------|-------|
| 0 | damper | Sönümleyici | DAMPER_RING |
| 1 | fastener | Bağlantı elemanı | BRACKET_BOLT |
| 2 | other | Diğer | Sınıflanamayan |
| 3 | plastic_bushing | Plastik burç | PLASTIC_BUSHING |
| 4 | spring | Yay | LOCKING_BAR |

---

## Model Performansı

### Eğitim Metrikleri

| Metrik | Değer |
|--------|-------|
| Eğitim verisi | 47 örnek |
| Test verisi | 12 örnek |
| Epoch | 40 |
| En iyi doğruluk | %58.33 |
| Final loss | 0.97 |

### Sınıf Bazlı Performans

```
 Precision Recall F1-Score
damper 0.67 1.00 0.80
fastener 0.60 0.50 0.55
other 0.50 0.60 0.55
plastic_bush 0.55 0.45 0.50
spring 0.65 0.55 0.60
```

---

## Model Kullanımı

### Model Yükleme

```python
import torch
from src.models.brep_gnn import BRepGNN, BRepGNNConfig

# Checkpoint yükle
checkpoint = torch.load('checkpoints/best_model_fgen2.pt',
 map_location='cpu')

# Model oluştur
config = BRepGNNConfig(**checkpoint['config'])
model = BRepGNN(config)
model.load_state_dict(checkpoint['model_state_dict'])
model.eval()

# Label map
label_map = checkpoint['label_map']
```

### Tahmin Yapma

```python
from src.step_reader import STEPReader
from src.feature_extractor import BRepFeatureExtractor
from src.graph_builder import GraphBuilder

# CAD dosyası oku
reader = STEPReader('part.stp')
shape = reader.read()

# Özellik çıkar
extractor = BRepFeatureExtractor(shape)
extractor.extract_all()
features = extractor.to_feature_matrix()

# Graf oluştur
builder = GraphBuilder(shape)
data = builder.build_pyg_data(features)

# Tahmin
with torch.no_grad():
 logits = model(data.x, data.edge_index, None)
 probs = torch.softmax(logits, dim=1)
 pred = logits.argmax(dim=1).item()
 confidence = probs.max().item()

print(f"Sınıf: {label_map[pred]}")
print(f"Güven: {confidence:.1%}")
```

### Embedding Çıkarma

```python
# Model forward pass ile embedding al
with torch.no_grad():
 x = data.x
 edge_index = data.edge_index

 # GNN katmanları
 for conv, bn in zip(model.convs, model.batch_norms):
 x = conv(x, edge_index)
 x = bn(x)
 x = torch.relu(x)

 # Global pooling
 embedding = x.mean(dim=0) # [64] boyutunda vektör
```

---

## Hiperparametreler

### Eğitim Parametreleri

| Parametre | Değer | Açıklama |
|-----------|-------|----------|
| Learning Rate | 0.001 | Öğrenme oranı |
| Batch Size | 8 | Mini-batch boyutu |
| Epochs | 40 | Eğitim döngüsü |
| Dropout | 0.3 | Regularization |
| Weight Decay | 0.0001 | L2 regularization |

### Optimizer

```python
optimizer = torch.optim.Adam(
 model.parameters(),
 lr=0.001,
 weight_decay=0.0001
)
```

### Loss Fonksiyonu

```python
loss = F.cross_entropy(logits, labels)
```

---

## Alternatif Model Tipleri

### 1. BRepClassifier
Sadece sınıflandırma için

### 2. BRepEmbedder
Sadece embedding çıkarma için

### 3. FaceSegmenter
Yüzey bazlı segmentasyon için

### 4. UVNet
UV parametre uzayında çalışan model

---

## Önceki: [04 - Streamlit](04_STREAMLIT.md)
## Sonraki: [06 - FAISS](06_FAISS.md)
