% SIMULASI ENERGI KINETIK TRANSLASI DAN ROTASI - MENGGELINDING DI BIDANG MIRING
% + PEMBUAT TABEL GALAT RELATIF (format "Tabel V": Besaran | Analitik | MATLAB | GNUplot/GUI | eps)
% Kompatibel MATLAB R2014b ke atas (tanpa toolbox tambahan, tanpa fungsi lokal).
% Cara pakai: simpan sebagai simulasi_tabel_galat.m, lalu klik Run (F5).
clear; clc; close all;

%% 1. PARAMETER
g    = 9.81;      % gravitasi (m/s^2)
th   = 30;        % sudut bidang miring (derajat)
m    = 1.0;       % massa (kg)
R    = 0.08;      % jari-jari (m)
L    = 5.0;       % panjang lintasan (m)
mu_r = 0.02;      % koefisien hambatan guling
mu_s = 0.6;       % gesek statis (asumsi, untuk cek selip)
thr  = th*pi/180;

nama = {'Bola pejal','Silinder pejal','Silinder berongga'};
cc   = [0.4 0.5 1.0];          % konstanta inersia I = c*m*R^2

% Nilai pembanding dari screenshot (bola pejal, m=1 kg) - koreksi jika perlu
GN_T   = 1.70;                                % GNUplot: waktu akhir kurva (s)
GN_Et  = 16.7;  GN_Er = 6.7;  GN_Ek = 23.4;   % GNUplot (dibaca dari grafik, J)
GUI_ft = 71.4;  GUI_fr = 28.6;                % GUI Python (persen)

AN  = zeros(3,6);   % analitik : T v Et Er Ek Em_akhir
NM  = zeros(3,5);   % numerik  : T v Et Er Ek
thk = zeros(3,1);   % sudut kritis tanpa selip

%% 2. SIMULASI TIGA KONFIGURASI
figure('Position',[100 100 1100 330]);
for k = 1:3
    c = cc(k);
    I = c*m*R^2;

    % --- analitik
    a_an = g*(sin(thr) - mu_r*cos(thr))/(1+c);
    T_an = sqrt(2*L/a_an);
    v_an = a_an*T_an;
    Et_an = 0.5*m*v_an^2;
    Er_an = 0.5*I*(v_an/R)^2;
    Em_an = m*g*L*sin(thr) - mu_r*m*g*cos(thr)*L;
    AN(k,:) = [T_an v_an Et_an Er_an Et_an+Er_an Em_an];
    thk(k)  = atan(((1+c)*mu_s - mu_r)/c)*180/pi;

    % --- numerik ode45, y = [s; v; omega]
    f = @(t,y) [y(2); g*(sin(thr)-mu_r*cos(thr))/(1+c); g*(sin(thr)-mu_r*cos(thr))/(1+c)/R];
    tspan = linspace(0, 1.2*T_an, 2401);
    opts  = odeset('RelTol',1e-10,'AbsTol',1e-12);
    [t,y] = ode45(f, tspan, [0;0;0], opts);

    T_nm = interp1(y(:,1), t, L, 'pchip');     % waktu saat s = L
    v_nm = interp1(t, y(:,2), T_nm, 'pchip');
    w_nm = interp1(t, y(:,3), T_nm, 'pchip');
    Et_nm = 0.5*m*v_nm^2;
    Er_nm = 0.5*I*w_nm^2;
    NM(k,:) = [T_nm v_nm Et_nm Er_nm Et_nm+Er_nm];

    % --- energi terhadap waktu (sampai s = L)
    idx = (t <= T_nm);
    Et = 0.5*m*y(idx,2).^2;
    Er = 0.5*I*y(idx,3).^2;
    Ek = Et + Er;
    Em = m*g*(L - y(idx,1))*sin(thr) + Ek;

    subplot(1,3,k); hold on; grid on;
    plot(t(idx),Et,'LineWidth',1.5);
    plot(t(idx),Er,'LineWidth',1.5);
    plot(t(idx),Ek,'LineWidth',1.5);
    plot(t(idx),Em,'--','LineWidth',1.5);
    xlabel('t (s)'); ylabel('Energi (J)'); title(nama{k});
    if k == 1
        legend('Ek trans','Ek rot','Ek total','E mekanik','Location','northwest');
    end
end
print('-dpng','fig_matlab_energi.png','-r200');

%% 3. TABEL HASIL TIGA KONFIGURASI (NUMERIK ode45)
fprintf('\n=== HASIL: th=%g deg, m=%g kg, R=%g m, L=%g m, mu_r=%g ===\n',th,m,R,L,mu_r);
fprintf('%-18s %8s %8s %9s %9s %9s %7s %9s\n','Konfigurasi','T(s)','v(m/s)','Et(J)','Er(J)','Ek(J)','%Et','th_krit');
for k = 1:3
    if th < thk(k)
        status = 'tanpa selip';
    else
        status = 'SELIP';
    end
    fprintf('%-18s %8.4f %8.4f %9.4f %9.4f %9.4f %7.2f %8.1f  %s\n', nama{k}, ...
        NM(k,1),NM(k,2),NM(k,3),NM(k,4),NM(k,5),100*NM(k,3)/NM(k,5),thk(k),status);
end

