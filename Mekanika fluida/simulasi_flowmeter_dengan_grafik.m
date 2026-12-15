%% STUDI KASUS MEKANIKA FLUIDA - PIPA PVC AW 2 INCI (ISO 5167)
% Komparasi Flowmeter Tabung Venturi vs. Pelat Orifice
% Fluida: Air Bersih 30 C | Sensor: DP Transmitter (0 - 25 kPa)
%
% Grafik yang ditampilkan:
% 1. Beda tekanan Venturi dan Orifice terhadap debit (beta = 0.50)
% 2. Beda tekanan terhadap debit untuk variasi beta (0.40, 0.50, 0.65)
% 3. Rugi tekanan permanen terhadap debit (beta = 0.50)
% 4. Bilangan Reynolds terhadap debit
% 5. Perbandingan beda tekanan Venturi dan Orifice untuk skenario S1-S5
% 6. Kecepatan aliran pipa dan throat terhadap debit (beta = 0.50)

clear; clc; close all;

%% 1. PARAMETER SISTEM & FLUIDA
D_mm = 52.5;                % Diameter dalam pipa PVC AW 2 inci (mm)
D = D_mm / 1000.0;          % Konversi ke meter (m)
A1 = pi * (D / 2.0)^2;      % Luas penampang pipa utama (m^2)

rho = 995.7;                % Massa jenis air pada 30 C (kg/m^3)
mu = 0.000798;              % Viskositas dinamik air pada 30 C (Pa.s)
batas_sensor = 25.0;        % Batas ukur maksimal DP Transmitter (kPa)

Cd_venturi = 0.985;         % Koefisien debit Tabung Venturi
Cd_orifice = 0.610;         % Koefisien debit Pelat Orifice

%% 2. SIMULASI KURVA KONTINU (Q = 0.5 s.d. 6.0 L/s, 120 Titik)
Q_list = linspace(0.5, 6.0, 120)';
hasil_kurva = zeros(length(Q_list), 13);

for i = 1:length(Q_list)
    Q_lps = Q_list(i);
    Q_si = Q_lps / 1000.0;  % m^3/s

    v1 = Q_si / A1;
    Re = (rho * v1 * D) / mu;

    % Hitung untuk beta standar (0.50)
    [v2_050, dp_v_050, dp_o_050, loss_v_050, loss_o_050] = ...
        hitung_flow(Q_si, D, 0.50, rho, Cd_venturi, Cd_orifice);

    % Hitung untuk variasi beta sempit (0.40) dan longgar (0.65)
    [~, dp_v_040, dp_o_040, ~, ~] = ...
        hitung_flow(Q_si, D, 0.40, rho, Cd_venturi, Cd_orifice);
    [~, dp_v_065, dp_o_065, ~, ~] = ...
        hitung_flow(Q_si, D, 0.65, rho, Cd_venturi, Cd_orifice);

    hasil_kurva(i, :) = [Q_lps, v1, v2_050, Re, ...
                         dp_v_050, dp_o_050, loss_v_050, loss_o_050, ...
                         dp_v_040, dp_o_040, dp_v_065, dp_o_065, batas_sensor];
end

%% 2A. EKSPOR KURVA KONTINU KE CSV
fid1 = fopen('hasil_flowmeter.csv', 'w');
if fid1 == -1
    error('Tidak dapat membuat file hasil_flowmeter.csv. Periksa folder kerja MATLAB.');
end
fprintf(fid1, 'Q_lps,v1_ms,v2_ms,Re,dP_venturi_b050,dP_orifice_b050,loss_venturi_b050,loss_orifice_b050,dP_venturi_b040,dP_orifice_b040,dP_venturi_b065,dP_orifice_b065,batas_sensor_kPa\n');
for i = 1:size(hasil_kurva, 1)
    fprintf(fid1, '%.4f,%.4f,%.4f,%.1f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.2f\n', hasil_kurva(i, :));
end
fclose(fid1);

%% 3. PERHITUNGAN 5 SKENARIO UJI PAPER (S1 - S5)
skenario = [
    1, 3.5, 0.50;   % S1: Operasional normal
    2, 1.5, 0.50;   % S2: Debit rendah (uji sensitivitas)
    3, 5.0, 0.50;   % S3: Debit puncak (uji batas over-range)
    4, 3.5, 0.40;   % S4: Penyempitan sempit
    5, 3.5, 0.65    % S5: Penyempitan longgar
];

% Kolom: Q, beta, d, v1, v2, dP_Venturi, dP_Orifice, Loss_Venturi, Loss_Orifice
hasil_skenario = zeros(size(skenario, 1), 9);

fid2 = fopen('tabel_skenario_s1_s5.csv', 'w');
if fid2 == -1
    error('Tidak dapat membuat file tabel_skenario_s1_s5.csv. Periksa folder kerja MATLAB.');
end
fprintf(fid2, 'Skenario,Q_lps,beta,d_mm,v1_ms,v2_ms,dP_venturi_kPa,status_venturi,dP_orifice_kPa,status_orifice,loss_venturi_kPa,loss_orifice_kPa\n');

