set datafile separator ","
set terminal pngcairo size 960,540 enhanced font 'Times New Roman,12'
set grid lw 1 lc rgb '#cbd5e1'

# GRAFIK 1: Beda Tekanan dP vs Debit Q (beta = 0.50)
set output 'grafik_1_dp_vs_q.png'
set title "Perbandingan Beda Tekanan Venturi dan Orifice ({/Symbol b} = 0.50)" font 'Times New Roman,13'
set xlabel "Debit aliran, Q (L/s)"
set ylabel "Beda tekanan, {/Symbol D}P (kPa)"
set key left top box opaque
set yrange [0:165]
plot 'hasil_flowmeter.csv' every ::1 using 1:6 with lines lw 2.5 lc rgb '#ea580c' title 'Orifice (Cd = 0.610)', \
     'hasil_flowmeter.csv' every ::1 using 1:5 with lines lw 2.5 lc rgb '#2563eb' title 'Venturi (Cd = 0.985)', \
     'hasil_flowmeter.csv' every ::1 using 1:13 with lines dt 2 lw 2.2 lc rgb '#0f172a' title 'Batas sensor 25 kPa'

# GRAFIK 2: Pengaruh Rasio Diameter (beta = 0.40, 0.50, 0.65) - 2 Subplot Atas Bawah
set output 'grafik_2_pengaruh_beta.png'
set multiplot layout 2,1 title "Pengaruh Rasio Diameter ({/Symbol b} = d/D) terhadap Beda Tekanan" font 'Times New Roman,13'

set title "Venturi: Pengaruh Rasio Diameter ({/Symbol b})" font 'Times New Roman,11'
set xlabel ""
set ylabel "{/Symbol D}P Venturi (kPa)"
set yrange [0:160]
set key left top box opaque
plot 'hasil_flowmeter.csv' every ::1 using 1:9  with lines lw 2.2 lc rgb '#7c3aed' title '{/Symbol b} = 0.40 (Sempit)', \
     'hasil_flowmeter.csv' every ::1 using 1:5  with lines lw 2.2 lc rgb '#0284c7' title '{/Symbol b} = 0.50 (Standar)', \
     'hasil_flowmeter.csv' every ::1 using 1:11 with lines lw 2.2 lc rgb '#059669' title '{/Symbol b} = 0.65 (Longgar)', \
     'hasil_flowmeter.csv' every ::1 using 1:13 with lines dt 2 lw 1.8 lc rgb '#0f172a' title 'Batas sensor 25 kPa'

set title "Orifice: Pengaruh Rasio Diameter ({/Symbol b})" font 'Times New Roman,11'
set xlabel "Debit aliran, Q (L/s)"
set ylabel "{/Symbol D}P Orifice (kPa)"
set yrange [0:410]
plot 'hasil_flowmeter.csv' every ::1 using 1:10 with lines lw 2.2 lc rgb '#7c3aed' title '{/Symbol b} = 0.40 (Sempit)', \
     'hasil_flowmeter.csv' every ::1 using 1:6  with lines lw 2.2 lc rgb '#ea580c' title '{/Symbol b} = 0.50 (Standar)', \
     'hasil_flowmeter.csv' every ::1 using 1:12 with lines lw 2.2 lc rgb '#059669' title '{/Symbol b} = 0.65 (Longgar)', \
     'hasil_flowmeter.csv' every ::1 using 1:13 with lines dt 2 lw 1.8 lc rgb '#0f172a' title 'Batas sensor 25 kPa'

unset multiplot

# GRAFIK 3: Rugi Tekanan Permanen vs Debit (beta = 0.50)
set output 'grafik_3_rugi_tekanan.png'
set title "Perbandingan Rugi Tekanan Permanen ({/Symbol b} = 0.50)" font 'Times New Roman,13'
set xlabel "Debit aliran, Q (L/s)"
set ylabel "Rugi tekanan permanen (kPa)"
set yrange [0:125]
set key left top box opaque
plot 'hasil_flowmeter.csv' every ::1 using 1:8 with lines lw 2.5 lc rgb '#ea580c' title 'Orifice (~75% {/Symbol D}P)', \
     'hasil_flowmeter.csv' every ::1 using 1:7 with lines lw 2.5 lc rgb '#2563eb' title 'Venturi (~12% {/Symbol D}P)'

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
plot 'tabel_skenario_s1_s5.csv' every ::1 using 7:xtic(1) title 'Venturi' lc rgb '#2563eb', \
     '' every ::1 using 9 title 'Orifice' lc rgb '#ea580c', \
     25.00 with lines dt 2 lw 2.2 lc rgb '#dc2626' title 'Batas sensor 25 kPa'

# GRAFIK 6: Kecepatan pada Pipa Utama (v1) dan Throat (v2)
set output 'grafik_6_kecepatan.png'
set title "Kecepatan pada Pipa Utama dan Throat ({/Symbol b} = 0.50)" font 'Times New Roman,13'
set xlabel "Debit aliran, Q (L/s)"
set ylabel "Kecepatan aliran (m/s)"
set yrange [0:12]
set style data lines
set key left top box opaque
plot 'hasil_flowmeter.csv' every ::1 using 1:3 with lines lw 2.5 lc rgb '#ea580c' title 'Kecepatan throat, v2', \
     'hasil_flowmeter.csv' every ::1 using 1:2 with lines lw 2.5 lc rgb '#2563eb' title 'Kecepatan pipa utama, v1'
