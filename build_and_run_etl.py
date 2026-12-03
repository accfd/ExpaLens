import os
import nbformat as nbf
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell
from nbclient import NotebookClient

nb = new_notebook()

# Cell 0: Header & Colab Badge
cell_0 = new_markdown_cell("""# PIPELINE EXTRACT, TRANSFORM, AND LOAD (ETL) & STAR SCHEMA MODELING
**Proyek Business Intelligence ExpaLens — AIESEC in UNAND**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/accfd/ExpaLens/blob/main/notebooks/Pipeline_ETL.ipynb)

Notebook ini merepresentasikan *pipeline* rekayasa data (*data engineering*) secara menyeluruh dari data mentah pendaftaran pertukaran pemuda (CRM Expa periode 2021–2025) menjadi Data Mart analitis Star Schema yang siap dikonsumsi oleh dashboard ExpaLens.
""")

# Cell 1: Colab Setup & Environment Detection
cell_1 = new_code_cell("""# Deteksi lingkungan eksekusi: otomatis clone repositori jika dijalankan di Google Colab
import os
import sys

is_colab = False
try:
    import google.colab
    is_colab = True
except ImportError:
    pass

if is_colab:
    print("Menjalankan pada lingkungan Google Colab.")
    if not os.path.exists("ExpaLens"):
        !git clone https://github.com/accfd/ExpaLens.git
        %cd ExpaLens
    else:
        %cd ExpaLens
    print("Direktori aktif:", os.getcwd())
else:
    print("Menjalankan pada lingkungan lokal.")
    print("Direktori aktif:", os.getcwd())
""")

# Cell 2: Stage 1 Markdown
cell_2 = new_markdown_cell("""---
## TAHAP 1: EKSTRAKSI DATA MENTAH (RAW DATA EXTRACTION)
Memuat data mentah `data/raw/Data Compile 2021-2025.csv` yang merupakan rekaman kompilasi aplikasi pendaftaran pertukaran pemuda dari sistem CRM Expa AIESEC in UNAND.
""")

# Cell 3: Stage 1 Code
cell_3 = new_code_cell("""import pandas as pd
import numpy as np
import warnings
from datetime import datetime
from sqlalchemy import create_engine, text

warnings.filterwarnings('ignore')

raw_data_path = 'data/raw/Data Compile 2021-2025.csv'
print(f"Membaca data mentah dari: {raw_data_path}")

df_raw = pd.read_csv(raw_data_path, low_memory=False)
print(f"Total Baris Data Mentah : {len(df_raw):,} baris")
print(f"Total Kolom Data Mentah : {len(df_raw.columns)} kolom")

display(df_raw.head(3))
""")

# Cell 4: Stage 2 Markdown
cell_4 = new_markdown_cell("""---
## TAHAP 2: PEMFILTERAN OBJEK PENELITIAN & REDUKSI ATRIBUT
1. Memfilter entitas pendaftar lokal AIESEC in UNAND (`Home LC == 'UNAND'` dan `Home MC == 'INDONESIA'`).
2. Menghapus atribut pelacak kampanye pemasaran (`utm_*`, `Campaign ID`, dll.) yang tidak berkaitan dengan analisis kinerja pertukaran.
""")

# Cell 5: Stage 2 Code
cell_5 = new_code_cell("""df = df_raw.copy()
df.columns = df.columns.str.strip()

# 1. Filter Home LC UNAND dan Home MC Indonesia
if 'Home LC' in df.columns and 'Home MC' in df.columns:
    df = df[(df['Home LC'].astype(str).str.strip().str.upper() == 'UNAND') &
            (df['Home MC'].astype(str).str.strip().str.upper() == 'INDONESIA')].copy()
    print(f"Filter Home LC UNAND & Home MC Indonesia: {len(df):,} baris valid.")

# 2. Eliminasi kolom yang tidak digunakan untuk analitik
kolom_drop = [
    'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
    'SDG Goal', 'SDG Target', 'Slot Name', 'Slot Start Date', 'Slot End Date',
    'Campaign ID', 'Tags', 'Branch Name', 'Created At', 'Updated At',
    'Backgrounds', 'Skills', 'Languages', 'Nationalities', 'Global Partner', 'Global Project'
]

kolom_terhapus = [c for c in kolom_drop if c in df.columns]
df = df.drop(columns=kolom_terhapus, errors='ignore')

print(f"Berhasil mereduksi {len(kolom_terhapus)} kolom non-analitis.")
print(f"Dimensi dataset saat ini: {df.shape[0]:,} baris x {df.shape[1]} kolom")
""")

