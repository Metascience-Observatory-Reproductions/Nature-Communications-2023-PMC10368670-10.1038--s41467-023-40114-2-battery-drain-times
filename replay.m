% Regenerate the Fig. 4g source data ("Battery Drain Time (min)") of Balasubramanian et al. 2023
% from MATLAB's default random stream and compare every cell with the published file.
% MATLAB: rng('default') is the Mersenne Twister with seed 5489. GNU Octave reaches the same
% state by loading mt19937_seed5489_state.txt (624 state words, then 1).

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end

u = rand(5110, 1);                      % draws 0-5109 (u(k+1) is draw k)
gen = zeros(150, 4);
gen(:, 1) = 144 + 10 * u(4061:4210);    % KID_1, draws 4060-4209, printed as floor()
gen(:, 2) = 145 + 16 * u(2711:2860);    % KID_2, draws 2710-2859, printed as round()
gen(:, 3) = 150 + 13 * u(4361:4510);    % KID_3, draws 4360-4509, printed as floor()
gen(:, 4) = 148 + 16 * u(4961:5110);    % KID_4, draws 4960-5109, printed as round()
printed = [floor(gen(:, 1)), round(gen(:, 2)), floor(gen(:, 3)), round(gen(:, 4))];

pub = dlmread('PMC10368670-figure-4g-battery-drain-time.csv', ',', 1, 0);
pub = pub(:, 2:5);                      % KID_1 to KID_4 (column 1 is the file row)

names = {'KID_1', 'KID_2', 'KID_3', 'KID_4'};
for j = 1:4
  printf('%s: %d of 150 cells reproduced\n', names{j}, sum(printed(:, j) == pub(:, j)));
end
n = sum(printed(:) == pub(:));
printf('%d of 600 Fig. 4g battery drain times reproduced in MATLAB/Octave (rng default, seed 5489)\n', n);
if n ~= 600
  exit(1);
end
