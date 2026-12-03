**DOKUMENTASI TUGAS BESAR**  
**LEMBAR SAMPUL DOKUMEN A-4**

**Identitas Dokumen**

Judul Dokumen : Milestone 4 - Implementation & Insight Analysis  
Nama dokumen : Milestone 4.docx  
Tanggal diserahkan : 29 November 2026  

**Tim Penyusunan**

| No | Nama | NIM | Peran | Tanda Tangan |
| :---: | :--- | :---: | :---: | :---: |
| 1 | Nayla Puspita Sari | 2411521007 | Ketua | |
| 2 | Zilfa Julyafitri | 2411521013 | Anggota | |
| 3 | Fuadi Dhiyaulhaq | 2411522001 | Anggota | |
| 4 | Adinda Queen Salsabilla | 2411522008 | Anggota | |

**Dosen Pengampu**

| Nama | NIP | Tanda Tangan |
| :---: | :---: | :---: |
| Rahmatika Pratama Santi, S.Si., M.T. | 199308152022032017 | |

---

# **DAFTAR ISI**

- **DAFTAR ISI**
- **DAFTAR TABEL**
- **DAFTAR GAMBAR**
- **4.4 Implementation**
  - **4.4.1 Infrastruktur Teknis**
  - **4.4.2 Implementasi Proses ETL**
- **Lampiran A. Struktur Project**
- **Lampiran B. Requirements / Library**

---

# **DAFTAR TABEL**

- Tabel 4.1. Spesifikasi Perangkat Keras Pengembangan Sistem
- Tabel 4.2. Perangkat Lunak Sistem dan Manajemen Basis Data
- Tabel B.1. Daftar Pustaka Python (`requirements.txt`)
- Tabel B.2. Daftar Pustaka Frontend JavaScript (`frontend/package.json`)

---

# **DAFTAR GAMBAR**

- Gambar 4.1. Arsitektur Infrastruktur Teknis Sistem BI ExpaLens
- Gambar 4.2. Implementasi Tabel *Star Schema* pada Basis Data PostgreSQL (`aiesec_dw`)
- Gambar 4.3. Inisialisasi Lingkungan dan Aksesibilitas Google Colab pada `Pipeline_ETL.ipynb`
- Gambar 4.4. Hasil Ekstraksi Data Mentah CRM Expa (115.537 Baris)
- Gambar 4.5. Hasil Pembersihan Data Non-Seleksi Menjadi 75.520 Transaksi Bersih
- Gambar 4.6. Validasi Standarisasi Tanggal dan Distribusi Volume Tahunan (2021–2025)
- Gambar 4.7. Pembentukan Enam Tabel Dimensi dan Tabel Fakta `fact_exchange_application`
- Gambar 4.8. Pemuatan Data ke PostgreSQL dan Hasil Audit Integritas *Star Schema*

---

## **4.4 Implementation**

Tahap implementasi merupakan realisasi fisik dari rancangan *Business Intelligence* (BI) pada dokumen *Design* menjadi sistem ExpaLens yang dapat dijalankan dan digunakan oleh Departemen *Outgoing Exchange* AIESEC in Universitas Andalas. Pembangunan sistem dilakukan secara berurutan mulai dari penyiapan infrastruktur perangkat keras dan perangkat lunak, eksekusi pipa integrasi data (*Extract, Transform, Load*) menuju basis data PostgreSQL, hingga penyajian data melalui layanan REST API dan antarmuka dasbor interaktif.

### **4.4.1 Infrastruktur Teknis**

Implementasi sistem BI ExpaLens dijalankan pada arsitektur pengembangan lokal yang mencakup perangkat keras komputer pengembang, sistem manajemen basis data relasional, lingkungan pengolahan data berbasis Python, serta layanan *backend* dan *frontend* web.

#### **1. Spesifikasi Perangkat Keras**

Seluruh proses pengolahan berkas data mentah (*batch ETL*), penyimpanan basis data lokal PostgreSQL, serta eksekusi server *backend* FastAPI dan antarmuka React dijalankan pada perangkat komputer pengembang dengan rincian spesifikasi pada Tabel 4.1.

