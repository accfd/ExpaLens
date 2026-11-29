# DOKUMENTASI TUGAS BESAR
## LEMBAR SAMPUL DOKUMEN A-4

**Identitas Dokumen**
- **Judul Dokumen**: Milestone 4 - Implementation & Insight Analysis (Bagian Infrastruktur Teknis, Proses ETL, dan Lampiran)
- **Nama Dokumen**: Milestone 4.docx
- **Proyek**: ExpaLens - Sistem Business Intelligence Departemen Outgoing Exchange AIESEC in Universitas Andalas

---

## 4.4 Implementation

Tahap ini mengimplementasikan rancangan *Business Intelligence* (BI) dari dokumen *Design* sebelumnya ke dalam sistem yang dapat digunakan. Cakupan implementasi pada bagian ini terdiri dari penyiapan infrastruktur teknis, pembangunan pipa integrasi data (*Extract, Transform, Load*), serta struktur direktori dan daftar dependensi proyek.

---

### 4.4.1 Infrastruktur Teknis

Subbab ini menjelaskan arsitektur teknis yang digunakan untuk membangun dan menjalankan sistem BI ExpaLens, mulai dari perangkat keras, perangkat lunak sistem, *tools* pengolahan data, hingga tumpukan teknologi antarmuka dasbor.

#### 1. Spesifikasi Perangkat Keras
Seluruh proses pengembangan, pengolahan data mentah (*batch ETL*), penyimpanan basis data lokal, serta pengujian server *backend* dan *frontend* dijalankan pada perangkat komputer pengembang dengan spesifikasi yang dirangkum pada Tabel 4.1.

##### **Tabel 4.1. Spesifikasi Perangkat Keras Pengembangan Sistem**

| Komponen | Spesifikasi Teknis |
| :--- | :--- |
| Model Perangkat | Laptop Acer Swift 3 OLED (Swift SF314-71) |
| Prosesor (CPU) | Intel Core i5-12500H Generasi ke-12 (12 Cores, 16 Threads, hingga 4,50 GHz) |
| Memori (RAM) | 16 GB LPDDR5 Dual Channel |
| Media Penyimpanan | 512 GB SSD NVMe Micron PCIe Gen4 |
| Sistem Operasi | Microsoft Windows 11 Home Single Language 64-bit |

Spesifikasi memori sebesar 16 GB dan penyimpanan SSD NVMe memadai untuk mengeksekusi pengolahan berkas CSV berukuran ratusan ribu baris di memori (*in-memory processing*) menggunakan Pandas serta menjalankan layanan PostgreSQL, FastAPI, dan server pengembang React secara bersamaan tanpa kendala kapasitas.

#### 2. Perangkat Lunak Sistem dan Manajemen Basis Data (DBMS)
Lapisan sistem operasi, *runtime* bahasa pemrograman, dan perangkat lunak manajemen basis data yang digunakan dirangkum pada Tabel 4.2.

##### **Tabel 4.2. Perangkat Lunak Sistem dan DBMS**

| Kategori | Nama Perangkat Lunak | Versi | Peran dalam Sistem |
| :--- | :--- | :--- | :--- |
| Sistem Operasi | Windows 11 Home 64-bit | Build 26300 | Lingkungan eksekusi sistem lokal |
| DBMS (*Data Mart*) | PostgreSQL | 16 / 17 | Penyimpanan terpusat skema bintang (`aiesec_dw`) |
| Administrasi DB | pgAdmin 4 & psql CLI | 4.x | Pengelolaan tabel, relasi kunci, dan validasi kueri SQL |
| *Runtime* Backend/ETL | Python | 3.13 | Eksekusi skrip ETL dan layanan REST API |
| *Runtime* Frontend | Node.js & NPM | v20+ | Manajemen paket dan kompilasi antarmuka dasbor |
| Editor Kode | Visual Studio Code | Terbaru | Penulisan kode Python, SQL, dan JavaScript/React |

