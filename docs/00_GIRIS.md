# 00 - Giriş

## CAD Analiz Sistemi Nedir?

CAD Analiz Sistemi, endüstriyel CAD (Bilgisayar Destekli Tasarım) dosyalarını yapay zeka ve geometrik analiz teknikleriyle işleyen bir platformdur.

### Ana Amaç

CAD B-Rep Geometric Learning için geliştirilen bu sistem, otomotiv parçalarının:

1. **Otomatik Sınıflandırılması** - Parça tipini belirle (braket, silindir, vb.)
2. **Benzerlik Araması** - Veritabanında benzer parçaları bul
3. **Maliyet Tahmini** - Ağırlık ve üretim maliyetini hesapla
4. **Onarım Kararı** - "Onar" veya "Hurdaya ayır" kararını ver
5. **3D Görselleştirme** - Hataları model üzerinde göster

---

## Ne Sorun Çözüyor?

### Endüstriyel Problem

Otomotiv metal şekillendirme sektöründe:

- **%44** hurda/verim kaybı oranı (endüstri ortalaması)
- **HRC fiyatları** sürekli dalgalanıyor ($580/ton)
- **Manuel analiz** saatler sürüyor
- **Mühendislik bilgisi** emekli uzmanlarla kayboluyor

### Çözüm

Bu sistem:

- **Saniyeler içinde** parça analizi yapar
- **Otomatik** maliyet hesabı çıkarır
- **Görsel** hata tespiti sağlar
- **Kurumsal hafıza** olarak çalışır

---

## Temel Teknolojiler

| Teknoloji | Kullanım Alanı |
|-----------|----------------|
| **PythonOCC** | CAD dosya okuma (OpenCASCADE) |
| **PyTorch** | Derin öğrenme modeli |
| **PyTorch Geometric** | Graf sinir ağları (GNN) |
| **FAISS** | Vektör benzerlik arama |
| **Streamlit** | Web arayüzü |
| **FastAPI** | REST API |
| **PyVista** | 3D görselleştirme |

---

## Sistem Yetenekleri

### 1. CAD Dosya Desteği

| Format | Uzantılar | Açıklama |
|--------|-----------|----------|
| STEP | `.step`, `.stp` | ISO 10303-21 standardı |
| IGES | `.iges`, `.igs` | Eski ama yaygın format |

### 2. Analiz Tipleri

```

 CAD Dosyası





 Geometri Maliyet Unsur
 Analizi Tahmini Tanıma




 Sınıflan- ₺/kg Delik
 dırma Hesap Büküm

```

### 3. Çıktılar

- **Sınıflandırma:** "Bu parça bir L-bracket" (%95 güven)
- **Benzerlik:** "Veritabanında 5 benzer parça bulundu"
- **Maliyet:** "Ağırlık: 2.5kg, Tahmini: ₺47.50"
- **Onarım:** "Bu parçayı hurdaya ayırın (onarım maliyeti yüksek)"
- **Görselleştirme:** 3D model üzerinde kırmızı vurgulu hatalar

---

## Hedef Kullanıcılar

| Kullanıcı | Kullanım Senaryosu |
|-----------|-------------------|
| **Mühendis** | Parça analizi ve benzerlik arama |
| **Kalite Kontrolcü** | Hata tespiti ve görselleştirme |
| **Maliyet Analisti** | Üretim maliyet tahmini |
| **Üretim Yöneticisi** | Onarım vs hurda kararı |
| **IT Ekibi** | API entegrasyonu |

---

## Proje Yapısı (Genel Bakış)

```
/home/sirac/CAD/
 app.py # Ana Streamlit uygulaması
 api.py # FastAPI REST API
 pages/ # Streamlit sayfaları (10 adet)
 src/ # Python modülleri (14 adet)
 step_reader.py # CAD okuyucu
 feature_extractor.py # Özellik çıkarma
 models/ # AI modelleri
 ...
 data/training/ # Eğitim verileri (55 parça)
 checkpoints/ # Eğitilmiş model
 index/ # FAISS vektör indeksi
 docs/ # Bu dokümantasyon
```

---

## Hızlı Başlangıç

Sistemi başlatmak için:

```bash
# Terminal aç
cd /home/sirac/CAD
conda activate cad-ai
streamlit run app.py --server.port 8505
```

Tarayıcıda: http://localhost:8505

---

## Sonraki Adım

Kurulum ve sistem gereksinimleri için: [01_KURULUM.md](01_KURULUM.md)