fprintf('=================================================================================================================\n');
fprintf('  HASIL SIMULASI 5 SKENARIO STUDI KASUS (PIPA PVC 2 INCI, D = 52.5 mm, BATAS SENSOR = 25 kPa)\n');
fprintf('=================================================================================================================\n');
fprintf('Sken | Q(L/s) | beta | d(mm) | v1(m/s) | v2(m/s) | dP_Vent(kPa) | Status V | dP_Orif(kPa) | Status O | Loss_V | Loss_O\n');
fprintf('-----------------------------------------------------------------------------------------------------------------\n');

for k = 1:size(skenario, 1)
    no_s = skenario(k, 1);
    Q_lps = skenario(k, 2);
    beta = skenario(k, 3);

    Q_si = Q_lps / 1000.0;
    d_mm = beta * D_mm;
    v1 = Q_si / A1;
    [v2, dp_v, dp_o, loss_v, loss_o] = ...
        hitung_flow(Q_si, D, beta, rho, Cd_venturi, Cd_orifice);

    if dp_v <= batas_sensor
        st_v = 'AMAN';
    else
        st_v = 'OVER';
    end

    if dp_o <= batas_sensor
        st_o = 'AMAN';
    else
        st_o = 'OVER';
    end

    fprintf(' S%d  |  %4.1f  | %4.2f | %5.2f |  %5.2f  |  %5.2f  |    %6.2f    |   %-4s   |    %6.2f    |   %-4s   | %5.2f  | %5.2f\n', ...
            no_s, Q_lps, beta, d_mm, v1, v2, dp_v, st_v, dp_o, st_o, loss_v, loss_o);

    fprintf(fid2, 'S%d,%.1f,%.2f,%.2f,%.2f,%.2f,%.2f,%s,%.2f,%s,%.2f,%.2f\n', ...
            no_s, Q_lps, beta, d_mm, v1, v2, dp_v, st_v, dp_o, st_o, loss_v, loss_o);

    hasil_skenario(k, :) = [Q_lps, beta, d_mm, v1, v2, dp_v, dp_o, loss_v, loss_o];
end
fprintf('=================================================================================================================\n');
fclose(fid2);
fprintf('File tersimpan: hasil_flowmeter.csv & tabel_skenario_s1_s5.csv\n');

%% 4. GRAFIK HASIL SIMULASI
Q = hasil_kurva(:, 1);
warna_venturi = [0.00 0.45 0.74];
warna_orifice = [0.85 0.33 0.10];
warna_hitam = [0.15 0.15 0.15];

% GRAFIK 1: Beda tekanan terhadap debit pada beta = 0.50
figure('Name', 'Grafik 1 - Beda Tekanan vs Debit (beta 0.50)', ...
       'Color', 'w', 'Position', [100 100 850 520]);
plot(Q, hasil_kurva(:, 5), 'LineWidth', 2.2, 'Color', warna_venturi);
hold on;
plot(Q, hasil_kurva(:, 6), 'LineWidth', 2.2, 'Color', warna_orifice);
plot([min(Q) max(Q)], [batas_sensor batas_sensor], 'k--', 'LineWidth', 1.6);
grid on; box on;
xlabel('Debit aliran, Q (L/s)');
ylabel('Beda tekanan, \DeltaP (kPa)');
title('Perbandingan Beda Tekanan Venturi dan Orifice (\beta = 0.50)');
legend('Venturi', 'Orifice', 'Batas sensor 25 kPa', 'Location', 'northwest');
xlim([min(Q) max(Q)]);

% GRAFIK 2: Pengaruh beta terhadap beda tekanan Venturi dan Orifice
figure('Name', 'Grafik 2 - Pengaruh Beta terhadap Beda Tekanan', ...
       'Color', 'w', 'Position', [120 80 900 700]);

subplot(2, 1, 1);
plot(Q, hasil_kurva(:, 9), 'LineWidth', 1.9, 'Color', [0.49 0.18 0.56]);
hold on;
plot(Q, hasil_kurva(:, 5), 'LineWidth', 1.9, 'Color', warna_venturi);
plot(Q, hasil_kurva(:, 11), 'LineWidth', 1.9, 'Color', [0.47 0.67 0.19]);
plot([min(Q) max(Q)], [batas_sensor batas_sensor], 'k--', 'LineWidth', 1.4);
grid on; box on;
ylabel('\DeltaP Venturi (kPa)');
title('Venturi: Pengaruh Rasio Diameter (\beta)');
legend('\beta = 0.40', '\beta = 0.50', '\beta = 0.65', ...
       'Batas sensor 25 kPa', 'Location', 'northwest');
xlim([min(Q) max(Q)]);