#### 3. *Tools* ETL dan Pengolahan Data
Proses *Extract, Transform, and Load* (ETL) diimplementasikan menggunakan bahasa pemrograman Python di dalam **Jupyter Notebook** (`notebooks/Pipeline_ETL.ipynb`). Pemanfaatan Jupyter Notebook dipilih karena memungkinkan eksekusi bertahap per sel kode disertai dokumentasi keluaran (*output*) langsung pada setiap tahap. Notebook tersebut juga terhubung dengan **Google Colab** melalui mekanisme kloning repositori GitHub otomatis, sehingga dapat dijalankan ulang di lingkungan *cloud* tanpa mengunggah ulang berkas CSV mentah secara manual. Pustaka utama yang digunakan pada tahap ini adalah **Pandas** dan **NumPy** untuk manipulasi tabel data, serta **SQLAlchemy** dan **Psycopg2** sebagai penghubung menuju basis data PostgreSQL.

#### 4. *Tools* Backend API dan Visualisasi Dasbor
Penyajian data ke pengguna akhir dibangun dengan arsitektur web terpisah (*decoupled*) yang terdiri dari dua lapisan:
- **Lapisan Backend (FastAPI & Uvicorn):** Bertugas menerima parameter penyaringan dari pengguna, mengeksekusi kueri SQL agregasi secara langsung ke basis data PostgreSQL `aiesec_dw`, dan mengembalikan hasil perhitungan dalam format JSON.
- **Lapisan Frontend & Visualisasi (React 19, Vite, Tailwind CSS v4):** Membangun antarmuka dasbor interaktif berstandar *Progressive Web App* (PWA). Visualisasi grafik deret waktu, diagram batang, dan *scatter plot* menggunakan pustaka **Recharts**, sedangkan peta sebaran geografis negara tujuan menggunakan **React-Leaflet** dan **TopoJSON**.

*(Panduan Screenshot: Sisipkan diagram alir arsitektur teknis dari CSV Mentah -> Pipeline_ETL.ipynb -> PostgreSQL aiesec_dw -> FastAPI Backend -> React Dashboard pada posisi di bawah ini).*

> **[TEMPATKAN GAMBAR 4.1 DI SINI: Diagram Alir Infrastruktur Teknis Sistem ExpaLens]**
>
> **Gambar 4.1. Arsitektur Infrastruktur Teknis Sistem BI ExpaLens**

Berdasarkan Gambar 4.1, aliran data dimulai dari berkas kompilasi CSV mentah sistem CRM Expa yang diproses secara *batch* oleh notebook ETL berbasis Python. Hasil transformasi skema bintang dimuat ke dalam basis data PostgreSQL `aiesec_dw`. Ketika pengguna mengakses dasbor melalui peramban web pada `localhost:5173`, aplikasi React mengirimkan permintaan HTTP ke REST API FastAPI pada port `8000`, yang kemudian menarik data agregat dari PostgreSQL sesuai filter aktif yang dipilih pengguna.

*(Panduan Screenshot: Buka pgAdmin 4 -> perluas database `aiesec_dw` -> Schemas -> public -> Tables -> ambil tangkapan layar yang memperlihatkan ketujuh tabel: `dim_date`, `dim_host`, `dim_participant`, `dim_product`, `dim_rejection_reason`, `dim_status`, dan `fact_exchange_application`).*

> **[TEMPATKAN GAMBAR 4.2 DI SINI: Tangkapan Layar Daftar Tabel Skema Bintang pada pgAdmin 4]**
>
> **Gambar 4.2. Implementasi Tabel *Star Schema* pada Basis Data PostgreSQL (`aiesec_dw`)**

Gambar 4.2 memperlihatkan realisasi fisik tujuh tabel *Data Mart* pada basis data PostgreSQL `aiesec_dw`. Struktur tersebut terdiri dari enam tabel dimensi dan satu tabel fakta utama (`fact_exchange_application`) yang seluruhnya telah terisi data hasil eksekusi proses ETL.