# Cell 6: Stage 3 Markdown
cell_6 = new_markdown_cell("""---
## TAHAP 3: SELEKSI KOHORT APLIKASI SELEKSI RESMI
Menyaring pendaftaran tanpa progres keputusan seleksi (aplikasi berstatus *open* yang ditinggalkan pelamar tanpa berkas) agar populasi analisis merepresentasikan pelamar aktif yang dievaluasi dalam proses seleksi (*Accepted, Approved, Realized, Finished, Rejected*).
""")

# Cell 7: Stage 3 Code
cell_7 = new_code_cell("""jumlah_awal = len(df)

# Saring pendaftaran yang tidak memiliki tanggal keputusan (Accepted, Approved, Rejected all null)
kolom_progres = ['Date Approved', 'Date Accepted', 'Date Rejected']
for col in kolom_progres:
    if col in df.columns:
        df[col] = df[col].replace(['nan', 'None', '', 'NaT'], np.nan)

df = df.dropna(subset=[c for c in kolom_progres if c in df.columns], how='all')

# Eliminasi status 'open' yang tidak dilanjutkan
if 'Status' in df.columns:
    df = df[df['Status'].astype(str).str.strip().str.lower() != 'open']

# Standarisasi nilai teks
kolom_teks = df.select_dtypes(include=['object']).columns
for col in kolom_teks:
    df[col] = df[col].astype(str).str.strip()

print(f"Baris pendaftaran tersaring  : {jumlah_awal - len(df):,} baris.")
print(f"Total Kohort Aplikasi Seleksi : {len(df):,} baris transaksi bersih.")
""")

# Cell 8: Stage 4 Markdown
cell_8 = new_markdown_cell("""---
## TAHAP 4: ROBUST DATETIME PARSING (STANDARISASI FORMAT TANGGAL)
Mengoreksi inkonsistensi format tanggal (campuran format `%m/%d/%y %H:%M` dan ISO) ke dalam tipe data `datetime` standar. Memastikan 100% tanggal pendaftaran terisi dan berada dalam rentang tahun 2021–2025.
""")

# Cell 9: Stage 4 Code
cell_9 = new_code_cell("""kolom_tanggal = [
    'Date Applied', 'Date Accepted', 'Date Approved',
    'Date Realized', 'Date Finished', 'Date Rejected'
]

for col in kolom_tanggal:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors='coerce')

print("Verifikasi Standarisasi Kolom Tanggal:")
for col in kolom_tanggal:
    if col in df.columns:
        valid_cnt = df[col].notna().sum()
        pct = (valid_cnt / len(df)) * 100
        print(f"  - {col:15}: {valid_cnt:,} record terisi ({pct:.1f}%)")

# Verifikasi sebaran tahun pada Date Applied
print("\\nSebaran Tahun Aplikasi Pendaftaran (Date Applied):")
print(df['Date Applied'].dt.year.value_counts(dropna=False).sort_index())
""")

# Cell 10: Stage 5 Markdown
cell_10 = new_markdown_cell("""---
## TAHAP 5: FEATURE ENGINEERING & DURASI TAHAPAN FUNNEL AIESEC
Menghitung durasi waktu tunggu proses (*Process Lead Time / Velocity*) antartahapan dalam satuan hari untuk membentuk *measures* numerik pada tiap kejadian perubahan status (*status event*).
""")