##### **Tabel 4.1. Spesifikasi Perangkat Keras Pengembangan Sistem**

| Komponen | Spesifikasi Teknis |
| :--- | :--- |
| Model Perangkat | Laptop Acer Swift 3 OLED (Swift SF314-71) |
| Prosesor (CPU) | Intel Core i5-12500H Generasi ke-12 (12 Cores, 16 Threads, hingga 4,50 GHz) |
| Memori (RAM) | 16 GB LPDDR5 Dual Channel |
| Media Penyimpanan | 512 GB SSD NVMe Micron PCIe Gen4 |
| Sistem Operasi | Microsoft Windows 11 Home Single Language 64-bit (Build 26300) |

Kapasitas memori sebesar 16 GB dan media penyimpanan SSD NVMe memadai untuk memproses berkas CSV berjumlah ratusan ribu baris di dalam memori (*in-memory processing*) dengan Pandas sekaligus menjalankan layanan PostgreSQL, server API, dan peramban web secara bersamaan.

#### **2. Perangkat Lunak Sistem dan Manajemen Basis Data (DBMS)**

Sistem operasi, *runtime* bahasa pemrograman, serta perangkat lunak manajemen basis data yang terpasang pada lingkungan pengembangan dirangkum pada Tabel 4.2.

##### **Tabel 4.2. Perangkat Lunak Sistem dan Manajemen Basis Data**

| Kategori | Nama Perangkat Lunak | Versi | Peran dalam Sistem |
| :--- | :--- | :--- | :--- |
| Sistem Operasi | Windows 11 Home 64-bit | Build 26300 | Lingkungan eksekusi aplikasi lokal |
| DBMS (*Data Mart*) | PostgreSQL | 16 / 17 | Penyimpanan terpusat skema bintang (`aiesec_dw`) |
| Administrasi Basis Data | pgAdmin 4 & psql CLI | 4.x | Pengelolaan tabel, relasi kunci, dan verifikasi kueri SQL |
| *Runtime* Backend & ETL | Python | 3.13 | Eksekusi notebook ETL dan server REST API |
| *Runtime* Frontend | Node.js & NPM | v20+ | Manajemen paket dan kompilasi antarmuka dasbor |
| Editor Kode | Visual Studio Code | Terbaru | Penulisan kode Python, SQL, dan JavaScript/React |

#### **3. *Tools* ETL dan Pengolahan Data**

Pipa integrasi data (*Extract, Transform, and Load*) dibangun menggunakan bahasa pemrograman Python di dalam **Jupyter Notebook** (`notebooks/Pipeline_ETL.ipynb`). Penggunaan Jupyter Notebook memudahkan eksekusi bertahap per sel kode beserta pencatatan keluaran (*output*) pada setiap tahap transformasi. Notebook tersebut dilengkapi *badge* **Google Colab** dan skrip kloning otomatis dari repositori GitHub (`https://github.com/accfd/ExpaLens.git`), sehingga dapat dijalankan ulang di lingkungan *cloud* tanpa harus mengunggah ulang berkas CSV mentah secara manual. Pustaka utama yang digunakan pada tahap ETL adalah **Pandas** dan **NumPy** untuk pengolahan data tabular, serta **SQLAlchemy** dan **Psycopg2** untuk koneksi dan pemuatan data ke PostgreSQL.

#### **4. *Tools* Backend API dan Visualisasi Dasbor**

Penyajian informasi ke pengguna dibangun menggunakan arsitektur web terpisah (*decoupled*) yang terdiri dari dua lapisan:
- **Lapisan Backend (FastAPI dan Uvicorn):** Menerima parameter penyaringan dari pengguna, mengeksekusi kueri agregasi SQL secara langsung ke basis data PostgreSQL `aiesec_dw`, dan mengembalikan hasil perhitungan dalam format JSON.
- **Lapisan Frontend dan Visualisasi (React 19, Vite, dan Tailwind CSS v4):** Menyajikan antarmuka dasbor responsif berstandar *Progressive Web App* (PWA). Grafik garis, grafik batang, dan *scatter plot* dirender menggunakan pustaka **Recharts**, sedangkan peta sebaran geografis negara tujuan dibangun dengan **React-Leaflet**, **Leaflet**, dan **TopoJSON**.