subplot(2, 1, 2);
plot(Q, hasil_kurva(:, 10), 'LineWidth', 1.9, 'Color', [0.49 0.18 0.56]);
hold on;
plot(Q, hasil_kurva(:, 6), 'LineWidth', 1.9, 'Color', warna_orifice);
plot(Q, hasil_kurva(:, 12), 'LineWidth', 1.9, 'Color', [0.47 0.67 0.19]);
plot([min(Q) max(Q)], [batas_sensor batas_sensor], 'k--', 'LineWidth', 1.4);
grid on; box on;
xlabel('Debit aliran, Q (L/s)');
ylabel('\DeltaP Orifice (kPa)');
title('Orifice: Pengaruh Rasio Diameter (\beta)');
legend('\beta = 0.40', '\beta = 0.50', '\beta = 0.65', ...
       'Batas sensor 25 kPa', 'Location', 'northwest');
xlim([min(Q) max(Q)]);

% GRAFIK 3: Rugi tekanan permanen terhadap debit (beta = 0.50)
figure('Name', 'Grafik 3 - Rugi Tekanan Permanen vs Debit', ...
       'Color', 'w', 'Position', [140 120 850 520]);
plot(Q, hasil_kurva(:, 7), 'LineWidth', 2.2, 'Color', warna_venturi);
hold on;
plot(Q, hasil_kurva(:, 8), 'LineWidth', 2.2, 'Color', warna_orifice);
grid on; box on;
xlabel('Debit aliran, Q (L/s)');
ylabel('Rugi tekanan permanen (kPa)');
title('Perbandingan Rugi Tekanan Permanen (\beta = 0.50)');
legend('Venturi', 'Orifice', 'Location', 'northwest');
xlim([min(Q) max(Q)]);

% GRAFIK 4: Bilangan Reynolds terhadap debit
figure('Name', 'Grafik 4 - Bilangan Reynolds vs Debit', ...
       'Color', 'w', 'Position', [160 140 850 520]);
plot(Q, hasil_kurva(:, 4), 'LineWidth', 2.2, 'Color', warna_hitam);
grid on; box on;
xlabel('Debit aliran, Q (L/s)');
ylabel('Bilangan Reynolds, Re');
title('Hubungan Debit Aliran dengan Bilangan Reynolds');
xlim([min(Q) max(Q)]);

% GRAFIK 5: Perbandingan beda tekanan pada skenario S1-S5
figure('Name', 'Grafik 5 - Perbandingan Skenario S1-S5', ...
       'Color', 'w', 'Position', [180 160 900 540]);
data_dp_skenario = [hasil_skenario(:, 6), hasil_skenario(:, 7)];
bar(1:size(data_dp_skenario, 1), data_dp_skenario, 'grouped');
hold on;
plot([0.5 size(data_dp_skenario, 1)+0.5], ...
     [batas_sensor batas_sensor], 'r--', 'LineWidth', 1.8);
grid on; box on;
set(gca, 'XTick', 1:size(data_dp_skenario, 1), ...
         'XTickLabel', {'S1', 'S2', 'S3', 'S4', 'S5'});
xlabel('Skenario pengujian');
ylabel('Beda tekanan (kPa)');
title('Beda Tekanan Venturi dan Orifice pada Skenario S1-S5');
legend('Venturi', 'Orifice', 'Batas sensor 25 kPa', 'Location', 'northwest');

% GRAFIK 6: Kecepatan aliran pipa utama dan throat pada beta = 0.50
figure('Name', 'Grafik 6 - Kecepatan Aliran vs Debit', ...
       'Color', 'w', 'Position', [200 180 850 520]);
plot(Q, hasil_kurva(:, 2), 'LineWidth', 2.2, 'Color', warna_venturi);
hold on;
plot(Q, hasil_kurva(:, 3), 'LineWidth', 2.2, 'Color', warna_orifice);
grid on; box on;
xlabel('Debit aliran, Q (L/s)');
ylabel('Kecepatan aliran (m/s)');
title('Kecepatan pada Pipa Utama dan Throat (\beta = 0.50)');
legend('Kecepatan pipa utama, v_1', 'Kecepatan throat, v_2', ...
       'Location', 'northwest');
xlim([min(Q) max(Q)]);

fprintf('\nSemua grafik berhasil dibuat.\n');

%% FUNGSI LOKAL PERHITUNGAN BERNOULLI & RUGI TEKANAN
function [v2, dP_v, dP_o, loss_v, loss_o] = hitung_flow(Q_si, D, beta, rho, Cd_v, Cd_o)
    d = beta * D;
    A2 = pi * (d / 2.0)^2;
    v2 = Q_si / A2;

    % Beda tekanan terbaca sensor (kPa)
    dP_v = ((rho * (1.0 - beta^4)) / 2.0 * ...
            (Q_si / (Cd_v * A2))^2) / 1000.0;
    dP_o = ((rho * (1.0 - beta^4)) / 2.0 * ...
            (Q_si / (Cd_o * A2))^2) / 1000.0;

    % Rugi tekanan permanen (kPa)
    loss_v = 0.12 * dP_v;             % ~12% dari dP Venturi
    loss_o = (1.0 - beta^2) * dP_o;   % (1 - beta^2) dari dP Orifice
end
