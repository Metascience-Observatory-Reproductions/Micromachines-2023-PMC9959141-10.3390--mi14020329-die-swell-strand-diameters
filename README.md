# Reproducing data in "Experimental and Numerical Investigation of the Die Swell in 3D Printing Processes" with a random number generator

**Summary**

- 140 plotted markers of Figure 9 (page 10 of the article PDF; normalised strand diameters D<sub>h</sub>/D<sub>die</sub> and D<sub>p</sub>/D<sub>die</sub> against the length of the cropped image) equal values generated from the Mersenne Twister seeded with 5489, MATLAB's default stream (`rng('default'); rand`): the 60 blue markers of panel (a), the 60 red markers of panel (a) (the two-point moving mean of the blue ones minus 0.01), and the first 20 red markers of panel (b). `python replay.py` reproduces all 140.
- The blue series of panel (a) is `1.5625 + 0.02841 * u` for draws 1560-1619; the red series of panel (b) starts at draw 1440. The match is to the vector figure's resolution (tolerance 1e-5 axis units, 0.002 pt), not to printed digits.
- The caption says the diameters were "measured from the custom-made script"; the Methods describe a MATLAB image-analysis script applied to camera footage. The article does not say these values were simulated, and its Data Availability Statement is "Not applicable".
- Beyond the screen's finding: the red series of panel (a) is exactly `movmean(Dh, 2) - 0.01` of the blue one, and markers 21-60 of the red series of panel (b) follow draws 1460-1499 plus a small smooth offset (not reproduced).

## Paper

Stefano De Rosa, Daniele Tammaro, Gaetano D'Avino. "Experimental and Numerical Investigation of the Die Swell in 3D Printing Processes". *Micromachines* 14(2), 329 (2023). DOI: [10.3390/mi14020329](https://doi.org/10.3390/mi14020329). Europe PMC: [PMC9959141](https://europepmc.org/article/PMC/PMC9959141).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 9 plots, for a straight strand (a) and a bent strand (b), the horizontal and perpendicular strand diameters D<sub>h</sub> and D<sub>p</sub> divided by the die diameter, as a function of "the vertical length of the cropped image as obtained by the custom-made script" (3.1. Experimental Results). The caption: "Horizontal and perpendicular strand diameters, Dh and Dp, measured from the custom-made script, as function of the length of the cropped image: (a) straight strand and (b) bent strand. The two images are taken at different instants of the same experiment at 160 °C and 100 mm/min." The Methods (2.1.3. Experimental Protocol): "We have developed a custom-made Matlab script to evaluate whether the strand diameter was constant (after the transient zone) and to provide a consistent measure of this diameter considering both the oscillations of the strand and any possible oscillation in time of the flow rate and temperature." The text reads the plot as data: "the data in the graph are horizontal, meaning that the strand diameter is constant in the cropped region". Data Availability Statement: "Not applicable."

The values have no printed digits. `extract_figure_points.py` reads the 239 markers of the two panels (60 + 60 in panel a; 59 blue + 60 red in panel b) from the PDF's vector graphics and converts them with each panel's own axis ticks.

## Finding

MATLAB's default stream is the Mersenne Twister seeded with 5489, whose `rand` doubles equal NumPy's `RandomState(5489).random_sample()`. This complete program regenerates every claimed value (draw numbers in comments are 0-based, as in `replay.py`):

```matlab
rng('default');                                         % Mersenne Twister, seed 5489
u = rand(1620, 1);                                      % uniform draws, MATLAB numbering 1..1620
Dh_a = 1.5625 + (1.59091 - 1.5625) * u(1561:1620);      % panel (a), blue, markers 1-60: draws 1560-1619
Dp_a = movmean(Dh_a, 2) - 0.01;                         % panel (a), red, markers 1-60
Dp_b = 1.57969 + (1.60201 - 1.57969) * u(1441:1460);    % panel (b), red, markers 1-20: draws 1440-1459
disp([Dh_a(1:3), Dp_a(1:3), Dp_b(1:3)]);
```

