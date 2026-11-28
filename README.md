# Sistem Pakar Diagnosis Kerusakan PC

Aplikasi sistem pakar berbasis aturan (rule-based) untuk **mendiagnosis kerusakan komputer/PC desktop** dari gejala yang dialami pengguna. Aplikasi menyimpulkan dugaan kerusakan beserta **tingkat keyakinan (Certainty Factor)**, jejak aturan yang aktif, dan langkah penanganan.

| | |
|---|---|
| **Nama** | **Dika Rahmat Fadillah** |
| **NIM** | **241011400525** |
| **Mata Kuliah** | Sistem Pakar |
| **Domain** | Troubleshooting hardware & software PC |
| **Metode** | Forward Chaining + Certainty Factor (MYCIN) |

> **Catatan keselamatan:** hasil aplikasi ini hanya **dugaan awal (edukatif)** dan bukan pengganti teknisi profesional. Selalu matikan dan cabut kabel listrik PC sebelum membuka casing.

---

## 1. Struktur Proyek

```
sistem-pakar-diagnosis-pc/
├── README.md                    # Dokumentasi utama (file ini)
├── knowledge_base/              # Basis pengetahuan (terpisah dari kode)
│   ├── symptoms.json            # Daftar gejala (G01-G16)
│   ├── diagnoses.json           # Daftar kerusakan (K01-K09) + saran penanganan
│   └── rules.json               # Fakta antara (I01-I03) + aturan IF-THEN (R01-R26)
├── engine/                      # Mesin inferensi & penjelasan
│   ├── knowledge_loader.py      # Memuat + memvalidasi basis pengetahuan
│   ├── inference_engine.py      # Forward chaining + Certainty Factor
│   └── explanation.py           # Fitur penjelasan hasil
├── app/
│   └── main.py                  # Antarmuka CLI
└── tests/
    ├── test_cases.json          # Data uji
    └── run_tests.py             # Pelaksana skenario uji
```

Pemisahan tanggung jawab: **data** (`knowledge_base/`), **penalaran** (`engine/`), dan **antarmuka** (`app/`) berada di modul yang berbeda. Menambah gejala atau aturan cukup dengan mengedit file JSON, tanpa mengubah kode.

## 2. Teknologi & Cara Menjalankan

**Prasyarat:** Python 3.8 atau lebih baru. Tidak ada library tambahan (hanya *standard library*).

```bash
# 1. Masuk ke folder proyek
cd sistem-pakar-diagnosis-pc

# 2. Cek versi Python
python --version

# 3a. Mode interaktif (aplikasi menanyakan gejala satu per satu)
python -m app.main

# 3b. Mode langsung (tanpa tanya jawab)
python -m app.main --facts "G01=0.8,G13=1.0"

# 3c. Melihat daftar kode gejala
python -m app.main --list-symptoms

# 4. Menjalankan skenario uji
python -m tests.run_tests
```

> Jalankan semua perintah dari **folder root proyek**. Di Linux/macOS gunakan `python3` bila `python` belum tersedia.

Opsi lain: `--no-trace` menyembunyikan jejak aturan aktif.

**Skala keyakinan pengguna (mode interaktif):**

| Pilihan | Arti | Nilai CF |
|:-------:|------|:--------:|
| 0 (atau Enter) | Tidak | 0.0 |
| 1 | Sedikit yakin | 0.4 |
| 2 | Cukup yakin | 0.6 |
| 3 | Yakin | 0.8 |
| 4 | Sangat yakin | 1.0 |

## 3. Basis Pengetahuan (Knowledge Base)

### 3.1 Sumber Rujukan

Pengetahuan disusun dari praktik umum troubleshooting PC dan dokumentasi teknis berikut. Aturan dan bobot CF merupakan **penilaian pakar/penyusun** yang disesuaikan dengan sumber:

1. Buku manual motherboard dan dokumentasi *beep code* BIOS dari vendor (AMI / Award / Phoenix) untuk gejala POST dan bunyi beep.
2. Dokumentasi resmi produsen komponen (PSU, RAM, storage, GPU) mengenai gejala kerusakan dan cara pengujiannya.
3. Shortliffe, E. H. & Buchanan, B. G. (1975). *A model of inexact reasoning in medicine*. Mathematical Biosciences, 23, 351-379. (Dasar Certainty Factor.)
4. Russell, S. & Norvig, P. *Artificial Intelligence: A Modern Approach*. (Dasar forward chaining.)

