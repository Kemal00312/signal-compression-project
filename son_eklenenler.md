Proje Mimarisi
signalprojelast/
├── compression_gui.py          ← Ana GUI (CustomTkinter) — tüm özellikler burada
├── huffman_codec.py            ← Emir'in Huffman modülü (per-band entropy coding)
├── jpeg_jpeg2000_stage1.py     ← Aşama 1: DWT + görüntü ön işleme
├── stages/                     ← Kemal'in pipeline modülleri
│   ├── stage1_preprocessing.py     — Görüntü yükleme ve DWT
│   ├── stage2_quantization.py      — Uniform ve scalar kuantalama
│   ├── stage3_huffman_coding.py    — Huffman encoder/decoder
│   ├── stage4_bitstream.py         — JXC bitstream formatı
│   ├── stage5_decoder.py           — Decoder ve yeniden oluşturma
│   ├── stage6_metrics.py           — PSNR, SSIM, MSE, BPP hesabı
│   ├── stage_dct_transform.py      — DCT (JPEG) pipeline
│   └── stage_lossless.py           — Lossless (zlib) pipeline
├── core/                       ← Kemal'in yardımcı modülleri
│   ├── config.py                   — Merkezi konfigürasyon
│   ├── rate_distortion.py          — R-D analizi ve bit tahsisi
│   ├── image_type_comparison.py    — Görüntü türü karşılaştırması
│   ├── image_classifier.py         — Doğal/Sentetik/Hibrit sınıflandırıcı
│   ├── compression_modes.py        — Sıkıştırma modu yönetimi
│   ├── input_validation.py         — Girdi doğrulama
│   ├── logging_config.py           — Log sistemi
│   └── utils.py                    — Yardımcı fonksiyonlar
├── tests/                      ← Otomatik test sistemi
│   ├── conftest.py                 — Ortak test fixture'ları
│   ├── unit/                       — Birim testler
│   │   ├── test_huffman_roundtrip.py
│   │   ├── test_bitstream_packager.py
│   │   ├── test_metrics_calculator.py
│   │   └── test_input_validation.py
│   └── integration/                — Entegrasyon testleri
│       └── test_end_to_end_pipeline.py
├── beni_oku.md                 ← Kemal'in Aşama 1 dokümantasyonu
├── beni_oku_huffman.md         ← Emir'in Aşama 4 dokümantasyonu
├── test_proje.py               ← Emir'in 26 otomatik testi
├── requirements.txt            ← Üretim bağımlılıkları
├── requirements-dev.txt        ← Test bağımlılıkları (pytest)
├── pytest.ini                  ← Test konfigürasyonu
└── Parmak_izi.png, akcigerfilm.jfif, akcigerfilm2.jfif  ← Test görüntüleri

Katkı Dağılımı
Kemal ÖZDOMURCUK — Pipeline Mimarisi ve Ana GUI
Projenin temel altyapısını oluşturdu. stages/ ve core/ altındaki tüm modüller Kemal'e aittir.
Yaptıkları:

Aşama 1–6 pipeline'ı (preprocessing → DWT → kuantalama → Huffman → bitstream → decoder → metrikler)
DCT (JPEG) pipeline'ı — 8×8 blok tabanlı dönüşüm
Lossless pipeline — zlib/DEFLATE tabanlı kayıpsız sıkıştırma
Rate-Distortion analizi — kalite vs bitrate eğrisi
Görüntü türü karşılaştırması — Doğal/Sentetik/Hibrit
JXC özel dosya formatı — sıkıştırılmış çıktı
Ana GUI tasarımı (Tkinter tabanlı — hocanın gördüğü UI)
beni_oku.md — Aşama 1 teknik dokümantasyonu
Test altyapısı: pytest.ini, tests/ klasörü, birim ve entegrasyon testleri


Hüseyin Emir MACİT — Entropy Coding (Huffman) Modülü
SRS'deki FR-15'ten FR-20'ye kadar tüm entropy coding gereksinimlerini karşılayan huffman_codec.py modülünü sıfırdan yazdı.
Yaptıkları:

Per-band Huffman kodlama — Her DWT bandı (LL, HL, LH, HH) için ayrı Huffman ağacı

LL bandı: Geniş değer aralığı, yüksek entropi → ayrı optimizasyon
HH bandı: Değerlerin büyük kısmı sıfır, düşük entropi → çok yüksek tasarruf
Tek ağaç kullanan standart Huffman'dan daha verimli sıkıştırma


