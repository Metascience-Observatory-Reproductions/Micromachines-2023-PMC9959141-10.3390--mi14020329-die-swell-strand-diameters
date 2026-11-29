% Regenerate 140 plotted values of Figure 9 of De Rosa, Tammaro, D'Avino, Micromachines 14(2), 329 (2023)
% from MATLAB's default random stream (Mersenne Twister, seed 5489). Runs in MATLAB and in GNU Octave.
% The published values are the marker heights read from the article PDF (extract_figure_points.py).
% Run:  octave --no-gui --quiet replay.m      (or run replay in MATLAB)
if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));   % Octave: load MATLAB's default state
else
  rng('default');
end
u = rand(1620, 1);                                     % draws numbered 1..1620 (0..1619 in replay.py)

Dh_a = 1.5625  + (1.59091 - 1.5625)  * u(1561:1620);   % panel (a), blue, markers 1-60
Dp_a = Dh_a;                                           % movmean(Dh_a, 2) - 0.01
Dp_a(2:end) = (Dh_a(2:end) + Dh_a(1:end-1)) / 2;
Dp_a = Dp_a - 0.01;                                    % panel (a), red, markers 1-60
Dp_b = 1.57969 + (1.60201 - 1.57969) * u(1441:1460);   % panel (b), red, markers 1-20

fid = fopen('Micromachines-2023-PMC9959141-10.3390--mi14020329-die-swell-strand-diameters.csv');
fgetl(fid);                                            % header
TOL = 1e-5; ok = 0; n = 0; worst = 0;
while true
  line = fgetl(fid);
  if ~ischar(line), break; end
  f = strsplit(line, ',');                             % figure,panel,series,marker,draw_order,x_pt,y_pt,Length_mm,value
  panel = f{2}; series = f{3}; k = str2double(f{4}); pub = str2double(f{9});
  if panel == 'a' && strcmp(series, 'Dh/Ddie')
    gen = Dh_a(k);
  elseif panel == 'a' && strcmp(series, 'Dp/Ddie')
    gen = Dp_a(k);
  elseif panel == 'b' && strcmp(series, 'Dp/Ddie') && k <= 20
    gen = Dp_b(k);
  else
    continue;                                          % markers this recipe does not claim
  end
  n = n + 1; d = abs(pub - gen); worst = max(worst, d); ok = ok + (d <= TOL);
end
fclose(fid);
printf('%d of %d plotted values reproduced in MATLAB/Octave within %g (largest |published - generated| = %.2e)\n', ok, n, TOL, worst);
