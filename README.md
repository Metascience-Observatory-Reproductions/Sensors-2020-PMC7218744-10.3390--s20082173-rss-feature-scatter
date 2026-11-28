# Reproducing data in "A Rescue-Assistance Navigation Method by Using the Underground Location of WSN after Disasters" with a random number generator

**Summary**

- The heights of 6,400 plotted marks in Figure 2 (panels a, b, d, e: the Mean in dBm and the Skewness of the RSS sample groups of an "Obstructed link" and an "Unobstructed link", 800 samples each) equal, to within 0.001 pt of the vector figure, the output of MATLAB's default stream, `rng('default'); randn`. `python replay.py` reproduces all 6,400.
- Four consecutive windows of 800 draws (0-799, 800-1599, 3166-3965, 3966-4765) give the four series, each as `mean + sd * z` with round constants (for example `-50 + 4.5 z`). Panels d and e plot the same values again, with a cross where the classifier errs.
- The paper presents these as "raw feature data" from an indoor experiment ("Figure 2a-c is the raw feature data without analysis"); it never says they were simulated.
- The match carries extra structure: Mean values beyond -60 dBm (unobstructed) or -45 dBm (obstructed) sit exactly at that bound (11 and 22 of 800 draws), and 15 skewness values are the draw plus 2.
- The Rician K factor panels (c, f) are **not** reproduced.

## Paper

Li S, Guo T, Mo R, Zhao X, Zhou F, Liu W, Peng J. "A Rescue-Assistance Navigation Method by Using the Underground Location of WSN after Disasters". *Sensors* 2020; 20(8): 2173.
DOI: [10.3390/s20082173](https://doi.org/10.3390/s20082173) · Europe PMC: [PMC7218744](https://europepmc.org/article/PMC/PMC7218744)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 2 (page 10) has six scatter panels of 800 samples each, in two colours: (a) Mean (dBm), (b) Skewness, (c) Rician K factor, and (d)-(f) the same three features coloured by the output of the hypothesis testing classifier (HTC). The caption: "Illustration of how different features can detect the presence of the obstacles. (a-c) is the raw feature data without analysis. (d-f) is the result of processing the feature data using the hypothesis testing classifier (HTC) algorithm."

Section 2.1.4 (Obstacle Detection Method Based on Data-Driven) describes where the data come from: "In the indoor environment, we set a pair of sensor nodes in the room and corridor, respectively, and use doors to simulate obstacles." and "The transmitting node sends data in a cycle of 0.025 s, and the receiving node completes the sampling of the RSS samples once, and 1000 samples create a sample group." and "The final sample set is 1600 groups (800 groups with obstacles)." It then says: "Figure 2 a-c is the raw feature data without analysis." and "According to the analysis of the RSS samples, the distributions of features follow the Gaussian distribution." The article has no data availability statement and no supplementary file. The only simulations it describes (MATLAB, Table 2) are of node localisation and guidance paths, not of Figure 2.

`extract_figure_points.py` reads every mark of the page from the PDF's vector graphics: 9,600 marks (6 panels x 1,600) with their drawing order, sample number and value on the y axis. In the top row the drawing order is the sample order.

## Finding

```matlab
rng('default');                                   % Mersenne Twister, seed 5489
z = randn(4766, 1);                               % one stream of standard normals, read in order

mean_unobstructed = max(-50 + 4.5 * z(1:800), -60);          % draws 0-799, Figure 2a and 2d
mean_obstructed = min(-61.5 + 8 * z(801:1600), -45);         % draws 800-1599
skew_unobstructed = -0.77333 + 0.26667 * z(3167:3966);       % draws 3166-3965, Figure 2b and 2e
skew_unobstructed(5:50:705) = skew_unobstructed(5:50:705) + 2;
skew_obstructed = 0.66667 * z(3967:4766);                    % draws 3966-4765

sample = (1:800)';                                % the x axis of every panel
fprintf('%.4f %.4f\n', mean_unobstructed(1), skew_obstructed(800));
```

- **Series and positions.** Sample *s* of a series is draw `offset + s - 1`, plotted at x = *s*. Draws 1600-3165 are not used by any series found.
- **Constants.** Means and SDs of 5 decimals or fewer; 4 decimals do not fit the skewness series (0.0001 off). The Mean constants are round (-50 / 4.5 and -61.5 / 8); the skewness SDs are 2/3 and 4/15 and the unobstructed mean is -0.77333 = -2.9 x 4/15 (`checks.py`, items 3 and 5).
- **Bounds.** Unobstructed Mean draws below -60 are plotted at -60 (11 values); obstructed Mean draws above -45 are plotted at -45 (22 values).
- **Plus 2.** Skewness (unobstructed) samples 5, 55, 105, ... 705 (15 values) are the draw plus 2.0; the next in that pattern, sample 755, is not.
- **Panels d and e** plot the same values as a and b (agreement within 8e-5 and 2e-5, item 6). A mark's series is the one whose generated value at its sample number is nearer; a cross appears exactly where the colour (the classifier's decision) differs from that series (1,600 of 1,600 marks in both panels).
- The paper does not say the values were simulated.
- The plotted values have no printed digits, so there is no rounding rule; the comparison is to the figure's resolution.