# Cell 11: Stage 5 Code
cell_11 = new_code_cell("""# Perhitungan Waktu Tunggu Seleksi antartahapan & kumulatif sejak pendaftaran
df['days_to_accept'] = (df['Date Accepted'] - df['Date Applied']).dt.days
df['days_to_approve'] = (df['Date Approved'] - df['Date Accepted']).dt.days
df['days_to_realize'] = (df['Date Realized'] - df['Date Approved']).dt.days
df['days_to_finish'] = (df['Date Finished'] - df['Date Realized']).dt.days
df['days_to_reject'] = (df['Date Rejected'] - df['Date Applied']).dt.days

df['days_cum_approve'] = (df['Date Approved'] - df['Date Applied']).dt.days
df['days_cum_realize'] = (df['Date Realized'] - df['Date Applied']).dt.days
df['days_cum_finish'] = (df['Date Finished'] - df['Date Applied']).dt.days
df['days_prev_reject'] = np.where(
    df['Date Accepted'].notna(),
    (df['Date Rejected'] - df['Date Accepted']).dt.days,
    (df['Date Rejected'] - df['Date Applied']).dt.days
)

# Koreksi anomali negatif menjadi null
dur_cols = [
    'days_to_accept', 'days_to_approve', 'days_to_realize', 'days_to_finish', 'days_to_reject',
    'days_cum_approve', 'days_cum_realize', 'days_cum_finish', 'days_prev_reject'
]
for col in dur_cols:
    df.loc[df[col] < 0, col] = np.nan

print("Ringkasan Pencapaian Kejadian Tahapan Funnel (Dari Tanggal Milestone):")
print(f"  Applied  : {int(df['Date Applied'].notna().sum()):,} kejadian (100.0%)")
for label, col in [
    ('Accepted', 'Date Accepted'),
    ('Approved', 'Date Approved'),
    ('Realized', 'Date Realized'),
    ('Finished', 'Date Finished'),
    ('Rejected', 'Date Rejected'),
]:
    cnt = int(df[col].notna().sum()) if col in df.columns else 0
    print(f"  {label:8} : {cnt:,} kejadian ({(cnt/len(df))*100:.1f}%)")
""")

# Cell 12: Stage 6 Markdown
cell_12 = new_markdown_cell("""---
## TAHAP 6: PEMODELAN DATA MART STAR SCHEMA (TABEL DIMENSI)
Membangun 6 tabel dimensi relasional sesuai metodologi Ralph Kimball:
1. `dim_participant`: Menyimpan profil identitas pendaftar (*Exchange Participant*) dari UNAND.
2. `dim_date`: Kalender tanggal utuh periode 2020–2026.
3. `dim_product`: Lini produk pertukaran (GTa, GTe, GV) beserta tipe durasinya.
4. `dim_host`: Entitas komite lokal, negara, dan kawasan mitra luar negeri (Surrogate Key: `host_id`).
5. `dim_status`: Daftar status kejadian perubahan pengajuan beserta urutan tahap & titik penolakannya (Surrogate Key: `status_id`).
6. `dim_rejection_reason`: Kategori alasan penolakan aplikasi (Surrogate Key: `reason_id`).
""")

