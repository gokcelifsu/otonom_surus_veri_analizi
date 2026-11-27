# 🚗 Otonom Araç Sürüş, Fren Analizi ve Sensör Telemetri Sistemi

Bu proje, **Veri Ön İşleme** haftası kapsamında **NumPy**, **Pandas** ve **Matplotlib** kütüphaneleri kullanılarak geliştirilmiş bir otonom araç telemetri ve güvenlik analiz sistemidir.

Proje; otonom bir aracın farklı sürüş bölgelerindeki (**Şehir İçi, Otoyol, Kavşak**) hız verilerini, ön engel mesafelerini, fizik tabanlı durma mesafesi hesaplamalarını ve LiDAR sensör ölçümlerini simüle ederek analiz eder.

---

## 🎯 Projenin Amacı ve Kapsamı

* **Sentetik Telemetri Üretimi (NumPy):** Farklı yol koşullarına uygun gerçekçi hız profilleri, zaman dizileri ve 360 derecelik LiDAR tarama matrisleri oluşturulur.
* **Veri Ön İşleme ve Temizleme (Pandas):** Sensör kopmalarından kaynaklanan eksik veriler (`NaN`) istatistiksel yöntemlerle doldurulur, kritik durumlar filtrelenir ve bölgelere göre gruplandırılır.
* **Fizik Tabanlı Karar Mekanizması:** Aracın anlık hızına göre durma mesafesi hesaplanır ve önündeki engel mesafesiyle kıyaslanarak otonom karar üretilir (`ACİL FREN`, `DİKKAT`, `GÜVENLİ`).
* **Çok Panelli Görselleştirme (Matplotlib):** Tüm analiz sonuçları 4 farklı grafik türüyle tek bir dashboard ekranında sunulur.

---

## 🛠️ Kullanılan Teknolojiler ve Fonksiyonlar

| Kütüphane | Kullanılan Temel Fonksiyon ve Yöntemler |
| :--- | :--- |
| **NumPy** | `ndarray`, `arange`, `linspace`, `reshape`, `ndim`, `size`, `dtype`, `select`, matris ve vektör işlemleri |
| **Pandas** | `DataFrame`, `to_csv`, `read_csv`, `iloc`, `loc`, `fillna`, `sort_values`, `groupby`, `value_counts` |
| **Matplotlib** | `subplots` (Figure & Axes), `plot`, `scatter`, `bar`, `hist`, `legend`, `grid`, `tight_layout` |

---

## 📐 Kullanılan Fizik ve Karar Mantığı

1. **Durma Mesafesi Hesabı:**
   Aracın o anki hızında ($v$, m/s) kuru asfalt koşullarında ($\mu = 0.75$, $g = 9.81\text{ m/s}^2$) tamamen durabilmesi için gereken minimum mesafe hesaplanır:
   $$d_{\text{durma}} = \frac{v^2}{2 \cdot \mu \cdot g}$$

2. **Otonom Karar Kuralları:**
   * **`ACİL FREN`:** Engel Mesafesi $\le$ Durma Mesafesi
   * **`DİKKAT`:** Engel Mesafesi $\le$ Durma Mesafesi $\times 1.5$
   * **`GÜVENLİ`:** Engel Mesafesi $>$ Durma Mesafesi $\times 1.5$

---

## 📂 Proje Dosya Yapısı

```text
otonom-arac-telemetri-analizi/
├── proje_hafta_2.py       # Veri üretimi, analiz ve görselleştirme kodları
├── surus_telemetri.csv    # Simüle edilen 60 saniyelik ham sürüş veri seti
└── README.md              # Proje dokümantasyonu