**Tolerance.** A mark position in a PDF has no printed digits; the y coordinates are stored to about 0.001 pt and the axis tick marks deviate from a straight line by up to about 0.0005 pt. `replay.py` therefore accepts |published - generated| of 0.001 pt in axis units (0.00066 dBm in Mean panels, 0.000049 in Skewness panels). The largest difference seen is 1.1e-4 dBm in Mean panels and 2.0e-5 in Skewness panels (compare.csv, 0.17 and 0.4 of the tolerance in pt). At other stream positions within 60 draws, at most 2 of 800 values of a series fall within the tolerance (item 3).

`python replay.py` (NumPy only; MATLAB's `randn` written out from its algorithm) and `octave --no-gui --quiet replay.m` (MATLAB's `randn` rebuilt in Octave) both end with a line like:

```
6400 of 6400 plotted marks of Figure 2 panels (a), (b), (d), (e) reproduced within 0.001 pt by MATLAB randn, seed 5489
```

## Published vs generated values

First, second and last sample of each series in the top panels; `compare.csv` has all 6,400 marks including panels d and e. `published` is read off the y axis of the PDF; `generated` is the formula above (after the bound or the +2).

<table>
<tr><th rowspan="2">panel</th><th rowspan="2">series</th><th rowspan="2">sample</th><th rowspan="2">stream position</th><th rowspan="2">rule</th><th colspan="3">value plotted</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>(a) Mean (dBm)</td><td>unobstructed</td><td>1</td><td>0</td><td>plain</td><td>-47.581</td><td>-47.580</td><td>-3.21e-05</td></tr>
<tr><td>(a) Mean (dBm)</td><td>unobstructed</td><td>2</td><td>1</td><td>plain</td><td>-41.748</td><td>-41.748</td><td>-2.57e-06</td></tr>
<tr><td>(a) Mean (dBm)</td><td>unobstructed</td><td>800</td><td>799</td><td>plain</td><td>-40.377</td><td>-40.377</td><td>-1.01e-05</td></tr>
<tr><td>(a) Mean (dBm)</td><td>obstructed</td><td>1</td><td>800</td><td>plain</td><td>-57.171</td><td>-57.171</td><td>7.47e-05</td></tr>
<tr><td>(a) Mean (dBm)</td><td>obstructed</td><td>2</td><td>801</td><td>plain</td><td>-73.827</td><td>-73.827</td><td>4.75e-05</td></tr>
<tr><td>(a) Mean (dBm)</td><td>obstructed</td><td>800</td><td>1599</td><td>plain</td><td>-57.106</td><td>-57.106</td><td>-2.79e-05</td></tr>
<tr><td>(b) Skewness</td><td>unobstructed</td><td>1</td><td>3166</td><td>plain</td><td>-0.6062</td><td>-0.6062</td><td>-8.29e-06</td></tr>
<tr><td>(b) Skewness</td><td>unobstructed</td><td>2</td><td>3167</td><td>plain</td><td>-0.7729</td><td>-0.7729</td><td>2.04e-07</td></tr>
<tr><td>(b) Skewness</td><td>unobstructed</td><td>800</td><td>3965</td><td>plain</td><td>-0.7371</td><td>-0.7371</td><td>-1.16e-05</td></tr>
<tr><td>(b) Skewness</td><td>obstructed</td><td>1</td><td>3966</td><td>plain</td><td>-0.0253</td><td>-0.0253</td><td>5.09e-06</td></tr>
<tr><td>(b) Skewness</td><td>obstructed</td><td>2</td><td>3967</td><td>plain</td><td>-0.4621</td><td>-0.4621</td><td>1.38e-05</td></tr>
<tr><td>(b) Skewness</td><td>obstructed</td><td>800</td><td>4765</td><td>plain</td><td>-0.2021</td><td>-0.2021</td><td>2.11e-06</td></tr>
</table>

