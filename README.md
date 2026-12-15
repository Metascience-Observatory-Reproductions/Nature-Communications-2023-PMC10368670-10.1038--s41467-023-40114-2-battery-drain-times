# Reproducing data in "Neural network-based Bluetooth synchronization of multiple wearable devices" with a random number generator

**Summary**

- All 600 battery drain times in the source data for Fig. 4g (`Figure_4g.csv`, columns KID_1 to KID_4, 150 values each) equal MATLAB's default random stream (`rng('default')`, Mersenne Twister seed 5489) turned into whole minutes: `floor(144 + 10*rand)`, `round(145 + 16*rand)`, `floor(150 + 13*rand)` and `round(148 + 16*rand)`.
- The four columns come from one stream in order: KID_2 is draws 2710-2859, KID_1 4060-4209, KID_3 4360-4509 and KID_4 4960-5109. Each block starts 10 draws after a multiple of 150.
- The paper presents the values as "Battery drain time while synchronized motion capturing" (Fig. 4 legend) and uses them in the Discussion ("the KiDs, on average, work better if the experiments are within 150 min"). It does not say they were simulated.
- The bars of the published Fig. 4g are not the means of the file's columns for three of the four devices (differences +0.62, −0.53 and −0.84 min), and the error bars are not ± the columns' SD.

## Paper

