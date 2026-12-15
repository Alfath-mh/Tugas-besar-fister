import tkinter as tk
from tkinter import ttk, messagebox
import math
import csv
import subprocess
import shutil
import os

class SimulasiBolaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulasi Dinamika Rotasi: Bola Menggelinding (Python -> CSV -> Gnuplot)")
        self.root.geometry("1040x660")
        self.root.configure(bg="#0f172a")

        self.data_simulasi = []
        self.gnuplot_img = None
        self.mode_tampilan = tk.StringVar(value="preview")

        self.setup_ui()
        self.jalankan_simulasi()

    def setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#1e3a8a", pady=10, padx=16)
        header.pack(fill="x")
        tk.Label(
            header,
            text="SIMULASI DINAMIKA ROTASI: BOLA MENGGELINDING DI BIDANG MIRING",
            font=("Segoe UI", 13, "bold"),
            fg="white",
            bg="#1e3a8a"
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Alur Wajib: Komputasi Numerik Python -> Ekspor CSV -> Visualisasi Gnuplot -> Laporan LaTeX",
            font=("Segoe UI", 9),
            fg="#bfdbfe",
            bg="#1e3a8a"
        ).pack(anchor="w")

        main_frame = tk.Frame(self.root, bg="#0f172a", padx=14, pady=12)
        main_frame.pack(fill="both", expand=True)

        # Panel Kiri: Parameter Input
        left_panel = tk.Frame(main_frame, bg="#1e293b", padx=14, pady=14, width=330)
        left_panel.pack(side="left", fill="y", padx=(0, 12))
        left_panel.pack_propagate(False)

        tk.Label(
            left_panel, text="Parameter Fisika", font=("Segoe UI", 11, "bold"),
            fg="#f8fafc", bg="#1e293b"
        ).pack(anchor="w", pady=(0, 8))

        self.var_sudut = tk.DoubleVar(value=30.0)
        self.var_massa = tk.DoubleVar(value=1.0)
        self.var_jari = tk.DoubleVar(value=0.05)
        self.var_panjang = tk.DoubleVar(value=5.0)
        self.var_hambatan = tk.DoubleVar(value=0.02)
        self.var_bentuk = tk.StringVar(value="Bola Pejal (c = 2/5)")

        self.buat_slider(left_panel, "Sudut Kemiringan θ (°)", self.var_sudut, 5, 60, 1)
        self.buat_slider(left_panel, "Massa Benda m (kg)", self.var_massa, 0.2, 5.0, 0.1)
        self.buat_slider(left_panel, "Jari-jari R (m)", self.var_jari, 0.01, 0.20, 0.01)
        self.buat_slider(left_panel, "Panjang Lintasan L (m)", self.var_panjang, 1.0, 20.0, 0.5)
        self.buat_slider(left_panel, "Koef. Hambatan Gelinding μ_r", self.var_hambatan, 0.0, 0.15, 0.005)

        tk.Label(
            left_panel, text="Bentuk Benda (Momen Inersia I = c·m·R²)",
            font=("Segoe UI", 9, "bold"), fg="#cbd5e1", bg="#1e293b"
        ).pack(anchor="w", pady=(8, 3))

        combo = ttk.Combobox(
            left_panel,
            textvariable=self.var_bentuk,
            state="readonly",
            values=[
                "Bola Pejal (c = 2/5)",
                "Bola Berongga (c = 2/3)",
                "Silinder Pejal (c = 1/2)",
                "Cincin Tipis (c = 1)"
            ]
        )
        combo.pack(fill="x", pady=(0, 10))
        combo.bind("<<ComboboxSelected>>", lambda e: self.jalankan_simulasi())

        # Tombol Aksi
        btn_run = tk.Button(
            left_panel, text="1. Hitung & Update Preview Grafik",
            command=self.jalankan_simulasi,
            bg="#2563eb", fg="white", font=("Segoe UI", 9, "bold"),
            relief="flat", pady=6, cursor="hand2"
        )
        btn_run.pack(fill="x", pady=(2, 5))

        btn_export = tk.Button(
            left_panel, text="2. Ekspor CSV + Jalankan Gnuplot",
            command=self.ekspor_csv_dan_gnuplot,
            bg="#059669", fg="white", font=("Segoe UI", 9, "bold"),
            relief="flat", pady=6, cursor="hand2"
        )
        btn_export.pack(fill="x", pady=(0, 8))

        # Box Ringkasan Hasil
        self.lbl_info = tk.Label(
            left_panel, text="", justify="left", anchor="nw",
            font=("Consolas", 9), fg="#e2e8f0", bg="#0f172a",
            padx=8, pady=8
        )
        self.lbl_info.pack(fill="both", expand=True)

        # Panel Kanan: Area Grafik
        right_panel = tk.Frame(main_frame, bg="#1e293b", padx=12, pady=12)
        right_panel.pack(side="right", fill="both", expand=True)

        top_bar = tk.Frame(right_panel, bg="#1e293b")
        top_bar.pack(fill="x", pady=(0, 6))

        self.lbl_judul_grafik = tk.Label(
            top_bar,
            text="Preview Grafik Real-Time: Energi Kinetik Translasi, Rotasi, & Total vs Waktu (t)",
            font=("Segoe UI", 10, "bold"), fg="#f8fafc", bg="#1e293b"
        )
        self.lbl_judul_grafik.pack(side="left")

        btn_toggle = tk.Button(
            top_bar, text="Ganti: Preview / PNG Gnuplot",
            command=self.toggle_tampilan_grafik,
            bg="#475569", fg="white", font=("Segoe UI", 8, "bold"),
            relief="flat", padx=8, pady=3, cursor="hand2"
        )
        btn_toggle.pack(side="right")

        self.canvas = tk.Canvas(right_panel, bg="#0b1120", highlightthickness=1, highlightbackground="#334155")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.refresh_tampilan())

    def buat_slider(self, parent, label_text, var, vmin, vmax, res):
        frame = tk.Frame(parent, bg="#1e293b")
        frame.pack(fill="x", pady=2)
        tk.Label(frame, text=label_text, font=("Segoe UI", 9), fg="#cbd5e1", bg="#1e293b").pack(anchor="w")
        scale = tk.Scale(
            frame, variable=var, from_=vmin, to=vmax, resolution=res,
            orient="horizontal", bg="#1e293b", fg="white",
            troughcolor="#334155", highlightthickness=0,
            command=lambda val: self.jalankan_simulasi()
        )
        scale.pack(fill="x")

    def get_konstanta_inersia(self):
        pilihan = self.var_bentuk.get()
        if "2/5" in pilihan:
            return 2.0 / 5.0
        elif "2/3" in pilihan:
            return 2.0 / 3.0
        elif "1/2" in pilihan:
            return 1.0 / 2.0
        return 1.0

    def jalankan_simulasi(self):
        g = 9.81
        theta_deg = self.var_sudut.get()
        theta = math.radians(theta_deg)
        m = self.var_massa.get()
        R = self.var_jari.get()
        L = self.var_panjang.get()
        mu_r = self.var_hambatan.get()
        c = self.get_konstanta_inersia()

        I = c * m * (R ** 2)

        a_ideal = (g * math.sin(theta)) / (1.0 + c)
        a_aktual = max(0.0, (g * (math.sin(theta) - mu_r * math.cos(theta))) / (1.0 + c))

        dt = 0.01
        t = 0.0
        s = 0.0
        v = 0.0
        self.data_simulasi = []

        if a_aktual <= 1e-6:
            self.lbl_info.config(text="Sudut terlalu kecil dibanding hambatan!\nBenda tidak menggelinding (a = 0).")
            self.refresh_tampilan()
            return

        while s <= L and t <= 30.0:
            v_ideal = a_ideal * t
            omega = v / R
            ek_trans = 0.5 * m * (v ** 2)
            ek_rot = 0.5 * I * (omega ** 2)
            ek_total = ek_trans + ek_rot
            h_sisa = max(0.0, (L - s) * math.sin(theta))
            ep = m * g * h_sisa
            e_mekanik = ek_total + ep

            self.data_simulasi.append({
                "t": round(t, 4),
                "s": round(s, 4),
                "v": round(v, 4),
                "v_ideal": round(v_ideal, 4),
                "omega": round(omega, 4),
                "ek_trans": round(ek_trans, 4),
                "ek_rot": round(ek_rot, 4),
                "ek_total": round(ek_total, 4),
                "ep": round(ep, 4),
                "e_mekanik": round(e_mekanik, 4)
            })

            v += a_aktual * dt
            s += v * dt
            t += dt

        last = self.data_simulasi[-1]
        porsi_trans = (last["ek_trans"] / last["ek_total"] * 100) if last["ek_total"] > 0 else 0
        porsi_rot = (last["ek_rot"] / last["ek_total"] * 100) if last["ek_total"] > 0 else 0

        ringkasan = (
            f"Konstanta Inersia c : {c:.3f}\n"
            f"Momen Inersia I     : {I:.5f} kg·m²\n"
            f"a_ideal (tanpa μ_r) : {a_ideal:.3f} m/s²\n"
            f"a_aktual (dengan μ_r): {a_aktual:.3f} m/s²\n"
            f"Waktu Tempuh t      : {last['t']:.2f} s\n"
            f"Kecepatan Akhir v   : {last['v']:.2f} m/s\n"
            f"Porsi EK Translasi  : {porsi_trans:.1f}%\n"
            f"Porsi EK Rotasi     : {porsi_rot:.1f}%"
        )
        self.lbl_info.config(text=ringkasan)
        self.mode_tampilan.set("preview")
        self.refresh_tampilan()

    def toggle_tampilan_grafik(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        png_path = os.path.join(base_dir, "grafik_energi_bola.png")
        if self.mode_tampilan.get() == "preview":
            if os.path.exists(png_path):
                self.mode_tampilan.set("gnuplot")
            else:
                messagebox.showinfo(
                    "File PNG Gnuplot Belum Ada",
                    "Klik tombol hijau '2. Ekspor CSV + Jalankan Gnuplot' terlebih dahulu."
                )
        else:
            self.mode_tampilan.set("preview")
        self.refresh_tampilan()

    def refresh_tampilan(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        png_path = os.path.join(base_dir, "grafik_energi_bola.png")
        if self.mode_tampilan.get() == "gnuplot" and os.path.exists(png_path):
            self.tampilkan_png_gnuplot(png_path)
        else:
            self.lbl_judul_grafik.config(
                text="Preview Grafik Real-Time: Energi Kinetik Translasi, Rotasi, & Total vs Waktu (t)"
            )
            self.gambar_grafik()

    def tampilkan_png_gnuplot(self, png_path):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        self.lbl_judul_grafik.config(text="Output Resmi Gnuplot: grafik_energi_bola.png")
        try:
            img = tk.PhotoImage(file=png_path)
            scale_x = max(1, math.ceil(img.width() / max(1, w - 20)))
            scale_y = max(1, math.ceil(img.height() / max(1, h - 20)))
            faktor = max(scale_x, scale_y)
            if faktor > 1:
                img = img.subsample(faktor, faktor)
            self.gnuplot_img = img
            self.canvas.create_image(w // 2, h // 2, image=self.gnuplot_img, anchor="center")
        except Exception as e:
            self.canvas.create_text(
                w // 2, h // 2,
                text=f"Gagal memuat PNG Gnuplot:\n{e}",
                fill="#f87171", font=("Segoe UI", 10)
            )

    def gambar_grafik(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 100 or h < 100 or len(self.data_simulasi) < 2:
            return

        pad_l, pad_r, pad_t, pad_b = 55, 25, 30, 45
        plot_w = w - pad_l - pad_r
        plot_h = h - pad_t - pad_b

        self.canvas.create_line(pad_l, h - pad_b, w - pad_r, h - pad_b, fill="#64748b", width=2)
        self.canvas.create_line(pad_l, pad_t, pad_l, h - pad_b, fill="#64748b", width=2)

        t_max = max(d["t"] for d in self.data_simulasi) or 1.0
        e_max = max(max(d["e_mekanik"], d["ek_total"]) for d in self.data_simulasi) or 1.0

        for i in range(5):
            y = pad_t + i * (plot_h / 4)
            val_e = e_max * (1 - i / 4)
            self.canvas.create_line(pad_l, y, w - pad_r, y, fill="#1e293b", dash=(3, 3))
            self.canvas.create_text(pad_l - 8, y, text=f"{val_e:.1f}J", fill="#94a3b8", font=("Segoe UI", 8), anchor="e")

        self.canvas.create_text(w / 2, h - 14, text=f"Waktu t (0 s  →  {t_max:.2f} s)", fill="#cbd5e1", font=("Segoe UI", 9))

        def plot_kurva(key, warna, lebar=2):
            pts = []
            for d in self.data_simulasi:
                x = pad_l + (d["t"] / t_max) * plot_w
                y = (h - pad_b) - (d[key] / e_max) * plot_h
                pts.extend([x, y])
            if len(pts) >= 4:
                self.canvas.create_line(pts, fill=warna, width=lebar, smooth=True)

        plot_kurva("e_mekanik", "#94a3b8", 2)
        plot_kurva("ek_total", "#38bdf8", 2.5)
        plot_kurva("ek_trans", "#22c55e", 2.5)
        plot_kurva("ek_rot", "#f59e0b", 2.5)

        legenda = [
            ("E Mekanik Total", "#94a3b8"),
            ("EK Total", "#38bdf8"),
            ("EK Translasi (1/2 mv²)", "#22c55e"),
            ("EK Rotasi (1/2 Iω²)", "#f59e0b"),
        ]
        lx = pad_l + 12
        for teks, warna in legenda:
            self.canvas.create_line(lx, 15, lx + 18, 15, fill=warna, width=3)
            self.canvas.create_text(lx + 24, 15, text=teks, fill="#e2e8f0", font=("Segoe UI", 8), anchor="w")
            lx += 145

    def ekspor_csv_dan_gnuplot(self):
        if not self.data_simulasi:
            return

        base_dir = os.path.dirname(os.path.abspath(__file__))
        csv_file = os.path.join(base_dir, "hasil_bola_menggelinding.csv")
        gp_file = os.path.join(base_dir, "plot_bola_menggelinding.gp")
        png_file = os.path.join(base_dir, "grafik_energi_bola.png")

        with open(csv_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(self.data_simulasi[0].keys()))
            writer.writeheader()
            writer.writerows(self.data_simulasi)

        gp_script = f"""set datafile separator ","
set terminal pngcairo size 880,490 enhanced font 'Arial,11'
set output 'grafik_energi_bola.png'
set title "Distribusi Energi Kinetik Translasi dan Rotasi Bola Menggelinding"
set xlabel "Waktu t (detik)"
set ylabel "Energi (Joule)"
set grid
set key left top

plot 'hasil_bola_menggelinding.csv' using 1:6 with lines lw 2 title 'EK Translasi (1/2 m v^2)', \\
     'hasil_bola_menggelinding.csv' using 1:7 with lines lw 2 title 'EK Rotasi (1/2 I omega^2)', \\
     'hasil_bola_menggelinding.csv' using 1:8 with lines lw 2.5 title 'EK Total', \\
     'hasil_bola_menggelinding.csv' using 1:10 with lines dt 2 lw 2 title 'Energi Mekanik Total'
"""
        with open(gp_file, mode="w", encoding="utf-8") as f:
            f.write(gp_script)

        gnuplot_path = shutil.which("gnuplot")
        if not gnuplot_path:
            for kandidat in [
                r"C:\Program Files\gnuplot\bin\gnuplot.exe",
                r"C:\Program Files (x86)\gnuplot\bin\gnuplot.exe",
            ]:
                if os.path.exists(kandidat):
                    gnuplot_path = kandidat
                    break

        if gnuplot_path:
            try:
                subprocess.run([gnuplot_path, "plot_bola_menggelinding.gp"], cwd=base_dir, check=True)
                self.mode_tampilan.set("gnuplot")
                self.refresh_tampilan()
                messagebox.showinfo(
                    "Sukses Lengkap!",
                    "1. Data tersimpan: hasil_bola_menggelinding.csv\n"
                    "2. Skrip Gnuplot: plot_bola_menggelinding.gp\n"
                    "3. Grafik Gnuplot dirender & langsung tampil di GUI: grafik_energi_bola.png"
                )
            except Exception as err:
                messagebox.showwarning(
                    "CSV & Skrip GP Tersimpan",
                    f"Gnuplot ditemukan tapi gagal merender:\n{err}"
                )
        else:
            messagebox.showwarning("Gnuplot Tidak Ditemukan", "Pastikan gnuplot.exe ada di C:\\Program Files\\gnuplot\\bin\\")

if __name__ == "__main__":
    root = tk.Tk()
    app = SimulasiBolaApp(root)
    root.mainloop()