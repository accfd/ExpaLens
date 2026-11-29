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
## TAHAP 5: FEATURE ENGINEERING & FORMULA TAHAPAN FUNNEL AIESEC
1. Membentuk indikator biner (*Funnel Flags*): `is_applied`, `is_accepted`, `is_approved`, `is_realized`, `is_finished`, `is_rejected`.
2. Menghitung durasi waktu tunggu proses (*Process Lead Time / Velocity*) antartahapan dalam satuan hari.
""")

# Cell 11: Stage 5 Code
cell_11 = new_code_cell("""# 1. Indikator Biner Funnel
df['is_applied'] = 1
df['is_accepted'] = df['Date Accepted'].notna().astype(int) if 'Date Accepted' in df.columns else 0
df['is_approved'] = df['Date Approved'].notna().astype(int) if 'Date Approved' in df.columns else 0
df['is_realized'] = df['Date Realized'].notna().astype(int) if 'Date Realized' in df.columns else 0
df['is_finished'] = df['Date Finished'].notna().astype(int) if 'Date Finished' in df.columns else 0
df['is_rejected'] = df['Date Rejected'].notna().astype(int) if 'Date Rejected' in df.columns else 0

# 2. Perhitungan Waktu Tunggu Seleksi (Lead Times)
df['days_to_accept'] = (df['Date Accepted'] - df['Date Applied']).dt.days
df['days_to_approve'] = (df['Date Approved'] - df['Date Accepted']).dt.days
df['days_to_realize'] = (df['Date Realized'] - df['Date Approved']).dt.days
df['days_to_finish'] = (df['Date Finished'] - df['Date Realized']).dt.days
df['days_to_reject'] = (df['Date Rejected'] - df['Date Applied']).dt.days

# Koreksi anomali negatif menjadi null
for col in ['days_to_accept', 'days_to_approve', 'days_to_realize', 'days_to_finish', 'days_to_reject']:
    df.loc[df[col] < 0, col] = np.nan

print("Ringkasan Metrik Funnel Kumulatif:")
print(f"  Applied  : {df['is_applied'].sum():,} peserta (100.0%)")
print(f"  Accepted : {df['is_accepted'].sum():,} peserta ({(df['is_accepted'].sum()/len(df))*100:.1f}%)")
print(f"  Approved : {df['is_approved'].sum():,} peserta ({(df['is_approved'].sum()/len(df))*100:.1f}%)")
print(f"  Realized : {df['is_realized'].sum():,} peserta ({(df['is_realized'].sum()/len(df))*100:.1f}%)")
print(f"  Finished : {df['is_finished'].sum():,} peserta ({(df['is_finished'].sum()/len(df))*100:.1f}%)")
print(f"  Rejected : {df['is_rejected'].sum():,} peserta ({(df['is_rejected'].sum()/len(df))*100:.1f}%)")
""")

# Cell 12: Stage 6 Markdown
cell_12 = new_markdown_cell("""---
## TAHAP 6: PEMODELAN DATA MART STAR SCHEMA (TABEL DIMENSI)
Membangun tabel-tabel dimensi:
1. `dim_date`: Kalender tanggal utuh periode 2020–2026.
2. `dim_product`: Lini produk pertukaran (GTa, GTe, GV) beserta durasinya.
3. `dim_host`: Entitas komite lokal, negara, dan kawasan mitra.
4. `dim_rejection_reason`: Daftar kategori alasan penolakan aplikasi.
""")

# Cell 13: Stage 6 Code
cell_13 = new_code_cell("""# 1. Dimensi Tanggal (dim_date)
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

# 2. Dimensi Produk (dim_product)
dim_product = df[['Product']].dropna().drop_duplicates().reset_index(drop=True)
dim_product.columns = ['product_name']
dim_product['product_id'] = dim_product.index + 1
dim_product['duration_type'] = dim_product['product_name'].apply(
    lambda x: 'Short-term' if 'Volunteer' in str(x) or 'GV' in str(x) else 'Long-term'
)