## Figure overlays

Red ring: a published mark the generator reproduces. Black `+`: the generated value, at the mark's own sample position. Grey ring: a mark that is not reproduced (panels c and f) (`python make_overlays.py`).

![Figure 2: 6400 of 9600 marks reproduced](overlays/figure_2_overlay.png)
Figure 2 of Li et al. 2020 (CC BY 4.0), with markers added.

## Blocks by seed

One generator (MATLAB `randn`) and one seed (the default 5489), four windows of one stream, each plotted in two panels.

| seed | generator | blocks | cells | draws used (0-based) | where |
|---|---|---|---|---|---|
| 5489 (`rng('default')`) | MATLAB `randn` | 4 | 6400 | 0-1599, 3166-4765 | Figure 2 panels (a), (b), (d), (e): Mean 3,200 marks, Skewness 3,200 marks |
| **total** | | **4** | **6400** | 3200 draws | of which 66 held at a bound and 30 with +2 |

The four windows are used in stream order (Mean, then Skewness). The 1,566 draws between them (1600-3165) are not accounted for.

## Supporting observations (`python checks.py`)

1. **Reading the PDF.** 9,600 marks, exactly two at every sample number 1-800 in each of the six panels; in the top panels the drawing order is the sample order. Axis calibration from the tick marks: largest residual 0.0003 dBm (Mean), under 0.0001 (Skewness), 0.0204 in the K factor panels (their tick spacing is uneven by 0.43 pt).
2. **The printed accuracies come from the marks.** Dots / (dots + crosses) is 1333/1600 = 83.3% in (d), 1310/1600 = 81.9% in (e) and 1258/1600 = 78.6% in (f), as printed under the panels.
3. **Constants and controls.** Unconstrained fits of the unflagged draws give -49.99998 + 4.50000 z, -61.49999 + 8.00000 z, -0.7733311 + 0.2666666 z (a/b = -2.89999) and 0.0000021 + 0.6666666 z (axis units). At the recipe's position 789, 778, 785 and 800 of 800 values are within tolerance; at the other 120 positions within 60 draws no more than 2, 0, 2 and 1 are.
4. **Rician K factor.** The best correlation of the panel c series with any 800-draw window of draws 0-7999 is 0.12 and 0.15 (the reproduced series: 0.994-1.000).
5. **Bounds and +2.** The 11 and 22 values at -60 and -45 dBm are exactly the draws beyond those bounds; the next plotted value inside is -59.871 and -45.414. Samples 5, 55, ..., 705 of the unobstructed skewness are shifted by 2.0; sample 755 is not.
6. **Panels d-f redraw a-c.** The two values at each sample number agree within 8.0e-5 (a/d), 2.0e-5 (b/e) and 2.0e-5 (c/f).
7. **Classifier colours.** One threshold on the plotted value gives the colour of 99.6% of the marks in (d) (-55.368 dBm) and 99.2% in (e) (-0.362).

## Not explained

