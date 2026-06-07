# 08 - Eğitim ve Model Güncelleme

## Ne Zaman Yeniden Eğitim Gerekir?

| Durum | Aksiyon |
|-------|---------|
| Yeni parça kategorisi eklendi | Yeniden eğitim |
| Mevcut kategoriye veri eklendi | Yeniden eğitim (opsiyonel) |
| Model doğruluğu düşük | Hiperparametre ayarı + yeniden eğitim |
| Yeni proje verileri | Yeniden eğitim |

---

## Eğitim Veri Hazırlığı

### 1. Veri Kategorizasyonu

```bash
# FGEN2 verilerini kategorize et
cd /home/sirac/CAD
python scripts/categorize_fgen2.py
```

### 2. Kategori Yapısı

```
data/training_fgen2/
 spring/ # Yay parçaları
 part1.stp → symlink to original
 part2.stp
 ...
 fastener/ # Bağlantı elemanları
 damper/ # Sönümleyiciler
 plastic_bushing/ # Plastik burçlar
 other/ # Diğer
```

### 3. Yeni Kategori Ekleme

```python
# categorize_fgen2.py içinde CATEGORY_RULES'a ekle:
CATEGORY_RULES = {
 # ... mevcut kurallar ...
 "foam": {
 "keywords": ["FOAM", "KÖPÜK", "SPONGE"],
 "prefixes": [],
 "patterns": [r".*FOAM.*", r".*CUSHION.*"]
 }
}
```

---

## Model Eğitimi

### Eğitim Scripti

```bash
cd /home/sirac/CAD
python scripts/train_fgen2_v2.py \
 --max_files 200 \
 --epochs 50 \
 --batch_size 8 \
 --lr 0.001
```

### Parametreler

| Parametre | Varsayılan | Açıklama |
|-----------|------------|----------|
| `--max_files` | 100 | Maksimum dosya sayısı |
| `--max_faces` | 100 | Yüzey sayısı limiti |
| `--epochs` | 30 | Eğitim epoch sayısı |
| `--batch_size` | 8 | Mini-batch boyutu |
| `--lr` | 0.001 | Öğrenme oranı |
| `--hidden` | 64 | Gizli katman boyutu |
| `--layers` | 3 | GNN katman sayısı |

### Örnek Çıktı

```
============================================================
 FGEN2 BRepGNN Eğitimi v2
============================================================
 Device: cpu

 Dosyalar yükleniyor...
 Toplam: 675 dosya

 Kategoriler:
 spring : 33 dosya
 other : 29 dosya
 fastener : 26 dosya
 plastic_bushing : 8 dosya
 damper : 3 dosya

 Model: in=25, hidden=64, classes=5

 Eğitim (40 epoch)...
------------------------------------------------------------
Epoch 1/40 | Loss: 1.5438 | Acc: 25.00%
Epoch 5/40 | Loss: 1.3882 | Acc: 33.33%
Epoch 10/40 | Loss: 1.3049 | Acc: 41.67%
Epoch 20/40 | Loss: 1.1034 | Acc: 50.00%
Epoch 30/40 | Loss: 1.0760 | Acc: 50.00%
Epoch 40/40 | Loss: 0.9713 | Acc: 58.33%
------------------------------------------------------------
 Tamamlandı! En iyi doğruluk: 58.33%
 Model: checkpoints/best_model_fgen2.pt
```

---

## Eğitim İpuçları

### 1. Veri Dengesi

Her kategoride benzer sayıda örnek olmalı:
```
 İyi:
 spring: 15
 fastener: 15
 damper: 12

 Kötü:
 spring: 100
 fastener: 5
 damper: 2
```

### 2. Minimum Örnek Sayısı

- **Minimum:** Kategori başına 5 örnek
- **Önerilen:** Kategori başına 20+ örnek

### 3. Overfitting Kontrolü

```
Train accuracy: 95%
Test accuracy: 30%
→ Overfitting! Dropout artır veya veri ekle.
```

### 4. Learning Rate Scheduling

```python
# Eğitim sırasında LR düşürme
scheduler = torch.optim.lr_scheduler.StepLR(
 optimizer, step_size=10, gamma=0.5
)
```

---

## FAISS İndeksini Güncelleme

Model eğitildikten sonra FAISS indeksini yeniden oluşturun:

```bash
python scripts/build_faiss_index.py
```

### Neden Gerekli?

- Model ağırlıkları değişti → Embedding'ler değişti
- Eski indeks artık tutarsız
- Her model güncellemesinden sonra zorunlu

---

## Model Doğrulama

### Test Scripti

```bash
python scripts/demo_fgen2.py
```

### Manuel Test

```python
import torch
from pathlib import Path

# Model yükle
checkpoint = torch.load('checkpoints/best_model_fgen2.pt',
 map_location='cpu')
print(f"Accuracy: {checkpoint['accuracy']:.2%}")
print(f"Classes: {checkpoint['label_map']}")
print(f"Epoch: {checkpoint.get('epoch', 'N/A')}")
```

---

## Performans İyileştirme

### 1. Daha Fazla Veri

```
50 örnek → %58 accuracy
100 örnek → %70 accuracy (tahmini)
500 örnek → %85 accuracy (tahmini)
```

### 2. Daha Derin Model

```python
config = BRepGNNConfig(
 num_layers=5, # 3 → 5
 hidden_channels=128 # 64 → 128
)
```

### 3. Data Augmentation

CAD için augmentation zor ama:
- Rastgele ölçekleme (scale)
- Gürültü ekleme (özellik vektörüne)
- Dropout artırma

### 4. Transfer Learning

Önceden eğitilmiş modeldan başla:
```python
pretrained = torch.load('checkpoints/pretrained.pt')
model.load_state_dict(pretrained['model_state_dict'], strict=False)
```

---

## Eğitim Kontrol Listesi

- [ ] Veri kategorize edildi
- [ ] Kategori dengesi kontrol edildi
- [ ] Minimum örnek sayısı sağlandı
- [ ] Eğitim scripti çalıştırıldı
- [ ] Loss azalıyor
- [ ] Test accuracy artıyor
- [ ] Model kaydedildi
- [ ] FAISS indeksi güncellendi
- [ ] Demo ile test edildi
- [ ] Streamlit'te çalışıyor

---

## Önceki: [07 - API](07_API.md)
## Sonraki: [09 - Sorun Giderme](09_SORUN_GIDERME.md)
