# 04 - Web Arayüzü (Streamlit)

## Başlatma

```bash
conda activate cad-ai
cd /home/sirac/CAD
streamlit run app.py --server.port 8505
```

**Erişim:** http://localhost:8505

---

## Sayfa Listesi

| # | Sayfa | Simge | Açıklama |
|---|-------|-------|----------|
| 0 | Ana Sayfa | | Dashboard, genel bakış |
| 1 | Toplu Analiz | | Birden fazla dosya analizi |
| 2 | Benzerlik | | Parça karşılaştırma |
| 3 | İstatistik | | Veri görselleştirme |
| 4 | Detaylı Analiz | | 3D görselleştirme |
| 5 | Model Eğitimi | | AI model yönetimi |
| 6 | Rapor | | Rapor oluşturma |
| 7 | Endüstriyel Analiz | | Mühendislik analizi |
| 8 | Unsur Görselleştirme | | Unsur vurgulama |
| 9 | Maliyet Merkezi | | Maliyet analizi |
| 10 | Semantik | | Değişiklik tespiti |

---

## Ana Sayfa (Dashboard)

### Özellikler
- Sistem durumu gösterimi
- Model bilgileri
- Son aktiviteler
- Hızlı erişim butonları

### Gösterilen Bilgiler
```
 Model: best_model_fgen2.pt
 Sınıf: 5 kategori
 Doğruluk: %58.33
 İndeks: 100 parça
```

---

## Toplu Analiz

### Kullanım Amacı
Birden fazla CAD dosyasını tek seferde analiz etmek.

### Adımlar
1. **Dosya Yükle** - Drag & Drop veya buton ile
2. **Analiz Başlat** - "Analiz Et" butonuna tıkla
3. **Sonuçları Gör** - Tablo ve grafikler

### Çıktılar
- Sınıflandırma sonuçları
- Güven skorları
- Yüzey istatistikleri
- Karşılaştırmalı grafikler

### Örnek Kullanım
```
1. 10 adet STEP dosyası yükle
2. " Analiz Et" butonuna tıkla
3. İlerleme çubuğunu takip et
4. Sonuçları tablo olarak gör
5. CSV olarak indir
```

---

## Benzerlik Arama

### Kullanım Amacı
Yeni bir parçaya benzer mevcut parçaları bulmak.

### Nasıl Çalışır?
1. **Query dosyası yükle** - Aranacak parça
2. **Benzerlik ara** - FAISS ile vektör araması
3. **Top-K sonuç** - En benzer parçalar

### Benzerlik Skoru
- **%100** - Aynı parça
- **%95+** - Çok benzer (varyant)
- **%80-95** - Benzer geometri
- **<%80** - Farklı parçalar

### Örnek Çıktı
```
 Query: CAPTAIN_CHAIR_LOCKING_BAR.stp

Benzer Parçalar:
1. M120SP101_03E.stp (99.3%)
2. M120SP101_04EOA.stp (99.3%)
3. M120SP101_02E.stp (99.3%)
4. M120SP101.stp (99.0%)
5. CAPTAIN_CHAIR_SPRING.stp (97.8%)
```

---

## Endüstriyel Analiz

### Özellikler

#### 1. Geometri Onarımı
```
 Başarılı | Onarım: STANDARD
Bulunan: 2 hata | Düzeltilen: 2
```

#### 2. Maliyet Tahmini
```
 Hacim: 13.2 cm³
 Ağırlık: 0.104 kg
 Tahmini: €0.24
```

#### 3. Unsur Tanıma
```
155 unsur tespit edildi:
• 77x Montaj Noktası
• 50x Büküm
• 22x Radyus
• 6x Delik
```

#### 4. AI Sınıflandırma
```
 wedge (78.4% güven)
```

---

## Unsur Görselleştirme

### Kullanım Amacı
CAD parçasındaki mühendislik unsurlarını 3D görselleştirmek.

### Tespit Edilen Unsurlar

| Unsur | Açıklama | Renk |
|-------|----------|------|
| Delik | Silindirik boşluk | Kırmızı |
| Montaj Noktası | Bağlantı yeri | 🟢 Yeşil |
| Büküm | Eğimli yüzey | Mavi |
| Radyus | Köşe yuvarlatma | 🟡 Sarı |

### Çıktı Formatı
```
ID Tip Güven Yüzey Açıklama
0 Montaj Noktası 85% 4 M10 montaj deliği olabilir
1 Delik 90% 22 Ø20.0mm delik
2 Büküm 75% 38 Sac bükümü
```

---

## Rapor Oluşturma

### Desteklenen Formatlar
- **HTML** - Tarayıcıda görüntülenebilir
- **JSON** - Programatik erişim

### Rapor İçeriği
```
 Parça Analizleri
 Dosya adı
 AI Sınıflandırma (güven ile)
 Geometrik özellikler
 Yüzey sayısı
 Kenar sayısı
 Köşe sayısı
 Alan bilgileri
 Yüzey tipi dağılımı
```

### Örnek Rapor
```
#1 JU5A-632B01-A.stp
wedge (78.4% güven)

Özellik Değer

Yüzey Sayısı 282
Kenar Sayısı 1437
Köşe Sayısı 2874
Toplam Alan 12,500 mm²

Yüzey Tipleri: BSPLINE: 117, CYLINDER: 74, PLANE: 63
```

---

## Maliyet Merkezi

### Maliyet Hesaplama Faktörleri

| Faktör | Açıklama |
|--------|----------|
| Hacim | cm³ cinsinden |
| Malzeme | Çelik, Alüminyum, Plastik |
| Karmaşıklık | Düşük (x1), Orta (x1.5), Yüksek (x2) |
| İşleme | Yüzey tiplerine göre |

### Maliyet Formülü
```
Maliyet = Ağırlık × Birim_Fiyat × Karmaşıklık_Faktörü
```

### Örnek
```
Parça: M120BC101 (Bracket Bolt)

Hacim: 5.2 cm³
Malzeme: Çelik (7.85 g/cm³)
Ağırlık: 40.8 g
Birim: €2.5/kg
Karmaşıklık: Orta (x1.5)

Maliyet = 0.0408 × 2.5 × 1.5 = €0.15
```

---

## Model Eğitimi Sayfası

### Özellikler
- Mevcut model bilgileri
- Eğitim durumu
- Doğruluk grafikleri
- Model karşılaştırma

### Gösterilen Metrikler
```
 Eğitim Metrikleri
 Epoch: 40
 Train Loss: 0.97
 Test Accuracy: 58.33%
 Sınıf sayısı: 5
 Örneklem: 59
```

---

## Semantik Değişiklik Tespiti

### Kullanım Amacı
İki CAD versiyonu arasındaki farkları bulmak.

### Tespit Edilen Değişiklikler
- Geometri farklılıkları
- Yüzey ekleme/silme
- Boyut değişiklikleri
- Topoloji değişiklikleri

---

## ⌨ Klavye Kısayolları

| Kısayol | İşlev |
|---------|-------|
| R | Sayfayı yenile |
| C | Cache temizle |
| Ctrl+Enter | Formu gönder |

---

## Ayarlar

### Sidebar Ayarları
- Model seçimi
- Benzerlik eşiği
- Görüntüleme seçenekleri

### Config Dosyası
```python
# app.py içinde
st.set_page_config(
 page_title="CAD Analiz",
 page_icon="",
 layout="wide"
)
```

---

## Önceki: [03 - Veri Yapısı](03_VERI_YAPISI.md)
## Sonraki: [05 - AI Model](05_AI_MODEL.md)