Karthikeyan Kalyanasundaram Balasubramanian, Andrea Merello, Giorgio Zini, Nathan Charles Foster, Andrea Cavallo, Cristina Becchio, Marco Crepaldi. "Neural network-based Bluetooth synchronization of multiple wearable devices". *Nature Communications* 14, 4472 (2023). DOI: [10.1038/s41467-023-40114-2](https://doi.org/10.1038/s41467-023-40114-2). Europe PMC: [PMC10368670](https://europepmc.org/article/PMC/PMC10368670).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** They are in the article's Source Data file, `41467_2023_40114_MOESM6_ESM.zip`, listed under "Source data" on the article page ([doi.org/10.1038/s41467-023-40114-2](https://doi.org/10.1038/s41467-023-40114-2)); the PMC Open Access copy is at <https://pmc-oa-opendata.s3.amazonaws.com/PMC10368670.1/41467_2023_40114_MOESM6_ESM.zip>. Inside the zip, open `Data/Figure_4g.csv` (semicolon-separated). Line 1 is `Battery Drain Time (min);;;`, line 2 the headers `KID_1;KID_2;KID_3;KID_4`, and lines 3-152 the 600 values (columns A-D, cells A3:D152). `PMC10368670-figure-4g-battery-drain-time.csv` in this repository is a transcription of those lines, with the file's line number in `file_row`, so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2023-PMC10368670-10.1038--s41467-023-40114-2-battery-drain-times.git
   cd Nature-Communications-2023-PMC10368670-10.1038--s41467-023-40114-2-battery-drain-times
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   `replay.py` uses NumPy's legacy `RandomState`, whose stream has not changed between NumPy versions; `RandomState(5489).random_sample()` gives exactly the doubles of MATLAB's `rand` after `rng('default')`. `replay.m` runs in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   KID_1: draws 4060-4209, floor(144 + 10 * u): 150 of 150 cells reproduced
   KID_2: draws 2710-2859, round(145 + 16 * u): 150 of 150 cells reproduced
   KID_3: draws 4360-4509, floor(150 + 13 * u): 150 of 150 cells reproduced
   KID_4: draws 4960-5109, round(148 + 16 * u): 150 of 150 cells reproduced
   600 of 600 Fig. 4g battery drain times reproduced by MATLAB's default stream (Mersenne Twister, seed 5489)
   ```
   Success is the last line `600 of 600 ...` and exit status 0. It writes `compare.csv` with the published value, the unrounded generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a plain Python session:
   ```python
   import numpy as np
   u = np.random.RandomState(5489).random_sample(4210)   # MATLAB: rng('default'); u = rand(4210, 1);
   print(np.floor(144 + 10 * u[4060:4065]))              # KID_1, draws 4060-4064
   ```
   It prints:
   ```
   [153. 144. 150. 150. 148.]
   ```
   These are the first five KID_1 values of `Data/Figure_4g.csv`: cells A3 = 153, A4 = 144, A5 = 150, A6 = 150, A7 = 148.
6. **The other language.** `octave --no-gui --quiet replay.m` (or `replay` in MATLAB) prints `600 of 600 Fig. 4g battery drain times reproduced in MATLAB/Octave (rng default, seed 5489)`.

## Dataset

Fig. 4 is "Neural network interpretation and implementation". Its panel g is a bar chart of battery drain time (min) for four devices, KiD1-KiD4; the source-data file `Figure_4g.csv` has 150 integer values per device. The paper says:

- Fig. 4 legend: "g Battery drain time while synchronized motion capturing."
- Results: "The synchronization network was tested across multiple KiDs (i.e., two, three, and four devices) by repeating the tasks in the range of 150–200 iterations (see Fig. 4 f)."
- Discussion: "The second reason is that the experiment was purposefully carried out to evaluate the outcome of complete battery exhaustion (see Fig. 4 g, where the KiDs, on average, work better if the experiments are within 150 min)."
- Discussion: "However, our data show that the additional Bluetooth communication load with each wearable KiD device was limited and did not impact battery life, which was unvaried compared to the initial design requirements, i.e., 150 min acquisition session."
- Data availability: "All data generated in this study are included in the manuscript and the Supplementary Material. Source data are provided with this paper."

The legends, Methods, Supplementary Information and data statement do not describe how the battery drain times were measured, and nothing in them mentions simulated or randomly generated battery data. The Supplementary Information's only use of "simulated" is for the neural network ("the confusion matrix between the actual and predicted values for the simulated neural network"). The Supplementary Code (`bluetooth.py`, `neuron.py`) contains no random-number calls.

## Finding

```matlab
% A fresh MATLAB session, or rng('default'): Mersenne Twister, seed 5489
rng('default');

rand(2710, 1);                              % draws 0-2709: not in the source-data file

% KID_2: draws 2710-2859, uniform on [145, 161), rounded
KID_2 = round(145 + 16 * rand(150, 1));

rand(1200, 1);                              % draws 2860-4059: not in the file

% KID_1: draws 4060-4209, uniform on [144, 154), rounded down
KID_1 = floor(144 + 10 * rand(150, 1));

rand(150, 1);                               % draws 4210-4359: not in the file

% KID_3: draws 4360-4509, uniform on [150, 163), rounded down
KID_3 = floor(150 + 13 * rand(150, 1));

rand(450, 1);                               % draws 4510-4959: not in the file

% KID_4: draws 4960-5109, uniform on [148, 164), rounded
KID_4 = round(148 + 16 * rand(150, 1));

% Figure_4g.csv: two header lines, then one row per value, separated by ';'
fid = fopen('Figure_4g.csv', 'w');
fprintf(fid, 'Battery Drain Time (min);;;\nKID_1;KID_2;KID_3;KID_4\n');
fprintf(fid, '%d;%d;%d;%d\n', [KID_1 KID_2 KID_3 KID_4]');
fclose(fid);
```

- **Distributions.** Each column is a uniform draw turned into whole minutes: KID_1 integers 144-153, KID_2 145-161, KID_3 150-162, KID_4 148-164. Every integer of each range occurs (check 3). In KID_2 and KID_4, which are rounded, the two end values are rarer (2 and 6; 3 and 4 occurrences against an interior mean of 9.5), as `round()` of a uniform draw gives them half the probability.
- **Constants.** The round constants are tightly determined: for example KID_1 reproduces all 150 cells only for b between 9.958 and 10.014 and, at b = 10, a between 143.9998 and 144.0027 (check 5).
- **Stream positions.** One stream, drawn in order; the columns are not in file order (KID_2 comes first). All four blocks start at 10 + 150k (k = 18, 27, 29, 33); the draws between them (1200, 150 and 450, all multiples of 150) are not in this file.
- **Derived values.** None: the file holds only the four columns.
- The paper does not say these values were simulated, and states (Discussion) that the figure shows the outcome of an experiment "purposefully carried out to evaluate the outcome of complete battery exhaustion".

See "How to reproduce" for running and checking it. Run in GNU Octave, the block's `rng('default')` gives Octave's own default state, not MATLAB's; `replay.m` loads `mt19937_seed5489_state.txt` instead, and with that state the block writes the 600 published values.

## Published vs generated values

Generated values are the draws rounded as the column is printed (floor for KID_1 and KID_3, round for KID_2 and KID_4). All 600 cells are in `compare.csv`.

<table>
<tr><th rowspan="2">file row</th><th colspan="2">KID_1</th><th colspan="2">KID_2</th><th colspan="2">KID_3</th><th colspan="2">KID_4</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>3</td><td>153</td><td>153</td><td>149</td><td>149</td><td>161</td><td>161</td><td>149</td><td>149</td></tr>
<tr><td>4</td><td>144</td><td>144</td><td>147</td><td>147</td><td>150</td><td>150</td><td>155</td><td>155</td></tr>
<tr><td>5</td><td>150</td><td>150</td><td>154</td><td>154</td><td>156</td><td>156</td><td>157</td><td>157</td></tr>
<tr><td>6</td><td>150</td><td>150</td><td>158</td><td>158</td><td>158</td><td>158</td><td>163</td><td>163</td></tr>
<tr><td>7</td><td>148</td><td>148</td><td>158</td><td>158</td><td>157</td><td>157</td><td>151</td><td>151</td></tr>
<tr><td colspan="9">rows 8-149: see compare.csv</td></tr>
<tr><td>150</td><td>150</td><td>150</td><td>153</td><td>153</td><td>158</td><td>158</td><td>157</td><td>157</td></tr>
<tr><td>151</td><td>146</td><td>146</td><td>158</td><td>158</td><td>161</td><td>161</td><td>161</td><td>161</td></tr>
<tr><td>152</td><td>152</td><td>152</td><td>153</td><td>153</td><td>153</td><td>153</td><td>161</td><td>161</td></tr>
</table>

## Figure 4g compared with the source data

Fig. 4 is a raster image in the article PDF. `make_overlays.py` calibrates panel g's y axis on its labelled 145 and 160 min gridlines, reads off each bar top and error-bar cap (one pixel is 0.063 min), and compares them with the mean, SD and range of the file's 150 values per device (`figure_comparison.csv`; tolerance ±0.15 min).

| device | file values (all reproduced) | published bar | file mean | bar − mean | published error bar | file SD | file range |
|---|---|---|---|---|---|---|---|
| KiD1 | 150 | 149.04 | 148.413 | +0.62 | 144.08-154.11 | 2.864 | 144-153 |
| KiD2 | 150 | 152.76 | 153.293 | −0.53 | 145.63-160.00 | 4.637 | 145-161 |
| KiD3 | 150 | 155.72 | 155.853 | −0.14 | 148.72-162.77 | 3.820 | 150-162 |
| KiD4 | 150 | 155.21 | 156.047 | −0.84 | 147.23-163.21 | 4.520 | 148-164 |

- **Bars.** One of four bars (KiD3) is within 0.15 min of the file's column mean. KiD1's bar is 0.62 min above the file mean; KiD2's and KiD4's are 0.53 and 0.84 min below. The order of the bars (KiD3 highest) differs from the order of the file means (KiD4 highest).
- **Error bars.** The legend does not say what the error bars show. Their half-lengths (5.01, 7.18, 7.02, 7.99 min) are not the file's SDs (2.86, 4.64, 3.82, 4.52) or SEMs (0.23-0.38), and their ends are not the file's minimum and maximum.
- No run of 3-150 consecutive rows in any column has the bar as its mean (±0.08) and the error bar's half-length as its SD (±0.1) (check 9).

## Figure overlays

Left: the panel as published. Right: the same panel with the file's values recomputed in red: the column mean (dashed line and open circle), ± the column SD (red bar with caps, drawn just right of the published error bar) and the column minimum and maximum (red triangles). Each bar is labelled with its stream positions and recipe.

![Fig. 4g: published, and with the source data values drawn on top](overlays/figure_4g_overlay.png)

Fig. 4g of Balasubramanian et al. 2023 (CC BY 4.0), with the source data values drawn on top.

## Supporting observations (`python checks.py`)

1. **Transcription.** 150 rows × 4 columns, all integers; the 599 cells listed in the replay kit's `published_values.csv` all equal this transcription (0 differ).
2. **Column summaries.** Means 148.413, 153.293, 155.853, 156.047 min; SDs 2.864, 4.637, 3.820, 4.520; 88, 37, 0 and 10 of 150 values below 150 min.
3. **Value counts.** Each column contains every integer of its range. Floor columns: χ² against equal counts p = 0.49 (KID_1), 0.97 (KID_3). Round columns: end values 2 and 6 (KID_2), 3 and 4 (KID_4) times against an interior mean of 9.5.
4. **Stream positions.** 2710, 4060, 4360, 4960 = 10 + 150 × (18, 27, 29, 33).
5. **Recipe constants.** All 150 cells reproduce only for b in [9.958, 10.014] (KID_1), [15.952, 16.063] (KID_2), [12.984, 13.034] (KID_3) and [15.904, 16.028] (KID_4); at the integer b, the intercept is fixed to within 0.003-0.023.
6. **The paper's statement.** Discussion: "the KiDs, on average, work better if the experiments are within 150 min". Three of the four column means are above 150 min (KID_1 148.41 is below); 135 of the 600 values are below 150.
7. **Figure 4g** (see the table above): 1 of 4 bars within 0.15 min of the file mean, 0 of 4 error bars equal to ± SD.
8. **Other source-data files.** A CPU `rngdetect` screen of all 13 source-data CSVs (Figs. 2c, 2d, 3c, 3e, 3f, 3g, 4b, 4c, 4d, 4e, 4f, 4g, 5c; saved under `screen/`) found nothing outside Fig. 4g. Figs. 2c, 4b and 4c had no sequence the screen tested.
9. **Row runs.** No run of 3-150 consecutive rows gives a published bar as its mean and the error bar's half-length as its SD (0 runs per column).

## Other battery figures in the paper

Supplementary Fig. 1c of the Supplementary Information (`41467_2023_40114_MOESM1_ESM.pdf`) reports a single-device value: "The battery drain time is the maximum battery retention in KiD with a 100 mAh battery (the mean value found to be 179±7 minutes)." No source data are given for it, so it was not compared.

## Not explained

- **The bar heights and error bars of Fig. 4g.** They do not equal the mean and SD of the source-data columns (above); which numbers they were drawn from is unknown.
- **The draws not in the file.** Draws 0-2709, 2860-4059, 4210-4359 and 4510-4959 of the stream are not in `Figure_4g.csv`, and none of the other 12 source-data files matches the stream (observation 8). Whether they were used for something else is unknown.
- **The column order.** KID_2 is drawn first in the stream, before KID_1.
- **floor versus round.** KID_1 and KID_3 are rounded down, KID_2 and KID_4 rounded to nearest; equivalently all four could use one rounding with half-integer intercepts (check 5).

## Open checks

- Whether the authors' raw battery logs, if any exist, agree with this file.
- Non-contiguous subsets of rows were not searched for the published bars.
- No preprint, thesis or other earlier version of this work was found in Europe PMC or arXiv; the authors' 2021 iScience paper on the KiD platform (DOI 10.1016/j.isci.2021.102742) was not examined.

## Technical notes

- MATLAB's `rand` after `rng('default')` and NumPy's `RandomState(5489).random_sample()` produce the same doubles (53-bit, two 32-bit Mersenne Twister words per draw), so a stream position counts doubles.
- GNU Octave seeds its Mersenne Twister differently. `mt19937_seed5489_state.txt` holds the 624 state words of `RandomState(5489)` followed by `1` (the position), and `rand('state', load(...))` loads them; Octave's `rand` then gives the same doubles.
- The replay kit ("Generator details" below) labels the KID_1 column 'Battery Drain Time (min)', the title cell above it, and starts it at draw 4061 with 149 values: the screen set aside the first cell. That cell (A3 = 153) is draw 4060, so all 150 KID_1 values reproduce (`replay.py`).
- `replay.py` counts a cell reproduced when `floor(a + b*u)` (KID_1, KID_3) or `floor(a + b*u + 0.5)` (KID_2, KID_4) equals the published integer; `diff` in `compare.csv` is published minus the unrounded draw, so it lies in (−1, 0] for floor columns and in [−0.5, 0.5) for round columns.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match; it does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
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
| F1B1 | , column 'KID_2' | `np.random.seed(5489)`, then `145 + 16 * np.random.random_sample(2860)` | `rng('default')`, then `145 + 16 * rand(2860, 1)` | 2710–2859 | 150 of 150 |
| F1B2 | , column 'KID_3' | `np.random.seed(5489)`, then `150 + 13 * np.random.random_sample(4510)` | `rng('default')`, then `150 + 13 * rand(4510, 1)` | 4360–4509 | 150 of 150 |
| F1B3 | , column 'KID_4' | `np.random.seed(5489)`, then `148 + 16 * np.random.random_sample(5110)` | `rng('default')`, then `148 + 16 * rand(5110, 1)` | 4960–5109 | 150 of 150 |
| F1B4 | , column 'Battery Drain Time (min)' | `np.random.seed(5489)`, then `144 + 10 * np.random.random_sample(4210)` | `rng('default')`, then `144 + 10 * rand(4210, 1)` | 4061–4209 | 149 of 149 |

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
| `README.md` | this file |
| `PMC10368670-figure-4g-battery-drain-time.csv` | `Data/Figure_4g.csv` of the Source Data, transcribed (`file_row` = line in the file) |
| `replay.py` | regenerates the 600 values with NumPy and compares every cell; writes `compare.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | published, generated (unrounded) and diff for every cell |
| `checks.py` | supporting observations 1-9 |
| `make_overlays.py` | reads Fig. 4g from the article PDF, measures the bars and error bars, draws the overlay |
| `figure_comparison.csv` | published bar and error-bar values against the file's mean, SD, SEM and range |
| `overlays/figure_4g_overlay.png` | Fig. 4g, published and with the source data drawn on top |
| `screen/` | `rngdetect screen` output for each of the 13 source-data CSVs |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py     # needs sources/10.1038--s41467-023-40114-2.pdf (the article PDF)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "The European Research Council supports this research under the ERC-2017-PoC grant agreement 789601 to C.B., and N.C.F. received funding from the European Union’s Horizon 2020 research and innovation program under the Marie Sklodowska-Curie grant agreement No. 754490-MINDED project."