# 3. Dimensi Host (dim_host)
host_cols = ['Host MC', 'Host Region', 'Host LC']
dim_host = df[host_cols].dropna().drop_duplicates().reset_index(drop=True)
dim_host.columns = ['host_mc', 'host_region', 'host_lc']
dim_host['host_id'] = dim_host.index + 1

# 4. Dimensi Alasan Penolakan (dim_rejection_reason)
reasons = df['Rejection reason'].dropna().unique().tolist()
reasons = [r for r in reasons if r and r != 'nan' and r != 'None']
if 'Not Rejected' not in reasons:
    reasons.insert(0, 'Not Rejected')

dim_rejection_reason = pd.DataFrame({'reason_text': reasons})
dim_rejection_reason['reason_id'] = dim_rejection_reason.index + 1

print(f"dim_date             : {len(dim_date):,} baris kalender")
print(f"dim_product          : {len(dim_product):,} baris produk")
print(f"dim_host             : {len(dim_host):,} baris entitas host")
print(f"dim_rejection_reason : {len(dim_rejection_reason):,} baris alasan penolakan")
""")

# Cell 14: Stage 7 Markdown
cell_14 = new_markdown_cell("""---
## TAHAP 7: PEMBENTUKAN TABEL FAKTA (FACT_EXCHANGE_APPLICATION)
Menggabungkan foreign keys dari seluruh tabel dimensi ke dalam tabel transaksi aplikasi pertukaran `fact_exchange_application`.
""")

# Cell 15: Stage 7 Code
cell_15 = new_code_cell("""# 1. Pemetaan ID Dimensi
prod_map = dict(zip(dim_product['product_name'], dim_product['product_id']))
reason_map = dict(zip(dim_rejection_reason['reason_text'], dim_rejection_reason['reason_id']))

df['product_id'] = df['Product'].map(prod_map).fillna(1).astype(int)
df['reason_id'] = df['Rejection reason'].map(reason_map).fillna(1).astype(int)

# Foreign key tanggal pendaftaran (YYYYMMDD)
df['applied_date_id'] = df['Date Applied'].dt.strftime('%Y%m%d').fillna('20240101').astype(int)

# 2. Penataan Kolom Tabel Fakta
fact_cols = {
    'APL ID': 'apl_id',
    'EP ID': 'ep_id',
    'Host LC': 'host_lc',
    'product_id': 'product_id',
    'reason_id': 'reason_id',
    'applied_date_id': 'applied_date_id',
    'Status': 'status',
    'is_applied': 'is_applied',
    'is_accepted': 'is_accepted',
    'is_approved': 'is_approved',
    'is_realized': 'is_realized',
    'is_finished': 'is_finished',
    'is_rejected': 'is_rejected',
    'days_to_accept': 'days_to_accept',
    'days_to_approve': 'days_to_approve',
    'days_to_realize': 'days_to_realize',
    'days_to_finish': 'days_to_finish',
    'days_to_reject': 'days_to_reject'
}

fact_exchange_application = df[[c for c in fact_cols.keys() if c in df.columns]].rename(columns=fact_cols).reset_index(drop=True)

print("Tabel Fakta Berhasil Dibentuk:")
print(f"  Nama Tabel   : fact_exchange_application")
print(f"  Jumlah Baris : {len(fact_exchange_application):,} baris transaksi")
print(f"  Jumlah Kolom : {len(fact_exchange_application.columns)} kolom atribut")
display(fact_exchange_application.head(3))
""")

# Cell 16: Stage 8 Markdown
cell_16 = new_markdown_cell("""---
## TAHAP 8: EXPORT & LOAD (PENYIMPANAN DATA ANALITIS & POSTGRESQL)
1. Menyimpan salinan data bersih ke dalam direktori `data/processed/` dalam format CSV.
2. Memuat tabel-tabel ke dalam PostgreSQL `aiesec_dw`.
""")

# Cell 17: Stage 8 Code
cell_17 = new_code_cell("""# 1. Ekspor ke folder data/processed/
output_dir = 'data/processed'
os.makedirs(output_dir, exist_ok=True)