---

### 4.4.2 Implementasi Proses ETL

Proses *Extract, Transform, and Load* (ETL) diimplementasikan secara terstruktur dalam berkas `notebooks/Pipeline_ETL.ipynb` yang tersimpan pada repositori GitHub proyek (`https://github.com/accfd/ExpaLens/blob/main/notebooks/Pipeline_ETL.ipynb`). Seluruh tahapan dirancang untuk mengubah berkas mentah hasil ekspor CRM Expa menjadi struktur *Star Schema* yang siap dikueri oleh aplikasi BI.

#### 1. Sumber Data dan Inisialisasi Lingkungan
Sumber data utama berasal dari berkas flat `data/raw/Data Compile 2021-2025.csv` yang merekam transaksi pendaftaran pertukaran pemuda periode 2021 hingga 2025. Pada bagian paling atas notebook disediakan *badge* **Open in Colab** beserta sel inisialisasi lingkungan yang secara otomatis mendeteksi apakah notebook dijalankan secara lokal atau di Google Colab. Jika dijalankan di Colab, skrip otomatis mengkloning repositori GitHub proyek sehingga berkas CSV mentah langsung tersedia tanpa intervensi pengunggahan manual.

*(Panduan Screenshot: Buka `Pipeline_ETL.ipynb` di GitHub -> ambil tangkapan layar Cell 0 (Badge Colab) dan Cell 1 (Kode Auto-Clone & Import Library)).*

> **[TEMPATKAN GAMBAR 4.3 DI SINI: Tangkapan Layar Header Notebook, Badge Colab, dan Inisialisasi Lingkungan]**
>
> **Gambar 4.3. Inisialisasi Lingkungan dan Aksesibilitas Google Colab pada `Pipeline_ETL.ipynb`**

Berdasarkan Gambar 4.3, skrip memeriksa keberadaan modul `google.colab` di lingkungan eksekusi. Mekanisme ini memastikan replikasi proses ETL dapat dilakukan oleh penguji atau anggota tim lain pada perangkat berbeda dengan hasil keluaran yang identik.

#### 2. Tahap *Extract* (Ekstraksi Data Mentah)
Pada tahap ekstraksi (Cell 3), Pandas membaca berkas `Data Compile 2021-2025.csv` dengan pengaturan *encoding* UTF-8. Pembacaan awal menghasilkan dimensi dataset mentah sebesar **115.537 baris** dan **39 kolom** atribut. Kolom-kolom tersebut masih memuat data mentah operasional, termasuk parameter kampanye pemasaran (*UTM tags*), rincian slot lowongan, serta format tanggal yang tidak seragam.

*(Panduan Screenshot: Ambil tangkapan layar kode dan output Cell 3 yang menampilkan total 115.537 baris x 39 kolom serta pratinjau 5 baris pertama).*

> **[TEMPATKAN GAMBAR 4.4 DI SINI: Tangkapan Layar Output Ekstraksi Data Mentah pada Cell 3]**
>
> **Gambar 4.4. Hasil Ekstraksi Data Mentah CRM Expa (115.537 Baris)**

Gambar 4.4 menunjukkan struktur awal data mentah sebelum pembersihan. Terlihat bahwa nilai kosong (*NaN*) masih tersebar pada beberapa kolom tahapan seleksi dan alasan penolakan, serta nama kolom masih menggunakan spasi dan huruf kapital sesuai format ekspor asli sistem Expa.

#### 3. Tahap *Transform* (Transformasi dan Pemodelan Dimensional)
Tahap transformasi dibagi menjadi lima langkah berurutan untuk menjaga akurasi data analitik:

1. **Penyaringan Batasan Objek dan Reduksi Atribut (Cell 5):**
   Data disaring secara spesifik untuk pendaftar yang berasal dari AIESEC in Universitas Andalas (`Home LC = 'UNAND'` dan `Home MC = 'Indonesia'`), menyisakan **115.533 baris**. Selanjutnya, sebanyak **15 kolom non-analitis** (seperti `utm_source`, `utm_medium`, `SDG Goal`, `Slot Name`, `Campaign ID`, `Tags`, `Branch Name`, dan `Global Partner`) dihapus sehingga menyisakan 24 kolom inti.

