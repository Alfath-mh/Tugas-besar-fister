from collections import deque
import glob
import math
import os
import random
import shutil
import subprocess
import tkinter as tk


class SimulasiPipaInteraktif:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulator Mekanika Fluida — Pipa PVC 2 Inci (Venturi vs Pelat Orifice)")
        self.root.geometry("1380x820")
        self.root.minsize(1180, 700)
        self.root.configure(bg="#f1f5f9")

        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.animasi_aktif = True
        self.sudut_pusaran = 0.0
        self.halaman_aktif = "SIMULASI"

        # Parameter tetap studi kasus (Pipa PVC AW 2 inci, air bersih 30°C)
        self.D_mm = 52.5
        self.rho = 995.7
        self.mu = 0.000798

        self.var_Q = tk.DoubleVar(value=3.5)
        self.var_beta = tk.DoubleVar(value=0.50)
        self.var_batas = tk.DoubleVar(value=25.0)
        self.skenario_aktif = "S1"

        # Daftar 6 grafik Gnuplot (menyamai 6 figure MATLAB)
        self.daftar_grafik = [
            ("Grafik 1: Beda Tekanan (ΔP vs Q)", "grafik_1_dp_vs_q.png"),
            ("Grafik 2: Pengaruh Diameter (β)", "grafik_2_pengaruh_beta.png"),
            ("Grafik 3: Rugi Tekanan Permanen", "grafik_3_rugi_tekanan.png"),
            ("Grafik 4: Bilangan Reynolds (Re)", "grafik_4_reynolds.png"),
            ("Grafik 5: Perbandingan S1–S5", "grafik_5_skenario_s1_s5.png"),
            ("Grafik 6: Kecepatan Aliran (v1 & v2)", "grafik_6_kecepatan.png"),
        ]
        self.grafik_terpilih = 0
        self.cache_foto = []

        # Partikel aliran air
        self.partikel_venturi = self._buat_partikel(105)
        self.partikel_orifice = self._buat_partikel(125)

        self._bangun_ui()
        self._update_data()
        self._loop_animasi()

    def _buat_partikel(self, jumlah):
        daftar = []
        for _ in range(jumlah):
            daftar.append({
                "prog": random.random(),
                "rel_y": random.uniform(-0.84, 0.84),
                "mode_pusaran": False,
                "sisi_pusaran": 1,
                "pusat_idx": 0,
                "sudut_orbit": random.uniform(0, 2 * math.pi),
                "radius_orbit": random.uniform(0.25, 0.95),
                "sisa_putaran": 0,
                "jejak": deque(maxlen=6),
            })
        return daftar

    def _bangun_ui(self):
        # ================= TOP NAVBAR (TEMA PUTIH CERAH) =================
        navbar = tk.Frame(self.root, bg="#ffffff", height=62, padx=20)
        navbar.pack(fill="x")
        navbar.pack_propagate(False)

        kiri_hdr = tk.Frame(navbar, bg="#ffffff")
        kiri_hdr.pack(side="left", pady=9)
        tk.Label(
            kiri_hdr,
            text="SIMULASI ALIRAN FLUIDA — PIPA PVC 2 INCI (DN50)",
            font=("Segoe UI", 12, "bold"),
            fg="#0f172a",
            bg="#ffffff",
        ).pack(anchor="w")
        tk.Label(
            kiri_hdr,
            text="Komparasi Tabung Venturi vs. Pelat Orifice (ISO 5167 | Air 30°C | Sensor DP 25 kPa)",
            font=("Segoe UI", 9),
            fg="#475569",
            bg="#ffffff",
        ).pack(anchor="w")

        # Menu Tombol Navigasi Halaman di Kanan Navbar
        menu_box = tk.Frame(navbar, bg="#f1f5f9", padx=4, pady=4)
        menu_box.pack(side="right", pady=12)

        self.btn_tab_sim = tk.Button(
            menu_box,
            text="1. Simulasi Aliran Pipa",
            font=("Segoe UI", 9, "bold"),
            bg="#2563eb",
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
            command=lambda: self._pindah_halaman("SIMULASI"),
        )
        self.btn_tab_sim.pack(side="left", padx=(0, 4))

        self.btn_tab_gp = tk.Button(
            menu_box,
            text="2. Tampilkan Grafik Gnuplot (6 Grafik)",
            font=("Segoe UI", 9, "bold"),
            bg="#f1f5f9",
            fg="#334155",
            activebackground="#e2e8f0",
            activeforeground="#0f172a",
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
            command=lambda: self._pindah_halaman("GNUPLOT"),
        )
        self.btn_tab_gp.pack(side="left")

        tk.Frame(self.root, bg="#cbd5e1", height=1).pack(fill="x")

        # ================= CONTAINER HALAMAN =================
        self.container = tk.Frame(self.root, bg="#f1f5f9")
        self.container.pack(fill="both", expand=True)

        self.page_simulasi = tk.Frame(self.container, bg="#f1f5f9", padx=14, pady=12)
        self.page_gnuplot = tk.Frame(self.container, bg="#f1f5f9", padx=14, pady=12)

        self._bangun_halaman_simulasi(self.page_simulasi)
        self._bangun_halaman_gnuplot(self.page_gnuplot)

        self.page_simulasi.pack(fill="both", expand=True)

    def _pindah_halaman(self, tujuan):
        self.halaman_aktif = tujuan
        if tujuan == "SIMULASI":
            self.page_gnuplot.pack_forget()
            self.page_simulasi.pack(fill="both", expand=True)
            self.btn_tab_sim.config(bg="#2563eb", fg="#ffffff")
            self.btn_tab_gp.config(bg="#f1f5f9", fg="#334155")
        else:
            self.page_simulasi.pack_forget()
            self.page_gnuplot.pack(fill="both", expand=True)
            self.btn_tab_gp.config(bg="#2563eb", fg="#ffffff")
            self.btn_tab_sim.config(bg="#f1f5f9", fg="#334155")
            # Otomatis generate & tampilkan jika file grafik belum ada
            if not os.path.exists(os.path.join(self.base_dir, "grafik_1_dp_vs_q.png")):
                self._jalankan_matlab_dan_gnuplot()
            else:
                self._tampilkan_gambar_gnuplot(self.grafik_terpilih)

    # =========================================================================
    # HALAMAN 1: SIMULASI INTERAKTIF ALIRAN PIPA (TEMA PUTIH)
    # =========================================================================
    def _bangun_halaman_simulasi(self, parent):
        left = tk.Frame(parent, bg="#f1f5f9", width=395)
        left.pack(side="left", fill="y", padx=(0, 14))
        left.pack_propagate(False)

        # Kartu 1: Kontrol Slider
        c1 = self._buat_kartu(left, "1. ATUR KONDISI AIR & UKURAN LUBANG")
        self.lbl_val_Q = self._buat_slider(
            c1, "Seberapa Deras Air Mengalir (Q)", self.var_Q, 0.5, 6.0, 0.1, "L/s", "#0284c7"
        )
        self.lbl_val_beta = self._buat_slider(
            c1, "Lebar Lubang Penyempitan (β = d/D)", self.var_beta, 0.30, 0.75, 0.01, "", "#7c3aed"
        )
        self.lbl_val_batas = self._buat_slider(
            c1, "Batas Maksimal Sensor Tekanan", self.var_batas, 10.0, 50.0, 1.0, "kPa", "#059669"
        )

        # Kartu 2: Preset 5 Skenario
        c2 = self._buat_kartu(left, "2. UJI CEPAT 5 SKENARIO PAPER (S1–S5)")
        grid_p = tk.Frame(c2, bg="#ffffff")
        grid_p.pack(fill="x")

        self.btn_presets = {}
        skenario_list = [
            ("S1", "S1 Normal\n3.5 L/s | β 0.50", 3.5, 0.50),
            ("S2", "S2 Pelan\n1.5 L/s | β 0.50", 1.5, 0.50),
            ("S3", "S3 Deras\n5.0 L/s | β 0.50", 5.0, 0.50),
            ("S4", "S4 Sempit\n3.5 L/s | β 0.40", 3.5, 0.40),
            ("S5", "S5 Longgar\n3.5 L/s | β 0.65", 3.5, 0.65),
        ]
        for idx, (kode, teks, q_v, b_v) in enumerate(skenario_list):
            btn = tk.Button(
                grid_p,
                text=teks,
                font=("Segoe UI", 8, "bold"),
                bg="#f1f5f9",
                fg="#1e293b",
                activebackground="#2563eb",
                activeforeground="white",
                relief="flat",
                pady=5,
                cursor="hand2",
                command=lambda k=kode, q=q_v, b=b_v: self._set_preset(k, q, b),
            )
            btn.grid(row=idx // 3, column=idx % 3, sticky="ew", padx=3, pady=3)
            self.btn_presets[kode] = btn
        for c in range(3):
            grid_p.columnconfigure(c, weight=1)

        # Kartu 3: Hasil Pembacaan Sensor & Beban Pompa
        c3 = self._buat_kartu(left, "3. HASIL BACAAN SENSOR & BEBAN POMPA", expand=True)

        # Blok Venturi
        box_v = tk.Frame(c3, bg="#f8fafc", highlightbackground="#93c5fd", highlightthickness=1, padx=10, pady=8)
        box_v.pack(fill="x", pady=(0, 8))

        hdr_v = tk.Frame(box_v, bg="#f8fafc")
        hdr_v.pack(fill="x")
        tk.Label(hdr_v, text="TABUNG VENTURI", font=("Segoe UI", 9, "bold"), fg="#0369a1", bg="#f8fafc").pack(side="left")
        self.lbl_st_v = tk.Label(hdr_v, text="AMAN", font=("Segoe UI", 8, "bold"), fg="#065f46", bg="#d1fae5", padx=8, pady=1)
        self.lbl_st_v.pack(side="right")

        self.lbl_dp_v = tk.Label(box_v, text="Tekanan Sensor: 20.12 kPa", font=("Segoe UI", 10, "bold"), fg="#0f172a", bg="#f8fafc")
        self.lbl_dp_v.pack(anchor="w", pady=(3, 2))
        self.bar_v = tk.Canvas(box_v, height=12, bg="#e2e8f0", highlightthickness=0)
        self.bar_v.pack(fill="x", pady=(0, 4))
        self.lbl_loss_v = tk.Label(box_v, text="Tenaga dorong terbuang: 2.41 kPa (Irit Pompa)", font=("Segoe UI", 8), fg="#475569", bg="#f8fafc")
        self.lbl_loss_v.pack(anchor="w")

        # Blok Orifice
        box_o = tk.Frame(c3, bg="#f8fafc", highlightbackground="#fda4af", highlightthickness=1, padx=10, pady=8)
        box_o.pack(fill="x", pady=(0, 8))

        hdr_o = tk.Frame(box_o, bg="#f8fafc")
        hdr_o.pack(fill="x")
        tk.Label(hdr_o, text="PELAT ORIFICE", font=("Segoe UI", 9, "bold"), fg="#be123c", bg="#f8fafc").pack(side="left")
        self.lbl_st_o = tk.Label(hdr_o, text="MENTOK", font=("Segoe UI", 8, "bold"), fg="#991b1b", bg="#fee2e2", padx=8, pady=1)
        self.lbl_st_o.pack(side="right")

        self.lbl_dp_o = tk.Label(box_o, text="Tekanan Sensor: 52.46 kPa", font=("Segoe UI", 10, "bold"), fg="#0f172a", bg="#f8fafc")
        self.lbl_dp_o.pack(anchor="w", pady=(3, 2))
        self.bar_o = tk.Canvas(box_o, height=12, bg="#e2e8f0", highlightthickness=0)
        self.bar_o.pack(fill="x", pady=(0, 4))
        self.lbl_loss_o = tk.Label(box_o, text="Tenaga dorong terbuang: 39.35 kPa (Boros Pompa)", font=("Segoe UI", 8), fg="#475569", bg="#f8fafc")
        self.lbl_loss_o.pack(anchor="w")

        self.lbl_ringkasan = tk.Label(
            c3,
            text="Pusaran di belakang Pelat Orifice membuang tenaga pompa 16.3x lebih besar.",
            font=("Segoe UI", 8, "bold"),
            fg="#b45309",
            bg="#ffffff",
            wraplength=345,
            justify="left",
        )
        self.lbl_ringkasan.pack(anchor="w", pady=(2, 0))

        # Tombol Kontrol Bawah
        act = tk.Frame(left, bg="#f1f5f9")
        act.pack(fill="x", pady=(2, 0))

        self.btn_pause = tk.Button(
            act,
            text="⏸ Jeda",
            font=("Segoe UI", 9, "bold"),
            bg="#ffffff",
            fg="#0f172a",
            activebackground="#e2e8f0",
            relief="solid",
            bd=1,
            width=10,
            pady=7,
            cursor="hand2",
            command=self._toggle_animasi,
        )
        self.btn_pause.pack(side="left", padx=(0, 6))

        tk.Button(
            act,
            text="Cetak & Lihat 6 Grafik Gnuplot ➔",
            font=("Segoe UI", 9, "bold"),
            bg="#059669",
            fg="#ffffff",
            activebackground="#047857",
            activeforeground="#ffffff",
            relief="flat",
            pady=8,
            cursor="hand2",
            command=self._aksi_cetak_dan_buka_gnuplot,
        ).pack(side="right", fill="x", expand=True)

        # Kanvas Kanan (Putih Bersih)
        right = tk.Frame(parent, bg="#ffffff", highlightbackground="#cbd5e1", highlightthickness=1, padx=8, pady=8)
        right.pack(side="right", fill="both", expand=True)

        self.canvas = tk.Canvas(right, bg="#ffffff", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

    # =========================================================================
    # HALAMAN 2: PENAMPIL 6 GRAFIK GNUPLOT (MENYAMAI 6 FIGURE MATLAB)
    # =========================================================================
    def _bangun_halaman_gnuplot(self, parent):
        # Toolbar Atas Halaman Gnuplot
        toolbar = tk.Frame(parent, bg="#ffffff", highlightbackground="#cbd5e1", highlightthickness=1, padx=12, pady=10)
        toolbar.pack(fill="x", pady=(0, 10))

        btn_row = tk.Frame(toolbar, bg="#ffffff")
        btn_row.pack(fill="x")

        self.btn_pilihan_grafik = []
        for idx, (judul_pendek, _) in enumerate(self.daftar_grafik):
            b = tk.Button(
                btn_row,
                text=judul_pendek,
                font=("Segoe UI", 8, "bold"),
                bg="#f1f5f9",
                fg="#1e293b",
                activebackground="#2563eb",
                activeforeground="white",
                relief="flat",
                padx=8,
                pady=6,
                cursor="hand2",
                command=lambda i=idx: self._tampilkan_gambar_gnuplot(i),
            )
            b.pack(side="left", padx=(0, 5))
            self.btn_pilihan_grafik.append(b)

        # Tombol Lihat Semua Grid 2x3 & Tombol Refresh Data
        btn_grid = tk.Button(
            btn_row,
            text="Semua 6 Grafik (Grid)",
            font=("Segoe UI", 8, "bold"),
            bg="#0f172a",
            fg="#ffffff",
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self._tampilkan_semua_grid_gnuplot,
        )
        btn_grid.pack(side="left", padx=(4, 5))
        self.btn_pilihan_grafik.append(btn_grid)

        tk.Button(
            btn_row,
            text="↻ Hitung Ulang & Render Gnuplot",
            font=("Segoe UI", 8, "bold"),
            bg="#059669",
            fg="#ffffff",
            activebackground="#047857",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
            command=self._jalankan_matlab_dan_gnuplot,
        ).pack(side="right")

        self.lbl_status_gp = tk.Label(
            toolbar,
            text="Menampilkan output resmi Gnuplot (.png) dari perhitungan studi kasus Pipa PVC 2 Inci.",
            font=("Segoe UI", 8),
            fg="#475569",
            bg="#ffffff",
        )
        self.lbl_status_gp.pack(anchor="w", pady=(6, 0))

        # Area Tampilan Gambar Gnuplot (Putih Bersih)
        self.panel_gambar_gp = tk.Frame(parent, bg="#ffffff", highlightbackground="#cbd5e1", highlightthickness=1)
        self.panel_gambar_gp.pack(fill="both", expand=True)

    def _aksi_cetak_dan_buka_gnuplot(self):
        self._jalankan_matlab_dan_gnuplot()
        self._pindah_halaman("GNUPLOT")

    def _jalankan_matlab_dan_gnuplot(self):
        self.lbl_status_gp.config(text="Sedang menghitung data & merender 6 grafik Gnuplot...", fg="#d97706")
        self.root.update()

        batas = self.var_batas.get()

        # 1. Hitung & simpan CSV (coba MATLAB dulu; jika tidak ada di PATH, hitung presisi identik via Python)
        matlab_path = shutil.which("matlab")
        if not matlab_path:
            kandidat = sorted(glob.glob(r"C:\Program Files\MATLAB\R*\bin\matlab.exe"), reverse=True)
            if kandidat:
                matlab_path = kandidat[0]

        m_file = os.path.join(self.base_dir, "simulasi_flowmeter_lengkap.m")
        sukses_matlab = False
        if matlab_path and os.path.exists(m_file):
            try:
                subprocess.run([matlab_path, "-batch", "simulasi_flowmeter_lengkap"], cwd=self.base_dir, check=True)
                sukses_matlab = True
            except Exception:
                sukses_matlab = False

        if not sukses_matlab:
            self._tulis_csv_identik(batas)

        # 2. Tulis skrip Gnuplot untuk 6 grafik sekaligus (menyatu dengan gaya 6 figure MATLAB)
        gp_code = f"""set datafile separator ","
set terminal pngcairo size 960,540 enhanced font 'Times New Roman,12'
set grid lw 1 lc rgb '#cbd5e1'

# GRAFIK 1: Beda Tekanan dP vs Debit Q (beta = 0.50)
set output 'grafik_1_dp_vs_q.png'
set title "Perbandingan Beda Tekanan Venturi dan Orifice ({{/Symbol b}} = 0.50)" font 'Times New Roman,13'
set xlabel "Debit aliran, Q (L/s)"
set ylabel "Beda tekanan, {{/Symbol D}}P (kPa)"
set key left top box opaque
set yrange [0:165]
plot 'hasil_flowmeter.csv' every ::1 using 1:6 with lines lw 2.5 lc rgb '#ea580c' title 'Orifice (Cd = 0.610)', \\
     'hasil_flowmeter.csv' every ::1 using 1:5 with lines lw 2.5 lc rgb '#2563eb' title 'Venturi (Cd = 0.985)', \\
     'hasil_flowmeter.csv' every ::1 using 1:13 with lines dt 2 lw 2.2 lc rgb '#0f172a' title 'Batas sensor {batas:.0f} kPa'

# GRAFIK 2: Pengaruh Rasio Diameter (beta = 0.40, 0.50, 0.65) - 2 Subplot Atas Bawah
set output 'grafik_2_pengaruh_beta.png'
set multiplot layout 2,1 title "Pengaruh Rasio Diameter ({{/Symbol b}} = d/D) terhadap Beda Tekanan" font 'Times New Roman,13'

set title "Venturi: Pengaruh Rasio Diameter ({{/Symbol b}})" font 'Times New Roman,11'
set xlabel ""
set ylabel "{{/Symbol D}}P Venturi (kPa)"
set yrange [0:160]
set key left top box opaque
plot 'hasil_flowmeter.csv' every ::1 using 1:9  with lines lw 2.2 lc rgb '#7c3aed' title '{{/Symbol b}} = 0.40 (Sempit)', \\
     'hasil_flowmeter.csv' every ::1 using 1:5  with lines lw 2.2 lc rgb '#0284c7' title '{{/Symbol b}} = 0.50 (Standar)', \\
     'hasil_flowmeter.csv' every ::1 using 1:11 with lines lw 2.2 lc rgb '#059669' title '{{/Symbol b}} = 0.65 (Longgar)', \\
     'hasil_flowmeter.csv' every ::1 using 1:13 with lines dt 2 lw 1.8 lc rgb '#0f172a' title 'Batas sensor {batas:.0f} kPa'

set title "Orifice: Pengaruh Rasio Diameter ({{/Symbol b}})" font 'Times New Roman,11'
set xlabel "Debit aliran, Q (L/s)"
set ylabel "{{/Symbol D}}P Orifice (kPa)"
set yrange [0:410]
plot 'hasil_flowmeter.csv' every ::1 using 1:10 with lines lw 2.2 lc rgb '#7c3aed' title '{{/Symbol b}} = 0.40 (Sempit)', \\
     'hasil_flowmeter.csv' every ::1 using 1:6  with lines lw 2.2 lc rgb '#ea580c' title '{{/Symbol b}} = 0.50 (Standar)', \\
     'hasil_flowmeter.csv' every ::1 using 1:12 with lines lw 2.2 lc rgb '#059669' title '{{/Symbol b}} = 0.65 (Longgar)', \\
     'hasil_flowmeter.csv' every ::1 using 1:13 with lines dt 2 lw 1.8 lc rgb '#0f172a' title 'Batas sensor {batas:.0f} kPa'

unset multiplot

# GRAFIK 3: Rugi Tekanan Permanen vs Debit (beta = 0.50)
set output 'grafik_3_rugi_tekanan.png'
set title "Perbandingan Rugi Tekanan Permanen ({{/Symbol b}} = 0.50)" font 'Times New Roman,13'
set xlabel "Debit aliran, Q (L/s)"
set ylabel "Rugi tekanan permanen (kPa)"
set yrange [0:125]
set key left top box opaque
plot 'hasil_flowmeter.csv' every ::1 using 1:8 with lines lw 2.5 lc rgb '#ea580c' title 'Orifice (~75% {{/Symbol D}}P)', \\
     'hasil_flowmeter.csv' every ::1 using 1:7 with lines lw 2.5 lc rgb '#2563eb' title 'Venturi (~12% {{/Symbol D}}P)'

# GRAFIK 4: Bilangan Reynolds vs Debit
set output 'grafik_4_reynolds.png'
set title "Hubungan Debit Aliran dengan Bilangan Reynolds (Re)" font 'Times New Roman,13'
set xlabel "Debit aliran, Q (L/s)"
set ylabel "Bilangan Reynolds, Re"
set yrange [0:200000]
set key left top box opaque
plot 'hasil_flowmeter.csv' every ::1 using 1:4 with lines lw 2.5 lc rgb '#0f172a' title 'Bilangan Reynolds (Aliran Turbulen Re > 4000)'

# GRAFIK 5: Diagram Batang Perbandingan Skenario S1 - S5
set output 'grafik_5_skenario_s1_s5.png'
set title "Beda Tekanan Venturi dan Orifice pada Skenario S1–S5" font 'Times New Roman,13'
set xlabel "Skenario pengujian"
set ylabel "Beda tekanan (kPa)"
set yrange [0:145]
set style data histograms
set style histogram clustered gap 2
set style fill solid 0.90 border -1
set boxwidth 0.85
set key left top box opaque
plot 'tabel_skenario_s1_s5.csv' every ::1 using 7:xtic(1) title 'Venturi' lc rgb '#2563eb', \\
     '' every ::1 using 9 title 'Orifice' lc rgb '#ea580c', \\
     {batas:.2f} with lines dt 2 lw 2.2 lc rgb '#dc2626' title 'Batas sensor {batas:.0f} kPa'

# GRAFIK 6: Kecepatan pada Pipa Utama (v1) dan Throat (v2)
set output 'grafik_6_kecepatan.png'
set title "Kecepatan pada Pipa Utama dan Throat ({{/Symbol b}} = 0.50)" font 'Times New Roman,13'
set xlabel "Debit aliran, Q (L/s)"
set ylabel "Kecepatan aliran (m/s)"
set yrange [0:12]
set style data lines
set key left top box opaque
plot 'hasil_flowmeter.csv' every ::1 using 1:3 with lines lw 2.5 lc rgb '#ea580c' title 'Kecepatan throat, v2', \\
     'hasil_flowmeter.csv' every ::1 using 1:2 with lines lw 2.5 lc rgb '#2563eb' title 'Kecepatan pipa utama, v1'
"""
        gp_path = os.path.join(self.base_dir, "plot_semua.gp")
        with open(gp_path, "w", encoding="utf-8") as f:
            f.write(gp_code)

        gnuplot_path = (
            shutil.which("gnuplot")
            or (r"C:\Program Files\gnuplot\bin\gnuplot.exe" if os.path.exists(r"C:\Program Files\gnuplot\bin\gnuplot.exe") else None)
            or (r"C:\Program Files (x86)\gnuplot\bin\gnuplot.exe" if os.path.exists(r"C:\Program Files (x86)\gnuplot\bin\gnuplot.exe") else None)
        )

        if not gnuplot_path:
            self.lbl_status_gp.config(text="Executable gnuplot.exe tidak ditemukan di sistem.", fg="#dc2626")
            return

        try:
            subprocess.run([gnuplot_path, "plot_semua.gp"], cwd=self.base_dir, check=True)
            sumber = "MATLAB + Gnuplot" if sukses_matlab else "Python + Gnuplot"
            self.lbl_status_gp.config(
                text=f"Berhasil merender 6 grafik resmi ({sumber}) di folder: {self.base_dir}",
                fg="#059669",
            )
            self._tampilkan_gambar_gnuplot(self.grafik_terpilih)
        except Exception as e:
            self.lbl_status_gp.config(text=f"Gagal menjalankan Gnuplot: {e}", fg="#dc2626")

    def _tulis_csv_identik(self, batas_sensor):
        D = self.D_mm / 1000.0
        A1 = math.pi * (D / 2.0) ** 2
        Cd_v, Cd_o = 0.985, 0.610

        def hitung_baris(Q_si, beta):
            d = beta * D
            A2 = math.pi * (d / 2.0) ** 2
            v2 = Q_si / A2
            dp_v = ((self.rho * (1.0 - beta**4)) / 2.0 * (Q_si / (Cd_v * A2)) ** 2) / 1000.0
            dp_o = ((self.rho * (1.0 - beta**4)) / 2.0 * (Q_si / (Cd_o * A2)) ** 2) / 1000.0
            return v2, dp_v, dp_o, 0.12 * dp_v, (1.0 - beta**2) * dp_o

        with open(os.path.join(self.base_dir, "hasil_flowmeter.csv"), "w", encoding="utf-8") as f1:
            f1.write("Q_lps,v1_ms,v2_ms,Re,dP_venturi_b050,dP_orifice_b050,loss_venturi_b050,loss_orifice_b050,dP_venturi_b040,dP_orifice_b040,dP_venturi_b065,dP_orifice_b065,batas_sensor_kPa\n")
            for i in range(120):
                Q_lps = 0.5 + (5.5 * i / 119.0)
                Q_si = Q_lps / 1000.0
                v1 = Q_si / A1
                Re = (self.rho * v1 * D) / self.mu
                v2_050, dp_v050, dp_o050, lv050, lo050 = hitung_baris(Q_si, 0.50)
                _, dp_v040, dp_o040, _, _ = hitung_baris(Q_si, 0.40)
                _, dp_v065, dp_o065, _, _ = hitung_baris(Q_si, 0.65)
                f1.write(f"{Q_lps:.4f},{v1:.4f},{v2_050:.4f},{Re:.1f},{dp_v050:.4f},{dp_o050:.4f},{lv050:.4f},{lo050:.4f},{dp_v040:.4f},{dp_o040:.4f},{dp_v065:.4f},{dp_o065:.4f},{batas_sensor:.2f}\n")

        skenario = [
            (1, 3.5, 0.50),
            (2, 1.5, 0.50),
            (3, 5.0, 0.50),
            (4, 3.5, 0.40),
            (5, 3.5, 0.65),
        ]
        with open(os.path.join(self.base_dir, "tabel_skenario_s1_s5.csv"), "w", encoding="utf-8") as f2:
            f2.write("Skenario,Q_lps,beta,d_mm,v1_ms,v2_ms,dP_venturi_kPa,status_venturi,dP_orifice_kPa,status_orifice,loss_venturi_kPa,loss_orifice_kPa\n")
            for no_s, Q_lps, beta in skenario:
                Q_si = Q_lps / 1000.0
                v1 = Q_si / A1
                v2, dp_v, dp_o, lv, lo = hitung_baris(Q_si, beta)
                st_v = "AMAN" if dp_v <= batas_sensor else "OVER"
                st_o = "AMAN" if dp_o <= batas_sensor else "OVER"
                f2.write(f"S{no_s},{Q_lps:.1f},{beta:.2f},{beta*self.D_mm:.2f},{v1:.2f},{v2:.2f},{dp_v:.2f},{st_v},{dp_o:.2f},{st_o},{lv:.2f},{lo:.2f}\n")

    def _tampilkan_gambar_gnuplot(self, idx):
        self.grafik_terpilih = idx
        for i, btn in enumerate(self.btn_pilihan_grafik):
            if i == idx:
                btn.config(bg="#2563eb", fg="#ffffff")
            else:
                btn.config(bg="#f1f5f9", fg="#1e293b")

        for w_child in self.panel_gambar_gp.winfo_children():
            w_child.destroy()
        self.cache_foto.clear()

        judul, nama_file = self.daftar_grafik[idx]
        path_png = os.path.join(self.base_dir, nama_file)
        if not os.path.exists(path_png):
            tk.Label(
                self.panel_gambar_gp,
                text=f"File {nama_file} belum tersedia. Klik 'Hitung Ulang & Render Gnuplot' di kanan atas.",
                font=("Segoe UI", 10, "bold"),
                fg="#64748b",
                bg="#ffffff",
            ).pack(expand=True)
            return

        foto = tk.PhotoImage(file=path_png)
        self.cache_foto.append(foto)

        tk.Label(
            self.panel_gambar_gp,
            text=f"{judul}  —  ({nama_file})",
            font=("Segoe UI", 10, "bold"),
            fg="#0f172a",
            bg="#ffffff",
            pady=6,
        ).pack()

        lbl_img = tk.Label(self.panel_gambar_gp, image=foto, bg="#ffffff")
        lbl_img.pack(expand=True)

    def _tampilkan_semua_grid_gnuplot(self):
        for i, btn in enumerate(self.btn_pilihan_grafik):
            if i == len(self.daftar_grafik):
                btn.config(bg="#2563eb", fg="#ffffff")
            else:
                btn.config(bg="#f1f5f9", fg="#1e293b")

        for w_child in self.panel_gambar_gp.winfo_children():
            w_child.destroy()
        self.cache_foto.clear()

        grid_frame = tk.Frame(self.panel_gambar_gp, bg="#ffffff", padx=8, pady=8)
        grid_frame.pack(fill="both", expand=True)

        for idx, (judul, nama_file) in enumerate(self.daftar_grafik):
            r, c = idx // 3, idx % 3
            cell = tk.Frame(grid_frame, bg="#f8fafc", highlightbackground="#e2e8f0", highlightthickness=1, padx=4, pady=4)
            cell.grid(row=r, column=c, sticky="nsew", padx=4, pady=4)
            grid_frame.columnconfigure(c, weight=1)
            grid_frame.rowconfigure(r, weight=1)

            path_png = os.path.join(self.base_dir, nama_file)
            if os.path.exists(path_png):
                foto_asli = tk.PhotoImage(file=path_png)
                foto_kecil = foto_asli.subsample(3, 3)
                self.cache_foto.append(foto_kecil)

                btn_img = tk.Button(
                    cell,
                    image=foto_kecil,
                    bg="#ffffff",
                    relief="flat",
                    cursor="hand2",
                    command=lambda i=idx: self._tampilkan_gambar_gnuplot(i),
                )
                btn_img.pack(expand=True)
                tk.Label(cell, text=f"{judul} (Klik untuk perbesar)", font=("Segoe UI", 8, "bold"), fg="#334155", bg="#f8fafc").pack()

    # =========================================================================
    # HELPER KARTU, SLIDER, FISIKA & ANIMASI KANVAS PUTIH
    # =========================================================================
    def _buat_kartu(self, parent, judul, expand=False):
        box = tk.Frame(parent, bg="#ffffff", highlightbackground="#cbd5e1", highlightthickness=1, padx=12, pady=10)
        box.pack(fill="both" if expand else "x", expand=expand, pady=(0, 9))
        tk.Label(box, text=judul, font=("Segoe UI", 8, "bold"), fg="#475569", bg="#ffffff").pack(anchor="w", pady=(0, 6))
        return box

    def _buat_slider(self, parent, judul, var, mn, mx, res, satuan, warna):
        row = tk.Frame(parent, bg="#ffffff")
        row.pack(fill="x", pady=3)

        top = tk.Frame(row, bg="#ffffff")
        top.pack(fill="x")
        tk.Label(top, text=judul, font=("Segoe UI", 9), fg="#1e293b", bg="#ffffff").pack(side="left")

        lbl_val = tk.Label(
            top,
            text=f"{var.get():.2f} {satuan}".strip(),
            font=("Segoe UI", 9, "bold"),
            fg=warna,
            bg="#f1f5f9",
            padx=8,
            pady=1,
        )
        lbl_val.pack(side="right")

        def on_slide(_):
            self.skenario_aktif = "CUSTOM"
            self._update_data()

        tk.Scale(
            row,
            variable=var,
            from_=mn,
            to=mx,
            resolution=res,
            orient="horizontal",
            showvalue=False,
            bg="#ffffff",
            fg=warna,
            troughcolor="#e2e8f0",
            activebackground=warna,
            highlightthickness=0,
            sliderlength=18,
            width=8,
            command=on_slide,
        ).pack(fill="x", pady=(2, 0))

        return (lbl_val, satuan)

    def _set_preset(self, kode, q_val, b_val):
        self.skenario_aktif = kode
        self.var_Q.set(q_val)
        self.var_beta.set(b_val)
        self._update_data()

    def _toggle_animasi(self):
        self.animasi_aktif = not self.animasi_aktif
        self.btn_pause.config(text="⏸ Jeda" if self.animasi_aktif else "▶ Lanjut")

    def _hitung_fisika(self):
        Q_lps = self.var_Q.get()
        beta = self.var_beta.get()
        batas = self.var_batas.get()

        D = self.D_mm / 1000.0
        d = beta * D
        A1 = math.pi * (D / 2.0) ** 2
        A2 = math.pi * (d / 2.0) ** 2
        Q_si = Q_lps / 1000.0

        v1 = Q_si / A1
        v2 = Q_si / A2

        Cd_v, Cd_o = 0.985, 0.610
        dp_v = ((self.rho * (1.0 - beta**4)) / 2.0 * (Q_si / (Cd_v * A2)) ** 2) / 1000.0
        dp_o = ((self.rho * (1.0 - beta**4)) / 2.0 * (Q_si / (Cd_o * A2)) ** 2) / 1000.0

        loss_v = 0.12 * dp_v
        loss_o = (1.0 - beta**2) * dp_o

        return {
            "Q_lps": Q_lps,
            "beta": beta,
            "d_mm": beta * self.D_mm,
            "batas": batas,
            "v1": v1,
            "v2": v2,
            "dp_v": dp_v,
            "dp_o": dp_o,
            "loss_v": loss_v,
            "loss_o": loss_o,
            "over_v": dp_v > batas,
            "over_o": dp_o > batas,
        }

    def _gambar_bar_meter(self, kanvas_bar, nilai, batas, warna_aman):
        kanvas_bar.update_idletasks()
        w = max(220, kanvas_bar.winfo_width())
        h = 12
        kanvas_bar.delete("all")

        skala_maks = batas * 1.4
        pos_batas = int((batas / skala_maks) * w)
        pos_nilai = min(w, int((nilai / skala_maks) * w))
        is_over = nilai > batas

        kanvas_bar.create_rectangle(0, 0, pos_nilai, h, fill="#dc2626" if is_over else warna_aman, outline="")
        kanvas_bar.create_line(pos_batas, 0, pos_batas, h, fill="#0f172a", width=2)

    def _update_data(self):
        h = self._hitung_fisika()

        self.lbl_val_Q[0].config(text=f"{h['Q_lps']:.1f} {self.lbl_val_Q[1]}")
        self.lbl_val_beta[0].config(text=f"{h['beta']:.2f} ({h['d_mm']:.0f} mm)")
        self.lbl_val_batas[0].config(text=f"{h['batas']:.0f} {self.lbl_val_batas[1]}")

        for kode, btn in self.btn_presets.items():
            if kode == self.skenario_aktif:
                btn.config(bg="#2563eb", fg="#ffffff")
            else:
                btn.config(bg="#f1f5f9", fg="#1e293b")

        # Update Venturi
        self.lbl_dp_v.config(text=f"Tekanan Sensor: {h['dp_v']:.2f} kPa")
        if h["over_v"]:
            self.lbl_st_v.config(text="MENTOK (OVER-RANGE)", fg="#991b1b", bg="#fee2e2")
        else:
            self.lbl_st_v.config(text="AMAN TERBACA", fg="#065f46", bg="#d1fae5")
        self.lbl_loss_v.config(text=f"Tenaga dorong terbuang: {h['loss_v']:.2f} kPa (Irit Pompa)")
        self._gambar_bar_meter(self.bar_v, h["dp_v"], h["batas"], "#0284c7")

        # Update Orifice
        self.lbl_dp_o.config(text=f"Tekanan Sensor: {h['dp_o']:.2f} kPa")
        if h["over_o"]:
            self.lbl_st_o.config(text="MENTOK (OVER-RANGE)", fg="#991b1b", bg="#fee2e2")
        else:
            self.lbl_st_o.config(text="AMAN TERBACA", fg="#065f46", bg="#d1fae5")
        self.lbl_loss_o.config(text=f"Tenaga dorong terbuang: {h['loss_o']:.2f} kPa (Boros Pompa)")
        self._gambar_bar_meter(self.bar_o, h["dp_o"], h["batas"], "#e11d48")

        rasio = h["loss_o"] / max(h["loss_v"], 1e-6)
        self.lbl_ringkasan.config(
            text=f"Pusaran di belakang Pelat Orifice membuang tenaga pompa {rasio:.1f}x lebih besar daripada Tabung Venturi."
        )

    def _jari_jari_venturi(self, prog, R_px, r_px):
        if prog < 0.24:
            return R_px
        elif prog < 0.37:
            t = (prog - 0.24) / 0.13
            smooth_t = 0.5 * (1 - math.cos(math.pi * t))
            return R_px - smooth_t * (R_px - r_px)
        elif prog < 0.47:
            return r_px
        elif prog < 0.72:
            t = (prog - 0.47) / 0.25
            smooth_t = 0.5 * (1 - math.cos(math.pi * t))
            return r_px + smooth_t * (R_px - r_px)
        else:
            return R_px

    def _loop_animasi(self):
        if self.animasi_aktif and self.halaman_aktif == "SIMULASI":
            q_now = self.var_Q.get()
            self.sudut_pusaran = (self.sudut_pusaran + 0.08 + q_now * 0.035) % (2 * math.pi)
            self._gambar_frame()
        self.root.after(28, self._loop_animasi)

    def _gambar_frame(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 200 or h < 200:
            w, h = 920, 720

        data = self._hitung_fisika()
        beta = data["beta"]

        x0 = 70
        x1 = w - 60
        panjang_pipa = max(340, x1 - x0)

        R_px = 58
        r_px = max(14, R_px * beta)

        cy_top = int(h * 0.27)
        cy_bot = int(h * 0.73)

        self.canvas.create_line(24, h // 2, w - 24, h // 2, fill="#e2e8f0", width=2)

        self._gambar_pipa_venturi(x0, panjang_pipa, cy_top, R_px, r_px, data)
        self._gambar_pipa_orifice(x0, panjang_pipa, cy_bot, R_px, r_px, data)
        self._gambar_legenda(x0, h - 22)

    def _gambar_legenda(self, lx, ly):
        items = [
            ("#0284c7", "Aliran Air Normal"),
            ("#1d4ed8", "Air Menyembur Cepat di Penyempitan"),
            ("#ea580c", "Pusaran Air (Turbulensi) yang Membuang Tenaga"),
        ]
        cx = lx
        for col, teks in items:
            self.canvas.create_oval(cx, ly - 5, cx + 10, ly + 5, fill=col, outline="")
            self.canvas.create_text(cx + 16, ly, text=teks, fill="#334155", anchor="w", font=("Segoe UI", 9))
            cx += len(teks) * 6 + 42

    def _gambar_spiral_pusaran(self, cx, cy, max_r, arah_putar, sudut_awal):
        if max_r < 8:
            return

        self.canvas.create_oval(cx - max_r, cy - max_r, cx + max_r, cy + max_r, fill="#ffedd5", outline="")

        for lengan in range(2):
            pts = []
            offset_lengan = lengan * math.pi
            n_titik = 26
            for i in range(n_titik):
                frac = i / (n_titik - 1)
                r = 2.0 + frac * (max_r - 2.0)
                theta = sudut_awal + offset_lengan + arah_putar * (frac * 3.4 * math.pi)
                px = cx + r * math.cos(theta)
                py = cy + r * math.sin(theta)
                pts.extend([px, py])

            if len(pts) >= 6:
                self.canvas.create_line(*pts, fill="#ea580c", width=2, smooth=True, capstyle="round")
                x_end, y_end = pts[-2], pts[-1]
                x_prev, y_prev = pts[-4], pts[-3]
                ang = math.atan2(y_end - y_prev, x_end - x_prev)
                p1x = x_end - 7 * math.cos(ang - 0.5)
                p1y = y_end - 7 * math.sin(ang - 0.5)
                p2x = x_end - 7 * math.cos(ang + 0.5)
                p2y = y_end - 7 * math.sin(ang + 0.5)
                self.canvas.create_polygon(x_end, y_end, p1x, p1y, p2x, p2y, fill="#c2410c", outline="")

    def _gambar_pipa_venturi(self, x0, panjang, cy, R_px, r_px, data):
        self.canvas.create_text(
            x0,
            cy - R_px - 74,
            text="1. TABUNG VENTURI (Corong Menyempit Pelan-Pelan)",
            fill="#0369a1",
            anchor="w",
            font=("Segoe UI", 11, "bold"),
        )
        self.canvas.create_text(
            x0,
            cy - R_px - 54,
            text="Air mengalir mulus mengikuti dinding corong tanpa pusaran → Tenaga dorong tetap awet",
            fill="#475569",
            anchor="w",
            font=("Segoe UI", 9),
        )

        self._gambar_kartu_sensor_kanvas(x0 + panjang - 225, cy - R_px - 66, data["dp_v"], data["over_v"])

        atas_pts = []
        bawah_pts = []
        steps = 70
        for i in range(steps + 1):
            p = i / steps
            px = x0 + p * panjang
            rad = self._jari_jari_venturi(p, R_px, r_px)
            atas_pts.extend([px, cy - rad])
            bawah_pts = [px, cy + rad] + bawah_pts

        self.canvas.create_polygon(*(atas_pts + bawah_pts), fill="#e0f2fe", outline="")

        for rasio_y in [-0.62, -0.31, 0.0, 0.31, 0.62]:
            garis_arus = []
            for i in range(0, steps + 1, 2):
                p = i / steps
                px = x0 + p * panjang
                rad = self._jari_jari_venturi(p, R_px, r_px)
                garis_arus.extend([px, cy + rasio_y * (rad - 6)])
            self.canvas.create_line(*garis_arus, fill="#bae6fd", width=1, smooth=True)

        kecepatan_dasar = 0.0024 * data["Q_lps"]
        for pt in self.partikel_venturi:
            rad_lokal = self._jari_jari_venturi(pt["prog"], R_px, r_px)
            faktor_cepat = min(4.2, (R_px / rad_lokal) ** 1.45)
            pt["prog"] += kecepatan_dasar * faktor_cepat

            if pt["prog"] > 1.0:
                pt["prog"] -= 1.0
                pt["rel_y"] = random.uniform(-0.84, 0.84)
                pt["jejak"].clear()

            px = x0 + pt["prog"] * panjang
            py = cy + pt["rel_y"] * (rad_lokal - 6)
            pt["jejak"].append((px, py))

            if len(pt["jejak"]) >= 2:
                flat = [coord for xy in pt["jejak"] for coord in xy]
                warna = "#1d4ed8" if faktor_cepat > 1.7 else "#0284c7"
                self.canvas.create_line(*flat, fill=warna, width=2, smooth=(len(flat) >= 6), capstyle="round")

        self.canvas.create_line(*atas_pts, fill="#475569", width=4)
        self.canvas.create_line(*bawah_pts, fill="#475569", width=4)

        self.canvas.create_text(x0 - 30, cy, text="MASUK\n➔", fill="#0284c7", font=("Segoe UI", 8, "bold"))
        self.canvas.create_text(x0 + panjang + 30, cy, text="KELUAR\n➔", fill="#0284c7", font=("Segoe UI", 8, "bold"))
        self.canvas.create_text(
            x0 + 0.42 * panjang,
            cy + r_px + 18,
            text="Air mengebut di leher sempit lalu kembali tenang",
            fill="#0369a1",
            font=("Segoe UI", 9),
        )

    def _gambar_pipa_orifice(self, x0, panjang, cy, R_px, r_px, data):
        self.canvas.create_text(
            x0,
            cy - R_px - 74,
            text="2. PELAT ORIFICE (Dihadang Pelat Berlubang Tajam)",
            fill="#be123c",
            anchor="w",
            font=("Segoe UI", 11, "bold"),
        )
        self.canvas.create_text(
            x0,
            cy - R_px - 54,
            text="Air menabrak pelat & berputar jadi pusaran di belakangnya → Banyak tenaga dorong hilang",
            fill="#475569",
            anchor="w",
            font=("Segoe UI", 9),
        )

        self._gambar_kartu_sensor_kanvas(x0 + panjang - 225, cy - R_px - 66, data["dp_o"], data["over_o"])

        x_plat = x0 + 0.34 * panjang
        self.canvas.create_rectangle(x0, cy - R_px, x0 + panjang, cy + R_px, fill="#e0f2fe", outline="")

        ruang_tepi = max(12, R_px - r_px)
        r_vortex_1 = min(ruang_tepi * 0.56, 26)
        r_vortex_2 = min(ruang_tepi * 0.40, 18)

        vx1 = x_plat + r_vortex_1 + 14
        vx2 = vx1 + r_vortex_1 + r_vortex_2 + 16
        vy_atas = cy - (r_px + ruang_tepi * 0.52)
        vy_bawah = cy + (r_px + ruang_tepi * 0.52)

        self._gambar_spiral_pusaran(vx1, vy_atas, r_vortex_1, -1, self.sudut_pusaran)
        self._gambar_spiral_pusaran(vx1, vy_bawah, r_vortex_1, +1, -self.sudut_pusaran)
        self._gambar_spiral_pusaran(vx2, vy_atas + 2, r_vortex_2, -1, self.sudut_pusaran + 1.2)
        self._gambar_spiral_pusaran(vx2, vy_bawah - 2, r_vortex_2, +1, -self.sudut_pusaran - 1.2)

        kecepatan_dasar = 0.0024 * data["Q_lps"]
        beta = data["beta"]

        for pt in self.partikel_orifice:
            if pt["mode_pusaran"]:
                sisi = pt["sisi_pusaran"]
                cx_v = vx1 if pt["pusat_idx"] == 0 else vx2
                cy_v = vy_atas if sisi == -1 else vy_bawah
                r_max_v = r_vortex_1 if pt["pusat_idx"] == 0 else r_vortex_2

                arah = -1 if sisi == -1 else 1
                kecepatan_sudut = arah * (0.14 + data["Q_lps"] * 0.045)
                pt["sudut_orbit"] += kecepatan_sudut
                pt["sisa_putaran"] -= abs(kecepatan_sudut)

                r_orb = max(4.0, r_max_v * pt["radius_orbit"])
                px = cx_v + r_orb * math.cos(pt["sudut_orbit"])
                py = cy_v + r_orb * math.sin(pt["sudut_orbit"])
                pt["jejak"].append((px, py))

                if len(pt["jejak"]) >= 2:
                    flat = [coord for xy in pt["jejak"] for coord in xy]
                    self.canvas.create_line(*flat, fill="#d97706", width=2, smooth=(len(flat) >= 6), capstyle="round")

                if pt["sisa_putaran"] <= 0:
                    pt["mode_pusaran"] = False
                    pt["prog"] = (cx_v + r_max_v - x0) / panjang
                    pt["rel_y"] = sisi * random.uniform(0.15, 0.55)
                    pt["jejak"].clear()
                continue

            px = x0 + pt["prog"] * panjang

            if px < x_plat - 45:
                pt["prog"] += kecepatan_dasar
                py = cy + pt["rel_y"] * (R_px - 6)
                warna = "#0284c7"
            elif px <= x_plat + 18:
                faktor = min(4.8, (1.0 / max(beta, 0.3)) ** 1.5)
                pt["prog"] += kecepatan_dasar * faktor
                py = cy + (pt["rel_y"] * beta * 0.85) * (R_px - 6)
                warna = "#1d4ed8"
            elif px < vx2 + r_vortex_2 + 20:
                if abs(pt["rel_y"]) > 0.38 and random.random() < 0.08 and ruang_tepi > 14:
                    pt["mode_pusaran"] = True
                    pt["sisi_pusaran"] = -1 if pt["rel_y"] < 0 else 1
                    pt["pusat_idx"] = 0 if px < vx1 + r_vortex_1 else 1
                    pt["sudut_orbit"] = random.uniform(0, 2 * math.pi)
                    pt["radius_orbit"] = random.uniform(0.35, 0.92)
                    pt["sisa_putaran"] = random.uniform(1.8 * math.pi, 3.5 * math.pi)
                    pt["jejak"].clear()
                    continue

                jarak_rel = (px - (x_plat + 18)) / max(1.0, (vx2 + r_vortex_2 + 20 - (x_plat + 18)))
                pt["prog"] += kecepatan_dasar * 1.45
                spread = beta + (1.0 - beta) * min(1.0, jarak_rel)
                py = cy + (pt["rel_y"] * spread) * (R_px - 6)
                warna = "#0369a1"
            else:
                pt["prog"] += kecepatan_dasar
                py = cy + pt["rel_y"] * (R_px - 6)
                warna = "#0284c7"

            if pt["prog"] > 1.0:
                pt["prog"] -= 1.0
                pt["rel_y"] = random.uniform(-0.84, 0.84)
                pt["jejak"].clear()

            pt["jejak"].append((px, py))
            if len(pt["jejak"]) >= 2:
                flat = [coord for xy in pt["jejak"] for coord in xy]
                self.canvas.create_line(*flat, fill=warna, width=2, smooth=(len(flat) >= 6), capstyle="round")

        self.canvas.create_line(x0, cy - R_px, x0 + panjang, cy - R_px, fill="#475569", width=4)
        self.canvas.create_line(x0, cy + R_px, x0 + panjang, cy + R_px, fill="#475569", width=4)

        self.canvas.create_rectangle(x_plat - 4, cy - R_px - 6, x_plat + 4, cy - r_px, fill="#334155", outline="#0f172a")
        self.canvas.create_rectangle(x_plat - 4, cy + r_px, x_plat + 4, cy + R_px + 6, fill="#334155", outline="#0f172a")

        self.canvas.create_text(x0 - 30, cy, text="MASUK\n➔", fill="#0284c7", font=("Segoe UI", 8, "bold"))
        self.canvas.create_text(x0 + panjang + 30, cy, text="KELUAR\n➔", fill="#0284c7", font=("Segoe UI", 8, "bold"))
        self.canvas.create_text(
            (vx1 + vx2) / 2,
            cy + R_px + 18,
            text="Pusaran Air (Turbulensi) — Tenaga Dorong Habis di Sini",
            fill="#c2410c",
            font=("Segoe UI", 9, "bold"),
        )

    def _gambar_kartu_sensor_kanvas(self, x, y, nilai_dp, is_over):
        bg = "#fee2e2" if is_over else "#f0f9ff"
        border = "#dc2626" if is_over else "#0284c7"
        teks_col = "#991b1b" if is_over else "#0369a1"
        status_teks = "SENSOR MENTOK!" if is_over else "SENSOR AMAN"

        self.canvas.create_rectangle(x, y, x + 225, y + 34, fill=bg, outline=border, width=2)
        self.canvas.create_text(
            x + 112,
            y + 17,
            text=f"ΔP = {nilai_dp:.2f} kPa  |  {status_teks}",
            fill=teks_col,
            font=("Segoe UI", 9, "bold"),
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = SimulasiPipaInteraktif(root)
    root.mainloop()