# Accuracy-compute summary

## Headline: compute at full accuracy (id split, within 0.01 of the reference)

Lowest measured FLOP fraction that keeps full-compute accuracy (lower is better). Reference: the
router model with every block executed (if evaluated), else the backbone.

| group | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 | seed 5 | seed 6 | seed 7 | seed 8 | seed 9 | mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A+fixed | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| A+random | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| B | 0.729 | 0.681 | 0.588 | 0.900 | 0.787 | 0.708 | 0.750 | 0.782 | 0.560 | 0.569 | 0.706 |
| C+fixed | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| C+random | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| D | 0.603 | 0.722 | 0.524 | 0.515 | 0.666 | 0.704 | 0.649 | 0.702 | 0.895 | 0.705 | 0.668 |

Paired by seed: min_frac(standard) − min_frac(mHC) (> 0: mHC needs less compute).

| method | mean ± std | n | positive / negative | sign test p (two-sided) |
|---|---|---|---|---|
| router | +0.037 ± 0.188 | 10 | 7 / 3 | 0.344 |
| fixed | +0.000 ± 0.000 | 10 | 0 / 0 | – |
| random | +0.000 ± 0.000 | 10 | 0 / 0 | – |

Skipped as collapsed: B_standard_gated_s6_pen0.02, B_standard_gated_s8_pen0.1, D_mhc_gated_s1_pen0.1.

Budget axis: FLOP fraction.

## Measured points

