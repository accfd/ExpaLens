import React from 'react';
import {
  TrendingUp,
  Calendar,
  Layers,
  Clock,
  Users
} from 'lucide-react';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  LabelList
} from 'recharts';

const formatNumber = (num) => {
  if (num === null || num === undefined) return '0';
  return Number(num).toLocaleString('id-ID');
};

const formatPercent = (num, decimals = 1) => {
  if (num === null || num === undefined) return '0,0%';
  return Number(num).toFixed(decimals).replace('.', ',') + '%';
};

export default function ApplicationTrends({ data, isLoading }) {
  if (isLoading && !data) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3 text-slate-500 font-sans">
        <div className="w-8 h-8 border-4 border-[#037EF3] border-t-transparent rounded-full animate-spin"></div>
        <p className="text-sm font-semibold">Memuat analisis tren pendaftaran...</p>
      </div>
    );
  }

  const monthlyTrend = data?.monthly_trend || [];
  const statusDynamics = data?.status_dynamics || [];
  const productYearly = data?.product_yearly || [];
  const seasonalityMatrix = data?.seasonality_matrix || [];
  const preferenceMethod = data?.preference_method || [];

  // 1. Perhitungan 4 Kartu Sorotan Tren
  const totalApplicants = monthlyTrend.reduce((sum, item) => sum + (item.total_apps || 0), 0);
  
  const peakMonth = monthlyTrend.reduce((max, item) => {
    return (item.total_apps || 0) > (max?.total_apps || 0) ? item : max;
  }, null);

  const formatPeakMonth = (item) => {
    if (!item) return '-';
    if (item.month_name && item.year) {
      return `${item.month_name} ${item.year}`;
    }
    if (item.year_month) {
      const parts = item.year_month.split('-');
      if (parts.length === 2) {
        const yr = parts[0];
        const mIdx = parseInt(parts[1], 10) - 1;
        const idMonths = [
          'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
          'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'
        ];
        if (mIdx >= 0 && mIdx < 12) {
          return `${idMonths[mIdx]} ${yr}`;
        }
      }
      return item.year_month;
    }
    return '-';
  };

  const topProduct = preferenceMethod.reduce((max, item) => {
    return (item.total_apps || 0) > (max?.total_apps || 0) ? item : max;
  }, null);
  const topProductShare = totalApplicants > 0 && topProduct 
    ? (topProduct.total_apps / totalApplicants) * 100 
    : 0;

  // Hitung Pertumbuhan Tahunan (YoY) dinamis dari data bulanan/tahunan aktif
  const yearlyTotalsMap = monthlyTrend.reduce((acc, item) => {
    const yr = Number(item.year);
    if (yr) acc[yr] = (acc[yr] || 0) + (item.total_apps || 0);
    return acc;
  }, {});
  const availableYears = Object.keys(yearlyTotalsMap).map(Number).sort((a, b) => a - b);
  const yoyTargetYear = availableYears.includes(2024) && availableYears.length > 2
    ? 2024
    : (availableYears[availableYears.length - 1] || 2024);
  const yoyPrevYear = yoyTargetYear - 1;
  const yoyCurrVal = yearlyTotalsMap[yoyTargetYear] || 0;
  const yoyPrevVal = yearlyTotalsMap[yoyPrevYear] || 0;
  const hasYoyComparison = yoyPrevVal > 0;
  const yoyGrowthPct = hasYoyComparison ? ((yoyCurrVal - yoyPrevVal) / yoyPrevVal) * 100 : null;
  const isYoyPositive = yoyGrowthPct === null || yoyGrowthPct >= 0;

  // 2. Heatmap Matriks Seasonality
  const maxSeasonalityVal = seasonalityMatrix.reduce((max, cur) => Math.max(max, cur.total_apps || 0), 1);
  const matrixYears = Array.from(new Set(seasonalityMatrix.map(m => m.year))).sort();
  const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];

  const getHeatmapColor = (val) => {
    if (!val || val === 0) return 'bg-slate-50 text-slate-300';
    const ratio = val / maxSeasonalityVal;
    if (ratio > 0.75) return 'bg-[#037EF3] text-white font-black';
    if (ratio > 0.50) return 'bg-[#60A5FA] text-white font-bold';
    if (ratio > 0.25) return 'bg-[#BFDBFE] text-slate-800 font-semibold';
    return 'bg-blue-50 text-slate-700';
  };

  return (
    <div className="space-y-4 font-sans text-slate-800">
      {/* =========================================================================
          LAYAR PERTAMA (ABOVE THE FOLD): 4 KARTU HIGHLIGHT & STACKED AREA CHART
      ========================================================================= */}
      
      {/* Baris 1: Kartu Sorotan Metrik Tren */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Kartu 1: Total Pendaftar Terdata */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 shadow-xs border border-slate-200 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wide">
              TOTAL PENDAFTAR TERDATA
            </span>
            <div className="w-8 h-8 rounded-lg bg-blue-50 text-[#037EF3] flex items-center justify-center">
              <Users className="w-4 h-4" />
            </div>
          </div>
          <div className="my-2">
            <div className="text-3xl font-black text-slate-900 tracking-tight">
              {formatNumber(totalApplicants)}
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Kumulatif Aplikasi Terdata 5 Tahun Kalender
            </p>
          </div>
          <div className="pt-2.5 border-t border-slate-100 flex items-center justify-between">
            <span className="text-[10px] font-bold text-[#037EF3] bg-blue-50 px-2 py-0.5 rounded">
              Basis CRM Expa
            </span>
            <span className="text-xs font-semibold text-slate-500">
              Periode 2021–2025
            </span>
          </div>
        </div>

        {/* Kartu 2: Bulan Puncak Tertinggi */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 shadow-xs border border-slate-200 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wide">
              BULAN PUNCAK TERTINGGI
            </span>
            <div className="w-8 h-8 rounded-lg bg-teal-50 text-[#0A8EA0] flex items-center justify-center">
              <TrendingUp className="w-4 h-4" />
            </div>
          </div>
          <div className="my-2">
            <div className="text-2xl sm:text-3xl font-black text-slate-900 tracking-tight">
              {formatPeakMonth(peakMonth)}
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Rekor Volume Pendaftaran Bulanan Terbanyak
            </p>
          </div>
          <div className="pt-2.5 border-t border-slate-100 flex items-center justify-between">
            <span className="text-[10px] font-bold text-[#0A8EA0] bg-teal-50 px-2 py-0.5 rounded">
              Rekor Bulanan
            </span>
            <span className="text-xs font-semibold text-slate-500">
              {peakMonth ? `${formatNumber(peakMonth.total_apps)} Pelamar` : '-'}
            </span>
          </div>
        </div>

        {/* Kartu 3: Produk Terbesar */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 shadow-xs border border-slate-200 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wide">
              PRODUK DENGAN VOLUME TERBESAR
            </span>
            <div className="w-8 h-8 rounded-lg bg-orange-50 text-[#F48924] flex items-center justify-center">
              <Layers className="w-4 h-4" />
            </div>
          </div>
          <div className="my-2">
            <div className="text-2xl sm:text-3xl font-black text-slate-900 tracking-tight">
              {topProduct?.product_name || 'Global Talent'}
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Program Pertukaran Paling Banyak Diminati
            </p>
          </div>
          <div className="pt-2.5 border-t border-slate-100 flex items-center justify-between">
            <span className="text-[10px] font-bold text-[#F48924] bg-orange-50 px-2 py-0.5 rounded">
              Pangsa Minat
            </span>
            <span className="text-xs font-semibold text-slate-500">
              {formatPercent(topProductShare)} Total Aplikasi
            </span>
          </div>
        </div>

        {/* Kartu 4: Pertumbuhan Tahunan (YoY Growth) */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 shadow-xs border border-slate-200 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wide">
              PERTUMBUHAN TAHUNAN (YoY)
            </span>
            <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${
              isYoyPositive ? 'bg-emerald-50 text-emerald-600' : 'bg-rose-50 text-rose-600'
            }`}>
              <TrendingUp className="w-4 h-4" />
            </div>
          </div>
          <div className="my-2">
            <div className={`text-2xl sm:text-3xl font-black tracking-tight ${
              !hasYoyComparison ? 'text-slate-700' : isYoyPositive ? 'text-emerald-600' : 'text-rose-600'
            }`}>
              {hasYoyComparison
                ? `${yoyGrowthPct > 0 ? '+' : ''}${formatPercent(yoyGrowthPct)}`
                : 'N/A'}
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              {hasYoyComparison
                ? `Perbandingan Volume ${yoyTargetYear} vs ${yoyPrevYear}`
                : 'Pilih minimal 2 tahun untuk pembanding YoY'}
            </p>
          </div>
          <div className="pt-2.5 border-t border-slate-100 flex items-center justify-between">
            <span className={`text-[10px] font-bold px-2 py-0.5 rounded ${
              !hasYoyComparison
                ? 'text-slate-600 bg-slate-100'
                : isYoyPositive
                  ? 'text-emerald-700 bg-emerald-50'
                  : 'text-rose-700 bg-rose-50'
            }`}>
              {!hasYoyComparison ? 'Single Year' : isYoyPositive ? 'Tumbuh Positif' : 'Penurunan'}
            </span>
            <span className="text-xs font-semibold text-slate-500">
              {hasYoyComparison ? `${formatNumber(yoyCurrVal)} vs ${formatNumber(yoyPrevVal)}` : `Tahun ${yoyTargetYear}`}
            </span>
          </div>
        </div>
      </section>

      {/* Baris 2: Dinamika Komposisi Status Peserta Bulanan (Visualisasi Inti 1 - Lebar Penuh 12/12) */}
      <section className="bg-white rounded-2xl p-5 sm:p-6 shadow-xs border border-slate-200 flex flex-col justify-between">
        <div className="pb-3 border-b border-slate-100 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              Dinamika Komposisi Status Peserta Bulanan
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Analisis deret waktu pendaftaran bulanan serta komposisi status Accepted, Finished, dan Rejected (2021–2025).
            </p>
          </div>
          <div className="flex items-center gap-3 text-xs">
            <span className="flex items-center gap-1.5 font-medium text-slate-600">
              <span className="w-2.5 h-2.5 rounded-full bg-[#BFDBFE] border border-[#037EF3]"></span>
              Accepted
            </span>
            <span className="flex items-center gap-1.5 font-medium text-slate-600">
              <span className="w-2.5 h-2.5 rounded-full bg-[#A7F3D0] border border-[#10B981]"></span>
              Finished
            </span>
            <span className="flex items-center gap-1.5 font-medium text-slate-600">
              <span className="w-2.5 h-2.5 rounded-full bg-[#FECDD3] border border-[#F43F5E]"></span>
              Rejected
            </span>
          </div>
        </div>

        <div className="h-64 sm:h-72 w-full mt-3">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={statusDynamics} margin={{ top: 15, right: 20, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" vertical={false} />
              <XAxis
                dataKey="year_month"
                tick={{ fill: '#64748B', fontSize: 10 }}
                axisLine={{ stroke: '#CBD5E1' }}
                tickLine={false}
              />
              <YAxis
                tick={{ fill: '#64748B', fontSize: 11 }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                formatter={(val, name) => [formatNumber(val) + ' Peserta', name]}
                contentStyle={{
                  backgroundColor: '#FFFFFF',
                  borderRadius: '12px',
                  border: '1px solid #E2E8F0',
                  fontSize: '12px',
                  boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                }}
              />
              <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '8px' }} />
              {/* Garis 1: Rejected (Ditolak) */}
              <Line
                type="monotone"
                dataKey="rejected"
                name="Ditolak (Rejected)"
                stroke="#F43F5E"
                strokeWidth={2.5}
                dot={{ r: 1.5, fill: '#F43F5E' }}
                activeDot={{ r: 5, fill: '#BE123C' }}
              />
              {/* Garis 2: Accepted (Diterima) */}
              <Line
                type="monotone"
                dataKey="accepted"
                name="Diterima (Accepted)"
                stroke="#037EF3"
                strokeWidth={2.5}
                dot={{ r: 1.5, fill: '#037EF3' }}
                activeDot={{ r: 5, fill: '#0A2540' }}
              />
              {/* Garis 3: Finished (Selesai) */}
              <Line
                type="monotone"
                dataKey="finished"
                name="Selesai (Finished)"
                stroke="#10B981"
                strokeWidth={2.5}
                dot={{ r: 1.5, fill: '#10B981' }}
                activeDot={{ r: 5, fill: '#047857' }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
          <span>Memantau tren volume pendaftar makro sekaligus rasio penerimaan terhadap penolakan aplikasi.</span>
          <span className="font-semibold text-slate-700">Periode: Januari 2021 – Desember 2025</span>
        </div>
      </section>

      {/* =========================================================================
          LAYAR KEDUA (BELOW THE FOLD): POLA MUSIMAN & PERTUMBUHAN PRODUK
      ========================================================================= */}
      
      {/* Baris 3: Pola Musiman Pendaftaran (Visualisasi Inti 2 - Lebar Penuh 12/12) */}
      <section className="pt-8 mt-6 border-t border-slate-200">
        <div className="bg-white rounded-2xl p-5 sm:p-6 shadow-xs border border-slate-200">
          <div className="pb-3 border-b border-slate-100 mb-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <h3 className="text-base font-bold text-slate-900">
                Pola Musim Puncak Aktivitas Pendaftaran (Seasonality Heatmap)
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Identifikasi periode puncak pendaftaran pertukaran pemuda (Summer Peak & Winter Peak).
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-[10px] font-bold text-[#037EF3] bg-blue-50 border border-blue-200 px-2.5 py-1 rounded-lg">
                Summer Peak: Mei–Juli
              </span>
              <span className="text-[10px] font-bold text-[#0A2540] bg-slate-100 border border-slate-300 px-2.5 py-1 rounded-lg">
                Winter Peak: Nov–Jan
              </span>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-center text-xs border-collapse">
              <thead>
                <tr className="border-b border-slate-200">
                  <th className="py-2.5 px-3 text-left font-bold text-slate-700 bg-slate-50 rounded-l-lg">Tahun</th>
                  {monthNames.map((m, idx) => (
                    <th key={idx} className="py-2.5 px-2 font-bold text-slate-600 bg-slate-50">{m}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {matrixYears.map((yr) => (
                  <tr key={yr} className="hover:bg-slate-50/50">
                    <td className="py-2.5 px-3 text-left font-black text-slate-900">{yr}</td>
                    {Array.from({ length: 12 }, (_, i) => i + 1).map((mNum) => {
                      const cell = seasonalityMatrix.find(s => s.year === yr && s.month === mNum);
                      const val = cell ? cell.total_apps : 0;
                      return (
                        <td key={mNum} className="p-1">
                          <div
                            className={`py-2 px-1 rounded-lg transition-all ${getHeatmapColor(val)}`}
                            title={`Tahun ${yr}, Bulan ${monthNames[mNum - 1]}: ${formatNumber(val)} Pendaftar`}
                          >
                            {val > 0 ? formatNumber(val) : '-'}
                          </div>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="pt-4 border-t border-slate-100 mt-4 flex flex-col sm:flex-row items-center justify-between text-xs text-slate-500 gap-2">
            <span>Gradasi warna menunjukkan konsentrasi intensitas pendaftar pada bulan tersebut.</span>
            <div className="flex items-center gap-2">
              <span className="text-[10px] text-slate-400">Rendah</span>
              <div className="flex gap-1">
                <span className="w-3.5 h-3.5 rounded bg-blue-50 border border-blue-200"></span>
                <span className="w-3.5 h-3.5 rounded bg-[#BFDBFE]"></span>
                <span className="w-3.5 h-3.5 rounded bg-[#60A5FA]"></span>
                <span className="w-3.5 h-3.5 rounded bg-[#037EF3]"></span>
              </div>
              <span className="text-[10px] text-slate-700 font-bold">Puncak</span>
            </div>
          </div>
        </div>
      </section>

      {/* Baris 4: Pertumbuhan Tahunan Produk & Komposisi Durasi (Visualisasi Inti 3 - Berdampingan) */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Kolom Kiri (Lebar 7/12): Clustered Column Pertumbuhan Tahunan */}
        <div className="lg:col-span-7 bg-white rounded-2xl p-5 sm:p-6 shadow-xs border border-slate-200 flex flex-col justify-between">
          <div className="pb-3 border-b border-slate-100">
            <h3 className="text-base font-bold text-slate-900">
              Pertumbuhan Pendaftaran Tahunan per Program
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Perbandingan volume tahunan program GTa, GTe, dan GV (2021–2025).
            </p>
          </div>

          <div className="h-72 w-full mt-4">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={productYearly} margin={{ top: 20, right: 20, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" vertical={false} />
                <XAxis dataKey="year" tick={{ fill: '#334155', fontSize: 12, fontWeight: 'bold' }} axisLine={{ stroke: '#CBD5E1' }} tickLine={false} />
                <YAxis tick={{ fill: '#64748B', fontSize: 11 }} axisLine={false} tickLine={false} />
                <Tooltip
                  formatter={(val, name) => [formatNumber(val) + ' Pendaftar', name]}
                  contentStyle={{
                    backgroundColor: '#FFFFFF',
                    borderRadius: '12px',
                    border: '1px solid #E2E8F0',
                    fontSize: '12px'
                  }}
                />
                <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '8px' }} />
                <Bar dataKey="GTa" name="Global Talent (GTa)" fill="#0A8EA0" radius={[4, 4, 0, 0]}>
                  <LabelList dataKey="GTa" position="top" style={{ fontSize: '9px', fill: '#0A8EA0', fontWeight: 'bold' }} />
                </Bar>
                <Bar dataKey="GTe" name="Global Teacher (GTe)" fill="#F48924" radius={[4, 4, 0, 0]}>
                  <LabelList dataKey="GTe" position="top" style={{ fontSize: '9px', fill: '#F48924', fontWeight: 'bold' }} />
                </Bar>
                <Bar dataKey="GV (New)" name="Global Volunteer (GV)" fill="#F85A40" radius={[4, 4, 0, 0]}>
                  <LabelList dataKey="GV (New)" position="top" style={{ fontSize: '9px', fill: '#F85A40', fontWeight: 'bold' }} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
            <span>{topProduct ? `${topProduct.product_name} mencatatkan volume tertinggi pada filter aktif.` : 'Perbandingan volume pendaftaran tahunan per produk.'}</span>
            <span className="font-semibold text-slate-700">Tahun 2021–2025</span>
          </div>
        </div>

        {/* Kolom Kanan (Lebar 5/12): Preferensi Tipe Durasi Program */}
        <div className="lg:col-span-5 bg-white rounded-2xl p-5 sm:p-6 shadow-xs border border-slate-200 flex flex-col justify-between">
          <div className="pb-3 border-b border-slate-100">
            <h3 className="text-base font-bold text-slate-900">
              Preferensi Durasi Program
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Proporsi agregat peminat program jangka pendek (Short-term) vs jangka panjang (Long-term).
            </p>
          </div>

          <div className="my-4 space-y-4">
            {/* Bar Komparasi Agregat Keseluruhan */}
            {(() => {
              const sumShort = preferenceMethod.reduce((s, x) => s + (x.short_term_count || 0), 0);
              const sumLong = preferenceMethod.reduce((s, x) => s + (x.long_term_count || 0), 0);
              const sumAll = sumShort + sumLong;
              const pctShort = sumAll > 0 ? (sumShort / sumAll) * 100 : 0;
              const pctLong = sumAll > 0 ? (sumLong / sumAll) * 100 : 0;

              return (
                <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-3">
                  <div className="flex items-center justify-between text-xs font-bold">
                    <span className="text-slate-800">Komposisi Durasi Terpilih</span>
                    <span className="text-slate-500">Total: {formatNumber(sumAll)}</span>
                  </div>

                  <div className="w-full bg-slate-200 h-5 rounded-full overflow-hidden flex">
                    {pctLong > 0 && (
                      <div
                        style={{ width: `${pctLong}%` }}
                        className="bg-[#0A2540] h-full flex items-center justify-center text-[10px] text-white font-extrabold transition-all duration-500"
                        title={`Long-term: ${formatPercent(pctLong)}`}
                      >
                        {pctLong >= 15 ? formatPercent(pctLong) : ''}
                      </div>
                    )}
                    {pctShort > 0 && (
                      <div
                        style={{ width: `${pctShort}%` }}
                        className="bg-[#037EF3] h-full flex items-center justify-center text-[10px] text-white font-extrabold transition-all duration-500"
                        title={`Short-term: ${formatPercent(pctShort)}`}
                      >
                        {pctShort >= 15 ? formatPercent(pctShort) : ''}
                      </div>
                    )}
                  </div>

                  <div className="grid grid-cols-2 gap-2.5 pt-1">
                    <div className="bg-white p-2.5 rounded-lg border border-slate-200">
                      <div className="flex items-center gap-1.5 text-[11px] font-bold text-slate-600">
                        <span className="w-2.5 h-2.5 rounded-full bg-[#0A2540]"></span>
                        <span>Long-term</span>
                      </div>
                      <div className="text-base font-black text-slate-900 mt-1">{formatNumber(sumLong)}</div>
                      <div className="text-[10px] font-semibold text-slate-500">{formatPercent(pctLong)} (GTa & GTe)</div>
                    </div>
                    <div className="bg-white p-2.5 rounded-lg border border-slate-200">
                      <div className="flex items-center gap-1.5 text-[11px] font-bold text-slate-600">
                        <span className="w-2.5 h-2.5 rounded-full bg-[#037EF3]"></span>
                        <span>Short-term</span>
                      </div>
                      <div className="text-base font-black text-[#037EF3] mt-1">{formatNumber(sumShort)}</div>
                      <div className="text-[10px] font-semibold text-slate-500">{formatPercent(pctShort)} (GV)</div>
                    </div>
                  </div>
                </div>
              );
            })()}
          </div>

          <div className="pt-3 border-t border-slate-100 text-xs text-slate-500">
            <span>Klasifikasi lini produk: Short-term (&lt; 12 minggu), Long-term (&ge; 12 minggu).</span>
          </div>
        </div>
      </section>
    </div>
  );
}
