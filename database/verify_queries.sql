-- ==============================================================================
-- KUERI VERIFIKASI & REKONSILIASI DATA MART POSTGRESQL (aiesec_dw)
-- Transaction Fact Table: One Row Per Application Status Event
-- ==============================================================================

-- 1. Pengecekan Jumlah Baris Seluruh Tabel
SELECT 'fact_exchange_application' AS table_name, COUNT(*) AS row_count, 'Target: 156,268 baris status event' AS status FROM fact_exchange_application
UNION ALL
SELECT 'distinct_applications', COUNT(DISTINCT application_record_id), 'Target: 75,520 pengajuan unik' FROM fact_exchange_application
UNION ALL
SELECT 'dim_participant', COUNT(*), 'Target: 3,703 baris' FROM dim_participant
UNION ALL
SELECT 'dim_host', COUNT(*), 'Target: 492 baris' FROM dim_host
UNION ALL
SELECT 'dim_product', COUNT(*), 'Target: 3 baris (GV, GTa, GTe)' FROM dim_product
UNION ALL
SELECT 'dim_status', COUNT(*), 'Target: 7 baris status kejadian' FROM dim_status
UNION ALL
SELECT 'dim_rejection_reason', COUNT(*), 'Target: 13 baris (12 Alasan + Not Rejected)' FROM dim_rejection_reason
UNION ALL
SELECT 'dim_date', COUNT(*), 'Target: 2,557 baris (2020-2026)' FROM dim_date;

-- 2. Pengecekan Integritas Kunci Asing (Foreign Key Orphan Check)
SELECT 'Orphan Participant FK' AS check_name, COUNT(*) AS invalid_count
FROM fact_exchange_application f
LEFT JOIN dim_participant d ON f.ep_id = d.ep_id
WHERE d.ep_id IS NULL
UNION ALL
SELECT 'Orphan Date FK', COUNT(*)
FROM fact_exchange_application f
LEFT JOIN dim_date d ON f.date_id = d.date_id
WHERE d.date_id IS NULL
UNION ALL
SELECT 'Orphan Product FK', COUNT(*)
FROM fact_exchange_application f
LEFT JOIN dim_product d ON f.product_id = d.product_id
WHERE d.product_id IS NULL
UNION ALL
SELECT 'Orphan Host FK', COUNT(*)
FROM fact_exchange_application f
LEFT JOIN dim_host d ON f.host_id = d.host_id
WHERE d.host_id IS NULL
UNION ALL
SELECT 'Orphan Status FK', COUNT(*)
FROM fact_exchange_application f
LEFT JOIN dim_status d ON f.status_id = d.status_id
WHERE d.status_id IS NULL
UNION ALL
SELECT 'Orphan Reason FK', COUNT(*)
FROM fact_exchange_application f
LEFT JOIN dim_rejection_reason d ON f.reason_id = d.reason_id
WHERE d.reason_id IS NULL;

-- 3. Verifikasi Distribusi Status Event
SELECT
    st.status_id,
    st.status_name,
    st.stage_order,
    st.rejection_stage,
    COUNT(f.fact_id) AS total_events
FROM fact_exchange_application f
JOIN dim_status st ON f.status_id = st.status_id
GROUP BY st.status_id, st.status_name, st.stage_order, st.rejection_stage
ORDER BY st.status_id;