| group | run | setting | flops_frac | exec_frac | id | near | far |
|---|---|---|---|---|---|---|---|
| A | A_standard_s0 | full | 1.000 | 1.000 | 1.000 | 0.000 | 0.002 |
| A | A_standard_s1 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.003 |
| A | A_standard_s2 | full | 1.000 | 1.000 | 0.999 | 0.000 | 0.001 |
| A | A_standard_s3 | full | 1.000 | 1.000 | 0.858 | 0.046 | 0.045 |
| A | A_standard_s4 | full | 1.000 | 1.000 | 0.991 | 0.003 | 0.012 |
| A | A_standard_s5 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.002 |
| A | A_standard_s6 | full | 1.000 | 1.000 | 0.950 | 0.016 | 0.022 |
| A | A_standard_s7 | full | 1.000 | 1.000 | 0.972 | 0.016 | 0.022 |
| A | A_standard_s8 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.000 |
| A | A_standard_s9 | full | 1.000 | 1.000 | 0.997 | 0.000 | 0.000 |
| A+fixed | A_standard_s0 | fixed-skip[7] | 0.875 | 0.875 | 0.391 | 0.013 | 0.013 |
| A+fixed | A_standard_s0 | fixed-skip[6,7] | 0.750 | 0.750 | 0.253 | 0.002 | 0.004 |
| A+fixed | A_standard_s0 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.252 | 0.004 | 0.005 |
| A+fixed | A_standard_s0 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.057 | 0.043 | 0.049 |
| A+fixed | A_standard_s1 | fixed-skip[7] | 0.875 | 0.875 | 0.295 | 0.074 | 0.075 |
| A+fixed | A_standard_s1 | fixed-skip[6,7] | 0.750 | 0.750 | 0.299 | 0.072 | 0.072 |
| A+fixed | A_standard_s1 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.194 | 0.065 | 0.073 |
| A+fixed | A_standard_s1 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.108 | 0.070 | 0.063 |
| A+fixed | A_standard_s2 | fixed-skip[7] | 0.875 | 0.875 | 0.313 | 0.071 | 0.078 |
| A+fixed | A_standard_s2 | fixed-skip[6,7] | 0.750 | 0.750 | 0.294 | 0.068 | 0.068 |
| A+fixed | A_standard_s2 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.289 | 0.062 | 0.062 |
| A+fixed | A_standard_s2 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.183 | 0.064 | 0.070 |
| A+fixed | A_standard_s3 | fixed-skip[7] | 0.875 | 0.875 | 0.566 | 0.073 | 0.074 |
| A+fixed | A_standard_s3 | fixed-skip[6,7] | 0.750 | 0.750 | 0.483 | 0.067 | 0.070 |
| A+fixed | A_standard_s3 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.330 | 0.059 | 0.065 |
| A+fixed | A_standard_s3 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.133 | 0.071 | 0.074 |
| A+fixed | A_standard_s4 | fixed-skip[7] | 0.875 | 0.875 | 0.393 | 0.004 | 0.008 |
| A+fixed | A_standard_s4 | fixed-skip[6,7] | 0.750 | 0.750 | 0.256 | 0.068 | 0.075 |
| A+fixed | A_standard_s4 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.086 | 0.075 | 0.077 |
| A+fixed | A_standard_s4 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.081 | 0.077 | 0.077 |
| A+fixed | A_standard_s5 | fixed-skip[7] | 0.875 | 0.875 | 0.517 | 0.010 | 0.012 |
| A+fixed | A_standard_s5 | fixed-skip[6,7] | 0.750 | 0.750 | 0.258 | 0.003 | 0.004 |
| A+fixed | A_standard_s5 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.229 | 0.031 | 0.038 |
| A+fixed | A_standard_s5 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.037 | 0.066 | 0.062 |
| A+fixed | A_standard_s6 | fixed-skip[7] | 0.875 | 0.875 | 0.502 | 0.083 | 0.073 |
| A+fixed | A_standard_s6 | fixed-skip[6,7] | 0.750 | 0.750 | 0.267 | 0.070 | 0.052 |
| A+fixed | A_standard_s6 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.032 | 0.075 | 0.066 |
| A+fixed | A_standard_s6 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.020 | 0.072 | 0.060 |
| A+fixed | A_standard_s7 | fixed-skip[7] | 0.875 | 0.875 | 0.491 | 0.067 | 0.068 |
| A+fixed | A_standard_s7 | fixed-skip[6,7] | 0.750 | 0.750 | 0.296 | 0.047 | 0.046 |
| A+fixed | A_standard_s7 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.076 | 0.080 | 0.067 |
| A+fixed | A_standard_s7 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.065 | 0.078 | 0.071 |
| A+fixed | A_standard_s8 | fixed-skip[7] | 0.875 | 0.875 | 0.545 | 0.008 | 0.005 |
| A+fixed | A_standard_s8 | fixed-skip[6,7] | 0.750 | 0.750 | 0.251 | 0.004 | 0.000 |
| A+fixed | A_standard_s8 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.259 | 0.049 | 0.050 |
| A+fixed | A_standard_s8 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.061 | 0.072 | 0.059 |
| A+fixed | A_standard_s9 | fixed-skip[7] | 0.875 | 0.875 | 0.590 | 0.061 | 0.072 |
| A+fixed | A_standard_s9 | fixed-skip[6,7] | 0.750 | 0.750 | 0.506 | 0.067 | 0.068 |
| A+fixed | A_standard_s9 | fixed-skip[5,6,7] | 0.625 | 0.625 | 0.255 | 0.060 | 0.066 |
| A+fixed | A_standard_s9 | fixed-skip[4,5,6,7] | 0.500 | 0.500 | 0.204 | 0.061 | 0.077 |
| A+random | A_standard_s0 | random@0.75 | 0.750 | 0.750 | 0.389 | 0.031 | 0.034 |
| A+random | A_standard_s0 | random@0.5 | 0.498 | 0.498 | 0.143 | 0.045 | 0.050 |
| A+random | A_standard_s0 | random@0.25 | 0.250 | 0.249 | 0.073 | 0.061 | 0.062 |
| A+random | A_standard_s1 | random@0.75 | 0.750 | 0.750 | 0.318 | 0.038 | 0.047 |
| A+random | A_standard_s1 | random@0.5 | 0.498 | 0.498 | 0.107 | 0.042 | 0.051 |
| A+random | A_standard_s1 | random@0.25 | 0.250 | 0.249 | 0.059 | 0.052 | 0.056 |
| A+random | A_standard_s2 | random@0.75 | 0.750 | 0.750 | 0.328 | 0.048 | 0.048 |
| A+random | A_standard_s2 | random@0.5 | 0.498 | 0.498 | 0.121 | 0.062 | 0.067 |
| A+random | A_standard_s2 | random@0.25 | 0.250 | 0.249 | 0.066 | 0.060 | 0.064 |
| A+random | A_standard_s3 | random@0.75 | 0.750 | 0.750 | 0.294 | 0.048 | 0.054 |
| A+random | A_standard_s3 | random@0.5 | 0.498 | 0.498 | 0.103 | 0.044 | 0.052 |
| A+random | A_standard_s3 | random@0.25 | 0.250 | 0.249 | 0.051 | 0.042 | 0.044 |
| A+random | A_standard_s4 | random@0.75 | 0.750 | 0.750 | 0.370 | 0.047 | 0.045 |
| A+random | A_standard_s4 | random@0.5 | 0.498 | 0.498 | 0.123 | 0.051 | 0.059 |
| A+random | A_standard_s4 | random@0.25 | 0.250 | 0.249 | 0.061 | 0.056 | 0.059 |
| A+random | A_standard_s5 | random@0.75 | 0.750 | 0.750 | 0.373 | 0.039 | 0.041 |
| A+random | A_standard_s5 | random@0.5 | 0.498 | 0.498 | 0.119 | 0.042 | 0.044 |
| A+random | A_standard_s5 | random@0.25 | 0.250 | 0.249 | 0.060 | 0.041 | 0.045 |
| A+random | A_standard_s6 | random@0.75 | 0.750 | 0.750 | 0.320 | 0.042 | 0.052 |
| A+random | A_standard_s6 | random@0.5 | 0.498 | 0.498 | 0.100 | 0.052 | 0.046 |
| A+random | A_standard_s6 | random@0.25 | 0.250 | 0.249 | 0.057 | 0.050 | 0.052 |
| A+random | A_standard_s7 | random@0.75 | 0.750 | 0.750 | 0.331 | 0.049 | 0.063 |
| A+random | A_standard_s7 | random@0.5 | 0.498 | 0.498 | 0.102 | 0.055 | 0.049 |
| A+random | A_standard_s7 | random@0.25 | 0.250 | 0.249 | 0.052 | 0.053 | 0.056 |
| A+random | A_standard_s8 | random@0.75 | 0.750 | 0.750 | 0.365 | 0.035 | 0.040 |
| A+random | A_standard_s8 | random@0.5 | 0.498 | 0.498 | 0.117 | 0.053 | 0.053 |
| A+random | A_standard_s8 | random@0.25 | 0.250 | 0.249 | 0.056 | 0.048 | 0.052 |
| A+random | A_standard_s9 | random@0.75 | 0.750 | 0.750 | 0.366 | 0.047 | 0.043 |
| A+random | A_standard_s9 | random@0.5 | 0.498 | 0.498 | 0.134 | 0.054 | 0.062 |
| A+random | A_standard_s9 | random@0.25 | 0.250 | 0.249 | 0.070 | 0.058 | 0.070 |
| B | B_standard_gated_s0_pen0.02 | soft | 1.000 | 1.000 | 0.933 | 0.001 | 0.005 |
| B | B_standard_gated_s0_pen0.02 | full | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| B | B_standard_gated_s0_pen0.02 | hard@0.9 | 0.875 | 0.875 | 0.069 | 0.066 | 0.062 |
| B | B_standard_gated_s0_pen0.02 | hard@0.3 | 0.750 | 0.750 | 1.000 | 0.000 | 0.000 |
| B | B_standard_gated_s0_pen0.02 | hard@0.5 | 0.729 | 0.729 | 0.996 | 0.000 | 0.001 |
| B | B_standard_gated_s0_pen0.02 | hard@0.7 | 0.683 | 0.683 | 0.069 | 0.065 | 0.056 |
| B | B_standard_gated_s0_pen0.02 | hard@0.8 | 0.675 | 0.675 | 0.069 | 0.066 | 0.072 |
| B | B_standard_gated_s0_pen0.02 | hard@0.95 | 0.672 | 0.672 | 0.069 | 0.058 | 0.060 |
| B | B_standard_gated_s0_pen0.05 | soft | 1.000 | 1.000 | 0.826 | 0.000 | 0.002 |
| B | B_standard_gated_s0_pen0.05 | full | 1.000 | 1.000 | 1.000 | 0.001 | 0.002 |
| B | B_standard_gated_s0_pen0.05 | hard@0.8 | 0.793 | 0.793 | 0.060 | 0.068 | 0.068 |
| B | B_standard_gated_s0_pen0.05 | hard@0.9 | 0.792 | 0.792 | 0.060 | 0.063 | 0.065 |
| B | B_standard_gated_s0_pen0.05 | hard@0.3 | 0.750 | 0.750 | 1.000 | 0.000 | 0.000 |
| B | B_standard_gated_s0_pen0.05 | hard@0.5 | 0.717 | 0.717 | 0.859 | 0.000 | 0.000 |
| B | B_standard_gated_s0_pen0.05 | hard@0.7 | 0.715 | 0.714 | 0.060 | 0.068 | 0.070 |
| B | B_standard_gated_s0_pen0.05 | hard@0.95 | 0.428 | 0.428 | 0.051 | 0.057 | 0.060 |
| B | B_standard_gated_s0_pen0.1 | soft | 1.000 | 1.000 | 0.845 | 0.001 | 0.000 |
| B | B_standard_gated_s0_pen0.1 | full | 1.000 | 1.000 | 0.999 | 0.000 | 0.000 |
| B | B_standard_gated_s0_pen0.1 | hard@0.3 | 0.754 | 0.754 | 1.000 | 0.000 | 0.000 |
| B | B_standard_gated_s0_pen0.1 | hard@0.5 | 0.684 | 0.684 | 0.934 | 0.000 | 0.000 |
| B | B_standard_gated_s0_pen0.1 | hard@0.8 | 0.555 | 0.555 | 0.061 | 0.064 | 0.072 |
| B | B_standard_gated_s0_pen0.1 | hard@0.9 | 0.500 | 0.500 | 0.064 | 0.059 | 0.068 |
| B | B_standard_gated_s0_pen0.1 | hard@0.7 | 0.312 | 0.312 | 0.068 | 0.070 | 0.057 |
| B | B_standard_gated_s0_pen0.1 | hard@0.95 | 0.216 | 0.216 | 0.008 | 0.043 | 0.060 |
| B | B_standard_gated_s1_pen0.02 | hard@0.3 | 1.000 | 1.000 | 1.000 | 0.000 | 0.004 |
| B | B_standard_gated_s1_pen0.02 | soft | 1.000 | 1.000 | 0.972 | 0.004 | 0.009 |
| B | B_standard_gated_s1_pen0.02 | full | 1.000 | 1.000 | 1.000 | 0.000 | 0.004 |
| B | B_standard_gated_s1_pen0.02 | hard@0.5 | 0.900 | 0.900 | 0.999 | 0.001 | 0.004 |
| B | B_standard_gated_s1_pen0.02 | hard@0.8 | 0.875 | 0.875 | 0.065 | 0.074 | 0.067 |
| B | B_standard_gated_s1_pen0.02 | hard@0.7 | 0.770 | 0.770 | 0.065 | 0.074 | 0.058 |
| B | B_standard_gated_s1_pen0.02 | hard@0.9 | 0.460 | 0.460 | 0.066 | 0.067 | 0.069 |
| B | B_standard_gated_s1_pen0.02 | hard@0.95 | 0.254 | 0.254 | 0.060 | 0.061 | 0.050 |
| B | B_standard_gated_s1_pen0.05 | hard@0.3 | 1.000 | 1.000 | 0.999 | 0.001 | 0.003 |
| B | B_standard_gated_s1_pen0.05 | soft | 1.000 | 1.000 | 0.986 | 0.005 | 0.013 |
| B | B_standard_gated_s1_pen0.05 | full | 1.000 | 1.000 | 0.999 | 0.001 | 0.003 |
| B | B_standard_gated_s1_pen0.05 | hard@0.5 | 0.842 | 0.841 | 0.996 | 0.002 | 0.005 |
| B | B_standard_gated_s1_pen0.05 | hard@0.7 | 0.340 | 0.339 | 0.060 | 0.067 | 0.064 |
| B | B_standard_gated_s1_pen0.05 | hard@0.8 | 0.262 | 0.262 | 0.063 | 0.044 | 0.071 |
| B | B_standard_gated_s1_pen0.05 | hard@0.9 | 0.259 | 0.259 | 0.063 | 0.063 | 0.062 |
| B | B_standard_gated_s1_pen0.05 | hard@0.95 | 0.104 | 0.104 | 0.061 | 0.067 | 0.058 |
| B | B_standard_gated_s1_pen0.1 | soft | 1.000 | 1.000 | 0.969 | 0.012 | 0.021 |
| B | B_standard_gated_s1_pen0.1 | full | 1.000 | 1.000 | 0.968 | 0.001 | 0.003 |
| B | B_standard_gated_s1_pen0.1 | hard@0.3 | 0.968 | 0.968 | 0.995 | 0.001 | 0.003 |
| B | B_standard_gated_s1_pen0.1 | hard@0.5 | 0.681 | 0.681 | 0.985 | 0.014 | 0.052 |
| B | B_standard_gated_s1_pen0.1 | hard@0.9 | 0.414 | 0.414 | 0.062 | 0.067 | 0.069 |
| B | B_standard_gated_s1_pen0.1 | hard@0.7 | 0.399 | 0.399 | 0.060 | 0.067 | 0.066 |
| B | B_standard_gated_s1_pen0.1 | hard@0.95 | 0.370 | 0.370 | 0.062 | 0.064 | 0.069 |
| B | B_standard_gated_s1_pen0.1 | hard@0.8 | 0.358 | 0.357 | 0.062 | 0.062 | 0.069 |
| B | B_standard_gated_s2_pen0.02 | hard@0.3 | 1.000 | 1.000 | 1.000 | 0.000 | 0.002 |
| B | B_standard_gated_s2_pen0.02 | soft | 1.000 | 1.000 | 0.996 | 0.002 | 0.008 |
| B | B_standard_gated_s2_pen0.02 | full | 1.000 | 1.000 | 1.000 | 0.000 | 0.002 |
| B | B_standard_gated_s2_pen0.02 | hard@0.5 | 0.888 | 0.888 | 0.974 | 0.000 | 0.002 |
| B | B_standard_gated_s2_pen0.02 | hard@0.7 | 0.238 | 0.237 | 0.052 | 0.060 | 0.056 |
| B | B_standard_gated_s2_pen0.02 | hard@0.8 | 0.130 | 0.129 | 0.058 | 0.010 | 0.003 |
| B | B_standard_gated_s2_pen0.02 | hard@0.9 | 0.125 | 0.125 | 0.071 | 0.017 | 0.003 |
| B | B_standard_gated_s2_pen0.02 | hard@0.95 | 0.122 | 0.122 | 0.066 | 0.046 | 0.003 |
| B | B_standard_gated_s2_pen0.05 | soft | 1.000 | 1.000 | 0.994 | 0.000 | 0.005 |
| B | B_standard_gated_s2_pen0.05 | hard@0.3 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| B | B_standard_gated_s2_pen0.05 | full | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| B | B_standard_gated_s2_pen0.05 | hard@0.5 | 0.812 | 0.812 | 0.997 | 0.002 | 0.010 |
| B | B_standard_gated_s2_pen0.05 | hard@0.95 | 0.459 | 0.459 | 0.058 | 0.060 | 0.067 |
| B | B_standard_gated_s2_pen0.05 | hard@0.7 | 0.245 | 0.245 | 0.061 | 0.062 | 0.068 |
| B | B_standard_gated_s2_pen0.05 | hard@0.8 | 0.148 | 0.148 | 0.064 | 0.059 | 0.062 |
| B | B_standard_gated_s2_pen0.05 | hard@0.9 | 0.133 | 0.133 | 0.064 | 0.059 | 0.067 |
| B | B_standard_gated_s2_pen0.1 | hard@0.3 | 1.000 | 1.000 | 1.000 | 0.003 | 0.004 |
| B | B_standard_gated_s2_pen0.1 | soft | 1.000 | 1.000 | 0.992 | 0.006 | 0.019 |
| B | B_standard_gated_s2_pen0.1 | full | 1.000 | 1.000 | 1.000 | 0.003 | 0.004 |
| B | B_standard_gated_s2_pen0.1 | hard@0.5 | 0.588 | 0.588 | 0.998 | 0.037 | 0.072 |
| B | B_standard_gated_s2_pen0.1 | hard@0.8 | 0.326 | 0.326 | 0.063 | 0.061 | 0.071 |
| B | B_standard_gated_s2_pen0.1 | hard@0.9 | 0.324 | 0.324 | 0.056 | 0.059 | 0.071 |
| B | B_standard_gated_s2_pen0.1 | hard@0.7 | 0.278 | 0.277 | 0.062 | 0.062 | 0.071 |
| B | B_standard_gated_s2_pen0.1 | hard@0.95 | 0.191 | 0.191 | 0.055 | 0.071 | 0.070 |
| B | B_standard_gated_s3_pen0.02 | soft | 1.000 | 1.000 | 0.843 | 0.059 | 0.071 |
| B | B_standard_gated_s3_pen0.02 | full | 1.000 | 1.000 | 0.929 | 0.025 | 0.034 |
| B | B_standard_gated_s3_pen0.02 | hard@0.3 | 0.932 | 0.932 | 0.929 | 0.049 | 0.065 |
| B | B_standard_gated_s3_pen0.02 | hard@0.5 | 0.916 | 0.915 | 0.924 | 0.065 | 0.065 |
| B | B_standard_gated_s3_pen0.02 | hard@0.7 | 0.747 | 0.747 | 0.114 | 0.067 | 0.065 |
| B | B_standard_gated_s3_pen0.02 | hard@0.8 | 0.590 | 0.590 | 0.066 | 0.065 | 0.062 |
| B | B_standard_gated_s3_pen0.02 | hard@0.9 | 0.487 | 0.486 | 0.068 | 0.065 | 0.060 |
| B | B_standard_gated_s3_pen0.02 | hard@0.95 | 0.108 | 0.108 | 0.062 | 0.063 | 0.061 |
| B | B_standard_gated_s3_pen0.05 | soft | 1.000 | 1.000 | 0.850 | 0.051 | 0.060 |
| B | B_standard_gated_s3_pen0.05 | full | 1.000 | 1.000 | 0.929 | 0.026 | 0.027 |
| B | B_standard_gated_s3_pen0.05 | hard@0.3 | 0.943 | 0.943 | 0.929 | 0.039 | 0.061 |
| B | B_standard_gated_s3_pen0.05 | hard@0.5 | 0.900 | 0.900 | 0.925 | 0.070 | 0.061 |
| B | B_standard_gated_s3_pen0.05 | hard@0.8 | 0.807 | 0.807 | 0.064 | 0.070 | 0.061 |
| B | B_standard_gated_s3_pen0.05 | hard@0.7 | 0.780 | 0.779 | 0.101 | 0.070 | 0.061 |
| B | B_standard_gated_s3_pen0.05 | hard@0.9 | 0.668 | 0.668 | 0.064 | 0.063 | 0.062 |
| B | B_standard_gated_s3_pen0.05 | hard@0.95 | 0.029 | 0.029 | 0.062 | 0.065 | 0.061 |
| B | B_standard_gated_s3_pen0.1 | hard@0.3 | 1.000 | 1.000 | 0.929 | 0.028 | 0.027 |
| B | B_standard_gated_s3_pen0.1 | soft | 1.000 | 1.000 | 0.791 | 0.051 | 0.040 |
| B | B_standard_gated_s3_pen0.1 | full | 1.000 | 1.000 | 0.929 | 0.028 | 0.027 |
| B | B_standard_gated_s3_pen0.1 | hard@0.5 | 0.960 | 0.959 | 0.926 | 0.030 | 0.032 |
| B | B_standard_gated_s3_pen0.1 | hard@0.7 | 0.875 | 0.875 | 0.063 | 0.061 | 0.064 |
| B | B_standard_gated_s3_pen0.1 | hard@0.8 | 0.872 | 0.872 | 0.064 | 0.061 | 0.064 |
| B | B_standard_gated_s3_pen0.1 | hard@0.9 | 0.730 | 0.730 | 0.052 | 0.061 | 0.054 |
| B | B_standard_gated_s3_pen0.1 | hard@0.95 | 0.006 | 0.006 | 0.062 | 0.065 | 0.064 |
| B | B_standard_gated_s4_pen0.02 | hard@0.3 | 1.000 | 1.000 | 1.000 | 0.001 | 0.001 |
| B | B_standard_gated_s4_pen0.02 | soft | 1.000 | 1.000 | 0.990 | 0.002 | 0.012 |
| B | B_standard_gated_s4_pen0.02 | full | 1.000 | 1.000 | 1.000 | 0.001 | 0.001 |
| B | B_standard_gated_s4_pen0.02 | hard@0.5 | 0.858 | 0.858 | 0.998 | 0.009 | 0.015 |
| B | B_standard_gated_s4_pen0.02 | hard@0.95 | 0.661 | 0.661 | 0.000 | 0.000 | 0.037 |
| B | B_standard_gated_s4_pen0.02 | hard@0.7 | 0.508 | 0.508 | 0.067 | 0.057 | 0.076 |
| B | B_standard_gated_s4_pen0.02 | hard@0.8 | 0.363 | 0.363 | 0.067 | 0.060 | 0.076 |
| B | B_standard_gated_s4_pen0.02 | hard@0.9 | 0.142 | 0.141 | 0.062 | 0.070 | 0.076 |
| B | B_standard_gated_s4_pen0.05 | hard@0.3 | 1.000 | 1.000 | 0.998 | 0.001 | 0.001 |
| B | B_standard_gated_s4_pen0.05 | soft | 1.000 | 1.000 | 0.942 | 0.004 | 0.003 |
| B | B_standard_gated_s4_pen0.05 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.001 |
| B | B_standard_gated_s4_pen0.05 | hard@0.5 | 0.814 | 0.814 | 0.997 | 0.002 | 0.005 |
| B | B_standard_gated_s4_pen0.05 | hard@0.95 | 0.726 | 0.726 | 0.000 | 0.000 | 0.021 |
| B | B_standard_gated_s4_pen0.05 | hard@0.7 | 0.341 | 0.341 | 0.065 | 0.071 | 0.076 |
| B | B_standard_gated_s4_pen0.05 | hard@0.8 | 0.125 | 0.125 | 0.064 | 0.069 | 0.072 |
| B | B_standard_gated_s4_pen0.05 | hard@0.9 | 0.125 | 0.125 | 0.064 | 0.069 | 0.072 |
| B | B_standard_gated_s4_pen0.1 | soft | 1.000 | 1.000 | 0.916 | 0.005 | 0.003 |
| B | B_standard_gated_s4_pen0.1 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.002 |
| B | B_standard_gated_s4_pen0.1 | hard@0.3 | 0.969 | 0.969 | 0.998 | 0.001 | 0.002 |
| B | B_standard_gated_s4_pen0.1 | hard@0.5 | 0.787 | 0.787 | 0.989 | 0.002 | 0.002 |
| B | B_standard_gated_s4_pen0.1 | hard@0.9 | 0.544 | 0.543 | 0.055 | 0.066 | 0.066 |
| B | B_standard_gated_s4_pen0.1 | hard@0.7 | 0.250 | 0.250 | 0.065 | 0.078 | 0.073 |
| B | B_standard_gated_s4_pen0.1 | hard@0.8 | 0.125 | 0.125 | 0.058 | 0.067 | 0.070 |
| B | B_standard_gated_s4_pen0.1 | hard@0.95 | 0.004 | 0.004 | 0.067 | 0.060 | 0.054 |
| B | B_standard_gated_s5_pen0.02 | soft | 1.000 | 1.000 | 0.897 | 0.008 | 0.011 |
| B | B_standard_gated_s5_pen0.02 | full | 1.000 | 1.000 | 0.995 | 0.000 | 0.001 |
| B | B_standard_gated_s5_pen0.02 | hard@0.3 | 0.875 | 0.875 | 1.000 | 0.001 | 0.001 |
| B | B_standard_gated_s5_pen0.02 | hard@0.5 | 0.710 | 0.710 | 0.999 | 0.003 | 0.017 |
| B | B_standard_gated_s5_pen0.02 | hard@0.7 | 0.563 | 0.563 | 0.067 | 0.068 | 0.067 |
| B | B_standard_gated_s5_pen0.02 | hard@0.8 | 0.552 | 0.552 | 0.067 | 0.067 | 0.061 |
| B | B_standard_gated_s5_pen0.02 | hard@0.9 | 0.402 | 0.402 | 0.068 | 0.059 | 0.066 |
| B | B_standard_gated_s5_pen0.02 | hard@0.95 | 0.183 | 0.183 | 0.070 | 0.068 | 0.058 |
| B | B_standard_gated_s5_pen0.05 | soft | 1.000 | 1.000 | 0.927 | 0.008 | 0.005 |
| B | B_standard_gated_s5_pen0.05 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.002 |
| B | B_standard_gated_s5_pen0.05 | hard@0.3 | 0.791 | 0.791 | 0.998 | 0.001 | 0.001 |
| B | B_standard_gated_s5_pen0.05 | hard@0.5 | 0.708 | 0.708 | 0.988 | 0.001 | 0.002 |
| B | B_standard_gated_s5_pen0.05 | hard@0.7 | 0.329 | 0.329 | 0.075 | 0.066 | 0.072 |
| B | B_standard_gated_s5_pen0.05 | hard@0.9 | 0.245 | 0.245 | 0.070 | 0.065 | 0.059 |
| B | B_standard_gated_s5_pen0.05 | hard@0.8 | 0.216 | 0.216 | 0.070 | 0.065 | 0.065 |
| B | B_standard_gated_s5_pen0.05 | hard@0.95 | 0.132 | 0.132 | 0.062 | 0.059 | 0.069 |
| B | B_standard_gated_s5_pen0.1 | soft | 1.000 | 1.000 | 0.913 | 0.006 | 0.005 |
| B | B_standard_gated_s5_pen0.1 | full | 1.000 | 1.000 | 0.998 | 0.002 | 0.002 |
| B | B_standard_gated_s5_pen0.1 | hard@0.3 | 0.739 | 0.739 | 0.999 | 0.001 | 0.001 |
| B | B_standard_gated_s5_pen0.1 | hard@0.5 | 0.687 | 0.687 | 0.933 | 0.001 | 0.001 |
| B | B_standard_gated_s5_pen0.1 | hard@0.7 | 0.268 | 0.268 | 0.067 | 0.062 | 0.051 |
| B | B_standard_gated_s5_pen0.1 | hard@0.8 | 0.250 | 0.250 | 0.067 | 0.062 | 0.069 |
| B | B_standard_gated_s5_pen0.1 | hard@0.9 | 0.250 | 0.250 | 0.067 | 0.062 | 0.059 |
| B | B_standard_gated_s5_pen0.1 | hard@0.95 | 0.075 | 0.075 | 0.000 | 0.014 | 0.056 |
| B | B_standard_gated_s6_pen0.02 | soft | 1.000 | 1.000 | 0.063 | 0.060 | 0.063 |
| B | B_standard_gated_s6_pen0.02 | full | 1.000 | 1.000 | 0.454 | 0.051 | 0.048 |
| B | B_standard_gated_s6_pen0.02 | hard@0.3 | 0.686 | 0.686 | 0.060 | 0.059 | 0.059 |
| B | B_standard_gated_s6_pen0.02 | hard@0.5 | 0.500 | 0.500 | 0.066 | 0.067 | 0.070 |
| B | B_standard_gated_s6_pen0.02 | hard@0.7 | 0.500 | 0.500 | 0.060 | 0.067 | 0.070 |
| B | B_standard_gated_s6_pen0.02 | hard@0.8 | 0.500 | 0.500 | 0.060 | 0.067 | 0.071 |
| B | B_standard_gated_s6_pen0.02 | hard@0.9 | 0.375 | 0.375 | 0.060 | 0.067 | 0.070 |
| B | B_standard_gated_s6_pen0.02 | hard@0.95 | 0.375 | 0.375 | 0.060 | 0.067 | 0.070 |
| B | B_standard_gated_s6_pen0.05 | soft | 1.000 | 1.000 | 0.810 | 0.048 | 0.045 |
| B | B_standard_gated_s6_pen0.05 | full | 1.000 | 1.000 | 0.959 | 0.013 | 0.018 |
| B | B_standard_gated_s6_pen0.05 | hard@0.3 | 0.875 | 0.875 | 0.959 | 0.015 | 0.020 |
| B | B_standard_gated_s6_pen0.05 | hard@0.7 | 0.750 | 0.750 | 0.067 | 0.066 | 0.067 |
| B | B_standard_gated_s6_pen0.05 | hard@0.8 | 0.750 | 0.750 | 0.067 | 0.066 | 0.067 |
| B | B_standard_gated_s6_pen0.05 | hard@0.9 | 0.750 | 0.750 | 0.067 | 0.066 | 0.067 |
| B | B_standard_gated_s6_pen0.05 | hard@0.5 | 0.563 | 0.563 | 0.899 | 0.060 | 0.052 |
| B | B_standard_gated_s6_pen0.05 | hard@0.95 | 0.452 | 0.452 | 0.067 | 0.068 | 0.064 |
| B | B_standard_gated_s6_pen0.1 | soft | 1.000 | 1.000 | 0.840 | 0.031 | 0.046 |
| B | B_standard_gated_s6_pen0.1 | full | 1.000 | 1.000 | 0.959 | 0.016 | 0.017 |
| B | B_standard_gated_s6_pen0.1 | hard@0.3 | 0.750 | 0.750 | 0.965 | 0.014 | 0.015 |
| B | B_standard_gated_s6_pen0.1 | hard@0.9 | 0.611 | 0.611 | 0.041 | 0.000 | 0.016 |
| B | B_standard_gated_s6_pen0.1 | hard@0.5 | 0.466 | 0.465 | 0.761 | 0.074 | 0.073 |
| B | B_standard_gated_s6_pen0.1 | hard@0.95 | 0.348 | 0.348 | 0.000 | 0.017 | 0.061 |
| B | B_standard_gated_s6_pen0.1 | hard@0.7 | 0.125 | 0.125 | 0.065 | 0.072 | 0.074 |
| B | B_standard_gated_s6_pen0.1 | hard@0.8 | 0.125 | 0.125 | 0.065 | 0.072 | 0.075 |
| B | B_standard_gated_s7_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.994 | 0.003 | 0.004 |
| B | B_standard_gated_s7_pen0.02 | soft | 1.000 | 1.000 | 0.913 | 0.021 | 0.019 |
| B | B_standard_gated_s7_pen0.02 | full | 1.000 | 1.000 | 0.994 | 0.003 | 0.004 |
| B | B_standard_gated_s7_pen0.02 | hard@0.5 | 0.853 | 0.853 | 0.992 | 0.059 | 0.073 |
| B | B_standard_gated_s7_pen0.02 | hard@0.8 | 0.750 | 0.750 | 0.057 | 0.053 | 0.050 |
| B | B_standard_gated_s7_pen0.02 | hard@0.9 | 0.750 | 0.750 | 0.057 | 0.053 | 0.050 |
| B | B_standard_gated_s7_pen0.02 | hard@0.7 | 0.716 | 0.716 | 0.061 | 0.053 | 0.050 |
| B | B_standard_gated_s7_pen0.02 | hard@0.95 | 0.125 | 0.125 | 0.060 | 0.067 | 0.070 |
| B | B_standard_gated_s7_pen0.05 | soft | 1.000 | 1.000 | 0.901 | 0.026 | 0.020 |
| B | B_standard_gated_s7_pen0.05 | full | 1.000 | 1.000 | 0.992 | 0.004 | 0.007 |
| B | B_standard_gated_s7_pen0.05 | hard@0.3 | 0.876 | 0.876 | 0.993 | 0.004 | 0.008 |
| B | B_standard_gated_s7_pen0.05 | hard@0.5 | 0.849 | 0.849 | 0.965 | 0.070 | 0.068 |
| B | B_standard_gated_s7_pen0.05 | hard@0.8 | 0.587 | 0.587 | 0.048 | 0.060 | 0.052 |
| B | B_standard_gated_s7_pen0.05 | hard@0.7 | 0.580 | 0.580 | 0.054 | 0.045 | 0.044 |
| B | B_standard_gated_s7_pen0.05 | hard@0.9 | 0.403 | 0.403 | 0.059 | 0.063 | 0.056 |
| B | B_standard_gated_s7_pen0.05 | hard@0.95 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| B | B_standard_gated_s7_pen0.1 | soft | 1.000 | 1.000 | 0.908 | 0.014 | 0.017 |
| B | B_standard_gated_s7_pen0.1 | full | 1.000 | 1.000 | 0.989 | 0.005 | 0.008 |
| B | B_standard_gated_s7_pen0.1 | hard@0.3 | 0.881 | 0.880 | 0.991 | 0.002 | 0.006 |
| B | B_standard_gated_s7_pen0.1 | hard@0.5 | 0.782 | 0.782 | 0.982 | 0.024 | 0.029 |
| B | B_standard_gated_s7_pen0.1 | hard@0.9 | 0.511 | 0.511 | 0.049 | 0.067 | 0.070 |
| B | B_standard_gated_s7_pen0.1 | hard@0.7 | 0.279 | 0.279 | 0.068 | 0.057 | 0.065 |
| B | B_standard_gated_s7_pen0.1 | hard@0.8 | 0.127 | 0.127 | 0.065 | 0.056 | 0.064 |
| B | B_standard_gated_s7_pen0.1 | hard@0.95 | 0.048 | 0.048 | 0.061 | 0.058 | 0.061 |
| B | B_standard_gated_s8_pen0.02 | soft | 1.000 | 1.000 | 0.910 | 0.018 | 0.012 |
| B | B_standard_gated_s8_pen0.02 | full | 1.000 | 1.000 | 0.998 | 0.002 | 0.004 |
| B | B_standard_gated_s8_pen0.02 | hard@0.3 | 0.961 | 0.961 | 0.998 | 0.002 | 0.004 |
| B | B_standard_gated_s8_pen0.02 | hard@0.5 | 0.809 | 0.808 | 0.982 | 0.064 | 0.051 |
| B | B_standard_gated_s8_pen0.02 | hard@0.8 | 0.718 | 0.717 | 0.069 | 0.068 | 0.067 |
| B | B_standard_gated_s8_pen0.02 | hard@0.7 | 0.693 | 0.693 | 0.069 | 0.068 | 0.071 |
| B | B_standard_gated_s8_pen0.02 | hard@0.9 | 0.692 | 0.692 | 0.069 | 0.059 | 0.065 |
| B | B_standard_gated_s8_pen0.02 | hard@0.95 | 0.360 | 0.360 | 0.070 | 0.063 | 0.064 |
| B | B_standard_gated_s8_pen0.05 | soft | 1.000 | 1.000 | 0.826 | 0.009 | 0.013 |
| B | B_standard_gated_s8_pen0.05 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.003 |
| B | B_standard_gated_s8_pen0.05 | hard@0.3 | 0.932 | 0.932 | 0.998 | 0.001 | 0.002 |
| B | B_standard_gated_s8_pen0.05 | hard@0.8 | 0.630 | 0.629 | 0.061 | 0.067 | 0.057 |
| B | B_standard_gated_s8_pen0.05 | hard@0.7 | 0.623 | 0.623 | 0.060 | 0.070 | 0.060 |
| B | B_standard_gated_s8_pen0.05 | hard@0.5 | 0.560 | 0.560 | 0.996 | 0.002 | 0.049 |
| B | B_standard_gated_s8_pen0.05 | hard@0.9 | 0.238 | 0.238 | 0.062 | 0.067 | 0.054 |
| B | B_standard_gated_s8_pen0.05 | hard@0.95 | 0.014 | 0.014 | 0.063 | 0.056 | 0.066 |
| B | B_standard_gated_s8_pen0.1 | soft | 1.000 | 1.000 | 0.917 | 0.003 | 0.008 |
| B | B_standard_gated_s8_pen0.1 | full | 1.000 | 1.000 | 0.887 | 0.003 | 0.003 |
| B | B_standard_gated_s8_pen0.1 | hard@0.3 | 0.820 | 0.820 | 0.998 | 0.000 | 0.002 |
| B | B_standard_gated_s8_pen0.1 | hard@0.8 | 0.637 | 0.636 | 0.066 | 0.056 | 0.064 |
| B | B_standard_gated_s8_pen0.1 | hard@0.5 | 0.555 | 0.554 | 0.997 | 0.023 | 0.059 |
| B | B_standard_gated_s8_pen0.1 | hard@0.9 | 0.555 | 0.554 | 0.064 | 0.060 | 0.058 |
| B | B_standard_gated_s8_pen0.1 | hard@0.7 | 0.394 | 0.394 | 0.064 | 0.056 | 0.062 |
| B | B_standard_gated_s8_pen0.1 | hard@0.95 | 0.011 | 0.011 | 0.060 | 0.067 | 0.070 |
| B | B_standard_gated_s9_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.996 | 0.001 | 0.001 |
| B | B_standard_gated_s9_pen0.02 | soft | 1.000 | 1.000 | 0.979 | 0.001 | 0.009 |
| B | B_standard_gated_s9_pen0.02 | full | 1.000 | 1.000 | 0.996 | 0.001 | 0.001 |
| B | B_standard_gated_s9_pen0.02 | hard@0.5 | 0.569 | 0.569 | 0.996 | 0.061 | 0.063 |
| B | B_standard_gated_s9_pen0.02 | hard@0.7 | 0.483 | 0.482 | 0.059 | 0.070 | 0.068 |
| B | B_standard_gated_s9_pen0.02 | hard@0.9 | 0.293 | 0.293 | 0.063 | 0.061 | 0.065 |
| B | B_standard_gated_s9_pen0.02 | hard@0.8 | 0.271 | 0.271 | 0.062 | 0.072 | 0.069 |
| B | B_standard_gated_s9_pen0.02 | hard@0.95 | 0.058 | 0.058 | 0.053 | 0.052 | 0.057 |
| B | B_standard_gated_s9_pen0.05 | soft | 1.000 | 1.000 | 0.345 | 0.032 | 0.005 |
| B | B_standard_gated_s9_pen0.05 | full | 1.000 | 1.000 | 0.990 | 0.001 | 0.003 |
| B | B_standard_gated_s9_pen0.05 | hard@0.3 | 0.659 | 0.659 | 0.304 | 0.045 | 0.003 |
| B | B_standard_gated_s9_pen0.05 | hard@0.5 | 0.248 | 0.247 | 0.172 | 0.067 | 0.064 |
| B | B_standard_gated_s9_pen0.05 | hard@0.7 | 0.125 | 0.125 | 0.065 | 0.071 | 0.076 |
| B | B_standard_gated_s9_pen0.05 | hard@0.8 | 0.125 | 0.125 | 0.065 | 0.071 | 0.076 |
| B | B_standard_gated_s9_pen0.05 | hard@0.9 | 0.125 | 0.125 | 0.065 | 0.064 | 0.067 |
| B | B_standard_gated_s9_pen0.05 | hard@0.95 | 0.043 | 0.043 | 0.065 | 0.066 | 0.069 |
| B | B_standard_gated_s9_pen0.1 | hard@0.3 | 1.000 | 1.000 | 0.996 | 0.001 | 0.001 |
| B | B_standard_gated_s9_pen0.1 | soft | 1.000 | 1.000 | 0.935 | 0.005 | 0.013 |
| B | B_standard_gated_s9_pen0.1 | full | 1.000 | 1.000 | 0.996 | 0.001 | 0.001 |
| B | B_standard_gated_s9_pen0.1 | hard@0.5 | 0.278 | 0.278 | 0.148 | 0.065 | 0.053 |
| B | B_standard_gated_s9_pen0.1 | hard@0.95 | 0.233 | 0.233 | 0.059 | 0.060 | 0.070 |
| B | B_standard_gated_s9_pen0.1 | hard@0.9 | 0.156 | 0.156 | 0.069 | 0.064 | 0.075 |
| B | B_standard_gated_s9_pen0.1 | hard@0.7 | 0.125 | 0.125 | 0.069 | 0.063 | 0.069 |
| B | B_standard_gated_s9_pen0.1 | hard@0.8 | 0.125 | 0.125 | 0.069 | 0.063 | 0.067 |
| C | C_mhc_s0 | full | 1.000 | 1.000 | 0.958 | 0.015 | 0.020 |
| C | C_mhc_s1 | full | 1.000 | 1.000 | 0.964 | 0.010 | 0.010 |
| C | C_mhc_s2 | full | 1.000 | 1.000 | 0.995 | 0.002 | 0.004 |
| C | C_mhc_s3 | full | 1.000 | 1.000 | 0.889 | 0.036 | 0.036 |
| C | C_mhc_s4 | full | 1.000 | 1.000 | 0.958 | 0.021 | 0.012 |
| C | C_mhc_s5 | full | 1.000 | 1.000 | 0.926 | 0.025 | 0.024 |
| C | C_mhc_s6 | full | 1.000 | 1.000 | 0.910 | 0.026 | 0.032 |
| C | C_mhc_s7 | full | 1.000 | 1.000 | 0.949 | 0.021 | 0.020 |
| C | C_mhc_s8 | full | 1.000 | 1.000 | 0.898 | 0.035 | 0.036 |
| C | C_mhc_s9 | full | 1.000 | 1.000 | 0.929 | 0.035 | 0.033 |
| C+fixed | C_mhc_s0 | fixed-skip[7] | 0.878 | 0.875 | 0.261 | 0.043 | 0.038 |
| C+fixed | C_mhc_s0 | fixed-skip[6,7] | 0.756 | 0.750 | 0.262 | 0.045 | 0.033 |
| C+fixed | C_mhc_s0 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.126 | 0.057 | 0.042 |
| C+fixed | C_mhc_s0 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.091 | 0.055 | 0.049 |
| C+fixed | C_mhc_s1 | fixed-skip[7] | 0.878 | 0.875 | 0.168 | 0.079 | 0.084 |
| C+fixed | C_mhc_s1 | fixed-skip[6,7] | 0.756 | 0.750 | 0.073 | 0.088 | 0.088 |
| C+fixed | C_mhc_s1 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.073 | 0.084 | 0.087 |
| C+fixed | C_mhc_s1 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.094 | 0.074 | 0.072 |
| C+fixed | C_mhc_s2 | fixed-skip[7] | 0.878 | 0.875 | 0.499 | 0.006 | 0.005 |
| C+fixed | C_mhc_s2 | fixed-skip[6,7] | 0.756 | 0.750 | 0.056 | 0.085 | 0.073 |
| C+fixed | C_mhc_s2 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.054 | 0.080 | 0.071 |
| C+fixed | C_mhc_s2 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.056 | 0.074 | 0.065 |
| C+fixed | C_mhc_s3 | fixed-skip[7] | 0.878 | 0.875 | 0.526 | 0.037 | 0.035 |
| C+fixed | C_mhc_s3 | fixed-skip[6,7] | 0.756 | 0.750 | 0.091 | 0.082 | 0.096 |
| C+fixed | C_mhc_s3 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.097 | 0.075 | 0.087 |
| C+fixed | C_mhc_s3 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.086 | 0.074 | 0.077 |
| C+fixed | C_mhc_s4 | fixed-skip[7] | 0.878 | 0.875 | 0.476 | 0.015 | 0.014 |
| C+fixed | C_mhc_s4 | fixed-skip[6,7] | 0.756 | 0.750 | 0.103 | 0.070 | 0.059 |
| C+fixed | C_mhc_s4 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.063 | 0.069 | 0.064 |
| C+fixed | C_mhc_s4 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.059 | 0.071 | 0.066 |
| C+fixed | C_mhc_s5 | fixed-skip[7] | 0.878 | 0.875 | 0.314 | 0.059 | 0.055 |
| C+fixed | C_mhc_s5 | fixed-skip[6,7] | 0.756 | 0.750 | 0.168 | 0.068 | 0.068 |
| C+fixed | C_mhc_s5 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.238 | 0.071 | 0.065 |
| C+fixed | C_mhc_s5 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.049 | 0.072 | 0.065 |
| C+fixed | C_mhc_s6 | fixed-skip[7] | 0.878 | 0.875 | 0.292 | 0.082 | 0.087 |
| C+fixed | C_mhc_s6 | fixed-skip[6,7] | 0.756 | 0.750 | 0.287 | 0.067 | 0.072 |
| C+fixed | C_mhc_s6 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.069 | 0.067 | 0.074 |
| C+fixed | C_mhc_s6 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.069 | 0.067 | 0.073 |
| C+fixed | C_mhc_s7 | fixed-skip[7] | 0.878 | 0.875 | 0.518 | 0.081 | 0.081 |
| C+fixed | C_mhc_s7 | fixed-skip[6,7] | 0.756 | 0.750 | 0.253 | 0.058 | 0.055 |
| C+fixed | C_mhc_s7 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.072 | 0.075 | 0.063 |
| C+fixed | C_mhc_s7 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.060 | 0.073 | 0.060 |
| C+fixed | C_mhc_s8 | fixed-skip[7] | 0.878 | 0.875 | 0.309 | 0.082 | 0.075 |
| C+fixed | C_mhc_s8 | fixed-skip[6,7] | 0.756 | 0.750 | 0.285 | 0.072 | 0.067 |
| C+fixed | C_mhc_s8 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.077 | 0.075 | 0.082 |
| C+fixed | C_mhc_s8 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.072 | 0.066 | 0.078 |
| C+fixed | C_mhc_s9 | fixed-skip[7] | 0.878 | 0.875 | 0.325 | 0.010 | 0.013 |
| C+fixed | C_mhc_s9 | fixed-skip[6,7] | 0.756 | 0.750 | 0.172 | 0.068 | 0.054 |
| C+fixed | C_mhc_s9 | fixed-skip[5,6,7] | 0.635 | 0.625 | 0.112 | 0.069 | 0.058 |
| C+fixed | C_mhc_s9 | fixed-skip[4,5,6,7] | 0.513 | 0.500 | 0.081 | 0.073 | 0.067 |
| C+random | C_mhc_s0 | random@0.75 | 0.756 | 0.750 | 0.315 | 0.053 | 0.056 |
| C+random | C_mhc_s0 | random@0.5 | 0.511 | 0.498 | 0.114 | 0.067 | 0.060 |
| C+random | C_mhc_s0 | random@0.25 | 0.269 | 0.249 | 0.064 | 0.059 | 0.059 |
| C+random | C_mhc_s1 | random@0.75 | 0.756 | 0.750 | 0.289 | 0.048 | 0.055 |
| C+random | C_mhc_s1 | random@0.5 | 0.511 | 0.498 | 0.097 | 0.056 | 0.063 |
| C+random | C_mhc_s1 | random@0.25 | 0.269 | 0.249 | 0.059 | 0.055 | 0.056 |
| C+random | C_mhc_s2 | random@0.75 | 0.756 | 0.750 | 0.357 | 0.042 | 0.047 |
| C+random | C_mhc_s2 | random@0.5 | 0.511 | 0.498 | 0.114 | 0.059 | 0.062 |
| C+random | C_mhc_s2 | random@0.25 | 0.269 | 0.249 | 0.059 | 0.057 | 0.060 |
| C+random | C_mhc_s3 | random@0.75 | 0.756 | 0.750 | 0.268 | 0.061 | 0.059 |
| C+random | C_mhc_s3 | random@0.5 | 0.511 | 0.498 | 0.095 | 0.059 | 0.058 |
| C+random | C_mhc_s3 | random@0.25 | 0.269 | 0.249 | 0.061 | 0.062 | 0.059 |
| C+random | C_mhc_s4 | random@0.75 | 0.756 | 0.750 | 0.318 | 0.046 | 0.044 |
| C+random | C_mhc_s4 | random@0.5 | 0.511 | 0.498 | 0.109 | 0.062 | 0.059 |
| C+random | C_mhc_s4 | random@0.25 | 0.269 | 0.249 | 0.064 | 0.058 | 0.057 |
| C+random | C_mhc_s5 | random@0.75 | 0.756 | 0.750 | 0.283 | 0.057 | 0.054 |
| C+random | C_mhc_s5 | random@0.5 | 0.511 | 0.498 | 0.104 | 0.062 | 0.055 |
| C+random | C_mhc_s5 | random@0.25 | 0.269 | 0.249 | 0.063 | 0.056 | 0.053 |
| C+random | C_mhc_s6 | random@0.75 | 0.756 | 0.750 | 0.312 | 0.060 | 0.055 |
| C+random | C_mhc_s6 | random@0.5 | 0.511 | 0.498 | 0.103 | 0.060 | 0.060 |
| C+random | C_mhc_s6 | random@0.25 | 0.269 | 0.249 | 0.063 | 0.059 | 0.057 |
| C+random | C_mhc_s7 | random@0.75 | 0.756 | 0.750 | 0.316 | 0.061 | 0.060 |
| C+random | C_mhc_s7 | random@0.5 | 0.511 | 0.498 | 0.108 | 0.063 | 0.061 |
| C+random | C_mhc_s7 | random@0.25 | 0.269 | 0.249 | 0.068 | 0.056 | 0.056 |
| C+random | C_mhc_s8 | random@0.75 | 0.756 | 0.750 | 0.312 | 0.056 | 0.058 |
| C+random | C_mhc_s8 | random@0.5 | 0.511 | 0.498 | 0.115 | 0.055 | 0.058 |
| C+random | C_mhc_s8 | random@0.25 | 0.269 | 0.249 | 0.059 | 0.051 | 0.057 |
| C+random | C_mhc_s9 | random@0.75 | 0.756 | 0.750 | 0.327 | 0.053 | 0.054 |
| C+random | C_mhc_s9 | random@0.5 | 0.511 | 0.498 | 0.115 | 0.057 | 0.056 |
| C+random | C_mhc_s9 | random@0.25 | 0.269 | 0.249 | 0.049 | 0.056 | 0.056 |
| D | D_mhc_gated_s0_pen0.02 | soft | 1.000 | 1.000 | 0.958 | 0.040 | 0.044 |
| D | D_mhc_gated_s0_pen0.02 | full | 1.000 | 1.000 | 0.985 | 0.005 | 0.009 |
| D | D_mhc_gated_s0_pen0.02 | hard@0.3 | 0.902 | 0.899 | 0.985 | 0.016 | 0.072 |
| D | D_mhc_gated_s0_pen0.02 | hard@0.5 | 0.756 | 0.750 | 0.985 | 0.070 | 0.066 |
| D | D_mhc_gated_s0_pen0.02 | hard@0.9 | 0.214 | 0.193 | 0.064 | 0.063 | 0.061 |
| D | D_mhc_gated_s0_pen0.02 | hard@0.7 | 0.180 | 0.159 | 0.066 | 0.063 | 0.065 |
| D | D_mhc_gated_s0_pen0.02 | hard@0.8 | 0.148 | 0.125 | 0.069 | 0.063 | 0.065 |
| D | D_mhc_gated_s0_pen0.02 | hard@0.95 | 0.035 | 0.010 | 0.060 | 0.066 | 0.064 |
| D | D_mhc_gated_s0_pen0.05 | soft | 1.000 | 1.000 | 0.952 | 0.056 | 0.055 |
| D | D_mhc_gated_s0_pen0.05 | full | 1.000 | 1.000 | 0.984 | 0.007 | 0.007 |
| D | D_mhc_gated_s0_pen0.05 | hard@0.3 | 0.894 | 0.891 | 0.984 | 0.047 | 0.069 |
| D | D_mhc_gated_s0_pen0.05 | hard@0.5 | 0.733 | 0.726 | 0.984 | 0.062 | 0.059 |
| D | D_mhc_gated_s0_pen0.05 | hard@0.7 | 0.518 | 0.505 | 0.079 | 0.037 | 0.054 |
| D | D_mhc_gated_s0_pen0.05 | hard@0.8 | 0.345 | 0.328 | 0.059 | 0.068 | 0.062 |
| D | D_mhc_gated_s0_pen0.05 | hard@0.9 | 0.123 | 0.099 | 0.062 | 0.061 | 0.066 |
| D | D_mhc_gated_s0_pen0.05 | hard@0.95 | 0.026 | 0.000 | 0.058 | 0.066 | 0.064 |
| D | D_mhc_gated_s0_pen0.1 | soft | 1.000 | 1.000 | 0.951 | 0.015 | 0.051 |
| D | D_mhc_gated_s0_pen0.1 | full | 1.000 | 1.000 | 0.994 | 0.006 | 0.009 |
| D | D_mhc_gated_s0_pen0.1 | hard@0.3 | 0.888 | 0.885 | 0.994 | 0.006 | 0.026 |
| D | D_mhc_gated_s0_pen0.1 | hard@0.5 | 0.603 | 0.593 | 0.992 | 0.043 | 0.060 |
| D | D_mhc_gated_s0_pen0.1 | hard@0.7 | 0.458 | 0.444 | 0.026 | 0.046 | 0.066 |
| D | D_mhc_gated_s0_pen0.1 | hard@0.8 | 0.323 | 0.305 | 0.004 | 0.024 | 0.060 |
| D | D_mhc_gated_s0_pen0.1 | hard@0.9 | 0.291 | 0.272 | 0.044 | 0.035 | 0.045 |
| D | D_mhc_gated_s0_pen0.1 | hard@0.95 | 0.194 | 0.172 | 0.066 | 0.069 | 0.056 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.998 | 0.001 | 0.001 |
| D | D_mhc_gated_s1_pen0.02 | soft | 1.000 | 1.000 | 0.996 | 0.001 | 0.001 |
| D | D_mhc_gated_s1_pen0.02 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.001 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.5 | 0.853 | 0.849 | 0.982 | 0.012 | 0.016 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.7 | 0.669 | 0.660 | 0.060 | 0.053 | 0.057 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.8 | 0.399 | 0.383 | 0.057 | 0.049 | 0.049 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.9 | 0.293 | 0.274 | 0.054 | 0.049 | 0.056 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.95 | 0.060 | 0.035 | 0.060 | 0.058 | 0.057 |
| D | D_mhc_gated_s1_pen0.05 | soft | 1.000 | 1.000 | 0.997 | 0.001 | 0.003 |
| D | D_mhc_gated_s1_pen0.05 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.001 |
| D | D_mhc_gated_s1_pen0.05 | hard@0.3 | 0.904 | 0.901 | 0.998 | 0.001 | 0.002 |
| D | D_mhc_gated_s1_pen0.05 | hard@0.8 | 0.860 | 0.856 | 0.061 | 0.066 | 0.070 |
| D | D_mhc_gated_s1_pen0.05 | hard@0.9 | 0.742 | 0.735 | 0.056 | 0.070 | 0.070 |
| D | D_mhc_gated_s1_pen0.05 | hard@0.5 | 0.722 | 0.714 | 0.997 | 0.060 | 0.061 |
| D | D_mhc_gated_s1_pen0.05 | hard@0.7 | 0.711 | 0.703 | 0.063 | 0.069 | 0.053 |
| D | D_mhc_gated_s1_pen0.05 | hard@0.95 | 0.095 | 0.071 | 0.061 | 0.058 | 0.057 |
| D | D_mhc_gated_s1_pen0.1 | soft | 1.000 | 1.000 | 0.059 | 0.063 | 0.049 |
| D | D_mhc_gated_s1_pen0.1 | full | 1.000 | 1.000 | 0.580 | 0.041 | 0.030 |
| D | D_mhc_gated_s1_pen0.1 | hard@0.3 | 0.659 | 0.650 | 0.052 | 0.053 | 0.043 |
| D | D_mhc_gated_s1_pen0.1 | hard@0.5 | 0.633 | 0.623 | 0.052 | 0.052 | 0.043 |
| D | D_mhc_gated_s1_pen0.1 | hard@0.9 | 0.286 | 0.267 | 0.062 | 0.055 | 0.056 |
| D | D_mhc_gated_s1_pen0.1 | hard@0.7 | 0.191 | 0.169 | 0.042 | 0.045 | 0.052 |
| D | D_mhc_gated_s1_pen0.1 | hard@0.8 | 0.149 | 0.126 | 0.035 | 0.041 | 0.044 |
| D | D_mhc_gated_s1_pen0.1 | hard@0.95 | 0.026 | 0.000 | 0.058 | 0.058 | 0.057 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.996 | 0.006 | 0.004 |
| D | D_mhc_gated_s2_pen0.02 | soft | 1.000 | 1.000 | 0.974 | 0.006 | 0.004 |
| D | D_mhc_gated_s2_pen0.02 | full | 1.000 | 1.000 | 0.996 | 0.006 | 0.004 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.5 | 0.896 | 0.893 | 0.996 | 0.008 | 0.033 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.7 | 0.569 | 0.558 | 0.064 | 0.062 | 0.065 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.8 | 0.425 | 0.410 | 0.062 | 0.054 | 0.071 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.9 | 0.126 | 0.103 | 0.060 | 0.071 | 0.075 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.95 | 0.026 | 0.000 | 0.062 | 0.063 | 0.055 |
| D | D_mhc_gated_s2_pen0.05 | hard@0.3 | 1.000 | 1.000 | 0.995 | 0.006 | 0.003 |
| D | D_mhc_gated_s2_pen0.05 | soft | 1.000 | 1.000 | 0.988 | 0.004 | 0.009 |
| D | D_mhc_gated_s2_pen0.05 | full | 1.000 | 1.000 | 0.995 | 0.006 | 0.003 |
| D | D_mhc_gated_s2_pen0.05 | hard@0.5 | 0.640 | 0.631 | 0.990 | 0.039 | 0.040 |
| D | D_mhc_gated_s2_pen0.05 | hard@0.7 | 0.223 | 0.203 | 0.064 | 0.061 | 0.068 |
| D | D_mhc_gated_s2_pen0.05 | hard@0.8 | 0.222 | 0.202 | 0.064 | 0.064 | 0.068 |
| D | D_mhc_gated_s2_pen0.05 | hard@0.9 | 0.094 | 0.070 | 0.065 | 0.060 | 0.068 |
| D | D_mhc_gated_s2_pen0.05 | hard@0.95 | 0.048 | 0.023 | 0.065 | 0.058 | 0.066 |
| D | D_mhc_gated_s2_pen0.1 | soft | 1.000 | 1.000 | 0.970 | 0.005 | 0.006 |
| D | D_mhc_gated_s2_pen0.1 | full | 1.000 | 1.000 | 0.996 | 0.004 | 0.003 |
| D | D_mhc_gated_s2_pen0.1 | hard@0.3 | 0.995 | 0.995 | 0.996 | 0.004 | 0.003 |
| D | D_mhc_gated_s2_pen0.1 | hard@0.8 | 0.638 | 0.629 | 0.063 | 0.065 | 0.066 |
| D | D_mhc_gated_s2_pen0.1 | hard@0.7 | 0.613 | 0.602 | 0.064 | 0.066 | 0.063 |
| D | D_mhc_gated_s2_pen0.1 | hard@0.5 | 0.524 | 0.511 | 0.988 | 0.059 | 0.023 |
| D | D_mhc_gated_s2_pen0.1 | hard@0.9 | 0.083 | 0.059 | 0.065 | 0.056 | 0.057 |
| D | D_mhc_gated_s2_pen0.1 | hard@0.95 | 0.026 | 0.000 | 0.065 | 0.058 | 0.061 |
| D | D_mhc_gated_s3_pen0.02 | soft | 1.000 | 1.000 | 0.980 | 0.006 | 0.019 |
| D | D_mhc_gated_s3_pen0.02 | full | 1.000 | 1.000 | 0.988 | 0.004 | 0.004 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.988 | 0.004 | 0.004 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.5 | 0.725 | 0.718 | 0.986 | 0.043 | 0.074 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.9 | 0.593 | 0.582 | 0.066 | 0.064 | 0.067 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.7 | 0.543 | 0.531 | 0.058 | 0.062 | 0.059 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.8 | 0.527 | 0.514 | 0.070 | 0.065 | 0.066 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.95 | 0.026 | 0.000 | 0.058 | 0.067 | 0.070 |
| D | D_mhc_gated_s3_pen0.05 | soft | 1.000 | 1.000 | 0.970 | 0.007 | 0.051 |
| D | D_mhc_gated_s3_pen0.05 | full | 1.000 | 1.000 | 0.987 | 0.004 | 0.005 |
| D | D_mhc_gated_s3_pen0.05 | hard@0.3 | 0.879 | 0.876 | 0.987 | 0.004 | 0.049 |
| D | D_mhc_gated_s3_pen0.05 | hard@0.5 | 0.515 | 0.502 | 0.978 | 0.070 | 0.075 |
| D | D_mhc_gated_s3_pen0.05 | hard@0.9 | 0.378 | 0.362 | 0.054 | 0.065 | 0.071 |
| D | D_mhc_gated_s3_pen0.05 | hard@0.8 | 0.259 | 0.239 | 0.069 | 0.068 | 0.064 |
| D | D_mhc_gated_s3_pen0.05 | hard@0.7 | 0.253 | 0.234 | 0.069 | 0.069 | 0.073 |
| D | D_mhc_gated_s3_pen0.05 | hard@0.95 | 0.026 | 0.000 | 0.058 | 0.066 | 0.064 |
| D | D_mhc_gated_s3_pen0.1 | soft | 1.000 | 1.000 | 0.823 | 0.045 | 0.075 |
| D | D_mhc_gated_s3_pen0.1 | full | 1.000 | 1.000 | 0.986 | 0.005 | 0.005 |
| D | D_mhc_gated_s3_pen0.1 | hard@0.3 | 0.813 | 0.808 | 0.984 | 0.005 | 0.058 |
| D | D_mhc_gated_s3_pen0.1 | hard@0.7 | 0.556 | 0.544 | 0.058 | 0.067 | 0.067 |
| D | D_mhc_gated_s3_pen0.1 | hard@0.5 | 0.493 | 0.479 | 0.804 | 0.065 | 0.077 |
| D | D_mhc_gated_s3_pen0.1 | hard@0.8 | 0.381 | 0.365 | 0.062 | 0.063 | 0.067 |
| D | D_mhc_gated_s3_pen0.1 | hard@0.9 | 0.124 | 0.101 | 0.061 | 0.062 | 0.058 |
| D | D_mhc_gated_s3_pen0.1 | hard@0.95 | 0.026 | 0.000 | 0.065 | 0.062 | 0.058 |
| D | D_mhc_gated_s4_pen0.02 | soft | 1.000 | 1.000 | 0.927 | 0.037 | 0.014 |
| D | D_mhc_gated_s4_pen0.02 | full | 1.000 | 1.000 | 0.962 | 0.014 | 0.009 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.3 | 0.999 | 0.999 | 0.962 | 0.014 | 0.009 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.5 | 0.901 | 0.898 | 0.953 | 0.061 | 0.060 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.8 | 0.757 | 0.750 | 0.067 | 0.066 | 0.061 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.7 | 0.701 | 0.693 | 0.075 | 0.066 | 0.061 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.9 | 0.635 | 0.625 | 0.063 | 0.065 | 0.072 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.95 | 0.181 | 0.159 | 0.064 | 0.059 | 0.067 |
| D | D_mhc_gated_s4_pen0.05 | soft | 1.000 | 1.000 | 0.930 | 0.019 | 0.025 |
| D | D_mhc_gated_s4_pen0.05 | full | 1.000 | 1.000 | 0.964 | 0.013 | 0.018 |
| D | D_mhc_gated_s4_pen0.05 | hard@0.3 | 0.955 | 0.954 | 0.964 | 0.013 | 0.037 |
| D | D_mhc_gated_s4_pen0.05 | hard@0.5 | 0.666 | 0.657 | 0.964 | 0.040 | 0.062 |
| D | D_mhc_gated_s4_pen0.05 | hard@0.7 | 0.258 | 0.239 | 0.067 | 0.072 | 0.073 |
| D | D_mhc_gated_s4_pen0.05 | hard@0.8 | 0.191 | 0.170 | 0.073 | 0.069 | 0.063 |
| D | D_mhc_gated_s4_pen0.05 | hard@0.9 | 0.148 | 0.125 | 0.072 | 0.067 | 0.064 |
| D | D_mhc_gated_s4_pen0.05 | hard@0.95 | 0.026 | 0.000 | 0.064 | 0.059 | 0.061 |
| D | D_mhc_gated_s4_pen0.1 | soft | 1.000 | 1.000 | 0.919 | 0.017 | 0.022 |
| D | D_mhc_gated_s4_pen0.1 | full | 1.000 | 1.000 | 0.964 | 0.017 | 0.017 |
| D | D_mhc_gated_s4_pen0.1 | hard@0.3 | 0.942 | 0.940 | 0.964 | 0.017 | 0.044 |
| D | D_mhc_gated_s4_pen0.1 | hard@0.5 | 0.617 | 0.607 | 0.948 | 0.056 | 0.065 |
| D | D_mhc_gated_s4_pen0.1 | hard@0.7 | 0.258 | 0.239 | 0.064 | 0.071 | 0.074 |
| D | D_mhc_gated_s4_pen0.1 | hard@0.8 | 0.165 | 0.143 | 0.066 | 0.060 | 0.067 |
| D | D_mhc_gated_s4_pen0.1 | hard@0.9 | 0.148 | 0.125 | 0.064 | 0.059 | 0.067 |
| D | D_mhc_gated_s4_pen0.1 | hard@0.95 | 0.039 | 0.013 | 0.064 | 0.059 | 0.060 |
| D | D_mhc_gated_s5_pen0.02 | soft | 1.000 | 1.000 | 0.934 | 0.060 | 0.060 |
| D | D_mhc_gated_s5_pen0.02 | full | 1.000 | 1.000 | 0.956 | 0.015 | 0.017 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.3 | 0.925 | 0.922 | 0.955 | 0.050 | 0.070 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.5 | 0.817 | 0.812 | 0.956 | 0.063 | 0.070 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.7 | 0.625 | 0.615 | 0.073 | 0.063 | 0.070 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.8 | 0.529 | 0.516 | 0.066 | 0.068 | 0.073 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.9 | 0.447 | 0.432 | 0.067 | 0.066 | 0.064 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.95 | 0.251 | 0.232 | 0.065 | 0.060 | 0.066 |
| D | D_mhc_gated_s5_pen0.05 | soft | 1.000 | 1.000 | 0.762 | 0.069 | 0.068 |
| D | D_mhc_gated_s5_pen0.05 | full | 1.000 | 1.000 | 0.943 | 0.024 | 0.022 |
| D | D_mhc_gated_s5_pen0.05 | hard@0.3 | 0.901 | 0.898 | 0.943 | 0.058 | 0.057 |
| D | D_mhc_gated_s5_pen0.05 | hard@0.5 | 0.704 | 0.696 | 0.941 | 0.066 | 0.065 |
| D | D_mhc_gated_s5_pen0.05 | hard@0.7 | 0.369 | 0.353 | 0.068 | 0.059 | 0.067 |
| D | D_mhc_gated_s5_pen0.05 | hard@0.8 | 0.337 | 0.319 | 0.065 | 0.057 | 0.069 |
| D | D_mhc_gated_s5_pen0.05 | hard@0.9 | 0.250 | 0.230 | 0.065 | 0.055 | 0.067 |
| D | D_mhc_gated_s5_pen0.05 | hard@0.95 | 0.037 | 0.011 | 0.063 | 0.068 | 0.060 |
| D | D_mhc_gated_s5_pen0.1 | soft | 1.000 | 1.000 | 0.923 | 0.031 | 0.029 |
| D | D_mhc_gated_s5_pen0.1 | full | 1.000 | 1.000 | 0.945 | 0.018 | 0.021 |
| D | D_mhc_gated_s5_pen0.1 | hard@0.3 | 0.877 | 0.874 | 0.947 | 0.017 | 0.018 |
| D | D_mhc_gated_s5_pen0.1 | hard@0.5 | 0.514 | 0.501 | 0.914 | 0.055 | 0.073 |
| D | D_mhc_gated_s5_pen0.1 | hard@0.8 | 0.269 | 0.250 | 0.061 | 0.055 | 0.066 |
| D | D_mhc_gated_s5_pen0.1 | hard@0.7 | 0.259 | 0.239 | 0.061 | 0.055 | 0.069 |
| D | D_mhc_gated_s5_pen0.1 | hard@0.9 | 0.218 | 0.198 | 0.026 | 0.035 | 0.056 |
| D | D_mhc_gated_s5_pen0.1 | hard@0.95 | 0.026 | 0.000 | 0.066 | 0.063 | 0.058 |
| D | D_mhc_gated_s6_pen0.02 | soft | 1.000 | 1.000 | 0.894 | 0.043 | 0.046 |
| D | D_mhc_gated_s6_pen0.02 | full | 1.000 | 1.000 | 0.929 | 0.023 | 0.032 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.3 | 0.993 | 0.992 | 0.929 | 0.023 | 0.032 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.5 | 0.890 | 0.887 | 0.927 | 0.074 | 0.069 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.7 | 0.631 | 0.621 | 0.061 | 0.073 | 0.066 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.8 | 0.513 | 0.500 | 0.058 | 0.064 | 0.065 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.9 | 0.513 | 0.500 | 0.058 | 0.064 | 0.065 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.95 | 0.191 | 0.170 | 0.057 | 0.061 | 0.059 |
| D | D_mhc_gated_s6_pen0.05 | soft | 1.000 | 1.000 | 0.896 | 0.034 | 0.040 |
| D | D_mhc_gated_s6_pen0.05 | full | 1.000 | 1.000 | 0.935 | 0.026 | 0.028 |
| D | D_mhc_gated_s6_pen0.05 | hard@0.3 | 0.871 | 0.867 | 0.936 | 0.024 | 0.037 |
| D | D_mhc_gated_s6_pen0.05 | hard@0.5 | 0.711 | 0.703 | 0.928 | 0.071 | 0.073 |
| D | D_mhc_gated_s6_pen0.05 | hard@0.8 | 0.513 | 0.500 | 0.061 | 0.056 | 0.066 |
| D | D_mhc_gated_s6_pen0.05 | hard@0.7 | 0.447 | 0.432 | 0.061 | 0.056 | 0.067 |
| D | D_mhc_gated_s6_pen0.05 | hard@0.9 | 0.384 | 0.368 | 0.064 | 0.062 | 0.067 |
| D | D_mhc_gated_s6_pen0.05 | hard@0.95 | 0.026 | 0.000 | 0.058 | 0.058 | 0.057 |
| D | D_mhc_gated_s6_pen0.1 | soft | 1.000 | 1.000 | 0.890 | 0.033 | 0.033 |
| D | D_mhc_gated_s6_pen0.1 | full | 1.000 | 1.000 | 0.931 | 0.025 | 0.030 |
| D | D_mhc_gated_s6_pen0.1 | hard@0.3 | 0.832 | 0.827 | 0.933 | 0.022 | 0.029 |
| D | D_mhc_gated_s6_pen0.1 | hard@0.5 | 0.649 | 0.640 | 0.927 | 0.054 | 0.076 |
| D | D_mhc_gated_s6_pen0.1 | hard@0.7 | 0.350 | 0.333 | 0.064 | 0.059 | 0.067 |
| D | D_mhc_gated_s6_pen0.1 | hard@0.9 | 0.329 | 0.311 | 0.058 | 0.060 | 0.058 |
| D | D_mhc_gated_s6_pen0.1 | hard@0.8 | 0.316 | 0.298 | 0.052 | 0.052 | 0.059 |
| D | D_mhc_gated_s6_pen0.1 | hard@0.95 | 0.236 | 0.216 | 0.067 | 0.058 | 0.060 |
| D | D_mhc_gated_s7_pen0.02 | soft | 1.000 | 1.000 | 0.915 | 0.029 | 0.019 |
| D | D_mhc_gated_s7_pen0.02 | full | 1.000 | 1.000 | 0.967 | 0.012 | 0.013 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.3 | 0.910 | 0.907 | 0.968 | 0.011 | 0.012 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.5 | 0.857 | 0.853 | 0.968 | 0.063 | 0.075 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.7 | 0.757 | 0.750 | 0.072 | 0.062 | 0.069 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.8 | 0.728 | 0.721 | 0.072 | 0.060 | 0.067 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.9 | 0.521 | 0.509 | 0.072 | 0.063 | 0.064 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.95 | 0.026 | 0.000 | 0.062 | 0.065 | 0.064 |
| D | D_mhc_gated_s7_pen0.05 | soft | 1.000 | 1.000 | 0.922 | 0.026 | 0.011 |
| D | D_mhc_gated_s7_pen0.05 | full | 1.000 | 1.000 | 0.963 | 0.011 | 0.010 |
| D | D_mhc_gated_s7_pen0.05 | hard@0.3 | 0.906 | 0.904 | 0.964 | 0.012 | 0.009 |
| D | D_mhc_gated_s7_pen0.05 | hard@0.5 | 0.805 | 0.799 | 0.964 | 0.015 | 0.028 |
| D | D_mhc_gated_s7_pen0.05 | hard@0.7 | 0.757 | 0.750 | 0.070 | 0.066 | 0.068 |
| D | D_mhc_gated_s7_pen0.05 | hard@0.8 | 0.638 | 0.628 | 0.065 | 0.068 | 0.068 |
| D | D_mhc_gated_s7_pen0.05 | hard@0.9 | 0.308 | 0.290 | 0.067 | 0.064 | 0.062 |
| D | D_mhc_gated_s7_pen0.05 | hard@0.95 | 0.026 | 0.000 | 0.062 | 0.065 | 0.064 |
| D | D_mhc_gated_s7_pen0.1 | soft | 1.000 | 1.000 | 0.894 | 0.023 | 0.019 |
| D | D_mhc_gated_s7_pen0.1 | full | 1.000 | 1.000 | 0.958 | 0.012 | 0.011 |
| D | D_mhc_gated_s7_pen0.1 | hard@0.3 | 0.833 | 0.829 | 0.961 | 0.012 | 0.011 |
| D | D_mhc_gated_s7_pen0.1 | hard@0.5 | 0.702 | 0.694 | 0.960 | 0.035 | 0.061 |
| D | D_mhc_gated_s7_pen0.1 | hard@0.7 | 0.410 | 0.394 | 0.060 | 0.069 | 0.062 |
| D | D_mhc_gated_s7_pen0.1 | hard@0.8 | 0.389 | 0.373 | 0.068 | 0.070 | 0.057 |
| D | D_mhc_gated_s7_pen0.1 | hard@0.9 | 0.282 | 0.262 | 0.055 | 0.065 | 0.061 |
| D | D_mhc_gated_s7_pen0.1 | hard@0.95 | 0.027 | 0.001 | 0.063 | 0.065 | 0.064 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.945 | 0.016 | 0.020 |
| D | D_mhc_gated_s8_pen0.02 | soft | 1.000 | 1.000 | 0.930 | 0.019 | 0.019 |
| D | D_mhc_gated_s8_pen0.02 | full | 1.000 | 1.000 | 0.945 | 0.016 | 0.020 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.5 | 0.989 | 0.988 | 0.944 | 0.016 | 0.020 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.7 | 0.622 | 0.612 | 0.068 | 0.070 | 0.067 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.8 | 0.591 | 0.580 | 0.067 | 0.078 | 0.067 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.9 | 0.236 | 0.215 | 0.051 | 0.061 | 0.062 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.95 | 0.029 | 0.004 | 0.058 | 0.068 | 0.069 |
| D | D_mhc_gated_s8_pen0.05 | soft | 1.000 | 1.000 | 0.934 | 0.019 | 0.017 |
| D | D_mhc_gated_s8_pen0.05 | full | 1.000 | 1.000 | 0.942 | 0.019 | 0.019 |
| D | D_mhc_gated_s8_pen0.05 | hard@0.3 | 0.998 | 0.997 | 0.942 | 0.019 | 0.019 |
| D | D_mhc_gated_s8_pen0.05 | hard@0.5 | 0.895 | 0.892 | 0.935 | 0.019 | 0.021 |
| D | D_mhc_gated_s8_pen0.05 | hard@0.8 | 0.327 | 0.309 | 0.064 | 0.073 | 0.077 |
| D | D_mhc_gated_s8_pen0.05 | hard@0.7 | 0.191 | 0.170 | 0.072 | 0.074 | 0.058 |
| D | D_mhc_gated_s8_pen0.05 | hard@0.9 | 0.098 | 0.074 | 0.061 | 0.069 | 0.060 |
| D | D_mhc_gated_s8_pen0.05 | hard@0.95 | 0.026 | 0.000 | 0.058 | 0.068 | 0.069 |
| D | D_mhc_gated_s8_pen0.1 | soft | 1.000 | 1.000 | 0.926 | 0.022 | 0.022 |
| D | D_mhc_gated_s8_pen0.1 | full | 1.000 | 1.000 | 0.940 | 0.019 | 0.023 |
| D | D_mhc_gated_s8_pen0.1 | hard@0.3 | 0.948 | 0.946 | 0.939 | 0.019 | 0.021 |
| D | D_mhc_gated_s8_pen0.1 | hard@0.5 | 0.810 | 0.805 | 0.853 | 0.022 | 0.023 |
| D | D_mhc_gated_s8_pen0.1 | hard@0.8 | 0.347 | 0.330 | 0.063 | 0.065 | 0.077 |
| D | D_mhc_gated_s8_pen0.1 | hard@0.7 | 0.149 | 0.127 | 0.067 | 0.069 | 0.066 |
| D | D_mhc_gated_s8_pen0.1 | hard@0.9 | 0.083 | 0.058 | 0.058 | 0.059 | 0.052 |
| D | D_mhc_gated_s8_pen0.1 | hard@0.95 | 0.026 | 0.000 | 0.058 | 0.068 | 0.069 |
| D | D_mhc_gated_s9_pen0.02 | soft | 1.000 | 1.000 | 0.932 | 0.026 | 0.043 |
| D | D_mhc_gated_s9_pen0.02 | full | 1.000 | 1.000 | 0.953 | 0.022 | 0.022 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.3 | 0.944 | 0.942 | 0.953 | 0.036 | 0.070 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.5 | 0.741 | 0.734 | 0.953 | 0.061 | 0.071 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.7 | 0.432 | 0.417 | 0.070 | 0.063 | 0.075 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.8 | 0.270 | 0.251 | 0.074 | 0.066 | 0.071 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.95 | 0.180 | 0.158 | 0.062 | 0.062 | 0.070 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.9 | 0.148 | 0.125 | 0.071 | 0.062 | 0.070 |
| D | D_mhc_gated_s9_pen0.05 | soft | 1.000 | 1.000 | 0.922 | 0.025 | 0.035 |
| D | D_mhc_gated_s9_pen0.05 | full | 1.000 | 1.000 | 0.948 | 0.023 | 0.025 |
| D | D_mhc_gated_s9_pen0.05 | hard@0.3 | 0.917 | 0.915 | 0.948 | 0.023 | 0.051 |
| D | D_mhc_gated_s9_pen0.05 | hard@0.5 | 0.705 | 0.697 | 0.947 | 0.057 | 0.055 |
| D | D_mhc_gated_s9_pen0.05 | hard@0.7 | 0.167 | 0.144 | 0.069 | 0.064 | 0.063 |
| D | D_mhc_gated_s9_pen0.05 | hard@0.8 | 0.148 | 0.125 | 0.069 | 0.064 | 0.067 |
| D | D_mhc_gated_s9_pen0.05 | hard@0.9 | 0.148 | 0.125 | 0.069 | 0.064 | 0.073 |
| D | D_mhc_gated_s9_pen0.05 | hard@0.95 | 0.036 | 0.011 | 0.050 | 0.067 | 0.070 |
| D | D_mhc_gated_s9_pen0.1 | soft | 1.000 | 1.000 | 0.885 | 0.028 | 0.031 |
| D | D_mhc_gated_s9_pen0.1 | full | 1.000 | 1.000 | 0.933 | 0.029 | 0.028 |
| D | D_mhc_gated_s9_pen0.1 | hard@0.3 | 0.858 | 0.854 | 0.933 | 0.029 | 0.051 |
| D | D_mhc_gated_s9_pen0.1 | hard@0.5 | 0.500 | 0.486 | 0.705 | 0.059 | 0.058 |
| D | D_mhc_gated_s9_pen0.1 | hard@0.7 | 0.164 | 0.142 | 0.069 | 0.067 | 0.057 |
| D | D_mhc_gated_s9_pen0.1 | hard@0.8 | 0.148 | 0.125 | 0.069 | 0.067 | 0.069 |
| D | D_mhc_gated_s9_pen0.1 | hard@0.9 | 0.148 | 0.125 | 0.069 | 0.067 | 0.068 |
| D | D_mhc_gated_s9_pen0.1 | hard@0.95 | 0.107 | 0.083 | 0.067 | 0.067 | 0.068 |

