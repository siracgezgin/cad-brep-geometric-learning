# 03 - Kullanım Kılavuzu

## Uygulamayı Başlatma

### Streamlit Web Arayüzü

```bash
cd /home/sirac/CAD
conda activate cad-ai
streamlit run app.py --server.port 8505
```

Tarayıcıda açın: **http://localhost:8505**

---

## Sayfa Rehberi

### Ana Sayfa (app.py)

**Amaç:** Tek parça analizi

**Kullanım:**
1. CAD dosyası yükle (STEP veya IGES)
2. " Analizi Başlat" butonuna tıkla
3. Sonuçları incele:
 - Tahmin edilen sınıf
 - Güven skoru
 - 3D görselleştirme
 - Geometri özeti

---

### 1. Benzer Arama

**Amaç:** Yüklenen parçaya benzer parçaları bul

**Kullanım:**
1. CAD dosyası yükle
2. Benzerlik eşiği ayarla (varsayılan: 0.8)
3. "Ara" butonuna tıkla
4. Sonuç listesini incele

**Çıktı:**
- Benzer parça adları
- Benzerlik skorları
- Görsel karşılaştırma

---

### 2. Toplu Analiz

**Amaç:** Birden fazla CAD dosyasını analiz et

**Kullanım:**
1. Birden fazla dosya seç (STEP/IGES)
2. "Toplu Analizi Başlat"
3. Sonuç tablosunu incele
4. CSV olarak indir

**Çıktı:**
| Dosya | Tahmin | Güven | Yüzey Sayısı |
|-------|--------|-------|--------------|
| part1.step | Bracket | 0.92 | 24 |
| part2.iges | Cylinder | 0.87 | 12 |

---

### 3. Model Eğitimi

**Amaç:** AI modelini yeniden eğit

**Kullanım:**
1. Eğitim parametrelerini ayarla:
 - Epoch sayısı
 - Learning rate
 - Batch size
2. "Eğitimi Başlat"
3. Loss grafiğini izle
4. Model kaydedilir: `checkpoints/model.pt`

> **Dikkat:** Mevcut modelin üzerine yazılır!

---

### 4. Demo

**Amaç:** Sistem yeteneklerini göster

**Kullanım:**
1. Örnek parçalardan birini seç
2. Analiz sonuçlarını incele
3. Benzerlik araması yap

---

### 5. Karşılaştırma

**Amaç:** İki parçayı yan yana karşılaştır

**Kullanım:**
1. Sol tarafa ilk parçayı yükle
2. Sağ tarafa ikinci parçayı yükle
3. Karşılaştırma tablosunu incele:
 - Yüzey sayısı farkı
 - Alan farkı
 - Özellik vektörü benzerliği

---

### 6. Veri Yönetimi

**Amaç:** Eğitim veritabanını yönet

**Kullanım:**
- Yeni parça ekle
- Mevcut parçaları listele
- Parça sil
- FAISS indeksini yeniden oluştur

---

### 7. ℹ Hakkında

**Amaç:** Proje ve teknoloji bilgileri

---

### 8. Endüstriyel Analiz

**Amaç:** Tam endüstriyel pipeline

**Özellikler:**
1. **Geometri Onarımı** - Bozuk CAD dosyalarını düzelt
2. **Maliyet Tahmini** - Ağırlık ve ₺ hesapla
3. **Unsur Tanıma** - Delik, büküm, pah tespit et
4. **AI Sınıflandırma** - Parça tipini tahmin et

**Kullanım:**
1. CAD dosyası yükle
2. Malzeme seç (HRC Çelik, Alüminyum, vb.)
3. "Endüstriyel Analizi Başlat"
4. 4 aşamalı sonuçları incele

---

### 9. Unsur Görselleştirme

**Amaç:** Tespit edilen unsurları 3D model üzerinde göster

**Özellikler:**
- Yüzey vurgulama
- Isı haritası görünümü
- Unsur detay kartları

**Kullanım:**
1. CAD dosyası yükle
2. Görüntüleme modunu seç:
 - Normal görünüm
 - Isı haritası (alan bazlı)
 - Unsur vurgulama
3. Unsur listesinden seçim yap
4. 3D modelde vurgulamayı gör

---

### 10. Maliyet Merkezi

**Amaç:** Maliyet analizi ve onarım kararı

**Özellikler:**
1. **Piyasa Fiyatları** - HRC, hurda, enerji
2. **CAD Maliyet Analizi** - Malzeme maliyeti
3. **Onar vs Hurda Kararı** - Ekonomik karşılaştırma

**Kullanım:**
1. Parça parametrelerini gir:
 - Ağırlık
 - Hata tipi
 - Onarım maliyeti tahmini
2. "Karar Analizi"
3. Öneriyi incele: ONAR veya HURDAYA AYIR

---

## İleri Düzey Kullanım

### Büyük Dosya Yükleme

Varsayılan limit: **500 MB**

Değiştirmek için `.streamlit/config.toml`:
```toml
[server]
maxUploadSize = 1000 # MB
```

### Önbellekleme

Sistem bazı hesaplamaları önbelleğe alır:
- Model yükleme
- FAISS indeksi
- Demo dosyaları

Önbelleği temizlemek için:
```python
st.cache_resource.clear()
st.cache_data.clear()
```

---

## Sonraki Adım

API referansı için: [04_API.md](04_API.md)