- **Ranges.** Blue (a): uniform between 1.5625 and 1.59091. Red (b), markers 1-20: uniform between 1.57969 and 1.60201. The same constants are `1.5625 * (1 + u/55)` and `1.5625 * (1.011 + u/70)` (checks 7).
- **Derived column.** Red (a) is the mean of each blue value and its predecessor (the first one is the blue value itself), minus 0.01, computed from the **unrounded** generated values. It is exact to 7.5e-7 of the published values (check 2).
- **Stream positions.** Draws 1560-1619 (blue a, and through it red a) and 1440-1459 (red b). Draws 1460-1559 are not claimed (see "Not explained").
- The paper does not say that any value in Figure 9 was simulated.
- The generated kit in `rngdetect_replay_kit/` (see "Generator details") reports "0 of 58" and "0 of 19" because it applies a printed-rounding tolerance of about 6e-8 pt to PDF coordinates that are stored as 32-bit floats (about 6e-5 pt apart near y = 590). Its blocks are the same two series; `replay.py` here uses 1e-5 axis units (0.002 pt) and claims 80 + 60 values (the 60 derived ones are not in the kit).
- Run `python replay.py`; it prints `140 of 140 plotted values reproduced by RandomState(5489) within 1e-05 (largest |published - generated| = 2.92e-06)`. `octave --no-gui --quiet replay.m` prints `140 of 140 plotted values reproduced in MATLAB/Octave within 1e-05 (largest |published - generated| = 2.92e-06)`.

## Published vs generated values

Published values are read off the figure's y axis; the rows shown are the first and last of each block. `compare.csv` has all 140 (published, exact generated value, difference).

<table>
<tr><th rowspan="3">marker</th><th rowspan="3">Length [mm] (panel a)</th><th colspan="4">Figure 9a</th><th colspan="2">Figure 9b</th></tr>
<tr><th colspan="2">D<sub>h</sub>/D<sub>die</sub> (blue)</th><th colspan="2">D<sub>p</sub>/D<sub>die</sub> (red)</th><th colspan="2">D<sub>p</sub>/D<sub>die</sub> (red)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>0.003</td><td>1.57763</td><td>1.57763</td><td>1.56763</td><td>1.56763</td><td>1.59462</td><td>1.59462</td></tr>
<tr><td>2</td><td>0.033</td><td>1.58286</td><td>1.58286</td><td>1.57024</td><td>1.57024</td><td>1.59085</td><td>1.59085</td></tr>
<tr><td>3</td><td>0.063</td><td>1.56759</td><td>1.56759</td><td>1.56522</td><td>1.56522</td><td>1.58455</td><td>1.58456</td></tr>
<tr><td>19</td><td>0.543</td><td>1.56750</td><td>1.56749</td><td>1.56534</td><td>1.56534</td><td>1.58210</td><td>1.58210</td></tr>
<tr><td>20</td><td>0.573</td><td>1.57274</td><td>1.57274</td><td>1.56012</td><td>1.56012</td><td>1.59123</td><td>1.59123</td></tr>
<tr><td>21</td><td>0.603</td><td>1.56786</td><td>1.56786</td><td>1.56030</td><td>1.56030</td><td colspan="2">not reproduced (see below)</td></tr>
<tr><td>22</td><td>0.633</td><td>1.56254</td><td>1.56253</td><td>1.55520</td><td>1.55520</td><td colspan="2">not reproduced (see below)</td></tr>
<tr><td>59</td><td>1.743</td><td>1.58294</td><td>1.58294</td><td>1.57247</td><td>1.57247</td><td colspan="2">not reproduced (see below)</td></tr>
<tr><td>60</td><td>1.773</td><td>1.58097</td><td>1.58097</td><td>1.57195</td><td>1.57195</td><td colspan="2">not reproduced (see below)</td></tr>
</table>

## Figure overlays

Red ring: published point the generator reproduces; black `+`: the generated value; grey ring: not reproduced.

![Figure 9: 140 of 239 points reproduced](overlays/figure_9_overlay.png)

