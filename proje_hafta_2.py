import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ==========================================
# 1. GERÇEKÇİ VERİ ÜRETİMİ VE CSV KAYDI (NumPy & Pandas)
# ==========================================
np.random.seed(42)

saniye = np.arange(0, 60)
zaman_ekseni = np.linspace(0, 60, 60)

# Bölgelere göre gerçekçi hız profilleri (Şehir İçi, Otoyol, Kavşak)
bolgeler = np.repeat(["Şehir İçi", "Otoyol", "Kavşak"], 20)
hiz_sehir = np.random.normal(loc=50, scale=8, size=20).clip(30, 65)
hiz_otoyol = np.random.normal(loc=95, scale=10, size=20).clip(75, 120)
hiz_kavsak = np.random.normal(loc=28, scale=5, size=20).clip(15, 40)

hiz_kmh = np.concatenate([hiz_sehir, hiz_otoyol, hiz_kavsak])
hiz_ms = hiz_kmh / 3.6  # km/s -> m/s dönüşümü

# Engel mesafesi (metre) - Sensör kopması simülasyonu (NaN)
engel_mesafesi = np.random.uniform(10.0, 95.0, size=60)
engel_mesafesi[[5, 14, 27, 41, 53]] = np.nan

# Ham veriyi CSV olarak kaydet
ham_df = pd.DataFrame({
    "Saniye": saniye,
    "Bolge": bolgeler,
    "Hiz_kmh": np.round(hiz_kmh, 2),
    "Hiz_ms": np.round(hiz_ms, 2),
    "Engel_Mesafesi_m": np.round(engel_mesafesi, 2),
})
ham_df.to_csv("surus_telemetri.csv", index=False, sep=";", encoding="utf-8-sig")
# ==========================================
# 2. VERİ OKUMA, TEMİZLEME VE OTONOM KARAR (Pandas)
# ==========================================
df = pd.read_csv("surus_telemetri.csv", sep=";")

# Kayıp veri yönetimi (fillna)
df["Engel_Mesafesi_m"] = df["Engel_Mesafesi_m"].fillna(
    df["Engel_Mesafesi_m"].mean()
)

# Fizik Formülü ile Durma Mesafesi Hesabı: d = v^2 / (2 * mu * g)
# Kuru asfalt sürtünme katsayısı (mu = 0.75), yerçekimi (g = 9.81)
df["Durma_Mesafesi_m"] = np.round((df["Hiz_ms"] ** 2) / (2 * 0.75 * 9.81), 2)

# Otonom Karar Mekanizması (np.select ile çoklu koşul)
kosullar = [
    df["Engel_Mesafesi_m"] <= df["Durma_Mesafesi_m"],
    df["Engel_Mesafesi_m"] <= df["Durma_Mesafesi_m"] * 1.5,
]
kararlar = ["ACİL FREN", "DİKKAT"]
df["Karar"] = np.select(kosullar, kararlar, default="GÜVENLİ")

print("--- İLK 5 SATIR (iloc ile) ---")
print(df.iloc[:5])

# Filtreleme (loc): Acil fren gerektiren kritik anlar
acil_durumlar = df.loc[df["Karar"] == "ACİL FREN"].sort_values(
    by="Engel_Mesafesi_m"
)
print(f"\nACİL FREN Tetiklenme Sayısı: {len(acil_durumlar)}")
print(
    acil_durumlar[
        ["Saniye", "Bolge", "Hiz_kmh", "Durma_Mesafesi_m", "Engel_Mesafesi_m"]
    ]
)

print("\n--- BÖLGELERE GÖRE ORTALAMA DEĞERLER (groupby) ---")
bolge_ozet = (
    df.groupby("Bolge")[["Hiz_kmh", "Durma_Mesafesi_m", "Engel_Mesafesi_m"]]
    .mean()
    .round(2)
)
print(bolge_ozet)

print("\n--- OTONOM KARAR DAĞILIMI ---")
print(df["Karar"].value_counts())

