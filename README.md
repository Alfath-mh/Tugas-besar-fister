# Tugas Besar Fisika Terapan — Pemodelan, Simulasi Numerik & Visualisasi Interaktif

## Deskripsi Tugas Besar

Repositori ini merupakan arsip kode sumber, data komputasi, grafik visualisasi, dan naskah publikasi ilmiah untuk memenuhi **Tugas Besar Mata Kuliah Fisika Terapan** (Departemen Teknik Instrumentasi, Institut Teknologi Sepuluh Nopember). 

Tugas besar ini bertujuan menjembatani analisis fisika teoretis dengan pendekatan Teknologi komputasi melalui pengembangan aplikasi simulasi interaktif mandiri, validasi numerik lintas *platform* (**Python**, **MATLAB**, dan **Gnuplot**), serta penyusunan paper ilmiah berformat standar konferensi **IEEE**.

### Ruang Lingkup Kajian

1. **Dinamika Rotasi — Analisis Gerak Menggelinding Benda Tegar pada Bidang Miring**
   * **Fokus Kajian:** Memodelkan dinamika benda tegar yang menggelinding tanpa slip menuruni lintasan miring.
   * **Parameter Analisis:** Konversi energi potensial gravitasi menjadi energi kinetik translasi dan rotasi, pengaruh konstanta momen inersia ($k = I/mR^2$), percepatan pusat massa, kecepatan akhir, serta perbandingan waktu tempuh melintasi **5 skenario pengujian** dengan variasi sudut kemiringan dan parameter lintasan.

2. **Mekanika Fluida — Komparasi Performa *Flowmeter* Tabung Venturi dan Pelat Orifice (ISO 5167)**
   * **Fokus Kajian:** Mengevaluasi karakteristik hidrodinamika dan efisiensi instrumentasi pengukuran laju aliran fluida tak-termampatkan pada sistem perpipaan PVC berdiameter nominal 2 inci ($D = 52{,}5\text{ mm}$).
   * **Parameter Analisis:** Perbandingan penurunan tekanan diferensial ($\Delta P$), rugi tekanan permanen (*permanent pressure loss*), bilangan Reynolds ($Re$), profil kecepatan aliran pada bagian penyempitan (*throat*), serta identifikasi batas aman pembacaan sensor tekanan diferensial ($25\text{ kPa}$) pada **5 skenario operasi (S1–S5)** dengan variasi debit aliran ($Q$) dan rasio diameter ($\beta = d/D$).

---

## Perangkat Lunak & Teknologi yang Digunakan

| Komponen | Perangkat / Bahasa | Fungsi dalam Tugas Besar |
| :--- | :--- | :--- |
| **Simulasi Interaktif** | Python 3 (`tkinter`, `math`, `csv`) | Aplikasi GUI interaktif untuk mengubah parameter fisis secara *real-time* dan mengamati animasi sistem. |
| **Komputasi Numerik** | MATLAB (`.m`) | Perhitungan iteratif persamaan fisis, verifikasi tabel skenario, dan validasi hasil simulasi. |
| **Visualisasi Kurva** | Gnuplot (`.gp`) | Pembuatan grafik analisis multi-variabel resolusi tinggi dari keluaran data `.csv`. |
| **Dokumentasi Ilmiah** | IEEE LaTeX / PDF | Penulisan laporan akhir hasil kajian dalam format artikel ilmiah dua kolom standar IEEE. |

---

## Struktur Folder & Daftar File

### 1. `Dinamika Rotasi/`
* **Paper Ilmiah:** `FISTER DINAMIKA ROTASI IEEE.pdf`
* **Simulasi GUI (Python):** `coba.py`, `grafik_skenario.py`
* **Komputasi Numerik (MATLAB):** `tabel5.m`
* **Skrip Grafik (Gnuplot):** `plot_bola_menggelinding.gp`, `plot_waktu_tempuh.gp`
* **Dataset & Output Grafik:** `hasil_bola_menggelinding.csv`, `hasil_lima_skenario.csv`, `grafik_energi_bola.png`, `grafik_waktu_tempuh.png`

### 2. `Mekanika fluida/`
* **Paper Ilmiah:** `FISTER MEKFLU IEEE.pdf`
* **Simulasi GUI (Python):** `simulasi_interaktif_pipa.py`
* **Komputasi Numerik (MATLAB):** `simulasi_flowmeter_dengan_grafik.m`
* **Skrip Grafik (Gnuplot):** `plot_semua.gp`
* **Dataset & Output Grafik:** `hasil_flowmeter.csv`, `tabel_skenario_s1_s5.csv`, serta 6 grafik analisis (`grafik_1_dp_vs_q.png` hingga `grafik_6_kecepatan.png`)

---

## Cara Menjalankan Program

1. **Menjalankan Aplikasi GUI Python:**
   Buka terminal pada direktori utama repositori, lalu jalankan salah satu skrip berikut:
   ```bash
   python "Mekanika fluida/simulasi_interaktif_pipa.py"
   python "Dinamika Rotasi/coba.py"