2. **Pembersihan Kohort Seleksi Resmi (Cell 7):**
   Pada data mentah terdapat **40.013 baris** aplikasi berstatus `'open'` yang tidak memiliki catatan tanggal penerimaan (*Accepted*), persetujuan (*Approved*), maupun penolakan (*Rejected*). Baris-baris tersebut merupakan draf pendaftaran yang ditinggalkan tanpa proses seleksi resmi. Eliminasi baris tersebut menghasilkan populasi kohort seleksi bersih sebanyak tepat **75.520 transaksi aplikasi**.

*(Panduan Screenshot: Ambil tangkapan layar kode dan output Cell 7 yang menampilkan log penghapusan 40.013 baris dan hasil akhir 75.520 baris bersih).*

> **[TEMPATKAN GAMBAR 4.5 DI SINI: Tangkapan Layar Output Pembersihan Kohort Seleksi pada Cell 7]**
>
> **Gambar 4.5. Hasil Pembersihan Data Non-Seleksi Menjadi 75.520 Transaksi Bersih**

Berdasarkan Gambar 4.5, penyaringan status `'open'` menurunkan volume transaksi dari 115.533 baris menjadi 75.520 baris. Langkah ini mencegah bias pada perhitungan rasio konversi seleksi di dasbor karena hanya transaksi yang benar-benar masuk ke proses evaluasi yang dipertahankan.

3. **Standarisasi Format Tanggal Campuran (Cell 9):**
   Berkas sumber mengandung format penanggalan yang tidak seragam antara format Amerika (`%m/%d/%y %H:%M`) dan format standar ISO (`%Y-%m-%d`). Skrip menerapkan fungsi parser tanggal fleksibel pada enam kolom tanggal tahapan (`Date Applied`, `Date Accepted`, `Date Approved`, `Date Realized`, `Date Finished`, dan `Date Rejected`). Validasi hasil menunjukkan **100% dari 75.520 baris** memiliki `Date Applied` yang valid dan terdistribusi pada periode 2021–2025 tanpa ada data gagal baca (*Year 0*), yaitu 3.032 pendaftar (2021), 4.784 pendaftar (2022), 19.153 pendaftar (2023), 36.545 pendaftar (2024), dan 12.006 pendaftar (2025).

*(Panduan Screenshot: Ambil tangkapan layar output Cell 9 yang menampilkan persentase kelengkapan tanggal 100% dan tabel sebaran tahun 2021–2025).*

> **[TEMPATKAN GAMBAR 4.6 DI SINI: Tangkapan Layar Validasi Parsing Tanggal dan Sebaran Tahun pada Cell 9]**
>
> **Gambar 4.6. Validasi Standarisasi Tanggal dan Distribusi Volume Tahunan (2021–2025)**

Gambar 4.6 memverifikasi bahwa seluruh 75.520 baris transaksi telah memiliki tanggal pendaftaran yang terbaca sempurna. Selain itu, terlihat distribusi volume yang meningkat tajam pada tahun 2023 dan mencapai puncaknya pada tahun 2024 sebanyak 36.545 aplikasi.

4. **Rekayasa Fitur Indikator Funnel dan Durasi Proses (Cell 11):**
   Skrip membentuk enam indikator biner numerik (`is_applied`, `is_accepted`, `is_approved`, `is_realized`, `is_finished`, `is_rejected`) secara kumulatif. Seorang peserta yang berstatus akhir *Finished* otomatis bernilai `1` pada seluruh tahapan sebelumnya (`is_applied` hingga `is_realized`). Skrip juga menghitung lima metrik durasi waktu proses dalam satuan hari (`days_to_accept`, `days_to_approve`, `days_to_realize`, `days_to_finish`, dan `days_to_reject`). Nilai selisih negatif akibat kekeliruan pencatatan di sistem sumber diubah menjadi kosong (*NaN*) agar tidak merusak rata-rata waktu layanan.

