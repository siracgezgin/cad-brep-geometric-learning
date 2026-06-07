# CAD Analiz Sistemi - Kullanım Kılavuzu

Bu klasör, CAD Analiz Sistemi'nin kapsamlı kullanım belgelerini içerir.

## İçindekiler

| No | Belge | Açıklama |
|----|-------|----------|
| 00 | [Giriş ve Genel Bakış](00_GIRIS.md) | Proje nedir, ne için kullanılır |
| 01 | [Sistem Gereksinimleri](01_GEREKSINIMLER.md) | Donanım, yazılım ve kurulum |
| 02 | [Mimari ve Teknolojiler](02_MIMARI.md) | Sistem yapısı ve kullanılan teknolojiler |
| 03 | [Veri Yapısı](03_VERI_YAPISI.md) | CAD dosyaları, eğitim verileri, modeller |
| 04 | [Web Arayüzü (Streamlit)](04_STREAMLIT.md) | Tüm sayfaların detaylı kullanımı |
| 05 | [AI Modeli (BRepGNN)](05_AI_MODEL.md) | Yapay zeka modeli ve eğitimi |
| 06 | [Benzerlik Arama (FAISS)](06_FAISS.md) | Parça benzerlik sistemi |
| 07 | [API Kullanımı](07_API.md) | REST API endpoints ve entegrasyon |
| 08 | [Eğitim ve Model Güncelleme](08_EGITIM.md) | Yeni verilerle model eğitimi |
| 09 | [Sorun Giderme](09_SORUN_GIDERME.md) | Yaygın hatalar ve çözümleri |
| 10 | [Geliştirici Rehberi](10_GELISTIRICI.md) | Kod yapısı ve katkıda bulunma |

## Hızlı Başlangıç

```bash
# Ortamı aktive et
conda activate cad-ai

# Web arayüzünü başlat
cd /home/sirac/CAD
streamlit run app.py --server.port 8505

# Tarayıcıda aç
# http://localhost:8505
```

## İletişim

- **Proje:** CAD Analiz Sistemi
- **Departman:** ARGE / Core Engineering
- **Tarih:** 2026