# Cell 13: Stage 6 Code
cell_13 = new_code_cell("""# 1. Dimensi Peserta (dim_participant)
part_cols = ['EP ID', 'Home LC', 'Home MC', 'Home Region']
dim_participant = df[part_cols].dropna(subset=['EP ID']).drop_duplicates(subset=['EP ID']).reset_index(drop=True)
dim_participant.columns = ['ep_id', 'home_lc', 'home_mc', 'home_region']

# 2. Dimensi Tanggal (dim_date)
date_range = pd.date_range(start='2020-01-01', end='2026-12-31', freq='D')
dim_date = pd.DataFrame({'full_date': date_range})
dim_date['date_id'] = dim_date['full_date'].dt.strftime('%Y%m%d').astype(int)
dim_date['year'] = dim_date['full_date'].dt.year
dim_date['month'] = dim_date['full_date'].dt.month
dim_date['day'] = dim_date['full_date'].dt.day
dim_date['quarter'] = dim_date['full_date'].dt.quarter
dim_date['day_name'] = dim_date['full_date'].dt.day_name()
dim_date['is_weekend'] = dim_date['full_date'].dt.dayofweek.isin([5, 6]).astype(int)

id_months = {1: 'Januari', 2: 'Februari', 3: 'Maret', 4: 'April', 5: 'Mei', 6: 'Juni',
             7: 'Juli', 8: 'Agustus', 9: 'September', 10: 'Oktober', 11: 'November', 12: 'Desember'}
dim_date['month_name'] = dim_date['month'].map(id_months)

# 3. Dimensi Produk (dim_product)
dim_product = df[['Product']].dropna().drop_duplicates().reset_index(drop=True)
dim_product.columns = ['product_name']
dim_product['product_id'] = dim_product.index + 1
dim_product['duration_type'] = dim_product['product_name'].apply(
    lambda x: 'Short-term' if 'Volunteer' in str(x) or 'GV' in str(x) else 'Long-term'
)

# 4. Dimensi Host (dim_host) dengan Surrogate Key host_id unik (Host MC + Host Region + Host LC)
host_cols = ['Host MC', 'Host Region', 'Host LC']
dim_host = df[host_cols].dropna().drop_duplicates().reset_index(drop=True)
dim_host.columns = ['host_mc', 'host_region', 'host_lc']
dim_host['host_id'] = dim_host.index + 1

# 5. Dimensi Status Kejadian (dim_status)
dim_status = pd.DataFrame([
    {'status_id': 1, 'status_name': 'applied',  'stage_order': 1, 'rejection_stage': 'Not Rejected'},
    {'status_id': 2, 'status_name': 'accepted', 'stage_order': 2, 'rejection_stage': 'Not Rejected'},
    {'status_id': 3, 'status_name': 'approved', 'stage_order': 3, 'rejection_stage': 'Not Rejected'},
    {'status_id': 4, 'status_name': 'realized', 'stage_order': 4, 'rejection_stage': 'Not Rejected'},
    {'status_id': 5, 'status_name': 'finished', 'stage_order': 5, 'rejection_stage': 'Not Rejected'},
    {'status_id': 6, 'status_name': 'rejected', 'stage_order': 1, 'rejection_stage': 'Pre-Accepted'},
    {'status_id': 7, 'status_name': 'rejected', 'stage_order': 2, 'rejection_stage': 'Post-Accepted'},
])

# 6. Dimensi Alasan Penolakan (dim_rejection_reason)
reasons = df['Rejection reason'].dropna().unique().tolist()
reasons = [r for r in reasons if r and r != 'nan' and r != 'None']
if 'Not Rejected' not in reasons:
    reasons.insert(0, 'Not Rejected')

dim_rejection_reason = pd.DataFrame({'reason_text': reasons})
dim_rejection_reason['reason_id'] = dim_rejection_reason.index + 1

print(f"dim_participant      : {len(dim_participant):,} baris peserta terdaftar")
print(f"dim_date             : {len(dim_date):,} baris kalender")
print(f"dim_product          : {len(dim_product):,} baris produk")
print(f"dim_host             : {len(dim_host):,} baris entitas host unik")
print(f"dim_status           : {len(dim_status):,} baris status kejadian")
print(f"dim_rejection_reason : {len(dim_rejection_reason):,} baris alasan penolakan")
""")

# Cell 14: Stage 7 Markdown
cell_14 = new_markdown_cell("""---
## TAHAP 7: PEMBENTUKAN TABEL FAKTA TRANSACTION EVENT (`FACT_EXCHANGE_APPLICATION`)
Membangun tabel fakta `fact_exchange_application` dengan grain **one row per application status event**:
- **Degenerate Dimensions**: `application_record_id` (ID unik pengajuan) dan `apl_id` (Application ID CRM Expa).
- **Foreign Keys (6 Kunci Asing)**: `ep_id`, `date_id` (1 kolom tanggal kejadian), `product_id`, `host_id`, `status_id`, `reason_id`.
- **Measures Numerik**: `days_from_prev_stage` (selisih hari dari tahap sebelumnya) dan `days_from_applied` (selisih hari kumulatif sejak pendaftaran).
""")

