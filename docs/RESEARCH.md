# B-Rep Tabanlı Geometrik Derin Öğrenme - Araştırma Dokümanı

**Tarih:** 2026-01-22
**Hazırlayan:** Siraç Gezgin
**Kurum:** CAD B-Rep Geometric Learning
**Danışman:** Ahmet YAYLALIOĞLU (Core Engineering)

---

## İçindekiler

1. [Problem Tanımı](#problem-tanımı)
2. [Temel Kavramlar](#temel-kavramlar)
3. [B-Rep Yaklaşımı](#b-rep-yaklaşımı)
4. [Sinir Ağı Mimarileri](#sinir-ağı-mimarileri)
5. [Kütüphaneler ve Araçlar](#kütüphaneler-ve-araçlar)
6. [Uygulama Senaryoları](#uygulama-senaryoları)
7. [Referanslar](#referanslar)

---

## Problem Tanımı

### Projenin İhtiyacı

CAD B-Rep Geometric Learning, otomotiv koltuk sistemleri üretiminde binlerce CAD dosyası ile çalışmaktadır. Bu dosyalar:
- STEP (.step, .stp)
- IGES (.iges, .igs)

formatlarında saklanmaktadır.

### Temel Sorular

1. **Benzer parça bulma:** "Bu brakete benzer parçaları geçmiş projelerden getir"
2. **Otomatik sınıflandırma:** "Bu parça bir kızak mı, başlık mı, mekanizma mı?"
3. **Özellik tanıma:** "Bu parçada kaç delik var, büküm radyüsleri nedir?"
4. **Maliyet tahmini:** Geometri bazlı otomatik maliyet çıkarımı

### Kritik Kısıt

> "Yapıyı kaybetmek istemiyorum - ölçüleri vs."
> — Ahmet Bey

Bu kısıt, mesh veya voxel dönüşümü yapılmamasını gerektiriyor.

---

## Temel Kavramlar

### Veri Temsil Yöntemleri

| Yöntem | Yapı Kaybı | Ölçü Hassasiyeti | Topoloji | Uygunluk |
|--------|------------|------------------|----------|----------|
| **Voxel** | Yüksek | Düşük | Yok | |
| **Point Cloud** | Orta | Orta | Yok | |
| **Mesh** | Düşük | Orta | Sınırlı | |
| **B-Rep** | Sıfır | Yüksek | Tam | |

### B-Rep (Boundary Representation)

3D nesneyi matematiksel olarak kesin yüzeyler ve bunların bağlantı haritası ile tanımlama yöntemi.

```
Solid (Katı)
 Shell (Kabuk)
 Face (Yüzey) ← GNN Düğümü
 Wire (Çevrim)
 Edge (Kenar) ← GNN Bağlantı
 Vertex (Köşe)
```

### Graph Neural Networks (GNN)

Çizge yapısındaki verileri işleyen sinir ağları. CAD için:
- **Düğümler (Nodes):** Yüzeyler (Face)
- **Kenarlar (Edges):** Yüzey bitişikliği (ortak kenar)

---

## B-Rep Yaklaşımı

### Pipeline

```
STEP → OpenCASCADE → B-Rep Parse → Feature Extraction → Graph Data → GNN
```

### Feature Extraction

Her yüzey için çıkarılan özellikler:

| Kategori | Özellikler |
|----------|------------|
| **Tip** | Düzlem, Silindir, Koni, Küre, NURBS (one-hot) |
| **Geometrik** | Alan, Eğrilik (mean, gaussian), Centroid |
| **Parametrik** | Yarıçap, Eksen vektörü |
| **Normal** | Yüzey normal vektörü |

### Adjacency Graph

İki yüzey ortak bir kenar paylaşıyorsa, bunlar çizgede bağlıdır:

```python
# Edge if Face_A and Face_B share an Edge
if shared_edge(Face_A, Face_B):
 graph.add_edge(A, B)
```

---

## Sinir Ağı Mimarileri

### 1. Basit GNN (GCN/GraphSAGE)

```
Face Features → GNN Layers → Global Pooling → Classification
```

**Kullanım:** Parça sınıflandırma, basit embedding

### 2. UV-Net (CVPR 2021)

Hibrit yaklaşım: CNN + GNN

1. **Face Encoder:** Her yüzeyi UV grid (NxN) olarak örnekle, CNN ile encode et
2. **Graph Network:** Yüzey ilişkilerini GNN ile öğren
3. **Pooling:** Global embedding

**Avantaj:** Yüzey detaylarını yakalar

### 3. BRepNet (Autodesk)

B-Rep topolojisi üzerinde "co-edge" bazlı mesajlaşma.

**Avantaj:** İmalat özellikleri (delik, pah, fillet) tanımada güçlü

### 4. BRepFormer (2025)

Transformer + B-Rep

**Avantaj:** Uzun mesafeli ilişkileri yakalama

### Karşılaştırma

| Model | Girdi | Güçlü Yön | Hesaplama |
|-------|-------|-----------|-----------|
| BRepGNN | Feature + Graph | Basitlik | Düşük |
| UV-Net | UV-Grid + Graph | Yüzey detayları | Orta |
| BRepNet | Co-Edge | İmalat özellikleri | Düşük |
| BRepFormer | Transformer | Global ilişkiler | Yüksek |

---

## Kütüphaneler ve Araçlar

### CAD Kernel: PythonOCC

```bash
conda install -c conda-forge pythonocc-core
```

OpenCASCADE'in Python wrapper'ı. STEP/IGES native okuma, B-Rep traversal.

### Deep Learning: PyTorch Geometric

```bash
pip install torch-geometric
```

GNN modelleri, veri yönetimi, mini-batch training.

### Görselleştirme: Open3D (opsiyonel)

```bash
pip install open3d
```

Point cloud ve mesh görselleştirme. B-Rep'ten point cloud çıkardıktan sonra kullanılabilir.

### NetworkX (opsiyonel)

```bash
pip install networkx
```

Graph analizi ve görselleştirme.

---

## Uygulama Senaryoları

### Senaryo 1: Benzer Parça Arama

1. Tüm arşiv parçalarını encode et → Embedding vektörleri
2. Vektörleri FAISS ile indexle
3. Yeni parça gelince: En yakın K komşuyu bul

**Değer:** Kalıp maliyeti ve test sürecinden tasarruf

### Senaryo 2: Otomatik Sınıflandırma

1. Etiketli veri: "kızak", "başlık", "mekanizma"
2. BRepGNN ile sınıflandırma modeli eğit
3. Yeni parçaları otomatik kategorize et

**Değer:** PLM entegrasyonu, otomatik dosyalama

### Senaryo 3: İmalat Özelliği Tanıma

1. BRepNet ile segmentasyon: delik, büküm, kaynak somunu
2. Her özelliği say ve raporla
3. ERP birim fiyatlarıyla maliyet hesapla

**Değer:** Hızlı ve doğru maliyet tahmini

### Senaryo 4: Kontrastif Öğrenme (Etiket Yok)

1. SimCLR/MoCo yaklaşımı: Veri artırma ile pozitif çiftler
2. Etiket olmadan embedding öğren
3. Otomatik gruplama

**Değer:** Etiketlenmiş veri gerektirmez

---

## Referanslar

### Paper'lar

1. **UV-Net** (CVPR 2021)
 "UV-Net: Learning from Boundary Representations"
 https://openaccess.thecvf.com/content/CVPR2021/papers/Jayaraman_UV-Net_Learning_From_Boundary_Representations_CVPR_2021_paper.pdf

2. **BRepNet** (Autodesk, 2021)
 https://github.com/AutodeskAILab/BRepNet

3. **BRepFormer** (2025)
 arXiv - B-Rep üzerinde Transformer

4. **Geometric Deep Learning**
 "Geometric Deep Learning: Grids, Groups, Graphs, Geodesics, and Gauges"
 https://arxiv.org/abs/2104.13478

### Kütüphaneler

- **PythonOCC:** https://github.com/tpaviot/pythonocc-core
- **PyTorch Geometric:** https://pytorch-geometric.readthedocs.io/
- **Open3D:** http://www.open3d.org/docs/

### İlgili Projeler

- **NVIDIA PhysicsNemo:** https://github.com/NVIDIA/physicsnemo
- **ABC Dataset** (CAD dataset): https://deep-geometry.github.io/abc-dataset/

---

## Sonraki Adımlar

### Hafta 1-2: Temel Kurulum
- [ ] Conda ortamı kur
- [ ] PythonOCC + PyTorch Geometric kurulumu
- [ ] Örnek STEP dosyası ile test

### Hafta 3-4: Feature Extraction
- [ ] STEP → Feature Matrix pipeline
- [ ] Adjacency graph oluşturma
- [ ] Basit GNN ile sınıflandırma

### Hafta 5-6: UV-Net
- [ ] UV sampling implementasyonu
- [ ] UV-Net modeli eğitimi
- [ ] Embedding kalitesi değerlendirme

### Hafta 7-8: Üretim Entegrasyonu
- [ ] FAISS ile benzerlik arama
- [ ] API endpoint oluşturma
- [ ] PLM entegrasyonu planlama

---

> "Kolay konular değil ama gözde de büyütmeye gerek yok... gayet de çözebileceğin şeyler"
> — Ahmet Bey