Shannon entropi hesabı — Teorik minimum bit/sembol değeri
Metadata saklama — Decode için kod tablosu serialize/deserialize
Gerçek bitstream boyutu — GUI metrik tablosuna KB cinsinden gerçek değer
GUI entegrasyonu — Huffman boyutu metrik satırı, DWT alt bant thumbnail'ları, histogramlar
Kemal'in stage3'üne encode_per_band() metodunu entegre etti
beni_oku_huffman.md — Aşama 4 teknik dokümantasyonu
test_proje.py — 26 otomatik test (26/26 geçti)

Karşılanan SRS gereksinimleri:
GereksinimAçıklamaKarşılandığı YerFR-15Optimum bit tahsisiCoeffsBandEncoder — bant başına ayrı codecFR-16Rate-distortion optimizasyonucompression_stats — entropy vs. code lengthFR-17Sembol frekansına dayalı kodlama_build_tree — Counter + heapqFR-18Değişken uzunluklu kodlamaencode / decode — bitstream üretimiFR-19Encoding metadata saklamaget_metadata / load_metadataFR-20Doğru decode işlemidecode — reverse_table ile sembol çözme

Neslihan YILDIZ / Betül KILIÇ / Danya ÖZDİL / Erdem Tarık GÖKTOLGA
Kemal'in sinyal_proje modüllerinin compression_gui.py'e entegrasyonu ve aşağıdaki özelliklerin bağlanması:

Lossless mod — GUI'ye "Lossless (Kayıpsız)" seçeneği eklendi
R-D Analizi butonu — Matplotlib grafik penceresi
Tür Testi butonu — Doğal/Sentetik/Hibrit karşılaştırma popup'ı
Katmanları Gör butonu — DWT bantlarını ayrı pencerede görselleştirme
İşlem Geçmişi — Son 10 işlemin kaydı (saat, yöntem, PSNR, Huffman)
Kalite göstergesi — PSNR'a göre iyi/orta/düşük etiketleme


Çalışan Özellikler
ÖzellikAçıklamaSRSJPEG (DCT)OpenCV + 8×8 blok DCT sıkıştırmaFR-8, FR-9JPEG2000-benzeri (DWT)Haar/db4 dalgacık + per-band HuffmanFR-5, FR-17, FR-18KarşılaştırJPEG vs JPEG2000 yan yana metrikleriFR-10Losslesszlib kayıpsız — parmak izi/medikalFR-14DWT Alt BantlarıLL, HL, LH, HH thumbnail görselleştirmeFR-7HistogramlarKatsayı dağılımı grafikleriFR-7👁 Katmanları GörBantları ayrı matplotlib penceresinde gösterFR-7📈 R-D AnaliziKalite-bitrate eğrisi grafiğiFR-16🔬 Tür TestiDoğal/Sentetik/Hibrit karşılaştırma raporuFR-35📊 Metrik TablosuPSNR, MSE, Sıkıştırma kazancı, Huffman boyutuFR-30, FR-31, FR-32İşlem GeçmişiSon 10 işlem kaydı—

Çalıştırma
bash# Bağımlılıkları yükle
pip install -r requirements.txt

# GUI'yi başlat
python compression_gui.py

# Otomatik testleri çalıştır (Emir'in testleri)
python test_proje.py

# Pytest testleri (Kemal'in testleri)
pip install -r requirements-dev.txt
pytest -q

Test Sonuçları
Emir'in test_proje.py:
26/26 test geçti ✅
- Kütüphane kontrolleri        ✅
- Modül import testleri        ✅
- ImagePreprocessor testleri   ✅
- DWTTransformer testleri      ✅
- Kuantalama testleri          ✅
- HuffmanCodec testleri        ✅
- CoeffsBandEncoder testleri   ✅
- Tam pipeline testleri        ✅
Rate-Distortion Sonuçları (Lena 512×512):
YöntemStepPSNRHuffmanTasarrufDWT Haar255 dB189 KB%63DWT Haar843 dB108 KB%79DWT Haar2036 dB72 KB%86

R-D Analiz Sonuçları - Detaylı Açıklama

Görüntü Türü Karşılaştırma Tablosu Her Metodun Performansını Gösterir

**Tablo Sütunları:**
| Sütun | Açıklama | Hesaplandığı Yer |
|-------|----------|-----------------|
| **Tür** | Görüntü tipi: `natural` (doğal/fotoğraf) veya `synthetic` (yapay/çizim) | core/image_classifier.py |
| **Yöntem** | Sıkıştırma metodu: `DCT` (JPEG), `DWT` (JPEG2000), `Lossless` (kayıpsız) | stages/ modülleri |
| **PSNR** | Peak Signal-to-Noise Ratio — kalite metriği (dB cinsinden) | stages/stage6_metrics.py |
| **SSIM** | Structural Similarity Index — yapısal benzerlik (0-1 arası) | stages/stage6_metrics.py |

---