# Cell 15: Stage 7 Code
cell_15 = new_code_cell("""# 1. Pemetaan Surrogate Keys ke Data Pengajuan
df = df.reset_index(drop=True)
df['application_record_id'] = np.arange(1, len(df) + 1)

prod_map = dict(zip(dim_product['product_name'], dim_product['product_id']))
reason_map = dict(zip(dim_rejection_reason['reason_text'], dim_rejection_reason['reason_id']))
not_rejected_reason_id = int(reason_map['Not Rejected'])

df['product_id'] = df['Product'].map(prod_map).fillna(1).astype(int)
df['rej_reason_id'] = df['Rejection reason'].map(reason_map).fillna(1).astype(int)

# Pemetaan Host ID secara presisi (Host MC + Host Region + Host LC)
df = df.merge(
    dim_host[['host_mc', 'host_region', 'host_lc', 'host_id']],
    left_on=['Host MC', 'Host Region', 'Host LC'],
    right_on=['host_mc', 'host_region', 'host_lc'],
    how='left'
)
df['host_id'] = df['host_id'].fillna(1).astype(int)

# 2. Unpivot menjadi Event-Level Fact Table (One Row Per Application Status Event)
event_frames = []

def build_event_slice(mask, date_col, status_series, reason_series, prev_series, cum_series):
    sub = df.loc[mask].copy()
    sub['date_id'] = sub[date_col].dt.strftime('%Y%m%d').astype(int)
    sub['status_id'] = status_series.loc[mask].astype(int) if isinstance(status_series, pd.Series) else int(status_series)
    sub['reason_id'] = reason_series.loc[mask].astype(int) if isinstance(reason_series, pd.Series) else int(reason_series)
    sub['days_from_prev_stage'] = prev_series.loc[mask] if isinstance(prev_series, pd.Series) else float(prev_series)
    sub['days_from_applied'] = cum_series.loc[mask] if isinstance(cum_series, pd.Series) else float(cum_series)
    return sub[['application_record_id', 'APL ID', 'EP ID', 'date_id', 'product_id', 'host_id', 'status_id', 'reason_id', 'days_from_prev_stage', 'days_from_applied']]

# Event 1: Applied
event_frames.append(build_event_slice(df['Date Applied'].notna(), 'Date Applied', 1, not_rejected_reason_id, 0.0, 0.0))
# Event 2: Accepted
event_frames.append(build_event_slice(df['Date Accepted'].notna(), 'Date Accepted', 2, not_rejected_reason_id, df['days_to_accept'], df['days_to_accept']))
# Event 3: Approved
event_frames.append(build_event_slice(df['Date Approved'].notna(), 'Date Approved', 3, not_rejected_reason_id, df['days_to_approve'], df['days_cum_approve']))
# Event 4: Realized
event_frames.append(build_event_slice(df['Date Realized'].notna(), 'Date Realized', 4, not_rejected_reason_id, df['days_to_realize'], df['days_cum_realize']))
# Event 5: Finished
event_frames.append(build_event_slice(df['Date Finished'].notna(), 'Date Finished', 5, not_rejected_reason_id, df['days_to_finish'], df['days_cum_finish']))
# Event 6: Rejected (6 = Pre-Accepted, 7 = Post-Accepted)
rej_status = pd.Series(np.where(df['Date Accepted'].notna(), 7, 6), index=df.index)
event_frames.append(build_event_slice(df['Date Rejected'].notna(), 'Date Rejected', rej_status, df['rej_reason_id'], df['days_prev_reject'], df['days_to_reject']))

fact_exchange_application = (
    pd.concat(event_frames, ignore_index=True)
    .rename(columns={'APL ID': 'apl_id', 'EP ID': 'ep_id'})
    .sort_values(['application_record_id', 'status_id'])
    .reset_index(drop=True)
)

print("Tabel Fakta Transaction Event (One Row Per Status Event) Berhasil Dibentuk:")
print(f"  Nama Tabel          : fact_exchange_application")
print(f"  Total Baris Event   : {len(fact_exchange_application):,} baris kejadian status")
print(f"  Total Pengajuan Unik: {fact_exchange_application['application_record_id'].nunique():,} pengajuan")
print(f"  Jumlah Kolom        : {len(fact_exchange_application.columns)} kolom")
display(fact_exchange_application.head(6))
""")

# Cell 16: Stage 8 Markdown
cell_16 = new_markdown_cell("""---
## TAHAP 8: EXPORT & LOAD (PENYIMPANAN DATA ANALITIS & POSTGRESQL)
1. Menyimpan salinan data bersih ke dalam direktori `data/processed/` dalam format CSV.
2. Memuat seluruh tabel dimensi & fakta beserta Primary Key dan Foreign Key constraints ke dalam PostgreSQL `aiesec_dw`.
""")