*(Panduan Screenshot: Sisipkan diagram alir arsitektur teknis yang menggambarkan alur Data Mentah CSV -> `Pipeline_ETL.ipynb` -> PostgreSQL `aiesec_dw` -> FastAPI Backend -> React Frontend Dashboard).*

###### **Gambar 4.1. Arsitektur Infrastruktur Teknis Sistem BI ExpaLens**

Berdasarkan Gambar 4.1, alur data berawal dari berkas kompilasi CSV mentah sistem CRM Expa yang diolah secara *batch* oleh notebook ETL Python. Hasil pemodelan *Star Schema* dimuat ke dalam basis data PostgreSQL `aiesec_dw`. Saat pengguna membuka antarmuka dasbor React pada `localhost:5173`, permintaan data dikirimkan melalui HTTP ke layanan REST API FastAPI pada port `8000`, yang kemudian mengeksekusi kueri SQL terparameter pada PostgreSQL sesuai filter aktif yang dipilih.

*(Panduan Screenshot: Buka pgAdmin 4 -> perluas database `aiesec_dw` -> Schemas -> public -> Tables -> ambil tangkapan layar daftar ketujuh tabel: `dim_date`, `dim_host`, `dim_participant`, `dim_product`, `dim_rejection_reason`, `dim_status`, dan `fact_exchange_application`).*

###### **Gambar 4.2. Implementasi Tabel *Star Schema* pada Basis Data PostgreSQL (`aiesec_dw`)**

Gambar 4.2 memperlihatkan tujuh tabel *Data Mart* yang telah terbentuk pada skema `public` di basis data PostgreSQL `aiesec_dw`. Struktur tersebut terdiri dari enam tabel dimensi dan satu tabel fakta utama (`fact_exchange_application`) yang seluruhnya telah terisi data hasil eksekusi ETL.

---

### **4.4.2 Implementasi Proses ETL**

Proses *Extract, Transform, and Load* (ETL) diimplementasikan pada berkas `notebooks/Pipeline_ETL.ipynb` yang tersimpan di repositori GitHub proyek (`https://github.com/accfd/ExpaLens/blob/main/notebooks/Pipeline_ETL.ipynb`). Proses ini mengubah data mentah hasil ekspor CRM Expa menjadi tujuh tabel skema bintang yang siap dikueri oleh aplikasi BI.

#### **1. Sumber Data dan Inisialisasi Lingkungan**

Sumber data utama berasal dari berkas flat `data/raw/Data Compile 2021-2025.csv` yang mencatat pendaftaran pertukaran pemuda periode 2021 hingga 2025. Pada bagian awal notebook (Cell 0 dan Cell 1) ditempatkan *badge* **Open in Colab** serta blok kode deteksi lingkungan eksekusi. Apabila notebook dibuka melalui Google Colab, skrip secara otomatis melakukan `git clone` terhadap repositori proyek sehingga berkas dataset mentah langsung tersedia di direktori kerja tanpa perlu diunggah manual.

*(Panduan Screenshot: Buka `Pipeline_ETL.ipynb` di GitHub -> ambil tangkapan layar Cell 0 yang menampilkan Badge Google Colab dan Cell 1 yang berisi kode auto-clone serta import pustaka).*

###### **Gambar 4.3. Inisialisasi Lingkungan dan Aksesibilitas Google Colab pada `Pipeline_ETL.ipynb`**

Berdasarkan Gambar 4.3, skrip memeriksa keberadaan modul `google.colab` di lingkungan Python aktif sebelum memuat pustaka pengolahan data. Mekanisme ini mempermudah pengujian ulang notebook pada perangkat berbeda dengan urutan eksekusi yang sama.

