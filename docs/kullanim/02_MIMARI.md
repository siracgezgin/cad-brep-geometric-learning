# 02 - Mimari ve Teknolojiler

## Sistem Mimarisi

```

 KULLANICI
 (Tasarımcı / Mühendis / Analist)






 WEB ARAYÜZÜ REST API
 (Streamlit) (FastAPI)
 Port: 8505 Port: 8000






 İŞLEM KATMANI


 STEPReader FeatureExtract GraphBuilder
 (CAD Okuma) (Özellik Çıkar) (Graf Oluştur)






 BRepGNN Model
 (Graph Neural Network - Sınıflandırma)





 Sınıflan Embedding FAISS
 dırma Vektörü Arama





 VERİ KATMANI


 CAD Dosya Checkpoint FAISS
 (STEP/IGES) (PyTorch) (Index)


```

---

## Teknoloji Yığını

### 1. CAD İşleme

| Teknoloji | Versiyon | Kullanım Amacı |
|-----------|----------|----------------|
| **OpenCASCADE** | 7.7+ | CAD kernel (B-Rep işleme) |
| **PythonOCC** | 7.7+ | OpenCASCADE Python binding |

**OpenCASCADE Nedir?**
- Açık kaynak CAD kernel
- STEP, IGES formatları okur
- B-Rep (Boundary Representation) modeli
- Geometri onarımı, analiz

### 2. Yapay Zeka

| Teknoloji | Versiyon | Kullanım Amacı |
|-----------|----------|----------------|
| **PyTorch** | 2.0+ | Derin öğrenme framework |
| **PyTorch Geometric** | 2.3+ | Graph Neural Networks |
| **NumPy** | 1.24+ | Sayısal hesaplama |

**Neden Graph Neural Network (GNN)?**
- CAD parçaları doğal olarak **graf** yapısındadır
- Yüzeyler = Düğümler (Nodes)
- Kenar paylaşımları = Bağlantılar (Edges)
- GNN bu yapıyı öğrenebilir

### 3. Benzerlik Arama

| Teknoloji | Versiyon | Kullanım Amacı |
|-----------|----------|----------------|
| **FAISS** | 1.7+ | Vektör benzerlik araması |

**FAISS Nedir?**
- Facebook AI tarafından geliştirildi
- Milyonlarca vektörde hızlı arama
- Cosine similarity ile benzerlik

### 4. Web Arayüzü

| Teknoloji | Versiyon | Kullanım Amacı |
|-----------|----------|----------------|
| **Streamlit** | 1.28+ | Web uygulaması |
| **Plotly** | 5.0+ | İnteraktif grafikler |
| **Pandas** | 2.0+ | Veri işleme |

### 5. API

| Teknoloji | Versiyon | Kullanım Amacı |
|-----------|----------|----------------|
| **FastAPI** | 0.100+ | REST API |
| **Uvicorn** | 0.23+ | ASGI server |

---

## Kod Yapısı

### Kaynak Kod (src/)

```
src/
 step_reader.py # STEP/IGES dosya okuyucu
 STEPReader # Ana sınıf
 IGESReader # IGES için
 read_cad_file() # Otomatik format tespiti

 feature_extractor.py # B-Rep özellik çıkarıcı
 BRepFeatureExtractor # Ana sınıf
 FaceFeatures # Yüzey özellikleri (dataclass)
 SurfaceType # Yüzey tipleri (enum)

 graph_builder.py # Graf oluşturucu
 GraphBuilder # Ana sınıf
 build_pyg_data() # PyG Data oluşturma

 geometry_sanitizer.py # Geometri onarımı
 GeometrySanitizer # Hata düzeltme

 feature_recognizer.py # Unsur tanıma
 FeatureRecognizer # Delik, büküm tespiti

 models/
 brep_gnn.py # AI modelleri
 BRepGNN # Ana GNN modeli
 BRepClassifier # Sınıflandırma
 BRepEmbedder # Embedding çıkarma
 FaceSegmenter # Yüzey segmentasyonu
```

### Streamlit Sayfaları (pages/)

```
pages/
 1__Ana_Sayfa.py # Dashboard
 2__Toplu_Analiz.py # Çoklu dosya analizi
 3__Benzerlik.py # Parça karşılaştırma
 4__Istatistik.py # Veri görselleştirme
 5__Detayli_Analiz.py # 3D görselleştirme
 6__Model_Egitimi.py # Model eğitimi
 7__Rapor.py # Rapor oluşturma
 8__Endustriyel_Analiz.py # Mühendislik analizi
 9__Unsur_Gorsellestirme.py # Unsur vurgulama
 10__Maliyet_Merkezi.py # Maliyet analizi
 11__Semantik.py # Değişiklik tespiti
```

---

## Veri Akışı

### 1. CAD Dosyası Yükleme
```
STEP Dosya → STEPReader → TopoDS_Shape
```

### 2. Özellik Çıkarma
```
TopoDS_Shape → BRepFeatureExtractor → [N x 25] Feature Matrix
```

Her yüzey için 25 özellik:
- 10 yüzey tipi (one-hot)
- Alan, eğrilik (mean, gaussian, max, min)
- Normal vektörü (x, y, z)
- Yarıçap, eksen bilgisi

### 3. Graf Oluşturma
```
TopoDS_Shape → GraphBuilder → PyG Data
 - x: [N, 25] düğüm özellikleri
 - edge_index: [2, E] kenar bağlantıları
```

### 4. Model Tahmini
```
PyG Data → BRepGNN → [1, num_classes] logits
 → [1, 128] embedding
```

### 5. Benzerlik Araması
```
Embedding → FAISS Index → Top-K benzer parçalar
```

---

## Güvenlik

- CAD dosyaları yerel dizinde saklanır
- Dışarıya veri gönderilmez
- API token authentication (opsiyonel)
- Dosya boyutu limitleri (500MB)

---

## Önceki: [01 - Gereksinimler](01_GEREKSINIMLER.md)
## Sonraki: [03 - Veri Yapısı](03_VERI_YAPISI.md)