%% 4. TABEL V - GALAT RELATIF TERHADAP SOLUSI ANALITIK (BOLA PEJAL, S1)
% Baris : T, E_k,t, E_k,r, E_k, eta_t, eta_r
lblC = {'T (s)','Ek,t (J)','Ek,r (J)','Ek (J)','eta_t (%)','eta_r (%)'};
lblL = {'$T$ (s)','$E_{k,t}$ (J)','$E_{k,r}$ (J)','$E_k$ (J)','$\eta_t$ (\%)','$\eta_r$ (\%)'};
dec    = [4 3 3 3 2 2];        % jumlah desimal kolom Analitik & MATLAB
refDec = [2 1 1 1 1 1];        % jumlah desimal kolom GNUplot/GUI
tag    = {'','','','',' (GUI)',' (GUI)'};

A = [AN(1,1) AN(1,3) AN(1,4) AN(1,5) 100*AN(1,3)/AN(1,5) 100*AN(1,4)/AN(1,5)];  % analitik
M = [NM(1,1) NM(1,3) NM(1,4) NM(1,5) 100*NM(1,3)/NM(1,5) 100*NM(1,4)/NM(1,5)];  % MATLAB
X = [GN_T GN_Et GN_Er GN_Ek GUI_ft GUI_fr];                                      % GNUplot/GUI

errM = abs(M - A)./abs(A)*100;   % galat MATLAB (%)
epsX = abs(X - A)./abs(A)*100;   % galat GNUplot/GUI (%)

% --- 4a. Cetak di Command Window
fprintf('\nTABEL V. Galat relatif terhadap solusi analitik (bola pejal, S1)\n');
fprintf('%-11s %10s %10s %15s %13s %9s\n','Besaran','Analitik','MATLAB','Galat MATLAB(%)','GNUplot/GUI','eps (%)');
fprintf('%s\n',repmat('-',1,74));
for i = 1:6
    fprintf(['%-11s %10.' num2str(dec(i)) 'f %10.' num2str(dec(i)) 'f %15.2e %13.' ...
             num2str(refDec(i)) 'f %9.2f  %s\n'], lblC{i}, A(i), M(i), errM(i), X(i), epsX(i), tag{i});
end

% --- 4b. Tabel dalam jendela (uitable), bisa di-screenshot
D = cell(6,5);
for i = 1:6
    D{i,1} = sprintf(['%.' num2str(dec(i)) 'f'], A(i));
    D{i,2} = sprintf(['%.' num2str(dec(i)) 'f (%.1e %%)'], M(i), errM(i));
    D{i,3} = [sprintf(['%.' num2str(refDec(i)) 'f'], X(i)) tag{i}];
    D{i,4} = sprintf('%.2f', epsX(i));
end
D = D(:,1:4);
figT = figure('Name','Tabel V - Galat relatif','NumberTitle','off','Position',[150 150 720 220]);
uitable('Parent',figT,'Data',D,'RowName',lblC, ...
        'ColumnName',{'Analitik','MATLAB (galat)','GNUplot/GUI','eps (%)'}, ...
        'Units','normalized','Position',[0 0 1 1],'ColumnWidth',{110,170,130,90});

% --- 4c. Kode LaTeX tabel (salin ke main.tex)
fprintf('\n%% ====== SALIN KE OVERLEAF ======\n');
fprintf('\\begin{tabular}{lcccc}\n\\toprule\n');
fprintf('Besaran & Analitik & MATLAB$^\\ast$ & GNUplot/GUI$^\\dagger$ & $\\varepsilon$ (\\%%) \\\\\n\\midrule\n');
for i = 1:6
    if errM(i) == 0
        eS = '0';
    else
        ex = floor(log10(errM(i)));
        eS = sprintf('%.1f\\times10^{%d}', errM(i)/10^ex, ex);
    end
    fprintf(['%s & %.' num2str(dec(i)) 'f & %.' num2str(dec(i)) 'f ($%s$\\%%) & %.' ...
             num2str(refDec(i)) 'f%s & %.2f \\\\\n'], lblL{i}, A(i), M(i), eS, X(i), tag{i}, epsX(i));
end
fprintf('\\bottomrule\n\\end{tabular}\n');

% --- 4d. Simpan CSV tabel
fid = fopen('tabel_galat.csv','w');
fprintf(fid,'Besaran,Analitik,MATLAB,Galat_MATLAB_persen,GNUplot_GUI,eps_persen\n');
for i = 1:6
    fprintf(fid,'%s,%.6f,%.6f,%.3e,%.4f,%.4f\n', lblC{i}, A(i), M(i), errM(i), X(i), epsX(i));
end
fclose(fid);

%% 5. SIMPAN CSV (bola pejal), bisa dibandingkan dengan CSV dari GUI Python
c  = cc(1);  I = c*m*R^2;
a1 = g*(sin(thr) - mu_r*cos(thr))/(1+c);
tt = linspace(0, AN(1,1), 200)';
vv = a1*tt;
fid = fopen('hasil_matlab_bola.csv','w');
fprintf(fid,'t_s,Ek_trans_J,Ek_rot_J,Ek_total_J\n');
for i = 1:length(tt)
    et = 0.5*m*vv(i)^2;  erot = 0.5*I*(vv(i)/R)^2;
    fprintf(fid,'%.6f,%.6f,%.6f,%.6f\n',tt(i),et,erot,et+erot);
end
fclose(fid);
disp('Selesai. File dibuat: fig_matlab_energi.png, tabel_galat.csv, hasil_matlab_bola.csv');