## Accuracy loss vs. own full-compute backbone (mean ± std over seeds)

**id**

| group | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| A+fixed | +0.797 ± 0.104 | +0.697 ± 0.111 | +0.579 ± 0.113 | +0.384 ± 0.097 |
| A+random | +0.767 ± 0.035 | +0.676 ± 0.032 | +0.504 ± 0.026 | +0.252 ± 0.013 |
| B | +0.344 ± 0.329 | +0.130 ± 0.243 | +0.065 ± 0.176 | -0.019 ± 0.028 |
| C+fixed | +0.825 ± 0.048 | +0.747 ± 0.071 | +0.636 ± 0.088 | +0.439 ± 0.112 |
| C+random | +0.757 ± 0.028 | +0.674 ± 0.026 | +0.515 ± 0.022 | +0.258 ± 0.011 |
| D | +0.185 ± 0.304 | +0.091 ± 0.293 | -0.019 ± 0.041 | -0.039 ± 0.035 |

**near**

| group | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| A+fixed | -0.050 ± 0.021 | -0.044 ± 0.025 | -0.038 ± 0.024 | -0.027 ± 0.021 |
| A+random | -0.039 ± 0.015 | -0.036 ± 0.014 | -0.027 ± 0.011 | -0.014 ± 0.005 |
| B | -0.029 ± 0.014 | -0.012 ± 0.009 | -0.009 ± 0.010 | -0.005 ± 0.013 |
| C+fixed | -0.046 ± 0.009 | -0.042 ± 0.010 | -0.033 ± 0.018 | -0.021 ± 0.026 |
| C+random | -0.035 ± 0.011 | -0.032 ± 0.009 | -0.025 ± 0.007 | -0.013 ± 0.003 |
| D | -0.031 ± 0.013 | -0.024 ± 0.018 | -0.008 ± 0.017 | +0.012 ± 0.013 |