5. **Pemodelan Skema Bintang: 6 Tabel Dimensi dan 1 Tabel Fakta Murni (Cell 13 & Cell 15):**
   Data yang telah bersih dipecah menjadi enam tabel dimensi dengan pemberian kunci pengganti bilangan bulat (*surrogate key*):
   - `dim_participant` (**3.703 baris** peserta unik UNAND dengan PK `ep_id`).
   - `dim_date` (**2.557 baris** kalender harian 2020–2026 dengan PK `date_id` berformat `YYYYMMDD`).
   - `dim_product` (**3 baris** lini program GTa, GTe, GV dengan PK `product_id` dan klasifikasi `duration_type`).
   - `dim_host` (**492 baris** kombinasi unik `host_mc`, `host_region`, dan `host_lc` dengan PK `host_id` untuk mencegah duplikasi komite lokal bernama sama lintas negara, seperti komite MUST di Mesir dan Mongolia).
   - `dim_status` (**5 baris** kategori status akhir resmi dengan PK `status_id`).
   - `dim_rejection_reason` (**13 baris** kategori alasan penolakan standar dengan PK `reason_id`).

   Selanjutnya dibentuk tabel fakta murni `fact_exchange_application` sebanyak **75.520 baris** dan **18 kolom** yang hanya memuat satu *Degenerate Dimension* (`apl_id`), enam *Foreign Keys* (`ep_id`, `applied_date_id`, `product_id`, `host_id`, `status_id`, `reason_id`), enam *Additive Measures* indikator tahapan (`is_*`), serta lima metrik durasi hari (`days_to_*`). Atribut teks deskriptif dan kolom tanggal mentah telah dikeluarkan dari tabel fakta sesuai kaidah *Accumulating Snapshot Fact Table* Ralph Kimball.

*(Panduan Screenshot: Ambil tangkapan layar output Cell 13 dan Cell 15 yang memperlihatkan jumlah baris 6 tabel dimensi dan cuplikan 3 baris pertama tabel fakta murni `fact_exchange_application`).*

> **[TEMPATKAN GAMBAR 4.7 DI SINI: Tangkapan Layar Pembentukan 6 Tabel Dimensi dan Tabel Fakta pada Cell 13 & 15]**
>
> **Gambar 4.7. Pembentukan Enam Tabel Dimensi dan Tabel Fakta `fact_exchange_application`**

Berdasarkan Gambar 4.7, tabel fakta yang dihasilkan telah sepenuhnya berisi kunci relasi angka dan metrik pengukuran numerik. Struktur ini memastikan proses penggabungan tabel (*JOIN*) oleh server API berjalan presisi tanpa menyebabkan pelipatgandaan baris.

#### 4. Tahap *Load* dan Audit Integritas Relasional (Cell 17 & Cell 19)
Pada tahap pemuatan (Cell 17), ketujuh tabel bersih diekspor ke direktori `data/processed/` dalam format CSV sebagai arsip lokal, kemudian dimuat ke basis data PostgreSQL `aiesec_dw` menggunakan SQLAlchemy dengan metode *Full Refresh*. Skrip menjalankan perintah `DROP TABLE IF EXISTS ... CASCADE` sebelum mengunggah tabel baru guna mencegah duplikasi data jika notebook dijalankan berulang kali. Setelah tabel terbentuk, skrip mengeksekusi perintah DDL `ALTER TABLE ... ADD PRIMARY KEY` untuk menetapkan kunci utama pada keenam tabel dimensi.

Pada tahap verifikasi akhir (Cell 19), skrip menguji kecocokan seluruh kunci asing pada 75.520 baris tabel fakta terhadap kunci utama di keenam tabel dimensi. Hasil audit menunjukkan **100% cocok (Valid)** pada seluruh relasi tanpa ada rekaman yatim (*orphan records*).

