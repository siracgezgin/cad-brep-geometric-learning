# Veri Klasörü

Bu projenin gerçek CAD veri seti **büyük boyutludur** (gigabaytlar mertebesinde STEP/STP
dosyaları) ve **bu repoya dahil edilmemiştir.**

## Neden repoda yok?

- Veri seti çok büyük; Git ile sürümlemek pratik değildir.
- Binary CAD dosyaları depo geçmişini gereksiz şişirir.
- Üretim/üretim öncesi parça verisi harici/güvenli bir depoda tutulmalıdır.

## Örnek veriler nerede?

Yalnızca küçük, temsili örnek CAD dosyaları repo içinde tutulur:

```
examples/sample_cad/
```

Bu örnekler sentetik geometrik primitiflerdir (silindir, koni, küre, torus vb.) ve
boru hattını / kodu denemek için yeterlidir.

## Gerçek veri nasıl sağlanır?

Gerçek CAD veri seti **harici disk, bulut depolama (ör. Drive) veya kurum içi
depolama** üzerinde tutulmalı ve çalışma anında bu `data/` klasörüne yerleştirilmelidir.
`.gitignore` yapılandırması, `data/` altındaki tüm içeriği (bu README hariç) Git dışında
tutacak şekilde ayarlanmıştır.

Beklenen yerleşim örneği:

```
data/
├── README.md          # bu dosya (repoda)
├── training/          # eğitim STEP dosyaları (repoda değil)
└── <proje_verisi>/    # ham CAD dosyaları (repoda değil)
```