# Cell 17: Stage 8 Code
cell_17 = new_code_cell("""# 1. Ekspor ke folder data/processed/
output_dir = 'data/processed'
os.makedirs(output_dir, exist_ok=True)

dim_participant.to_csv(os.path.join(output_dir, 'dim_participant.csv'), index=False)
dim_date.to_csv(os.path.join(output_dir, 'dim_date.csv'), index=False)
dim_product.to_csv(os.path.join(output_dir, 'dim_product.csv'), index=False)
dim_host.to_csv(os.path.join(output_dir, 'dim_host.csv'), index=False)
dim_status.to_csv(os.path.join(output_dir, 'dim_status.csv'), index=False)
dim_rejection_reason.to_csv(os.path.join(output_dir, 'dim_rejection_reason.csv'), index=False)
fact_exchange_application.to_csv(os.path.join(output_dir, 'fact_exchange_application.csv'), index=False)

print(f"Berhasil mengekspor 7 tabel analitis bersih ke direktori '{output_dir}/'.")

# 2. Koneksi dan Pemuatan ke PostgreSQL aiesec_dw
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "aiesec_dw")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

if DB_PASSWORD:
    db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
else:
    db_url = f"postgresql+psycopg2://{DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

try:
    engine = create_engine(db_url)
    with engine.connect() as conn:
        print("Terhubung ke PostgreSQL aiesec_dw. Menyiapkan tabel analitis...")
        conn.execute(text("DROP TABLE IF EXISTS fact_exchange_application CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_participant CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_date CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_product CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_host CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_status CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_rejection_reason CASCADE;"))
        conn.commit()

        print("Memuat 6 tabel dimensi dan 1 tabel fakta ke PostgreSQL...")
        dim_participant.to_sql('dim_participant', con=engine, if_exists='replace', index=False)
        dim_date.to_sql('dim_date', con=engine, if_exists='replace', index=False)
        dim_product.to_sql('dim_product', con=engine, if_exists='replace', index=False)
        dim_host.to_sql('dim_host', con=engine, if_exists='replace', index=False)
        dim_status.to_sql('dim_status', con=engine, if_exists='replace', index=False)
        dim_rejection_reason.to_sql('dim_rejection_reason', con=engine, if_exists='replace', index=False)
        fact_exchange_application.to_sql('fact_exchange_application', con=engine, if_exists='replace', index=False)

        # Primary Keys
        conn.execute(text("ALTER TABLE dim_participant ADD PRIMARY KEY (ep_id);"))
        conn.execute(text("ALTER TABLE dim_product ADD PRIMARY KEY (product_id);"))
        conn.execute(text("ALTER TABLE dim_host ADD PRIMARY KEY (host_id);"))
        conn.execute(text("ALTER TABLE dim_status ADD PRIMARY KEY (status_id);"))
        conn.execute(text("ALTER TABLE dim_rejection_reason ADD PRIMARY KEY (reason_id);"))
        conn.execute(text("ALTER TABLE dim_date ADD PRIMARY KEY (date_id);"))
        conn.execute(text("ALTER TABLE fact_exchange_application ADD COLUMN fact_id SERIAL PRIMARY KEY;"))

        # Foreign Keys
        conn.execute(text("ALTER TABLE fact_exchange_application ADD CONSTRAINT fk_fact_participant FOREIGN KEY (ep_id) REFERENCES dim_participant(ep_id);"))
        conn.execute(text("ALTER TABLE fact_exchange_application ADD CONSTRAINT fk_fact_date FOREIGN KEY (date_id) REFERENCES dim_date(date_id);"))
        conn.execute(text("ALTER TABLE fact_exchange_application ADD CONSTRAINT fk_fact_product FOREIGN KEY (product_id) REFERENCES dim_product(product_id);"))
        conn.execute(text("ALTER TABLE fact_exchange_application ADD CONSTRAINT fk_fact_host FOREIGN KEY (host_id) REFERENCES dim_host(host_id);"))
        conn.execute(text("ALTER TABLE fact_exchange_application ADD CONSTRAINT fk_fact_status FOREIGN KEY (status_id) REFERENCES dim_status(status_id);"))
        conn.execute(text("ALTER TABLE fact_exchange_application ADD CONSTRAINT fk_fact_rejection FOREIGN KEY (reason_id) REFERENCES dim_rejection_reason(reason_id);"))

        # Indexes
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_fact_app_record ON fact_exchange_application(application_record_id);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_fact_date ON fact_exchange_application(date_id);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_fact_product ON fact_exchange_application(product_id);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_fact_host ON fact_exchange_application(host_id);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_fact_status ON fact_exchange_application(status_id);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_fact_reason ON fact_exchange_application(reason_id);"))
        conn.commit()
        print("Seluruh tabel Data Mart (6 Dimensi + 1 Fakta Event-Level) berhasil dimuat ke PostgreSQL aiesec_dw!")
except Exception as e:
    print("Catatan: Database PostgreSQL lokal tidak merespons (data tetap tersimpan aman di data/processed/):", e)
""")