#### **2. Tahap *Extract* (Ekstraksi Data Mentah)**

Pada Cell 3, pustaka Pandas membaca berkas `Data Compile 2021-2025.csv` menggunakan *encoding* UTF-8. Dataset mentah yang terbaca memiliki dimensi **115.537 baris** dan **39 kolom** atribut. Data awal ini masih memuat kolom teknis operasional, parameter kampanye pemasaran digital (*UTM tags*), nilai kosong (*NaN*) pada kolom tahapan seleksi, serta format tanggal yang tidak seragam.

*(Panduan Screenshot: Ambil tangkapan layar kode dan output Cell 3 pada GitHub `Pipeline_ETL.ipynb` yang menampilkan ukuran 115.537 baris x 39 kolom dan pratinjau 5 baris pertama data mentah).*

###### **Gambar 4.4. Hasil Ekstraksi Data Mentah CRM Expa (115.537 Baris)**

Gambar 4.4 menampilkan dimensi awal dataset beserta struktur kolom mentah hasil ekspor sistem Expa. Terlihat bahwa penamaan kolom masih mengandung spasi dan huruf kapital, serta terdapat beberapa kolom tahapan yang bernilai kosong bagi pelamar yang belum mencapai tahap tersebut.

#### **3. Tahap *Transform* (Transformasi dan Pemodelan Dimensional)**

Tahap transformasi terdiri dari lima langkah berurutan untuk membersihkan anomali dan membentuk skema dimensional:

1. **Penyaringan Lokus Penelitian dan Reduksi Atribut (Cell 5):**
   Data disaring khusus untuk pendaftar asal AIESEC in Universitas Andalas dengan syarat `Home LC = 'UNAND'` dan `Home MC = 'Indonesia'`, yang menghasilkan **115.533 baris**. Selanjutnya, sebanyak **15 kolom non-analitis** (antara lain `utm_source`, `utm_medium`, `SDG Goal`, `Slot Name`, `Campaign ID`, `Tags`, `Branch Name`, dan `Global Partner`) dihapus sehingga tersisa 24 kolom inti.

2. **Pembersihan Kohort Seleksi Resmi (Cell 7):**
   Pada dataset terdapat **40.013 baris** dengan status `'open'` yang tidak memiliki tanggal *Accepted*, *Approved*, maupun *Rejected*. Baris tersebut merupakan draf pendaftaran yang ditinggalkan tanpa tindak lanjut seleksi. Penghapusan baris non-seleksi tersebut menyisakan tepat **75.520 transaksi aplikasi bersih**.

*(Panduan Screenshot: Ambil tangkapan layar kode dan output Cell 7 pada GitHub `Pipeline_ETL.ipynb` yang mencetak log 40.013 baris tersaring dan 75.520 baris transaksi bersih).*

###### **Gambar 4.5. Hasil Pembersihan Data Non-Seleksi Menjadi 75.520 Transaksi Bersih**

Berdasarkan Gambar 4.5, eliminasi 40.013 baris draf berstatus `'open'` mempersempit populasi data menjadi 75.520 transaksi aplikasi resmi. Penyaringan ini menjaga akurasi perhitungan rasio konversi seleksi karena hanya pelamar yang benar-benar diproses oleh sistem yang diikutsertakan.

3. **Parsing Tanggal Format Campuran (Cell 9):**
   Berkas sumber mengandung campuran format penanggalan Amerika (`%m/%d/%y %H:%M`) dan format standar ISO (`%Y-%m-%d`). Skrip menerapkan parser tanggal fleksibel pada enam kolom waktu (`Date Applied`, `Date Accepted`, `Date Approved`, `Date Realized`, `Date Finished`, dan `Date Rejected`). Hasil validasi menunjukkan **100% dari 75.520 baris** memiliki `Date Applied` yang valid pada rentang tahun kalender 2021–2025 tanpa ada data cacat (*Year 0*), dengan sebaran 3.032 pendaftar (2021), 4.784 pendaftar (2022), 19.153 pendaftar (2023), 36.545 pendaftar (2024), dan 12.006 pendaftar (2025).