### 3.2 Daftar Gejala (Fakta Masukan)

| Kode | Gejala |
|------|--------|
| G01 | PC tidak menyala sama sekali (tidak ada lampu, tidak ada kipas berputar) |
| G02 | Kipas berputar sebentar lalu PC langsung mati |
| G03 | Lampu power menyala dan kipas berputar, tetapi layar blank |
| G04 | Terdengar bunyi beep berulang saat PC dinyalakan |
| G05 | Tidak ada bunyi beep sama sekali saat PC dinyalakan |
| G06 | PC sering restart atau mati sendiri saat digunakan |
| G07 | PC berjalan sangat lambat (lemot) |
| G08 | Muncul layar biru (Blue Screen / BSOD) |
| G09 | Terdengar bunyi klik atau gerinda dari harddisk |
| G10 | Muncul pesan 'No bootable device' atau 'Operating system not found' |
| G11 | Kipas sangat berisik dan casing/prosesor terasa sangat panas |
| G12 | Muncul garis, bintik, atau warna aneh (artefak) pada layar |
| G13 | Tercium bau gosong dari dalam casing |
| G14 | Membuka atau menyalin file sangat lama dan sering freeze |
| G15 | Kapasitas penyimpanan (drive C) hampir penuh |
| G16 | Monitor menampilkan pesan 'No Signal' |

### 3.3 Daftar Kerusakan (Kesimpulan)

| Kode | Kerusakan | Deskripsi |
|------|-----------|-----------|
| K01 | Power Supply (PSU) bermasalah | Catu daya tidak mampu memberi tegangan stabil ke komponen. |
| K02 | RAM bermasalah | Modul memori longgar, kotor, atau rusak sehingga PC gagal POST atau crash. |
| K03 | Harddisk / SSD bermasalah | Media penyimpanan rusak atau memiliki bad sector sehingga boot dan akses file gagal. |
| K04 | Overheating (pendinginan tidak optimal) | Suhu komponen terlalu tinggi sehingga sistem lambat atau mati otomatis. |
| K05 | VGA / GPU bermasalah | Kartu grafis atau drivernya bermasalah sehingga tampilan rusak. |
| K06 | Motherboard bermasalah | Papan induk mengalami kerusakan sehingga PC gagal melewati POST. |
| K07 | Sistem operasi korup / terinfeksi malware | File sistem rusak atau ada malware sehingga PC lambat dan crash. |
| K08 | Kabel video / monitor bermasalah | Sinyal video tidak sampai ke monitor meskipun PC menyala. |
| K09 | Kapasitas penyimpanan hampir penuh | Drive sistem penuh sehingga PC melambat. |

### 3.4 Fakta Antara (Turunan)

Fakta ini tidak ditanyakan ke pengguna, tetapi **disimpulkan** oleh aturan dan dipakai aturan lain (inilah yang membuat forward chaining berlangsung bertahap).

| Kode | Fakta Antara |
|------|--------------|
| I01 | Daya listrik tidak sampai ke komponen utama |
| I02 | PC gagal melewati tahap POST (booting awal) |
| I03 | Terindikasi panas berlebih pada sistem |

### 3.5 Aturan IF-THEN