**far**

| group | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| A+fixed | -0.048 ± 0.020 | -0.041 ± 0.024 | -0.036 ± 0.024 | -0.026 ± 0.022 |
| A+random | -0.040 ± 0.015 | -0.037 ± 0.012 | -0.029 ± 0.008 | -0.014 ± 0.004 |
| B | -0.037 ± 0.021 | -0.018 ± 0.019 | -0.013 ± 0.013 | -0.004 ± 0.013 |
| C+fixed | -0.043 ± 0.012 | -0.038 ± 0.014 | -0.031 ± 0.020 | -0.021 ± 0.026 |
| C+random | -0.035 ± 0.012 | -0.033 ± 0.010 | -0.026 ± 0.007 | -0.013 ± 0.004 |
| D | -0.036 ± 0.015 | -0.033 ± 0.016 | -0.021 ± 0.018 | -0.003 ± 0.017 |

## 2x2 contrast: loss(standard) − loss(mHC), paired by seed (> 0: mHC loses less)

**router**

| split | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| id | +0.150 ± 0.505 (n=9) | +0.028 ± 0.448 (n=9) | +0.082 ± 0.214 (n=7) | +0.015 ± 0.020 (n=4) |
| near | +0.002 ± 0.017 (n=9) | +0.013 ± 0.022 (n=9) | -0.001 ± 0.025 (n=7) | -0.014 ± 0.029 (n=4) |
| far | +0.001 ± 0.031 (n=9) | +0.016 ± 0.028 (n=9) | +0.011 ± 0.025 (n=7) | +0.008 ± 0.020 (n=4) |

**fixed**

| split | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| id | -0.028 ± 0.103 (n=10) | -0.050 ± 0.108 (n=10) | -0.057 ± 0.129 (n=10) | -0.054 ± 0.171 (n=10) |
| near | -0.004 ± 0.019 (n=10) | -0.002 ± 0.022 (n=10) | -0.005 ± 0.029 (n=10) | -0.007 ± 0.033 (n=10) |
| far | -0.005 ± 0.018 (n=10) | -0.003 ± 0.022 (n=10) | -0.005 ± 0.031 (n=10) | -0.006 ± 0.036 (n=10) |

**random**

| split | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| id | +0.010 ± 0.032 (n=10) | +0.001 ± 0.032 (n=10) | -0.011 ± 0.027 (n=10) | -0.006 ± 0.014 (n=10) |
| near | -0.003 ± 0.016 (n=10) | -0.003 ± 0.015 (n=10) | -0.002 ± 0.012 (n=10) | -0.001 ± 0.006 (n=10) |
| far | -0.005 ± 0.014 (n=10) | -0.004 ± 0.011 (n=10) | -0.003 ± 0.008 (n=10) | -0.001 ± 0.004 (n=10) |