- **Rician K factor, panels c and f (3,200 marks).** No window of the same stream fits (best |r| 0.12 and 0.15 over draws 0-7999, `checks.py` item 4), and a separate `rngdetect screen` of the 1,600 values of panel c against every generator and seed of the index found no match (`screen/panel_c`). They may be measurements, or come from a generator or transformation the screen does not cover.
- **Draws 1600-3165** are not used by any series found.
- **The bounds and the +2 at 15 samples.** The generated series are shaped by rules the paper does not mention; why is unknown.
- **The small residuals** (up to 1.1e-4 dBm and 2.0e-5), are of the size of the PDF's tick-spacing irregularity; this was not verified further.
- **How the values reached the figure.** A match does not say; the article describes an indoor experiment.

## Technical notes

- MATLAB's `randn` is a 256-layer ziggurat on the Mersenne Twister's 32-bit words (two words per attempt, one more pair for the wedge test); `replay.py` rebuilds it and `checks.py` prints the first draws against MATLAB's documented 0.5377, 1.8339, -2.2588, 0.8622. The detector named the stream `matlab:normal`, seed 0 (MATLAB's default).
- The detector's own replay kit (below) lists the same stream in 81 blocks (3,938 claimed y coordinates of Figure 2); it compares PDF coordinates in points with a float32-sized tolerance, which positions without printed digits cannot meet, so it reports 0 reproduced.

## Open checks