| ID | IF (premis) | THEN (konklusi) | CF Pakar |
|----|-------------|-----------------|:--------:|
| R01 | G01 (PC tidak menyala sama sekali (tidak ada lampu, tidak ada kipas berputar)) | I01 (Daya listrik tidak sampai ke komponen utama) | 0.90 |
| R02 | G03 (Lampu power menyala dan kipas berputar, tetapi layar blank) AND G05 (Tidak ada bunyi beep sama sekali saat PC dinyalakan) | I02 (PC gagal melewati tahap POST (booting awal)) | 0.80 |
| R03 | G04 (Terdengar bunyi beep berulang saat PC dinyalakan) | I02 (PC gagal melewati tahap POST (booting awal)) | 0.90 |
| R04 | G11 (Kipas sangat berisik dan casing/prosesor terasa sangat panas) AND G06 (PC sering restart atau mati sendiri saat digunakan) | I03 (Terindikasi panas berlebih pada sistem) | 0.80 |
| R05 | I01 (Daya listrik tidak sampai ke komponen utama) AND G13 (Tercium bau gosong dari dalam casing) | K01 (Power Supply (PSU) bermasalah) | 0.90 |
| R06 | I01 (Daya listrik tidak sampai ke komponen utama) | K01 (Power Supply (PSU) bermasalah) | 0.60 |
| R07 | G02 (Kipas berputar sebentar lalu PC langsung mati) | K01 (Power Supply (PSU) bermasalah) | 0.70 |
| R08 | I02 (PC gagal melewati tahap POST (booting awal)) AND G04 (Terdengar bunyi beep berulang saat PC dinyalakan) | K02 (RAM bermasalah) | 0.80 |
| R09 | I02 (PC gagal melewati tahap POST (booting awal)) AND G05 (Tidak ada bunyi beep sama sekali saat PC dinyalakan) | K06 (Motherboard bermasalah) | 0.40 |
| R10 | I02 (PC gagal melewati tahap POST (booting awal)) AND G03 (Lampu power menyala dan kipas berputar, tetapi layar blank) | K02 (RAM bermasalah) | 0.50 |
| R11 | G08 (Muncul layar biru (Blue Screen / BSOD)) AND G06 (PC sering restart atau mati sendiri saat digunakan) | K02 (RAM bermasalah) | 0.60 |
| R12 | G09 (Terdengar bunyi klik atau gerinda dari harddisk) | K03 (Harddisk / SSD bermasalah) | 0.80 |
| R13 | G10 (Muncul pesan 'No bootable device' atau 'Operating system not found') | K03 (Harddisk / SSD bermasalah) | 0.60 |
| R14 | G10 (Muncul pesan 'No bootable device' atau 'Operating system not found') AND G09 (Terdengar bunyi klik atau gerinda dari harddisk) | K03 (Harddisk / SSD bermasalah) | 0.95 |
| R15 | G14 (Membuka atau menyalin file sangat lama dan sering freeze) AND G07 (PC berjalan sangat lambat (lemot)) | K03 (Harddisk / SSD bermasalah) | 0.50 |
| R16 | I03 (Terindikasi panas berlebih pada sistem) | K04 (Overheating (pendinginan tidak optimal)) | 0.70 |
| R17 | I03 (Terindikasi panas berlebih pada sistem) AND G13 (Tercium bau gosong dari dalam casing) | K04 (Overheating (pendinginan tidak optimal)) | 0.80 |
| R18 | G12 (Muncul garis, bintik, atau warna aneh (artefak) pada layar) | K05 (VGA / GPU bermasalah) | 0.80 |
| R19 | G12 (Muncul garis, bintik, atau warna aneh (artefak) pada layar) AND G08 (Muncul layar biru (Blue Screen / BSOD)) | K05 (VGA / GPU bermasalah) | 0.85 |
| R20 | G12 (Muncul garis, bintik, atau warna aneh (artefak) pada layar) AND I03 (Terindikasi panas berlebih pada sistem) | K05 (VGA / GPU bermasalah) | 0.60 |
| R21 | G03 (Lampu power menyala dan kipas berputar, tetapi layar blank) AND G16 (Monitor menampilkan pesan 'No Signal') | K08 (Kabel video / monitor bermasalah) | 0.70 |
| R22 | G07 (PC berjalan sangat lambat (lemot)) AND G08 (Muncul layar biru (Blue Screen / BSOD)) | K07 (Sistem operasi korup / terinfeksi malware) | 0.50 |
| R23 | G08 (Muncul layar biru (Blue Screen / BSOD)) | K07 (Sistem operasi korup / terinfeksi malware) | 0.40 |
| R24 | G15 (Kapasitas penyimpanan (drive C) hampir penuh) AND G07 (PC berjalan sangat lambat (lemot)) | K09 (Kapasitas penyimpanan hampir penuh) | 0.80 |
| R25 | G07 (PC berjalan sangat lambat (lemot)) AND G11 (Kipas sangat berisik dan casing/prosesor terasa sangat panas) | K04 (Overheating (pendinginan tidak optimal)) | 0.40 |
| R26 | G10 (Muncul pesan 'No bootable device' atau 'Operating system not found') | K07 (Sistem operasi korup / terinfeksi malware) | 0.40 |

