% Regenerate the plotted values of Figure 2 (panels a, b, d, e) of Li et al., "A Rescue-Assistance
% Navigation Method by Using the Underground Location of WSN after Disasters", Sensors 20(8): 2173 (2020),
% https://doi.org/10.3390/s20082173, from MATLAB's default random stream.  Runs in MATLAB and in GNU Octave.
%
% z = randn(4766, 1) after rng('default') is read in order; four consecutive windows of it, a + b*z,
% are the Mean (dBm) and Skewness series of the unobstructed and obstructed links (same constants as
% replay.py; stream positions are 0-based there, 1-based here).  The generated values are compared
% with compare.csv written by replay.py (the published values read from the PDF figure and the
% NumPy generated values) within the tolerance column (0.001 pt in axis units).
%
% MATLAB: rng('default'); randn is MATLAB's own.  Octave's randn is a different algorithm, so there
% the same Mersenne Twister state (mt19937_seed5489_state.txt: 624 words, then a position line) is
% loaded into zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 4766;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

G = struct();
G.Mean_unobstructed = max(-50 + 4.5 * z(1:800), -60);
G.Mean_obstructed = min(-61.5 + 8 * z(801:1600), -45);
G.Skewness_unobstructed = -0.77333 + 0.26667 * z(3167:3966);
G.Skewness_unobstructed(5:50:705) = G.Skewness_unobstructed(5:50:705) + 2;
G.Skewness_obstructed = 0.66667 * z(3967:4766);

fid = fopen('compare.csv', 'r');
fgetl(fid);                                   % header
C = textscan(fid, '%s %s %s %f %s %f %f %s %f %f %f %s', 'Delimiter', ',');
fclose(fid);
n = numel(C{4});
ok = 0; same_as_numpy = 0;
for i = 1:n
  g = G.([C{2}{i} '_' C{3}{i}])(C{4}(i));
  if abs(g - C{10}(i)) <= C{9}(i), ok = ok + 1; end
  if abs(g - C{11}(i)) <= 1e-9 * max(1, abs(g)), same_as_numpy = same_as_numpy + 1; end
end
printf('%d of %d generated values equal the NumPy values of compare.csv (to 1e-9)\n', same_as_numpy, n);
printf('%d of %d plotted marks of Figure 2 panels (a), (b), (d), (e) reproduced within the tolerance column by MATLAB randn, seed 5489\n', ok, n);
if ok ~= n || same_as_numpy ~= n, exit(1); end