- The authors' MATLAB code or the RSS sample sets would show whether the feature values are measurements or generated.
- Whether the conference version (Li et al., IEEE-ISIE 2019, "An Escape Guidance Path Developing Method on Sparse Anchors for Underground Disaster Rescue") has this figure was not checked; it is not open access.
- The vector figure source would show whether the small residuals come from the export.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-28).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `138.5506933060998 + -13.545837486051544 * draw` | — | 3966–4765 | 0 of 798 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.7375786760125 + -12.146282426674501 * draw` | — | 800–1599 | 0 of 777 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `121.27729796370053 + -6.832253819409019 * draw` | — | 339–520 | 0 of 181 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `121.27729372193782 + -6.832274459205461 * draw` | — | 522–660 | 0 of 137 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `121.27729122132854 + -6.832263047117168 * draw` | — | 35–170 | 0 of 135 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.73757272747363 + -12.146288293985059 * draw` | — | 1048–1163 | 0 of 115 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26384927066374 + -5.418332779694394 * draw` | — | 3221–3319 | 0 of 98 |
| F1B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26383551450462 + -5.418337260435419 * draw` | — | 3871–3965 | 0 of 93 |
| F1B9 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.73757026553437 + -12.146279516803302 * draw` | — | 1404–1485 | 0 of 80 |
| F1B10 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.73756838037005 + -12.146246492171038 * draw` | — | 800–877 | 0 of 78 |
| F1B11 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.73756389772788 + -12.146265090659432 * draw` | — | 879–956 | 0 of 77 |
| F1B12 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `121.27731759909867 + -6.832289155442099 * draw` | — | 662–732 | 0 of 70 |
| F1B13 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `121.27729491650081 + -6.832278949285478 * draw` | — | 734–799 | 0 of 65 |
| F1B14 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `121.27729751779917 + -6.8322631157146985 * draw` | — | 172–236 | 0 of 64 |
| F1B15 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.73756782239326 + -12.14625698383545 * draw` | — | 1538–1599 | 0 of 60 |
| F1B16 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.7375517918206 + -12.146260836554111 * draw` | — | 1348–1402 | 0 of 55 |
| F1B17 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.73755806219026 + -12.146250055517886 * draw` | — | 1293–1346 | 0 of 53 |
| F1B18 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26384765446258 + -5.418344457267442 * draw` | — | 3171–3219 | 0 of 47 |
| F1B19 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26385321011318 + -5.418332918062879 * draw` | — | 3221–3269 | 0 of 48 |
| F1B20 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26383421045028 + -5.418321919056661 * draw` | — | 3271–3319 | 0 of 48 |
| F1B21 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26384104758034 + -5.41832272994437 * draw` | — | 3321–3369 | 0 of 48 |
| F1B22 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26384626974848 + -5.4183119223893765 * draw` | — | 3371–3419 | 0 of 48 |
| F1B23 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.2638287652631 + -5.4183450002393325 * draw` | — | 3421–3469 | 0 of 48 |
| F1B24 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26384020690506 + -5.418317932135687 * draw` | — | 3471–3519 | 0 of 49 |
| F1B25 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26382224382533 + -5.418334739453853 * draw` | — | 3521–3569 | 0 of 47 |
| F1B26 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26382084619436 + -5.418338612198508 * draw` | — | 3571–3619 | 0 of 47 |
| F1B27 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.2638233309796 + -5.41832313240059 * draw` | — | 3621–3669 | 0 of 48 |
| F1B28 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.2638413101913 + -5.418314324553669 * draw` | — | 3671–3719 | 0 of 49 |
| F1B29 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26384172042927 + -5.418334267534718 * draw` | — | 3721–3769 | 0 of 47 |
| F1B30 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.2638206412557 + -5.418323885353736 * draw` | — | 3771–3819 | 0 of 48 |
| F1B31 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam2' | `matlab:normal`, seed 0, value = `154.26383842401182 + -5.418332825832751 * draw` | — | 3821–3869 | 0 of 47 |
| F1B32 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.7375525809266 + -12.146249927972994 * draw` | — | 1218–1261 | 0 of 43 |
| F1B33 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam8' | `matlab:normal`, seed 0, value = `277.5685892457474 + -5.313174607279729 * draw` | — | 3421–3463 | 0 of 42 |
| F1B34 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.73754264738614 + -12.14626157384913 * draw` | — | 985–1025 | 0 of 40 |
| F1B35 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.73755628584746 + -12.146248839522764 * draw` | — | 1497–1535 | 0 of 38 |
| F1B36 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `121.27730950434425 + -6.8323015365938184 * draw` | — | 258–295 | 0 of 36 |
| F1B37 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `121.27730176748503 + -6.832257331895127 * draw` | — | 300–337 | 0 of 38 |
| F1B38 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `138.73757285290725 + -12.146264140034306 * draw` | — | 1179–1216 | 0 of 36 |
| F1B39 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam0' | `matlab:normal`, seed 0, value = `121.27728045734142 + -6.832265005625708 * draw` | — | 3–33 | 0 of 30 |
| F1B40 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7218744.1/PMC7218744.1.pdf [page 10], y 'p10-fam8' | `matlab:normal`, seed 0, value = `277.5685769732519 + -5.313183776957565 * draw` | — | 3639–3669 | 0 of 30 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Sensors-2020-PMC7218744-10.3390--s20082173-rss-feature-scatter.csv` | the 9,600 marks read from Figure 2: panel, feature, class (colour), marker, drawing order, PDF x and y (pt), sample number, value on the y axis |
| `axes.csv` | axis tick marks (PDF coordinate and label) used for the calibration |
| `extract_figure_points.py` | reads the marks and axes from the article PDF (PyMuPDF; `sources/10.3390--s20082173.pdf`) |
| `replay.py`, `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | regenerate the 6,400 marks (NumPy only; MATLAB / GNU Octave); `replay.py` writes `compare.csv` |
| `compare.csv` | published, generated (exact) and difference for each mark, with its stream position and rule |
| `checks.py` | the supporting observations |
| `readme_tables.py` | builds the two tables above from `compare.csv` |
| `make_overlays.py`, `overlays/` | the figure overlay (PyMuPDF, matplotlib; reads `compare.csv` and the PDF) |
| `screen/` | input and output of the `rngdetect screen` of the panel c values |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python extract_figure_points.py   # optional: rebuilds the CSV from sources/10.3390--s20082173.pdf
python make_overlays.py           # optional: redraws overlays/ (needs the same PDF)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research is funded by National Natural Science Foundation of China(61502055) and Hunan Science and Technology Plan Project (2016GK2003)."
