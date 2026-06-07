# CAD Analiz Sistemi - Dokümantasyon

## İçindekiler

| # | Doküman | Açıklama |
|---|---------|----------|
| 0 | [00_GIRIS.md](00_GIRIS.md) | Proje tanıtımı, ne yapar, neden önemli |
| 1 | [01_KURULUM.md](01_KURULUM.md) | Adım adım kurulum, bağımlılıklar |
| 2 | [02_MIMARI.md](02_MIMARI.md) | Sistem mimarisi, modüller, veri akışı |
| 3 | [03_KULLANIM.md](03_KULLANIM.md) | Sayfa bazlı kullanım kılavuzu |
| 4 | [04_API.md](04_API.md) | REST API endpoint'leri, örnekler |
| 5 | [05_SORUN_GIDERME.md](05_SORUN_GIDERME.md) | Yaygın hatalar ve çözümleri |

---

## Hızlı Başlangıç

```bash
# Ortamı aktive et
conda activate cad-ai

# Streamlit'i başlat
cd /home/sirac/CAD
streamlit run app.py --server.port 8505
```

Tarayıcıda: **http://localhost:8505**

---

## Proje Özeti

**CAD Analiz Sistemi**, otomotiv metal şekillendirme sektörü için geliştirilmiş bir yapay zeka platformudur.

### Temel Yetenekler

| Yetenek | Açıklama |
|---------|----------|
| **Sınıflandırma** | CAD parçasını otomatik kategorize et |
| **Benzerlik** | Veritabanında benzer parçaları bul |
| **Maliyet** | Ağırlık ve üretim maliyeti tahmin et |
| **Unsur Tanıma** | Delik, büküm, pah tespit et |
| **Onarım Kararı** | "Onar" veya "Hurdaya ayır" öner |

### Desteklenen Formatlar

- STEP (.step, .stp)
- IGES (.iges, .igs)

---

## Teknoloji Yığını

| Katman | Teknoloji |
|--------|-----------|
| CAD Kernel | PythonOCC (OpenCASCADE) |
| Deep Learning | PyTorch + PyTorch Geometric |
| Vector Search | FAISS |
| Web UI | Streamlit |
| API | FastAPI |
| 3D Viz | PyVista |

---

## Sayfa Listesi

| Sayfa | Amaç |
|-------|------|
| Ana Sayfa | Tek parça analizi |
| Benzer Arama | Benzerlik araması |
| Toplu Analiz | Çoklu dosya işleme |
| Model Eğitimi | AI model eğitimi |
| Demo | İnteraktif demo |
| Karşılaştırma | İki parça karşılaştır |
| Veri Yönetimi | Veritabanı yönetimi |
| ℹ Hakkında | Proje bilgileri |
| Endüstriyel Analiz | Tam pipeline |
| Unsur Görselleştirme | 3D feature vurgulama |
| Maliyet Merkezi | Maliyet ve onarım kararı |

---

## Proje Yapısı

```
/home/sirac/CAD/
 app.py # Ana uygulama
 api.py # REST API
 pages/ # Streamlit sayfaları
 src/ # Python modülleri
 data/ # CAD dosyaları
 checkpoints/ # Model ağırlıkları
 index/ # FAISS indeksi
 docs/ # Bu dokümantasyon
```

---

## İletişim

Sorularınız için geliştirici ile iletişime geçin.

---

*Son güncelleme: 2026-01-22*