**Jaminan konsistensi.** `knowledge_loader.py` memvalidasi basis pengetahuan setiap aplikasi dijalankan: ID aturan unik, semua premis/konklusi terdaftar, CF berada di rentang (0, 1], tidak ada aturan duplikat, dan aturan fakta antara hanya memakai gejala langsung (agar urutan inferensi stabil dan bebas konflik).

## 4. Metode Inferensi & Contoh Perhitungan

### 4.1 Forward Chaining

Penalaran maju (*data-driven*): dimulai dari fakta (gejala) menuju kesimpulan.

1. Gejala dari pengguna (CF >= **0.2**) dimasukkan ke *working memory*.
2. Pada tiap **putaran**, semua aturan yang seluruh premisnya terpenuhi ditembakkan (*fired*).
3. Kesimpulan baru masuk ke working memory sehingga dapat memicu aturan lain di putaran berikutnya.
4. Berhenti ketika tidak ada lagi aturan baru yang bisa ditembakkan.

### 4.2 Certainty Factor

| Langkah | Rumus |
|---------|-------|
| CF aturan (premis AND) | `CF_aturan = min(CF premis) x CF_pakar` |
| Gabungan dua aturan untuk kesimpulan sama | `CF_baru = CF_lama + CF_aturan x (1 - CF_lama)` |

### 4.3 Contoh Penelusuran Langkah demi Langkah

**Kasus:** PC mati total (G01, pengguna *Yakin* = 0.8) dan tercium bau gosong (G13, *Sangat yakin* = 1.0).

**Putaran 1**
- R01: IF G01 THEN I01 (CF pakar 0.90)
  - CF aturan = 0.8 x 0.90 = **0.720** -> fakta antara I01 = 0.720

**Putaran 2** (I01 kini terpenuhi)
- R05: IF I01 AND G13 THEN K01 (CF pakar 0.90)
  - min(0.720; 1.0) = 0.720, lalu 0.720 x 0.90 = **0.648**
- R06: IF I01 THEN K01 (CF pakar 0.60)
  - 0.720 x 0.60 = **0.432**

**Kombinasi CF untuk K01 (PSU bermasalah):**

```
CF_gabungan = 0.648 + 0.432 x (1 - 0.648)
            = 0.648 + 0.432 x 0.352
            = 0.648 + 0.152
            = 0.800  ->  keyakinan 80%
```

**Putaran 3:** tidak ada aturan baru, inferensi selesai. Kesimpulan: **PSU bermasalah (80%)**. Nilai ini sama dengan keluaran program pada bagian 5.

## 5. Fitur Penjelasan (Explanation Facility)

Modul `engine/explanation.py` menampilkan lima bagian pada setiap hasil:

1. **Hasil diagnosis**: dugaan utama dan peringkat seluruh dugaan beserta persentase keyakinan.
2. **Fakta terpenuhi**: gejala yang dipilih pengguna dan fakta turunan yang berhasil disimpulkan.
3. **Aturan aktif (jejak)**: tiap aturan yang ditembakkan, putaran keberapa, nilai min premis, dan CF hasilnya.
4. **Alasan**: daftar aturan yang mendukung dugaan utama.
5. **Saran penanganan**: langkah tindak lanjut untuk dugaan utama.

Jika tidak ada aturan yang cocok, aplikasi menampilkan pesan yang jelas dan tidak crash.

**Contoh keluaran nyata** (`python -m app.main --facts "G01=0.8,G13=1.0"`):