*(Panduan Screenshot: Ambil tangkapan layar output Cell 9 pada GitHub `Pipeline_ETL.ipynb` yang menampilkan persentase kelengkapan 100% pada `Date Applied` dan tabel sebaran volume tahun 2021–2025).*

###### **Gambar 4.6. Validasi Standarisasi Tanggal dan Distribusi Volume Tahunan (2021–2025)**

Gambar 4.6 memverifikasi bahwa seluruh 75.520 baris telah memiliki tanggal pendaftaran yang terbaca sempurna pada lima tahun kalender aktif. Tabel sebaran memperlihatkan lonjakan pendaftaran yang signifikan pada tahun 2023 dan mencapai volume tertinggi pada tahun 2024 sebanyak 36.545 aplikasi.

4. **Rekayasa Fitur Indikator Funnel dan Durasi Pemrosesan (Cell 11):**
   Skrip membentuk enam indikator biner numerik (`is_applied`, `is_accepted`, `is_approved`, `is_realized`, `is_finished`, `is_rejected`) secara kumulatif. Hasil agregasi kumulatif menunjukkan 75.520 pelamar *Applied* (100,0%), 3.577 *Accepted* (4,7%), 2.065 *Approved* (2,7%), 1.224 *Realized* (1,6%), 1.224 *Finished* (1,6%), serta 72.658 *Rejected* (96,2%, terdiri dari 71.943 penolakan *Pre-Accepted* dan 715 penolakan *Post-Accepted*). Skrip juga menghitung lima metrik durasi waktu dalam satuan hari (`days_to_accept`, `days_to_approve`, `days_to_realize`, `days_to_finish`, dan `days_to_reject`), dengan menormalisasi selisih hari bernilai negatif menjadi kosong (*NaN*).

5. **Pemodelan Skema Bintang Murni Ralph Kimball (Cell 13 dan Cell 15):**
   Data bersih dinormalisasi menjadi enam tabel dimensi dengan kunci utama pengganti bilangan bulat (*surrogate key*):
   - `dim_participant`: **3.703 baris** peserta unik UNAND (PK `ep_id`).
   - `dim_date`: **2.557 baris** kalender harian periode 2020–2026 (PK `date_id` berformat `YYYYMMDD`).
   - `dim_product`: **3 baris** program pertukaran (PK `product_id`, dilengkapi klasifikasi `duration_type`).
   - `dim_host`: **492 baris** kombinasi unik `host_mc`, `host_region`, dan `host_lc` (PK `host_id` untuk mencegah duplikasi komite bernama sama lintas negara, seperti komite MUST di Mesir dan Mongolia).
   - `dim_status`: **5 baris** kategori status resmi aplikasi (PK `status_id`).
   - `dim_rejection_reason`: **13 baris** kategori alasan penolakan standar (PK `reason_id`).

   Selanjutnya dibentuk tabel fakta murni `fact_exchange_application` berisi **75.520 baris** dan **18 kolom**, yang hanya memuat satu *Degenerate Dimension* (`apl_id`), enam *Foreign Keys* (`ep_id`, `applied_date_id`, `product_id`, `host_id`, `status_id`, `reason_id`), enam *Additive Measures* indikator biner (`is_*`), serta lima metrik durasi hari (`days_to_*`). Seluruh atribut teks deskriptif dan kolom tanggal mentah tidak dimasukkan ke tabel fakta.

*(Panduan Screenshot: Ambil tangkapan layar output Cell 13 dan Cell 15 pada GitHub `Pipeline_ETL.ipynb` yang menampilkan jumlah baris 6 tabel dimensi dan cuplikan 3 baris pertama tabel fakta `fact_exchange_application` berjumlah 18 kolom).*

###### **Gambar 4.7. Pembentukan Enam Tabel Dimensi dan Tabel Fakta `fact_exchange_application`**