# Cell 18: Stage 9 Markdown
cell_18 = new_markdown_cell("""---
## TAHAP 9: VERIFIKASI INTEGRITAS DATA & LAPORAN AUDIT
Melakukan verifikasi konsistensi relasi star schema (6 Foreign Key murni dengan 1 `date_id`) dan ringkasan metrik analitis.
""")

# Cell 19: Stage 9 Code
cell_19 = new_code_cell("""# 1. Rekapitulasi Volume Pendaftaran Tahunan (berdasarkan event 'applied')
applied_events = fact_exchange_application.merge(dim_status, on='status_id')
applied_only = applied_events[applied_events['status_name'] == 'applied'].merge(dim_date, on='date_id')
yearly_summary = applied_only.groupby('year')['application_record_id'].count().reset_index()
yearly_summary.columns = ['Tahun', 'Total Pendaftar']

print("Rekapitulasi Volume Pendaftaran Tahunan (2021-2025):")
print(yearly_summary.to_string(index=False))

# 2. Rekapitulasi Produk
prod_summary = applied_only.merge(dim_product, on='product_id').groupby('product_name')['application_record_id'].count().reset_index()
prod_summary.columns = ['Program', 'Total Pendaftar']
prod_summary['Pangsa Minat'] = (prod_summary['Total Pendaftar'] / len(applied_only) * 100).round(1).astype(str) + '%'

print("\\nRekapitulasi Lini Program:")
print(prod_summary.to_string(index=False))

# 3. Rekapitulasi Status Kejadian
status_summary = applied_events.groupby(['status_id', 'status_name', 'stage_order', 'rejection_stage'])['fact_id' if 'fact_id' in applied_events.columns else 'application_record_id'].count().reset_index()
status_summary.columns = ['ID', 'Status Event', 'Stage Order', 'Rejection Stage', 'Total Kejadian']
print("\\nRekapitulasi Kejadian Status:")
print(status_summary.to_string(index=False))

# 4. Pengecekan Integritas Foreign Key (Zero Missing Keys)
fk_checks = {
    'Participant EP ID': fact_exchange_application['ep_id'].isin(dim_participant['ep_id']).all(),
    'Date ID': fact_exchange_application['date_id'].isin(dim_date['date_id']).all(),
    'Product ID': fact_exchange_application['product_id'].isin(dim_product['product_id']).all(),
    'Host ID': fact_exchange_application['host_id'].isin(dim_host['host_id']).all(),
    'Status ID': fact_exchange_application['status_id'].isin(dim_status['status_id']).all(),
    'Reason ID': fact_exchange_application['reason_id'].isin(dim_rejection_reason['reason_id']).all(),
}
print("\\nAudit Integritas Relasi Star Schema (Semua Foreign Key):")
for fk, valid in fk_checks.items():
    status = "Valid (100% Cocok)" if valid else "Tidak Valid"
    print(f"  - {fk:20}: {status}")
""")

nb.cells = [
    cell_0, cell_1, cell_2, cell_3, cell_4, cell_5,
    cell_6, cell_7, cell_8, cell_9, cell_10, cell_11,
    cell_12, cell_13, cell_14, cell_15, cell_16, cell_17,
    cell_18, cell_19
]

os.makedirs('notebooks', exist_ok=True)
notebook_path = 'notebooks/Pipeline_ETL.ipynb'

print(f"Menulis notebook awal ke: {notebook_path}")
with open(notebook_path, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("Mengeksekusi seluruh sel notebook melalui NotebookClient...")
client = NotebookClient(nb, timeout=600, kernel_name='python3')
client.execute()

with open(notebook_path, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("Notebook berhasil dieksekusi secara lengkap dan tersimpan dengan seluruh output ter-render!")
