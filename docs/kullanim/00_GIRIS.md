# 00 - Giriş ve Genel Bakış

## Proje Nedir?

**CAD Analiz Sistemi**, otomotiv koltuk parçalarının CAD (Bilgisayar Destekli Tasarım) dosyalarını yapay zeka ile analiz eden bir platformdur.

### Temel Amaç

ARGE departmanı için geliştirilen bu sistem:

1. **CAD dosyalarını otomatik sınıflandırır** - Parça tipini belirler (spring, fastener, damper, vb.)
2. **Benzer parçaları bulur** - Veritabanındaki benzer geometrileri tespit eder
3. **Mühendislik unsurlarını tanır** - Delik, büküm, montaj noktası gibi
4. **Maliyet tahmini yapar** - Geometrik özelliklere göre yaklaşık maliyet
5. **Raporlar üretir** - Analiz sonuçlarını dışa aktarır

---

## Kullanım Alanları

### 1. Parça Sınıflandırma
Yeni bir CAD dosyası geldiğinde, sistem parçanın hangi kategoriye ait olduğunu tahmin eder:

- `spring` - Yay ve kilit parçaları
- `fastener` - Cıvata, vida, pim
- `damper` - Sönümleyici ve ring
- `plastic_bushing` - Plastik burçlar
- `foam` - Köpük parçalar
- `cover` - Kılıf ve örtü

### 2. Benzer Parça Arama
Tasarımcı bir parça üzerinde çalışırken:
- "Bu parçaya benzer mevcut parça var mı?"
- "Bunu daha önce tasarlamış mıydık?"
- "Standart parça kullanabilir miyiz?"

### 3. Kalite Kontrol
Üretim öncesi geometri kontrolü:
- Geometri onarımı (boşluk, çatlak düzeltme)
- Unsur analizi (doğru delik çapları mı?)
- Yüzey tipi dağılımı

### 4. Maliyet Analizi
Erken aşama maliyet tahmini:
- Hacim ve ağırlık hesabı
- Malzeme maliyeti
- Karmaşıklık faktörü

---

## Sistem Özellikleri

| Özellik | Açıklama |
|---------|----------|
| **CAD Formatları** | STEP (.stp, .step), IGES (.igs, .iges) |
| **AI Modeli** | BRepGNN (Graph Neural Network) |
| **Doğruluk** | %58+ (5 sınıf, eğitim devam ediyor) |
| **Benzerlik** | %99+ uyumlu parça tespiti |
| **Web Arayüzü** | Streamlit (çok sayfalı) |
| **API** | REST (FastAPI) |
| **Veritabanı** | FAISS (vektör indeksi) |

---

## Temel Bileşenler

```

 CAD Analiz Sistemi



 STEP B-Rep GNN
 Dosya Parser Model




 Rapor Analiz Tahmin
 Üretici Sonucu Engine



```

---

## Hedef Kullanıcılar

1. **Tasarım Mühendisleri** - Parça analizi ve benzerlik araması
2. **Kalite Mühendisleri** - Geometri kontrolü ve raporlama
3. **Maliyet Analistleri** - Erken aşama maliyet tahmini
4. **ARGE Yöneticileri** - Genel bakış ve raporlar

---

## Proje Durumu

| Faz | Durum | Açıklama |
|-----|-------|----------|
| Altyapı | Tamamlandı | PythonOCC, PyTorch, Streamlit |
| Veri Hazırlık | Tamamlandı | 675 FGEN2 dosyası kategorize |
| Model Eğitimi | Tamamlandı | %58.33 doğruluk (5 sınıf) |
| Web Arayüzü | Tamamlandı | 11 sayfa, tüm özellikler |
| API | Tamamlandı | FastAPI REST endpoints |
| Dokümantasyon | Devam ediyor | Bu kılavuz |

---

## Sonraki: [01 - Sistem Gereksinimleri](01_GEREKSINIMLER.md)
