-- ==============================================================================
-- DDL DATA MART STAR SCHEMA - AIESEC in UNAND OUTGOING EXCHANGE (aiesec_dw)
-- Transaction Fact Table: One Row Per Application Status Event
-- ==============================================================================

-- 1. Tabel Dimensi Waktu (dim_date)
CREATE TABLE IF NOT EXISTS dim_date (
    date_id INT PRIMARY KEY,                 -- Format integer YYYYMMDD (misal: 20210515)
    full_date DATE NOT NULL,                 -- Tanggal kalender riil
    year INT NOT NULL,                       -- Tahun kalender (2020-2026)
    month SMALLINT NOT NULL,                 -- Angka bulan (1-12)
    day SMALLINT NOT NULL,                   -- Hari dalam bulan (1-31)
    quarter SMALLINT NOT NULL,               -- Kuartal (1-4)
    day_name VARCHAR(20) NOT NULL,           -- Nama hari (Monday - Sunday)
    is_weekend SMALLINT NOT NULL,            -- Flag akhir pekan pada dimensi (1 jika Sabtu/Minggu, 0 jika bukan)
    month_name VARCHAR(20) NOT NULL          -- Nama bulan (Januari - Desember)
);

-- 2. Tabel Dimensi Peserta (dim_participant)
CREATE TABLE IF NOT EXISTS dim_participant (
    ep_id VARCHAR(64) PRIMARY KEY,           -- Exchange Participant ID unik
    home_lc VARCHAR(100) NOT NULL,           -- Komite lokal asal (UNAND)
    home_mc VARCHAR(100) NOT NULL,           -- Komite nasional asal (Indonesia)
    home_region VARCHAR(100) NOT NULL        -- Kawasan asal (Asia Pacific)
);

-- 3. Tabel Dimensi Komite Mitra & Lokasi Tujuan (dim_host)
CREATE TABLE IF NOT EXISTS dim_host (
    host_id INT PRIMARY KEY,                 -- Surrogate key unik kombinasi host_mc, host_region, host_lc
    host_mc VARCHAR(100) NOT NULL,           -- Negara tujuan
    host_region VARCHAR(100) NOT NULL,       -- Kawasan/benua tujuan
    host_lc VARCHAR(200) NOT NULL            -- Komite lokal / universitas mitra tujuan
);

-- 4. Tabel Dimensi Program Pertukaran (dim_product)
CREATE TABLE IF NOT EXISTS dim_product (
    product_id INT PRIMARY KEY,              -- ID program (1: GTa, 2: GTe, 3: GV (New))
    product_name VARCHAR(50) NOT NULL,       -- Nama program (GTa, GTe, GV (New))
    duration_type VARCHAR(50) NOT NULL       -- Kategori durasi (Short-term / Long-term)
);

-- 5. Tabel Dimensi Status Kejadian (dim_status)
CREATE TABLE IF NOT EXISTS dim_status (
    status_id INT PRIMARY KEY,               -- Surrogate key unik untuk setiap jenis status kejadian (1-7)
    status_name VARCHAR(50) NOT NULL,        -- Nama status kejadian (applied, accepted, approved, realized, finished, rejected)
    stage_order SMALLINT NOT NULL,           -- Urutan tahapan pada corong seleksi (1-5)
    rejection_stage VARCHAR(50) NOT NULL     -- Konteks titik penolakan (Not Rejected, Pre-Accepted, Post-Accepted)
);

-- 6. Tabel Dimensi Alasan Penolakan (dim_rejection_reason)
CREATE TABLE IF NOT EXISTS dim_rejection_reason (
    reason_id INT PRIMARY KEY,               -- ID alasan penolakan (1-13)
    reason_text VARCHAR(255) NOT NULL        -- Deskripsi alasan (termasuk 'Not Rejected')
);

-- 7. Tabel Fakta Kejadian Perubahan Status Aplikasi (fact_exchange_application)
-- Grain: One row per application status event
CREATE TABLE IF NOT EXISTS fact_exchange_application (
    fact_id SERIAL PRIMARY KEY,              -- Surrogate primary key unik per kejadian perubahan status
    application_record_id INT NOT NULL,      -- Degenerate Dimension: ID unik baris pengajuan (1-75520)
    apl_id BIGINT NOT NULL,                  -- Degenerate Dimension: Application ID dari CRM Expa
    ep_id VARCHAR(64) NOT NULL,              -- FK ke dim_participant
    date_id INT NOT NULL,                    -- FK ke dim_date (tanggal terjadinya perubahan status)
    product_id INT NOT NULL,                 -- FK ke dim_product
    host_id INT NOT NULL,                    -- FK ke dim_host
    status_id INT NOT NULL,                  -- FK ke dim_status (jenis status kejadian)
    reason_id INT NOT NULL,                  -- FK ke dim_rejection_reason

    -- Measures Numerik Kejadian
    days_from_prev_stage DOUBLE PRECISION,   -- Selisih hari dari tahap sebelumnya hingga status ini tercapai
    days_from_applied DOUBLE PRECISION,      -- Selisih hari kumulatif sejak tanggal pendaftaran (applied)

    -- Batasan Kunci Asing (Foreign Key Constraints)
    CONSTRAINT fk_fact_participant FOREIGN KEY (ep_id) REFERENCES dim_participant (ep_id) ON DELETE RESTRICT,
    CONSTRAINT fk_fact_date FOREIGN KEY (date_id) REFERENCES dim_date (date_id) ON DELETE RESTRICT,
    CONSTRAINT fk_fact_product FOREIGN KEY (product_id) REFERENCES dim_product (product_id) ON DELETE RESTRICT,
    CONSTRAINT fk_fact_host FOREIGN KEY (host_id) REFERENCES dim_host (host_id) ON DELETE RESTRICT,
    CONSTRAINT fk_fact_status FOREIGN KEY (status_id) REFERENCES dim_status (status_id) ON DELETE RESTRICT,
    CONSTRAINT fk_fact_rejection FOREIGN KEY (reason_id) REFERENCES dim_rejection_reason (reason_id) ON DELETE RESTRICT
);

-- Pembuatan Indeks untuk Kueri Analitik Cepat pada Dashboard
CREATE INDEX IF NOT EXISTS idx_fact_app_record ON fact_exchange_application(application_record_id);
CREATE INDEX IF NOT EXISTS idx_fact_date ON fact_exchange_application(date_id);
CREATE INDEX IF NOT EXISTS idx_fact_product ON fact_exchange_application(product_id);
CREATE INDEX IF NOT EXISTS idx_fact_host ON fact_exchange_application(host_id);
CREATE INDEX IF NOT EXISTS idx_fact_status ON fact_exchange_application(status_id);
CREATE INDEX IF NOT EXISTS idx_fact_reason ON fact_exchange_application(reason_id);