**PSNR (Decibel cinsinden) — Kalite Değerlendirmesi:**
| PSNR Değeri | Kalite Seviyesi | Görsel Sonuç |
|-------------|-----------------|-------------|
| **∞ (inf)** | 🟢 **Mükemmel** | Lossless — hatasız sıkıştırma, özgün ile bit-bit aynı |
| **40+ dB** | 🟢 **Çok İyi** | Gözle fark edilmeyen kalite kaybı |
| **30-40 dB** | 🟢 **İyi** | Hafif kalite kaybı, kabul edilebilir |
| **20-30 dB** | 🟡 **Kabul Edilebilir** | Görünür ancak tolere edilebilir artifacts |
| **< 20 dB** | 🔴 **Kötü** | Ciddi kalite kaybı, kullanılmaz |

---

**SSIM (Yapısal Benzerlik) — İnsan Algısı Tabanlı Ölçü:**
| SSIM Değeri | Kalite Seviyesi | Görsel Sonuç |
|-------------|-----------------|-------------|
| **1.0** | 🟢 **Mükemmel** | Özgün ile tamamen aynı (Lossless) |
| **0.95-1.0** | 🟢 **Mükemmel** | Gözle fark edilmez |
| **0.85-0.95** | 🟢 **Çok İyi** | Çok hafif fark, yüksek kalite |
| **0.75-0.85** | 🟢 **İyi** | Hafif fark, iyi kalite |
| **0.65-0.75** | 🟡 **Orta** | Görünür fark |
| **< 0.65** | 🔴 **Kötü** | Ciddi kalite kaybı |

---

**Tablo Analizi: Her Metod Hangi Değerleri Veriyor?**

### **Natural Görüntüler (Fotoğraflar) İçin:**

| Metod | PSNR Aralığı | SSIM Aralığı | Yorum |
|-------|------------|-------------|-------|
| **DWT** | 23.3 - 36.2 dB | 0.736 - 0.985 | Orta-iyi — sentetik için daha uygun |
| **DCT** | 25.4 - 42.4 dB | 0.874 - 0.986 | 🏆 **En İyi** — Natural fotoğraflar için ideal |
| **Lossless** | ∞ dB | 1.000 | Mükemmel ama düşük sıkıştırma oranı |

**Sonuç:** DCT (JPEG), doğal fotoğraflar için en iyi yöntemi. Düşük kalitelerde bile SSIM 0.874+ tutuyor.

### **Synthetic Görüntüler (Çizimler/Grafikler) İçin:**

| Metod | PSNR Aralığı | SSIM Aralığı | Yorum |
|-------|------------|-------------|-------|
| **DWT** | 26.4 - 41.5 dB | 0.861 - 0.995 | 🏆 **En İyi** — keskin kenarları korur |
| **DCT** | 36.1 - 38.7 dB | 0.984 - 0.991 | İyi ama dar aralık — parametrize edilmiş |
| **Lossless** | ∞ dB | 1.000 | Mükemmel ama sıkıştırma oranı çok düşük |

**Sonuç:** DWT (JPEG2000), sentetik görüntülerin keskin kenarlarını koruduğu için synthetic için tercih edilir.

---

**Neden Aynı Yöntemde Farklı PSNR/SSIM Değerleri Var?**

Tablodaki her satır **farklı kalite seviyesinde** (Q=10, 30, 50, 70, 90) yapılmış testleri temsil eder:

- **Q=10 (Düşük kalite):** Max sıkıştırma → PSNR/SSIM düşük
- **Q=50 (Orta kalite):** Dengeli → PSNR/SSIM orta
- **Q=90 (Yüksek kalite):** Min sıkıştırma → PSNR/SSIM yüksek

**Kod örneği** (core/rate_distortion.py):
```python
for quality in [10, 30, 50, 70, 90]:  # Farklı kalite seviyeleri
    bitrate, psnr, ssim = self._compute_rd_point(image, method, quality)
    rd_points.append((bitrate, psnr, ssim, quality))
    # → Aynı metod ama farklı Q değerleri = farklı PSNR/SSIM
```

Bu noktaları grafik olarak birleştirince **Rate-Distortion eğrisi** çıkıyor:
- **X-ekseni:** Bitrate (sıkıştırma oranı)
- **Y-ekseni:** PSNR/SSIM (kalite)
- **Eğri:** Kalite-bitrate tradeoff'ı gösterir

---

**Notlar (Sonraki Geliştirmeler İçin)

Gerçek JPEG2000 standardı Huffman yerine EBCOT (aritmetik kodlama) kullanır. Bu proje "inspired by JPEG2000" olup eğitim amaçlıdır.
Bozuk .jxc dosyaları için negatif testler eklenebilir.
CI/CD pipeline eklenirse pytest -q doğrudan kullanılabilir.