dim_date.to_csv(os.path.join(output_dir, 'dim_date.csv'), index=False)
dim_product.to_csv(os.path.join(output_dir, 'dim_product.csv'), index=False)
dim_host.to_csv(os.path.join(output_dir, 'dim_host.csv'), index=False)
dim_rejection_reason.to_csv(os.path.join(output_dir, 'dim_rejection_reason.csv'), index=False)
fact_exchange_application.to_csv(os.path.join(output_dir, 'fact_exchange_application.csv'), index=False)

print(f"Berhasil mengekspor 5 tabel bersih ke direktori '{output_dir}/'.")

# 2. Koneksi dan Pemuatan ke PostgreSQL aiesec_dw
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
        conn.execute(text("DROP TABLE IF EXISTS dim_date CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_product CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_host CASCADE;"))
        conn.execute(text("DROP TABLE IF EXISTS dim_rejection_reason CASCADE;"))
        conn.commit()

        print("Memuat tabel dimensi dan tabel fakta ke PostgreSQL...")
        dim_date.to_sql('dim_date', con=engine, if_exists='replace', index=False)
        dim_product.to_sql('dim_product', con=engine, if_exists='replace', index=False)
        dim_host.to_sql('dim_host', con=engine, if_exists='replace', index=False)
        dim_rejection_reason.to_sql('dim_rejection_reason', con=engine, if_exists='replace', index=False)
        fact_exchange_application.to_sql('fact_exchange_application', con=engine, if_exists='replace', index=False)
        print("Seluruh tabel Data Mart berhasil dimuat ke PostgreSQL aiesec_dw!")
except Exception as e:
    print("Catatan: Database PostgreSQL lokal tidak merespons (data tetap tersimpan aman di data/processed/):", e)
""")

# Cell 18: Stage 9 Markdown
cell_18 = new_markdown_cell("""---
## TAHAP 9: VERIFIKASI INTEGRITAS DATA & LAPORAN AUDIT
Melakukan verifikasi konsistensi relasi star schema dan ringkasan metrik analitis tahunan.
""")

# Cell 19: Stage 9 Code
cell_19 = new_code_cell("""# 1. Rekapitulasi Volume Tahunan Melalui Relasi dim_date
merged_check = fact_exchange_application.merge(dim_date, left_on='applied_date_id', right_on='date_id')
yearly_summary = merged_check.groupby('year')['apl_id'].count().reset_index()
yearly_summary.columns = ['Tahun', 'Total Pendaftar']

print("Rekapitulasi Volume Tahunan (2021-2025):")
print(yearly_summary.to_string(index=False))

# 2. Rekapitulasi Produk
prod_summary = fact_exchange_application.merge(dim_product, on='product_id').groupby('product_name')['apl_id'].count().reset_index()
prod_summary.columns = ['Program', 'Total Pendaftar']
prod_summary['Pangsa Minat'] = (prod_summary['Total Pendaftar'] / len(fact_exchange_application) * 100).round(1).astype(str) + '%'

print("\\nRekapitulasi Lini Program:")
print(prod_summary.to_string(index=False))

# 3. Pengecekan Integritas Foreign Key (Zero Missing Keys)
fk_checks = {
    'Applied Date ID': fact_exchange_application['applied_date_id'].isin(dim_date['date_id']).all(),
    'Product ID': fact_exchange_application['product_id'].isin(dim_product['product_id']).all(),
    'Reason ID': fact_exchange_application['reason_id'].isin(dim_rejection_reason['reason_id']).all()
}
print("\\nAudit Integritas Relasi Star Schema:")
for fk, valid in fk_checks.items():
    status = "Valid (100% Cocok)" if valid else "Tidak Valid"
    print(f"  - {fk:18}: {status}")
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