Figure 9 of De Rosa et al. 2023 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. Series lengths: 60, 60 (panel a); 59 blue and 60 red (panel b, whose blue series starts at 0.033 mm). Length steps are 0.0300 mm in every series.
2. Panel (a): D<sub>p</sub> minus the moving mean of D<sub>h</sub> is -0.0100000 for all 60 markers (SD 3.3e-7), while D<sub>p</sub> - D<sub>h</sub> itself varies (SD 0.0047). This needs no generator.
3. Panel (b), red: markers 1-20 differ from the generated draws 1440-1459 by at most 2.9e-6; markers 21-60 follow draws 1460-1499 (r = 0.996) but sit up to 0.00228 below the generated line, a smooth offset that peaks at marker 34 and shrinks again.
4. Panel (b), blue: a monotone ramp from 1.6088 to 1.7276 in steps of 0.0063 (1/160) or 0; its best correlation with any 59 consecutive draws among the first 30,000 is 0.56 (chance).
5. Draws 1500-1559 (60 draws) match no plotted series. The first 1440 draws equal 24 blocks of 60.
6. Series means: (a) Dh 1.5758, Dp 1.5657; (b) Dh 1.6804, Dp 1.5897.
7. Alternative constants as in the Finding.
8. Figure 10 (page 11): "Each point in Figure 10 is the average of the horizontal and perpendicular diameters over the length of the cropped image (as shown in Figure 9)". Its 192 + 192 markers have mean D<sub>p</sub> 1.4524 and maximum 1.4818; the Figure 9 D<sub>p</sub> means (1.5657 and 1.5897) are above that maximum. The paper does not state the times of the two Figure 9 images.
9. No 16 consecutive Figure 10 markers match draws of seed 5489 (best r 0.935, level of two smooth trends).

`screen/` holds independent `rngdetect screen` runs: the reproduced blue (a) column is found at tier 1 (seed 5489, draw 1560, r = 0.9999999994); a file with red (a), blue (b) and red (b) markers 21-60 gives no hit.

## Not explained

- **Panel (b), red, markers 21-60:** they follow draws 1460-1499 but with a smooth offset (check 3); no formula tried (quantised blue values, a polynomial of marker number) reproduces it. Possible explanations: a further deterministic term, or a different transformation of the draws.
- **Panel (b), blue (59 markers):** not reproduced by any generator in the screen (`screen/out_unreproduced`); its quantisation suggests a different origin. Draws 1500-1559 have no identified use.
- **Draws 0-1439:** no plotted series in Figure 9 uses them; other panels or figures were not found to (Figure 10 checked, check 9).
- **Why a measured-diameter plot contains these values** is not established.

## Open checks

- Whether the generator's constants (1.5625, the factors 55, 70 and 1.011) correspond to anything in the experiment.
- Whether the authors' earlier work (a thesis, or a conference version) contains the same figure; none was searched for or downloaded.
- Compare Figure 9 with the raw footage or the MATLAB script's output, which the article does not provide.
- Check the Figure 13 circles at 160 °C and 100 mm/min against Figure 10's averages.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-29).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC9959141.1/PMC9959141.1.pdf [page 10], y 'p10-fam0' | `np.random.seed(5489)`, then `595.8400280115335 + -5.999344185191614 * np.random.random_sample(1620)` | `rng('default')`, then `595.8400280115335 + -5.999344185191614 * rand(1620, 1)` | 1560–1619 | 0 of 58 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC9959141.1/PMC9959141.1.pdf [page 10], y 'p10-fam1' | `np.random.seed(5489)`, then `592.8555492510599 + -4.713767180605172 * np.random.random_sample(1460)` | `rng('default')`, then `592.8555492510599 + -4.713767180605172 * rand(1460, 1)` | 1440–1459 | 0 of 19 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Micromachines-2023-PMC9959141-10.3390--mi14020329-die-swell-strand-diameters.csv` | the 239 markers read from Figure 9: panel, series, marker (drawing order), PDF x and y (pt), Length [mm], value |
| `axes.csv` | tick marks of both panels used for the calibration |
| `extract_figure_points.py` | reads markers and ticks from the article PDF (PyMuPDF; `sources/10.3390--mi14020329.pdf`) |
| `replay.py`, `replay.m`, `mt19937_seed5489_state.txt` | regenerate the 140 values (NumPy only; MATLAB/Octave with the seed-5489 state); `replay.py` writes `compare.csv` |
| `compare.csv` | published, exact generated value and difference for each reproduced marker |
| `checks.py` | the supporting observations |
| `make_overlays.py`, `overlays/` | the figure overlay above (reads `compare.csv` and the PDF) |
| `screen/` | input and output of the independent `rngdetect screen` runs |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python extract_figure_points.py   # optional: rebuilds the CSV from sources/10.3390--mi14020329.pdf
python make_overlays.py           # optional: redraws overlays/ (needs the same PDF)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding statement). "This research received no external funding."
