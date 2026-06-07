# B-Rep Tabanlı Geometrik Derin Öğrenme - Görev Listesi

**Proje:** CAD Geometri Anlamlandırma
**Hazırlayan:** Siraç Gezgin
**Tarih:** 2026-01-22

---

## Faz 1: Ortam Kurulumu (Hafta 1)

- [x] Conda ortamı oluştur (`cad-ai`)
- [x] PythonOCC kurulumu (`conda install -c conda-forge pythonocc-core`)
- [x] PyTorch + PyTorch Geometric kurulumu
- [x] Kurulum testleri çalıştır

## Faz 2: Temel Pipeline (Hafta 2)

- [x] Basit bir STEP dosyası ile test
- [x] `STEPReader` ile dosya okuma
- [x] `BRepFeatureExtractor` ile özellik çıkarma
- [x] `GraphBuilder` ile adjacency graph oluşturma
- [x] PyTorch Geometric Data objesi oluşturma

## Faz 3: Model Eğitimi (Hafta 3-4)

- [x] Basit BRepGNN modeli ile sınıflandırma
- [x] Etiketli veri hazırlama (5 sınıf, sınıf başına 5 örnek)
- [x] Training loop implementasyonu
- [x] Accuracy ve loss takibi
- [x] Model kaydetme/yükleme
- [x] Predict script oluşturma

## Faz 4: UV-Net (Hafta 5-6)

- [x] `UVSampler` ile UV grid örnekleme
- [x] UV-Net modeli eğitimi (%60 accuracy, 170K params)
- [x] Basit GNN ile karşılaştırma (BRepGNN %100 vs UV-Net %60)
- [x] Embedding görselleştirme (t-SNE, Silhouette: 0.332)

## Faz 5: Benzerlik Arama (Hafta 7)

- [x] FAISS kurulumu
- [x] Embedding vektörleri indexleme (25 parça)
- [x] K-NN arama implementasyonu (%90.7 benzerlik)
- [x] Benzerlik search CLI (`scripts/similarity_search.py`)

## Faz 6: Entegrasyon (Hafta 8+)

- [x] REST API endpoint (FastAPI) - `api.py`
- [x] Streamlit Web Uygulaması - `app.py` (http://localhost:8505)
 - [x] Dosya yükleme ve analiz
 - [x] Benzerlik arama
 - [x] Veritabanı gezgini (pages/1__Veritabani.py)
 - [x] Toplu analiz (pages/2__Toplu_Analiz.py)
 - [x] İstatistikler (pages/3__Istatistikler.py)
- [x] Genişletilmiş veri seti (11 kategori, 55 parça)
- [x] FAISS index güncelleme
- [ ] PLM/PDM entegrasyon planı
- [ ] Gerçek STEP dosyaları ile test

---

## Notlar

### Ahmet Bey'den Gelen Yönergeler

> "Doğrudan CAD dataları deep learning ile analiz edebileceğim kütüphaneler var mı? İlla ara formata mı dönüştürmeliyim?"

**Cevap:** B-Rep üzerinde doğrudan çalışılabilir. PythonOCC + PyTorch Geometric ile mesh'e dönüştürmeden analiz mümkün.

### Kaçınılacaklar (Skip Listesi)

| Konu | Neden |
|------|-------|
| NVIDIA Omniverse | Kurulum çok zor |
| NVIDIA PhysicsNemo | CUDA gerekli, GPU yok |
| Mesh dönüşümü | Topoloji kaybı |
| STEP text tokenization | Verimsiz |

### Önemli Kaynaklar

- UV-Net Paper: https://openaccess.thecvf.com/content/CVPR2021/papers/Jayaraman_UV-Net_Learning_From_Boundary_Representations_CVPR_2021_paper.pdf
- BRepNet GitHub: https://github.com/AutodeskAILab/BRepNet
- PyTorch Geometric Docs: https://pytorch-geometric.readthedocs.io/