*(Panduan Screenshot: Ambil tangkapan layar output Cell 17 dan Cell 19 yang menampilkan status berhasil muat ke PostgreSQL `aiesec_dw`, rekap volume tahunan, rekap lini program, dan hasil audit 6 Foreign Key 100% Valid).*

> **[TEMPATKAN GAMBAR 4.8 DI SINI: Tangkapan Layar Pemuatan ke PostgreSQL dan Audit Integritas Relasi pada Cell 17 & 19]**
>
> **Gambar 4.8. Pemuatan Data ke PostgreSQL dan Hasil Audit Integritas *Star Schema***

Gambar 4.8 mengonfirmasi bahwa seluruh 75.520 transaksi aplikasi telah termuat ke PostgreSQL `aiesec_dw`. Rekapitulasi produk menunjukkan dominasi program Global Talent (GTa) sebesar 53.237 pendaftar (70,5%), diikuti Global Teacher (GTe) sebesar 12.025 pendaftar (15,9%), dan Global Volunteer (GV) sebesar 10.258 pendaftar (13,6%). Seluruh enam pengecekan kunci asing berstatus valid 100%, sehingga basis data siap digunakan oleh layanan REST API dan dasbor visualisasi.

---

## Lampiran A. Struktur Project

Keseluruhan berkas kode sumber, dataset mentah, data olahan, notebook ETL, layanan *backend*, antarmuka *frontend*, serta dokumentasi proyek ExpaLens disusun dalam struktur direktori berikut:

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
│   ├── public/                        # Aset statis, ikon PWA, dan data topologi peta dunia
│   ├── src/
│   │   ├── components/                # Komponen UI (Sidebar, Header, Filter Drawer, dsb.)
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
├── API_CONTRACT.md                    # Dokumentasi struktur endpoint dan format payload API
├── DESIGN.md                          # Panduan sistem desain antarmuka dan palet warna AIESEC
├── PRD.md                             # Dokumen spesifikasi kebutuhan produk (PRD)
├── README.md                          # Dokumentasi instalasi dan panduan menjalankan sistem
└── requirements.txt                   # Daftar pustaka Python untuk ETL dan Backend API
```

**Keterangan Ringkas Direktori Utama:**
- **`backend/`**: Berisi kode Python FastAPI yang menjadi perantara antara basis data PostgreSQL `aiesec_dw` dan antarmuka dasbor. Seluruh kueri agregasi SQL, penyaringan parameter dinamis, serta kalkulasi metrik terpusat di dalam folder ini.
- **`data/`**: Terbagi menjadi dua subdirektori, yaitu `raw/` untuk menyimpan berkas CSV mentah asli dari sistem Expa yang tidak boleh dimodifikasi, serta `processed/` untuk menyimpan arsip CSV bersih dari tujuh tabel *Star Schema* hasil keluaran ETL.
- **`database/`**: Menyimpan skrip SQL DDL sebagai dokumentasi struktur fisik relasional tabel dimensi dan tabel fakta pada PostgreSQL.
- **`docs/`**: Menyimpan seluruh dokumen tahapan proyek mulai dari Milestone 1 hingga Milestone 4 serta pedoman visual resmi AIESEC (*Blue Book*).
- **`frontend/`**: Menyimpan seluruh kode sumber antarmuka pengguna berbasis React, Vite, dan Tailwind CSS yang terbagi menjadi lima halaman modul analitik utama.
- **`notebooks/`**: Menyimpan berkas `Pipeline_ETL.ipynb` yang mengeksekusi seluruh tahapan ETL secara reproduktif baik di perangkat lokal maupun Google Colab.

---

## Lampiran B. Requirements / Library

Pengembangan sistem BI ExpaLens memanfaatkan dua kelompok dependensi pustaka, yaitu pustaka Python untuk proses ETL dan layanan *backend* (`requirements.txt`), serta pustaka JavaScript/NPM untuk pembangunan antarmuka dan visualisasi dasbor (`frontend/package.json`).

### 1. Dependensi Python (ETL dan Backend API)

##### **Tabel B.1. Daftar Pustaka Python (`requirements.txt`)**

| No | Nama Pustaka | Versi Minimum | Kategori | Peran dalam Sistem |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `pandas` | `>=2.0.0` | ETL & Olah Data | Membaca berkas CSV mentah, pembersihan data, parsing tanggal, dan pembentukan tabel *Star Schema*. |
| 2 | `numpy` | `>=1.24.0` | ETL & Komputasi | Operasi numerik vektorisasi, kalkulasi durasi hari, dan penanganan nilai kosong (*NaN*). |
| 3 | `sqlalchemy` | `>=2.0.0` | Konektor Database | *Engine* koneksi basis data PostgreSQL, pemuatan tabel (`to_sql`), dan eksekusi kueri SQL berparameter. |
| 4 | `psycopg2-binary` | `>=2.9.9` | Driver Database | Driver tingkat rendah penghubung Python dengan server DBMS PostgreSQL. |
| 5 | `fastapi` | `>=0.110.0` | Backend API | Kerangka kerja penyedia endpoint REST API untuk menyuplai data JSON ke dasbor. |
| 6 | `uvicorn` | `>=0.28.0` | Server ASGI | Server aplikasi berkinerja tinggi untuk menjalankan layanan FastAPI secara lokal. |
| 7 | `pydantic` | `>=2.0.0` | Validasi Data | Validasi tipe data parameter filter dan skema respons API secara otomatis. |
| 8 | `python-dotenv` | `>=1.0.0` | Konfigurasi | Membaca variabel kredensial basis data dari berkas `.env` secara aman. |

### 2. Dependensi Frontend JavaScript / NPM (Dasbor BI)

##### **Tabel B.2. Daftar Pustaka Frontend (`frontend/package.json`)**

| No | Nama Pustaka | Versi | Kategori | Peran dalam Sistem |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `react` & `react-dom` | `^19.3.1` | Core UI | Pustaka utama pembangunan antarmuka komponen interaktif dasbor SPA. |
| 2 | `vite` | `^8.3.6` | Build Tool | Server pengembang cepat (*Hot Module Replacement*) dan pengemas aset produksi. |
| 3 | `tailwindcss` & `@tailwindcss/vite` | `^4.3.5` | Styling | Kerangka kerja CSS berbasis utilitas untuk tata letak responsif dan tema warna AIESEC. |
| 4 | `recharts` | `^3.11.0` | Visualisasi Grafik | Pembangunan grafik garis (*multi-line*), grafik batang (*clustered bar*), dan *scatter plot*. |
| 5 | `leaflet` & `react-leaflet` | `^1.9.4` / `^5.0.0` | Visualisasi Peta | Pembuatan peta dunia datar interaktif dengan penanda lingkaran (*bubble markers*) dan *click-to-filter*. |
| 6 | `react-simple-maps` & `topojson-client` | `^5.0.5` / `^3.1.0` | Geospatial | Dukungan pembacaan batas wilayah peta vektor dan koordinat negara. |
| 7 | `d3-scale` | `^4.0.3` | Skala Visual | Perhitungan skala gradasi warna dan proporsi ukuran elemen visualisasi peta/matriks. |
| 8 | `axios` | `^1.21.1` | HTTP Client | Pengiriman permintaan asinkron ke endpoint backend FastAPI dengan parameter penyaring aktif. |
| 9 | `lucide-react` | `^1.78.0` | Ikonografi | Penyediaan ikon antarmuka minimalis standar profesional tanpa penggunaan emoji. |
| 10 | `vite-plugin-pwa` | `^2.0.0` | PWA | Registrasi *Service Worker* dan *Web App Manifest* agar dasbor dapat diinstal sebagai aplikasi PWA. |
