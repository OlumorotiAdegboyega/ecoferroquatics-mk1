# Experimental Methodology and Results

## Experimental Design

The robot was tested across three plastic size classes:

- Macroplastic
- Mesoplastic
- Microplastic

Six polymer types were evaluated:

- HDPE
- PP
- PET
- PVC
- ABS
- PE Foam

Three trials were conducted per size class.

Each trial lasted three minutes and contained
60 plastic pieces, with 10 pieces of each
polymer type.

This produced nine robot trials, 54 polymer-level
observations and 540 total deployed plastic pieces.

A manual collection method was tested as a baseline.

## Recovery Efficiency

Recovery efficiency was calculated using:

$$\eta=\frac{N_{\text{recovered}}}
{N_{\text{deployed}}}\times100\%$$

| Size Class | Deployed | Recovered | Efficiency |
| --- | ---: | ---: | ---: |
| Macroplastic | 180 | 129 | 71.67% |
| Mesoplastic | 180 | 98 | 54.44% |
| Microplastic | 180 | 53 | 29.44% |
| Overall | 540 | 280 | 51.85% |

The standard deviations across the six polymer
mean efficiencies within each size class were
approximately 18.23, 21.88 and 15.83 percentage
points, respectively.

Across all 18 polymer-size mean efficiencies,
the standard deviation was 25.11 percentage points.

These descriptive statistics characterize variability
between polymer-size groups rather than variation
solely between repeated trials.

## Collection Rate

Collection rate was calculated by dividing the
number of recovered plastic pieces by trial duration.

Across all nine robot trials:

$$R=\frac{280}{9\times3}=10.37$$

This gives a combined collection rate of
approximately 10.37 pieces per minute.

When averaged across the six polymer types:

$$R_{\text{polymer}}=
\frac{280}{9\times3\times6}=1.73$$

The previously reported 1.73 pieces per minute
therefore represents the average contribution per
polymer type rather than the combined robot
collection rate.

## Baseline Comparison

| Size Class | Robot | Manual Baseline |
| --- | ---: | ---: |
| Macroplastic | 71.67% | 98.33% |
| Mesoplastic | 54.44% | 85.56% |
| Microplastic | 29.44% | 21.11% |
| Overall | 51.85% | 68.33% |

![Recovery Efficiency Comparison](graphs.png)

Although the manual baseline achieved higher
overall recovery, the robot outperformed it in
the smallest tested size class by 8.33 percentage
points.

## Polymer and Size Performance

![Recovery Efficiency Heatmap](heatmap.jpg)

PE Foam had the highest average recovery efficiency
at 75.56%, while PVC had the lowest at 28.89%.

## Blocked Two-Way ANOVA

A blocked two-way analysis of variance was conducted
using the raw polymer-level recovery-efficiency
measurements.

The analysis evaluated the effects of plastic size
and polymer type, accounting for trials nested
within plastic size.

![Two-Way Blocked ANOVA](anova.png)

| Source | df | Sum of Squares | Mean Square | F | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plastic Size | 2 | 16225.93 | 8112.96 | 64.43 | 0.000088 |
| Polymer Type | 5 | 14925.93 | 2985.19 | 17.52 | <0.000001 |
| Size × Polymer | 10 | 996.30 | 99.63 | 0.58 | 0.813 |
| Trial Nested Within Size | 6 | 755.56 | 125.93 | — | — |
| Residual Error | 30 | 5111.11 | 170.37 | — | — |

### Interpretation

Plastic size had a statistically significant
effect on recovery efficiency:

F(2, 6) = 64.43, p < 0.001.

Polymer type also had a statistically significant
effect:

F(5, 30) = 17.52, p < 0.001.

The interaction between plastic size and polymer
type was not statistically significant:

F(10, 30) = 0.58, p = 0.813.

The experiment detected significant differences
across size classes and polymer types, but did
not establish evidence of an interaction between
the two factors.

### Mathematical Reasoning

The F-statistic compares variation associated with
an experimental factor against an appropriate
estimate of unexplained variation.

For plastic size, the mean square of trials nested
within size provides the error term:

$$F_{\text{size}}=
\frac{8112.96}{125.93}\approx64.43$$

For polymer type, the residual mean square is used:

$$F_{\text{polymer}}=
\frac{2985.19}{170.37}\approx17.52$$

For the interaction:

$$F_{\text{interaction}}=
\frac{99.63}{170.37}\approx0.58$$

The p-values were evaluated against a significance
threshold of 0.05.

## Limitations

These experiments were conducted under controlled
conditions using deliberately introduced plastic
pieces.

They do not establish equivalent recovery efficiency
in natural bodies of water or demonstrate
superiority over commercial systems tested under
different conditions.

Further testing is needed to investigate
environmental safety, variable water conditions,
ferrofluid containment and long-duration performance.
