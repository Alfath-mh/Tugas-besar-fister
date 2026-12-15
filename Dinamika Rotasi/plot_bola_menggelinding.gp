set datafile separator ","
set terminal pngcairo size 880,490 enhanced font 'Arial,11'
set output 'grafik_energi_bola.png'
set title "Distribusi Energi Kinetik Translasi dan Rotasi Bola Menggelinding"
set xlabel "Waktu t (detik)"
set ylabel "Energi (Joule)"
set grid
set key left top

plot 'hasil_bola_menggelinding.csv' using 1:6 with lines lw 2 title 'EK Translasi (1/2 m v^2)', \
     'hasil_bola_menggelinding.csv' using 1:7 with lines lw 2 title 'EK Rotasi (1/2 I omega^2)', \
     'hasil_bola_menggelinding.csv' using 1:8 with lines lw 2.5 title 'EK Total', \
     'hasil_bola_menggelinding.csv' using 1:10 with lines dt 2 lw 2 title 'Energi Mekanik Total'