Berdasarkan Gambar 4.7, tabel fakta yang terbentuk hanya berisi kunci relasi dan metrik numerik sesuai kaidah *Accumulating Snapshot Fact Table* Ralph Kimball. Penggunaan kunci angka `host_id` memastikan proses penggabungan tabel (*JOIN*) di server backend tidak menghasilkan duplikasi baris.

#### **4. Tahap *Load* dan Audit Integritas Relasional (Cell 17 dan Cell 19)**

Pada Cell 17, ketujuh tabel bersih diekspor ke direktori `data/processed/` dalam format CSV sebagai arsip dokumentasi, lalu dimuat ke basis data PostgreSQL `aiesec_dw` menggunakan SQLAlchemy dengan metode *Full Refresh*. Skrip mengeksekusi perintah `DROP TABLE IF EXISTS ... CASCADE` sebelum memuat tabel baru agar tidak terjadi penumpukan baris saat skrip dijalankan ulang. Setelah pemuatan selesai, skrip menambahkan kunci utama eksplisit melalui perintah `ALTER TABLE ... ADD PRIMARY KEY` pada keenam tabel dimensi.

Pada Cell 19, dilakukan audit integritas referensial untuk memeriksa kecocokan seluruh kunci asing pada 75.520 baris tabel fakta terhadap keenam tabel dimensi. Hasil audit menunjukkan **100% Cocok (Valid)** pada seluruh enam relasi kunci asing tanpa ada *orphan records*.

*(Panduan Screenshot: Ambil tangkapan layar output Cell 17 dan Cell 19 pada GitHub `Pipeline_ETL.ipynb` yang menampilkan pesan berhasil muat ke PostgreSQL `aiesec_dw`, rekap volume tahunan, rekap lini program, serta hasil audit 6 Foreign Key 100% Valid).*

###### **Gambar 4.8. Pemuatan Data ke PostgreSQL dan Hasil Audit Integritas *Star Schema***

Gambar 4.8 mengonfirmasi bahwa enam tabel dimensi dan satu tabel fakta berhasil dimuat ke PostgreSQL `aiesec_dw`. Rekapitulasi lini program menunjukkan dominasi Global Talent (GTa) sebesar 53.237 pendaftar (70,5%), diikuti Global Teacher (GTe) sebesar 12.025 pendaftar (15,9%), dan Global Volunteer (GV) sebesar 10.258 pendaftar (13,6%). Seluruh relasi kunci asing tercatat valid 100%, sehingga basis data siap melayani kueri analitik dasbor.

---

## **Lampiran A. Struktur Project**

Susunan direktori dan berkas inti proyek ExpaLens adalah sebagai berikut:

```text
ExpaLens/
├── backend/                           # Layanan REST API Analitik (FastAPI)
│   ├── main.py                        # Entry point API, konfigurasi CORS, dan definisi endpoint
│   └── database.py                    # Koneksi PostgreSQL SQLAlchemy dan kueri agregasi SQL
│
├── data/                              # Penyimpanan dataset mentah dan hasil olahan ETL
│   ├── raw/                           # Data sumber asli hasil ekspor CRM Expa
│   │   └── Data Compile 2021-2025.csv # Dataset kompilasi mentah (115.537 baris, 39 kolom)
│   └── processed/                     # Salinan CSV bersih hasil eksekusi Pipeline_ETL.ipynb
│       ├── dim_date.csv               # Tabel dimensi kalender (2.557 baris)
│       ├── dim_host.csv               # Tabel dimensi komite & negara mitra (492 baris)
│       ├── dim_participant.csv        # Tabel dimensi peserta UNAND (3.703 baris)
│       ├── dim_product.csv            # Tabel dimensi lini program (3 baris)
│       ├── dim_rejection_reason.csv   # Tabel dimensi alasan penolakan (13 baris)
│       ├── dim_status.csv             # Tabel dimensi status aplikasi (5 baris)
│       └── fact_exchange_application.csv # Tabel fakta transaksi bersih (75.520 baris)
│
├── database/                          # Skrip definisi skema basis data
│   └── schema_ddl.sql                 # DDL perancangan tabel Star Schema PostgreSQL
│
├── docs/                              # Dokumen laporan tugas besar dan panduan merek
│   ├── AIESEC+Brand+Guidelines+[Blue+Book].pdf
│   ├── Milestone 1 - Justification & Planning Kelompok 3.md
│   ├── Milestone 2 - Business Analysis Kelompok 3.md
│   ├── Milestone 3 - Design Kelompok 3.md
│   └── Milestone 4 - Implementation & Insight Analysis.docx
│
├── frontend/                          # Aplikasi Web Dasbor Interaktif (React + Vite)
│   ├── public/                        # Aset statis, ikon PWA, dan topologi peta dunia
│   ├── src/
│   │   ├── components/                # Komponen UI (Sidebar, Header, Panel Filter)
│   │   ├── pages/                     # 5 Halaman Modul Analitik Dasbor
│   │   │   ├── Overview.jsx           # Halaman 1: Ringkasan Utama & Customer Funnel
│   │   │   ├── ApplicationTrends.jsx  # Halaman 2: Tren Pendaftaran & Musim Puncak
│   │   │   ├── ConversionFunnel.jsx   # Halaman 3: Tahapan Seleksi & Lead Time
│   │   │   ├── Destinations.jsx       # Halaman 4: Peta Dunia & Negara Tujuan
│   │   │   └── Rejections.jsx         # Halaman 5: Analisis Alasan Penolakan
│   │   ├── App.jsx                    # Manajemen state filter global dan navigasi halaman
│   │   └── main.jsx                   # Titik masuk rendering React DOM
│   ├── index.html                     # Dokumen HTML utama dan konfigurasi font Lato
│   ├── package.json                   # Daftar dependensi NPM dan skrip build frontend
│   └── vite.config.js                 # Konfigurasi bundler Vite dan plugin PWA
│
├── notebooks/                         # Lingkungan eksekusi pipa ETL berbasis Jupyter
│   └── Pipeline_ETL.ipynb             # Notebook ETL lengkap (Extract, Transform, Load, Audit)
│
├── .env.example                       # Templat variabel lingkungan koneksi database
├── README.md                          # Dokumentasi instalasi dan panduan menjalankan sistem
└── requirements.txt                   # Daftar pustaka Python untuk ETL dan Backend API
```

**Keterangan Singkat Direktori Utama:**
- **`backend/`**: Berisi kode Python FastAPI yang menjadi penghubung antara basis data PostgreSQL `aiesec_dw` dan antarmuka dasbor. Seluruh kueri SQL agregasi, penyaringan parameter dinamis, dan perhitungan metrik diletakkan di dalam direktori ini.
- **`data/`**: Terdiri dari dua subdirektori, yaitu `raw/` untuk menyimpan berkas CSV mentah asli hasil ekspor sistem Expa dan `processed/` untuk menyimpan arsip CSV bersih dari tujuh tabel *Star Schema* hasil keluaran ETL.
- **`database/`**: Menyimpan skrip SQL DDL yang mendokumentasikan definisi fisik tabel dimensi dan tabel fakta pada PostgreSQL.
- **`docs/`**: Menyimpan dokumen laporan Milestone 1 hingga Milestone 4 beserta panduan identitas visual resmi AIESEC (*Blue Book*).
- **`frontend/`**: Menyimpan seluruh kode sumber antarmuka pengguna berbasis React, Vite, dan Tailwind CSS yang terbagi menjadi lima halaman modul analitik utama.
- **`notebooks/`**: Menyimpan berkas `Pipeline_ETL.ipynb` yang mengeksekusi seluruh tahapan ETL secara reproduktif di perangkat lokal maupun Google Colab.

---

## **Lampiran B. Requirements / Library**

