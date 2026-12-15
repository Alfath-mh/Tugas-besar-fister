import csv
import math
import os
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox


class AplikasiGrafikSkenario:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulasi Komparasi 5 Skenario: Python GUI -> CSV -> Gnuplot")
        self.root.geometry("1280x760")
        self.root.configure(bg="#0f172a")

        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.csv_path = os.path.join(self.base_dir, "hasil_lima_skenario.csv")
        self.gp_path = os.path.join(self.base_dir, "plot_waktu_tempuh.gp")
        self.png_path = os.path.join(self.base_dir, "grafik_waktu_tempuh.png")

        self.mode_tampilan = "preview"  # "preview" atau "gnuplot"
        self.img_gnuplot = None
        self.hasil_data = []

        self.bangun_ui()
        self.reset_default()

    def bangun_ui(self):
        # Header Atas
        header = tk.Frame(self.root, bg="#1e3a8a", pady=12, padx=20)
        header.pack(fill="x")
        tk.Label(
            header,
            text="KOMPARASI WAKTU TEMPUH LIMA SKENARIO (BOLA PEJAL, SILINDER PEJAL, SILINDER BERONGGA)",
            font=("Segoe UI", 13, "bold"),
            fg="white",
            bg="#1e3a8a",
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Alur Wajib: Input Parameter GUI -> Ekspor CSV -> Render Diagram Batang Gnuplot -> Laporan LaTeX",
            font=("Segoe UI", 9),
            fg="#bfdbfe",
            bg="#1e3a8a",
        ).pack(anchor="w")

        # Kontainer Utama
        main_frame = tk.Frame(self.root, bg="#0f172a", padx=15, pady=15)
        main_frame.pack(fill="both", expand=True)

        # Panel Kiri (Input Parameter & Hasil Numerik)
        left_panel = tk.Frame(main_frame, bg="#1e293b", width=380, padx=15, pady=15)
        left_panel.pack(side="left", fill="y", padx=(0, 15))
        left_panel.pack_propagate(False)

        tk.Label(
            left_panel,
            text="Parameter Lintasan & 5 Skenario",
            font=("Segoe UI", 11, "bold"),
            fg="white",
            bg="#1e293b",
        ).pack(anchor="w", pady=(0, 10))

        # Parameter Global L
        frame_L = tk.Frame(left_panel, bg="#1e293b")
        frame_L.pack(fill="x", pady=(0, 10))
        tk.Label(
            frame_L, text="Panjang Lintasan L (m):", font=("Segoe UI", 9), fg="#cbd5e1", bg="#1e293b"
        ).pack(side="left")
        self.var_L = tk.StringVar(value="5.0")
        tk.Entry(
            frame_L,
            textvariable=self.var_L,
            width=10,
            font=("Consolas", 10),
            bg="#0f172a",
            fg="white",
            insertbackground="white",
            relief="flat",
            justify="center",
        ).pack(side="right")

        # Header Tabel Input Skenario
        tbl_header = tk.Frame(left_panel, bg="#334155", pady=5)
        tbl_header.pack(fill="x")
        for teks, lebar in [("Skenario", 9), ("Sudut θ (°)", 10), ("Massa (kg)", 10), ("Hambatan μ_r", 12)]:
            tk.Label(
                tbl_header, text=teks, width=lebar, font=("Segoe UI", 8, "bold"), fg="white", bg="#334155"
            ).pack(side="left", padx=2)

        # Baris Input S1 - S5
        self.entries_skenario = []
        for idx in range(5):
            row_frame = tk.Frame(left_panel, bg="#1e293b", pady=3)
            row_frame.pack(fill="x")

            lbl = tk.Label(
                row_frame, text=f"S{idx+1}", width=9, font=("Consolas", 9, "bold"), fg="#38bdf8", bg="#1e293b"
            )
            lbl.pack(side="left", padx=2)

            var_th = tk.StringVar()
            var_m = tk.StringVar()
            var_mu = tk.StringVar()

            for var, w in [(var_th, 10), (var_m, 10), (var_mu, 12)]:
                ent = tk.Entry(
                    row_frame,
                    textvariable=var,
                    width=w,
                    font=("Consolas", 9),
                    bg="#0f172a",
                    fg="white",
                    insertbackground="white",
                    relief="flat",
                    justify="center",
                )
                ent.pack(side="left", padx=3)

            self.entries_skenario.append((f"S{idx+1}", var_th, var_m, var_mu))

        # Tombol Aksi
        tk.Button(
            left_panel,
            text="1. Hitung & Update Preview Grafik",
            font=("Segoe UI", 9, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            pady=8,
            cursor="hand2",
            command=self.aksi_preview,
        ).pack(fill="x", pady=(14, 6))

        tk.Button(
            left_panel,
            text="2. Ekspor CSV + Render Gnuplot (PNG)",
            font=("Segoe UI", 9, "bold"),
            bg="#16a34a",
            fg="white",
            activebackground="#15803d",
            activeforeground="white",
            relief="flat",
            pady=8,
            cursor="hand2",
            command=self.aksi_gnuplot,
        ).pack(fill="x", pady=(0, 6))

        tk.Button(
            left_panel,
            text="Reset Angka Default Paper (Tabel II)",
            font=("Segoe UI", 8),
            bg="#475569",
            fg="white",
            activebackground="#334155",
            activeforeground="white",
            relief="flat",
            pady=5,
            cursor="hand2",
            command=self.reset_default,
        ).pack(fill="x", pady=(0, 12))

        # Kotak Output Numerik (Ringkasan Tabel IV)
        tk.Label(
            left_panel,
            text="Hasil Waktu Tempuh T (detik):",
            font=("Segoe UI", 9, "bold"),
            fg="#cbd5e1",
            bg="#1e293b",
        ).pack(anchor="w", pady=(0, 4))

        self.txt_output = tk.Text(
            left_panel,
            height=12,
            font=("Consolas", 9),
            bg="#0b1120",
            fg="#e2e8f0",
            relief="flat",
            padx=8,
            pady=8,
        )
        self.txt_output.pack(fill="both", expand=True)

        # Panel Kanan (Kanvas Preview & Output Gnuplot)
        right_panel = tk.Frame(main_frame, bg="#1e293b", padx=15, pady=15)
        right_panel.pack(side="right", fill="both", expand=True)

        top_right = tk.Frame(right_panel, bg="#1e293b")
        top_right.pack(fill="x", pady=(0, 10))

        self.lbl_judul_kanan = tk.Label(
            top_right,
            text="Preview Diagram Batang Real-Time: Waktu Tempuh Tiap Konfigurasi",
            font=("Segoe UI", 10, "bold"),
            fg="white",
            bg="#1e293b",
        )
        self.lbl_judul_kanan.pack(side="left")

        tk.Button(
            top_right,
            text="Ganti: Preview / PNG Gnuplot",
            font=("Segoe UI", 8, "bold"),
            bg="#475569",
            fg="white",
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.toggle_tampilan,
        ).pack(side="right")

        self.canvas = tk.Canvas(right_panel, bg="#0b1120", highlightthickness=1, highlightbackground="#334155")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.refresh_kanvas())

    def reset_default(self):
        self.var_L.set("5.0")
        default_data = [
            ("30", "1.0", "0.02"),
            ("15", "1.0", "0.02"),
            ("45", "1.0", "0.02"),
            ("30", "2.0", "0.02"),
            ("30", "1.0", "0.10"),
        ]
        for idx, (_, v_th, v_m, v_mu) in enumerate(self.entries_skenario):
            th, m, mu = default_data[idx]
            v_th.set(th)
            v_m.set(m)
            v_mu.set(mu)
        self.aksi_preview()

    def hitung_semua(self):
        try:
            L = float(self.var_L.get())
            if L <= 0:
                raise ValueError("Panjang lintasan L harus > 0")
        except ValueError:
            messagebox.showerror("Input Tidak Valid", "Pastikan nilai Panjang Lintasan L berupa angka positif.")
            return False

        g = 9.81
        konfigurasi = [
            ("Bola pejal", 2.0 / 5.0),
            ("Silinder pejal", 1.0 / 2.0),
            ("Silinder berongga", 1.0),
        ]

        hasil = []
        try:
            for nama_s, v_th, v_m, v_mu in self.entries_skenario:
                theta_deg = float(v_th.get())
                _ = float(v_m.get())
                mu_r = float(v_mu.get())
                theta = math.radians(theta_deg)

                t_vals = []
                for _, c in konfigurasi:
                    a = (g * (math.sin(theta) - mu_r * math.cos(theta))) / (1.0 + c)
                    if a <= 1e-6:
                        raise ValueError(f"Pada {nama_s}, sudut terlalu kecil sehingga benda tidak menggelinding.")
                    T = math.sqrt((2.0 * L) / a)
                    t_vals.append(round(T, 3))
                hasil.append((nama_s, t_vals[0], t_vals[1], t_vals[2]))
        except ValueError as err:
            messagebox.showerror("Input Skenario Tidak Valid", str(err))
            return False

        self.hasil_data = hasil

        # Tampilkan ke kotak teks kiri bawah
        self.txt_output.delete("1.0", tk.END)
        self.txt_output.insert(tk.END, f"{'Sken':<5} | {'Bola':>6} | {'Sil.Pjl':>7} | {'Sil.Brg':>7}\n")
        self.txt_output.insert(tk.END, "-" * 35 + "\n")
        for s_nama, t_bola, t_sp, t_sb in self.hasil_data:
            self.txt_output.insert(tk.END, f"{s_nama:<5} | {t_bola:6.3f} | {t_sp:7.3f} | {t_sb:7.3f}\n")
        self.txt_output.insert(tk.END, "\nCatatan: Massa m tidak memengaruhi T,\nnamun menggandakan energi kinetik.")
        return True

    def aksi_preview(self):
        if self.hitung_semua():
            self.mode_tampilan = "preview"
            self.refresh_kanvas()

    def aksi_gnuplot(self):
        if not self.hitung_semua():
            return

        # 1. Simpan CSV
        with open(self.csv_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Skenario", "Bola_pejal", "Silinder_pejal", "Silinder_berongga"])
            for row in self.hasil_data:
                writer.writerow(row)

        # 2. Buat skrip Gnuplot
        max_t = max(max(r[1], r[2], r[3]) for r in self.hasil_data)
        y_atas = math.ceil(max_t + 0.5)

        isi_gp = f"""set datafile separator ","
set terminal pngcairo size 880,500 enhanced font 'Times New Roman,13'
set output 'grafik_waktu_tempuh.png'

set ylabel "Waktu tempuh (s)"
set yrange [0:{y_atas}]
set grid y
set style data histograms
set style histogram clustered gap 2
set style fill solid 1.0 border -1
set boxwidth 0.85
set key outside top center horizontal box

plot 'hasil_lima_skenario.csv' every ::1 using 2:xtic(1) title 'Bola pejal' lc rgb '#5b6be1', \\
     '' every ::1 using 3 title 'Silinder pejal' lc rgb '#f05a5a', \\
     '' every ::1 using 4 title 'Silinder berongga' lc rgb '#5bb85d'
"""
        with open(self.gp_path, mode="w", encoding="utf-8") as f:
            f.write(isi_gp)

        # 3. Jalankan Gnuplot
        gnuplot_path = shutil.which("gnuplot") or r"C:\Program Files\gnuplot\bin\gnuplot.exe"
        if not os.path.exists(gnuplot_path):
            messagebox.showerror(
                "Gnuplot Tidak Ditemukan",
                "Pastikan gnuplot.exe terpasang di C:\\Program Files\\gnuplot\\bin\\",
            )
            return

        try:
            subprocess.run([gnuplot_path, "plot_waktu_tempuh.gp"], cwd=self.base_dir, check=True)
            self.mode_tampilan = "gnuplot"
            self.refresh_kanvas()
            messagebox.showinfo(
                "Berhasil Dirender!",
                "File berhasil dibuat di folder Fisika Terapan:\n"
                "1. hasil_lima_skenario.csv\n"
                "2. plot_waktu_tempuh.gp\n"
                "3. grafik_waktu_tempuh.png",
            )
        except Exception as err:
            messagebox.showerror("Error Gnuplot", f"Gagal merender grafik:\n{err}")

    def toggle_tampilan(self):
        if self.mode_tampilan == "preview":
            if os.path.exists(self.png_path):
                self.mode_tampilan = "gnuplot"
            else:
                messagebox.showinfo("Info", "Klik tombol hijau dulu untuk mencetak grafik_waktu_tempuh.png dari Gnuplot.")
                return
        else:
            self.mode_tampilan = "preview"
        self.refresh_kanvas()

    def refresh_kanvas(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 100 or h < 100:
            return

        if self.mode_tampilan == "gnuplot" and os.path.exists(self.png_path):
            self.lbl_judul_kanan.config(text="Output Resmi Gnuplot: grafik_waktu_tempuh.png (Siap Tempel LaTeX)")
            self.img_gnuplot = tk.PhotoImage(file=self.png_path)
            self.canvas.create_image(w // 2, h // 2, image=self.img_gnuplot, anchor="center")
            return

        self.lbl_judul_kanan.config(text="Preview Diagram Batang Real-Time: Waktu Tempuh Tiap Konfigurasi")
        if not self.hasil_data:
            return

        # Gambar diagram batang real-time di kanvas GUI
        pad_l, pad_r, pad_t, pad_b = 70, 40, 65, 55
        plot_w = w - pad_l - pad_r
        plot_h = h - pad_t - pad_b

        max_t = max(max(r[1], r[2], r[3]) for r in self.hasil_data)
        y_max = max(3.6, math.ceil(max_t + 0.4))

        # Legenda atas
        legenda = [
            ("Bola pejal", "#5b6be1"),
            ("Silinder pejal", "#f05a5a"),
            ("Silinder berongga", "#5bb85d"),
        ]
        lx = w // 2 - 210
        for teks, warna in legenda:
            self.canvas.create_rectangle(lx, 22, lx + 16, 36, fill=warna, outline="white")
            self.canvas.create_text(lx + 24, 29, text=teks, fill="#e2e8f0", anchor="w", font=("Segoe UI", 9, "bold"))
            lx += 145

        # Garis grid horizontal & sumbu Y
        steps = 4
        for i in range(steps + 1):
            val = (y_max / steps) * i
            y_pos = pad_t + plot_h - (val / y_max) * plot_h
            self.canvas.create_line(pad_l, y_pos, pad_l + plot_w, y_pos, fill="#1e293b", width=1)
            self.canvas.create_text(pad_l - 10, y_pos, text=f"{val:.1f}", fill="#94a3b8", anchor="e", font=("Consolas", 9))

        self.canvas.create_line(pad_l, pad_t, pad_l, pad_t + plot_h, fill="#64748b", width=2)
        self.canvas.create_line(pad_l, pad_t + plot_h, pad_l + plot_w, pad_t + plot_h, fill="#64748b", width=2)
        self.canvas.create_text(22, pad_t + plot_h // 2, text="Waktu tempuh (s)", fill="#cbd5e1", angle=90, font=("Segoe UI", 9, "bold"))

        # Gambar batang berkelompok S1 - S5
        n_grup = len(self.hasil_data)
        grup_w = plot_w / n_grup
        bar_w = min(38, grup_w * 0.22)
        warna_bar = ["#5b6be1", "#f05a5a", "#5bb85d"]

        for idx, (s_nama, t1, t2, t3) in enumerate(self.hasil_data):
            cx = pad_l + grup_w * (idx + 0.5)
            vals = [t1, t2, t3]
            offsets = [-bar_w, 0, bar_w]

            for val, off, col in zip(vals, offsets, warna_bar):
                x0 = cx + off - bar_w / 2
                x1 = cx + off + bar_w / 2
                y1 = pad_t + plot_h
                y0 = y1 - (val / y_max) * plot_h
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=col, outline="#0f172a", width=1)
                self.canvas.create_text((x0 + x1) / 2, y0 - 8, text=f"{val:.2f}", fill="#cbd5e1", font=("Consolas", 8))

            self.canvas.create_text(cx, pad_t + plot_h + 18, text=s_nama, fill="white", font=("Segoe UI", 10, "bold"))


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiGrafikSkenario(root)
    root.mainloop()