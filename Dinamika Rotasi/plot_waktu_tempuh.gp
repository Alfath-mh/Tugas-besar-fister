set datafile separator ","
set terminal pngcairo size 900,520 enhanced font 'Times New Roman,13'
set output 'grafik_waktu_tempuh.png'

set ylabel "Waktu tempuh (s)"
set yrange [0:3.6]
set ytics 0,1,3
set grid y
set style data histograms
set style histogram clustered gap 2
set style fill solid 1.0 border -1
set boxwidth 0.85
set key outside top center horizontal box

plot 'hasil_lima_skenario.csv' every ::1 using 2:xtic(1) title 'Bola pejal' lc rgb '#5b6be1', \
     '' every ::1 using 3 title 'Silinder pejal' lc rgb '#f05a5a', \
     '' every ::1 using 4 title 'Silinder berongga' lc rgb '#5bb85d'