# ==========================================
# 3. LiDAR MATRİS İŞLEMLERİ (NumPy)
# ==========================================
lidar_matris = np.random.uniform(2.0, 45.0, size=60).reshape(12, 5)
lidar_kalibre = lidar_matris * 0.98

print(
    f"\nLiDAR Matris -> Boyut: {lidar_kalibre.ndim}D, Eleman:"
    f" {lidar_kalibre.size}, Tip: {lidar_kalibre.dtype}"
)

# ==========================================
# 4. GÖRSELLEŞTİRME DASHBOARD'U (Matplotlib)
# ==========================================
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
fig.suptitle(
    "Otonom Araç Sürüş, Fren Analizi ve Karar Sistemi",
    fontsize=15,
    fontweight="bold",
)

# Grafik 1: Zamanla Hız ve Durma Mesafesi Değişimi (plot)
axes[0, 0].plot(
    df["Saniye"], df["Hiz_kmh"], color="#1f77b4", linewidth=2, label="Hız (km/s)"
)
axes[0, 0].plot(
    df["Saniye"],
    df["Durma_Mesafesi_m"],
    color="#d62728",
    linestyle="--",
    label="Durma Mesafesi (m)",
)
axes[0, 0].set_title("Zamana Bağlı Hız ve Gereken Durma Mesafesi")
axes[0, 0].set_xlabel("Saniye")
axes[0, 0].set_ylabel("Değer (km/s | metre)")
axes[0, 0].legend()
axes[0, 0].grid(True, alpha=0.3)

# Grafik 2: Durma Mesafesi vs. Engel Mesafesi (scatter)
renk_haritasi = {"GÜVENLİ": "#2ca02c", "DİKKAT": "#ff7f0e", "ACİL FREN": "#d62728"}
for karar_tipi, renk in renk_haritasi.items():
    alt_kume = df[df["Karar"] == karar_tipi]
    axes[0, 1].scatter(
        alt_kume["Durma_Mesafesi_m"],
        alt_kume["Engel_Mesafesi_m"],
        color=renk,
        label=karar_tipi,
        edgecolors="black",
        s=65,
    )

# Çarpışma sınırı çizgisi (Durma Mesafesi = Engel Mesafesi)
max_val = max(df["Durma_Mesafesi_m"].max(), df["Engel_Mesafesi_m"].max())
axes[0, 1].plot(
    [0, max_val], [0, max_val], color="red", linestyle=":", label="Çarpışma Sınırı"
)
axes[0, 1].set_title("Fren Mesafesi vs. Engel Mesafesi (Karar Dağılımı)")
axes[0, 1].set_xlabel("Gereken Durma Mesafesi (m)")
axes[0, 1].set_ylabel("Ön Engel Mesafesi (m)")
axes[0, 1].legend()
axes[0, 1].grid(True, alpha=0.3)

# Grafik 3: Bölgelere Göre Ortalama Hız (bar)
sirali_bolge = bolge_ozet.loc[["Kavşak", "Şehir İçi", "Otoyol"]]
axes[1, 0].bar(
    sirali_bolge.index,
    sirali_bolge["Hiz_kmh"],
    color=["#2ca02c", "#ff7f0e", "#1f77b4"],
    width=0.5,
)
axes[1, 0].set_title("Sürüş Bölgelerine Göre Ortalama Hız")
axes[1, 0].set_xlabel("Bölge")
axes[1, 0].set_ylabel("Ortalama Hız (km/s)")
axes[1, 0].grid(axis="y", alpha=0.3)

# Grafik 4: LiDAR Sensör Mesafe Dağılımı (hist)
axes[1, 1].hist(
    lidar_kalibre.flatten(),
    bins=10,
    color="#9467bd",
    edgecolor="black",
    alpha=0.8,
)
axes[1, 1].set_title("Kalibre Edilmiş LiDAR Mesafe Histogramı")
axes[1, 1].set_xlabel("Tespit Edilen Mesafe (m)")
axes[1, 1].set_ylabel("Frekans (Ölçüm Sayısı)")
axes[1, 1].grid(axis="y", alpha=0.3)

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.show()