```text
SISTEM PAKAR DIAGNOSIS KERUSAKAN PC (Forward Chaining + Certainty Factor)

======================================================================
HASIL DIAGNOSIS
======================================================================
Dugaan utama : Power Supply (PSU) bermasalah (keyakinan 80.0%)

Peringkat dugaan:
  1. [K01] Power Supply (PSU) bermasalah - 80.0%

======================================================================
FAKTA TERPENUHI
======================================================================
  [G01] PC tidak menyala sama sekali (tidak ada lampu, tidak ada kipas berputar) (CF 0.80)
  [G13] Tercium bau gosong dari dalam casing (CF 1.00)
  [I01] (turunan) Daya listrik tidak sampai ke komponen utama (CF 0.720)

======================================================================
ATURAN AKTIF (JEJAK FORWARD CHAINING)
======================================================================
Putaran 1:
  R01: IF G01 THEN I01 (CF pakar 0.90)
       min(G01=0.800) = 0.800  ->  0.800 x 0.90 = 0.720
Putaran 2:
  R05: IF I01 AND G13 THEN K01 (CF pakar 0.90)
       min(I01=0.720, G13=1.000) = 0.720  ->  0.720 x 0.90 = 0.648
  R06: IF I01 THEN K01 (CF pakar 0.60)
       min(I01=0.720) = 0.720  ->  0.720 x 0.60 = 0.432

======================================================================
ALASAN & SARAN UNTUK: Power Supply (PSU) bermasalah
======================================================================
Aturan yang mendukung (2): R05, R06
Catu daya tidak mampu memberi tegangan stabil ke komponen.

Langkah penanganan:
  1. Cek kabel power, stop kontak, dan saklar belakang PSU.
  2. Coba PSU lain yang diketahui normal (PSU tester atau uji ganti).
  3. Ganti PSU jika terbukti rusak atau berbau gosong.

Catatan: hasil ini bersifat dugaan awal. Matikan dan cabut listrik PC sebelum membuka casing.
```

## 6. Skenario Pengujian

Dijalankan dengan `python -m tests.run_tests`. Data uji ada di `tests/test_cases.json`. Nilai "Diharapkan" dihitung manual dari aturan (toleransi CF +-0.01), sedangkan "Keluaran" diambil dari program.

| ID | Skenario | Input (gejala=CF) | Hasil Diharapkan | Keluaran Aplikasi | Status |
|----|----------|-------------------|------------------|-------------------|--------|
| T01 | PC mati total disertai bau gosong | G01=0.8, G13=1.0 | K01 (0.80) | K01 (0.80) | Sesuai |
| T02 | Bunyi beep berulang saat menyala | G04=1.0 | K02 (0.72) | K02 (0.72) | Sesuai |
| T03 | Bunyi klik harddisk + pesan No bootable device | G09=1.0, G10=0.8 | K03 (0.98) | K03 (0.98) | Sesuai |
| T04 | PC restart sendiri dan sangat panas | G06=0.8, G11=1.0 | K04 (0.45) | K04 (0.45) | Sesuai |
| T05 | Artefak layar disertai BSOD | G12=1.0, G08=0.8 | K05 (0.94) | K05 (0.94) | Sesuai |
| T06 | Layar blank dan monitor No Signal | G03=1.0, G16=1.0 | K08 (0.70) | K08 (0.70) | Sesuai |
| T07 | PC lemot dan drive C hampir penuh | G07=0.8, G15=1.0 | K09 (0.64) | K09 (0.64) | Sesuai |
| T08 | Layar blank tanpa bunyi beep | G03=0.8, G05=1.0 | K02 (0.32) | K02 (0.32) | Sesuai |
| T09 | Tidak ada gejala yang dipilih | (kosong) | Tidak ada kesimpulan | Tidak ada kesimpulan | Sesuai |
| T10 | Kode gejala tidak dikenal (G99) | G99=1.0 | Error input ditangani | ValueError (ditangani) | Sesuai |

Penanganan input: pilihan menu tidak valid diulang dan Enter dianggap 0 (mode interaktif); kode gejala tidak dikenal, format salah, atau CF di luar 0..1 menghasilkan pesan error tanpa crash; tanpa gejala menghasilkan pesan "tidak ada aturan yang cocok".

## 7. Batasan & Pengembangan

- Premis aturan hanya memakai operator **AND**; operator OR diwakili dengan membuat beberapa aturan.
- Fakta antara hanya boleh bergantung pada gejala langsung (divalidasi otomatis).
- Pengembangan: antarmuka web, bobot CF hasil kalibrasi data nyata, serta penambahan gejala/kerusakan (cukup edit file JSON).