Pengembangan sistem BI ExpaLens menggunakan dua kelompok pustaka, yaitu dependensi Python untuk proses ETL dan layanan *backend* (`requirements.txt`), serta dependensi JavaScript/NPM untuk pembangunan antarmuka dan visualisasi dasbor (`frontend/package.json`).

### **1. Dependensi Python (ETL dan Backend API)**

##### **Tabel B.1. Daftar Pustaka Python (`requirements.txt`)**

| No | Nama Pustaka | Versi Minimum | Kategori | Peran dalam Sistem |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `pandas` | `>=2.0.0` | ETL & Olah Data | Membaca berkas CSV mentah, pembersihan data, parsing tanggal, dan pembentukan tabel *Star Schema*. |
| 2 | `numpy` | `>=1.24.0` | ETL & Komputasi | Operasi numerik vektorisasi, perhitungan durasi hari, dan penanganan nilai kosong (*NaN*). |
| 3 | `sqlalchemy` | `>=2.0.0` | Konektor Database | *Engine* koneksi basis data PostgreSQL, pemuatan tabel (`to_sql`), dan eksekusi kueri SQL berparameter. |
| 4 | `psycopg2-binary` | `>=2.9.9` | Driver Database | Driver tingkat rendah penghubung Python dengan server DBMS PostgreSQL. |
| 5 | `fastapi` | `>=0.110.0` | Backend API | Kerangka kerja penyedia endpoint REST API untuk menyuplai data JSON ke dasbor. |
| 6 | `uvicorn` | `>=0.28.0` | Server ASGI | Server aplikasi untuk menjalankan layanan FastAPI secara lokal pada port 8000. |
| 7 | `pydantic` | `>=2.0.0` | Validasi Data | Validasi tipe data parameter penyaringan dan struktur respons API secara otomatis. |
| 8 | `python-dotenv` | `>=1.0.0` | Konfigurasi | Membaca variabel kredensial basis data dari berkas `.env`. |

### **2. Dependensi Frontend JavaScript (`frontend/package.json`)**

##### **Tabel B.2. Daftar Pustaka Frontend JavaScript (`frontend/package.json`)**

| No | Nama Pustaka | Versi | Kategori | Peran dalam Sistem |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `react` & `react-dom` | `^19.3.1` | Core UI | Pustaka utama pembangunan antarmuka komponen interaktif dasbor SPA. |
| 2 | `vite` | `^8.3.6` | Build Tool | Server pengembang cepat (*Hot Module Replacement*) dan pengemas aset produksi. |
| 3 | `tailwindcss` & `@tailwindcss/vite` | `^4.3.5` | Styling | Kerangka kerja CSS berbasis utilitas untuk tata letak responsif dan tema warna AIESEC. |
| 4 | `recharts` | `^3.11.0` | Visualisasi Grafik | Pembangunan grafik garis (*multi-line*), grafik batang (*clustered bar*), dan *scatter plot*. |
| 5 | `leaflet` & `react-leaflet` | `^1.9.4` / `^5.0.0` | Visualisasi Peta | Pembuatan peta dunia datar interaktif dengan penanda lingkaran (*bubble markers*) dan *click-to-filter*. |
| 6 | `react-simple-maps` & `topojson-client` | `^5.0.5` / `^3.1.0` | Geospatial | Dukungan pembacaan batas wilayah peta vektor dan koordinat negara. |
| 7 | `d3-scale` | `^4.0.3` | Skala Visual | Perhitungan skala gradasi warna dan proporsi ukuran elemen visualisasi peta serta matriks. |
| 8 | `axios` | `^1.21.1` | HTTP Client | Pengiriman permintaan asinkron ke endpoint backend FastAPI dengan parameter penyaring aktif. |
| 9 | `lucide-react` | `^1.78.0` | Ikonografi | Penyediaan ikon antarmuka minimalis tanpa karakter emoji. |
| 10 | `vite-plugin-pwa` | `^2.0.0` | PWA | Registrasi *Service Worker* dan *Web App Manifest* agar dasbor dapat diinstal sebagai aplikasi PWA. |
