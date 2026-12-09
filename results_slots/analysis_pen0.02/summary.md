# Accuracy-compute summary

## Headline: compute at full accuracy (id split, within 0.01 of the reference)

Lowest measured FLOP fraction that keeps full-compute accuracy (lower is better). Reference: the
router model with every block executed (if evaluated), else the backbone.

| group | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 | seed 5 | seed 6 | seed 7 | seed 8 | seed 9 | mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A+fixed | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| A+random | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| B | 0.729 | 0.900 | 1.000 | 0.916 | 0.858 | 0.710 | – | 0.853 | 0.961 | 0.569 | 0.833 |
| C+fixed | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| C+random | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| D | 0.756 | 1.000 | 0.896 | 0.725 | 0.901 | 0.817 | 0.890 | 0.857 | 0.989 | 0.741 | 0.857 |

Paired by seed: min_frac(standard) − min_frac(mHC) (> 0: mHC needs less compute).

| method | mean ± std | n | positive / negative | sign test p (two-sided) |
|---|---|---|---|---|
| router | -0.021 ± 0.110 | 9 | 2 / 7 | 0.180 |
| fixed | +0.000 ± 0.000 | 10 | 0 / 0 | – |
| random | +0.000 ± 0.000 | 10 | 0 / 0 | – |

Skipped as collapsed: B_standard_gated_s6_pen0.02.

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
| B | B_standard_gated_s1_pen0.02 | hard@0.3 | 1.000 | 1.000 | 1.000 | 0.000 | 0.004 |
| B | B_standard_gated_s1_pen0.02 | soft | 1.000 | 1.000 | 0.972 | 0.004 | 0.009 |
| B | B_standard_gated_s1_pen0.02 | full | 1.000 | 1.000 | 1.000 | 0.000 | 0.004 |
| B | B_standard_gated_s1_pen0.02 | hard@0.5 | 0.900 | 0.900 | 0.999 | 0.001 | 0.004 |
| B | B_standard_gated_s1_pen0.02 | hard@0.8 | 0.875 | 0.875 | 0.065 | 0.074 | 0.067 |
| B | B_standard_gated_s1_pen0.02 | hard@0.7 | 0.770 | 0.770 | 0.065 | 0.074 | 0.058 |
| B | B_standard_gated_s1_pen0.02 | hard@0.9 | 0.460 | 0.460 | 0.066 | 0.067 | 0.069 |
| B | B_standard_gated_s1_pen0.02 | hard@0.95 | 0.254 | 0.254 | 0.060 | 0.061 | 0.050 |
| B | B_standard_gated_s2_pen0.02 | hard@0.3 | 1.000 | 1.000 | 1.000 | 0.000 | 0.002 |
| B | B_standard_gated_s2_pen0.02 | soft | 1.000 | 1.000 | 0.996 | 0.002 | 0.008 |
| B | B_standard_gated_s2_pen0.02 | full | 1.000 | 1.000 | 1.000 | 0.000 | 0.002 |
| B | B_standard_gated_s2_pen0.02 | hard@0.5 | 0.888 | 0.888 | 0.974 | 0.000 | 0.002 |
| B | B_standard_gated_s2_pen0.02 | hard@0.7 | 0.238 | 0.237 | 0.052 | 0.060 | 0.056 |
| B | B_standard_gated_s2_pen0.02 | hard@0.8 | 0.130 | 0.129 | 0.058 | 0.010 | 0.003 |
| B | B_standard_gated_s2_pen0.02 | hard@0.9 | 0.125 | 0.125 | 0.071 | 0.017 | 0.003 |
| B | B_standard_gated_s2_pen0.02 | hard@0.95 | 0.122 | 0.122 | 0.066 | 0.046 | 0.003 |
| B | B_standard_gated_s3_pen0.02 | soft | 1.000 | 1.000 | 0.843 | 0.059 | 0.071 |
| B | B_standard_gated_s3_pen0.02 | full | 1.000 | 1.000 | 0.929 | 0.025 | 0.034 |
| B | B_standard_gated_s3_pen0.02 | hard@0.3 | 0.932 | 0.932 | 0.929 | 0.049 | 0.065 |
| B | B_standard_gated_s3_pen0.02 | hard@0.5 | 0.916 | 0.915 | 0.924 | 0.065 | 0.065 |
| B | B_standard_gated_s3_pen0.02 | hard@0.7 | 0.747 | 0.747 | 0.114 | 0.067 | 0.065 |
| B | B_standard_gated_s3_pen0.02 | hard@0.8 | 0.590 | 0.590 | 0.066 | 0.065 | 0.062 |
| B | B_standard_gated_s3_pen0.02 | hard@0.9 | 0.487 | 0.486 | 0.068 | 0.065 | 0.060 |
| B | B_standard_gated_s3_pen0.02 | hard@0.95 | 0.108 | 0.108 | 0.062 | 0.063 | 0.061 |
| B | B_standard_gated_s4_pen0.02 | hard@0.3 | 1.000 | 1.000 | 1.000 | 0.001 | 0.001 |
| B | B_standard_gated_s4_pen0.02 | soft | 1.000 | 1.000 | 0.990 | 0.002 | 0.012 |
| B | B_standard_gated_s4_pen0.02 | full | 1.000 | 1.000 | 1.000 | 0.001 | 0.001 |
| B | B_standard_gated_s4_pen0.02 | hard@0.5 | 0.858 | 0.858 | 0.998 | 0.009 | 0.015 |
| B | B_standard_gated_s4_pen0.02 | hard@0.95 | 0.661 | 0.661 | 0.000 | 0.000 | 0.037 |
| B | B_standard_gated_s4_pen0.02 | hard@0.7 | 0.508 | 0.508 | 0.067 | 0.057 | 0.076 |
| B | B_standard_gated_s4_pen0.02 | hard@0.8 | 0.363 | 0.363 | 0.067 | 0.060 | 0.076 |
| B | B_standard_gated_s4_pen0.02 | hard@0.9 | 0.142 | 0.141 | 0.062 | 0.070 | 0.076 |
| B | B_standard_gated_s5_pen0.02 | soft | 1.000 | 1.000 | 0.897 | 0.008 | 0.011 |
| B | B_standard_gated_s5_pen0.02 | full | 1.000 | 1.000 | 0.995 | 0.000 | 0.001 |
| B | B_standard_gated_s5_pen0.02 | hard@0.3 | 0.875 | 0.875 | 1.000 | 0.001 | 0.001 |
| B | B_standard_gated_s5_pen0.02 | hard@0.5 | 0.710 | 0.710 | 0.999 | 0.003 | 0.017 |
| B | B_standard_gated_s5_pen0.02 | hard@0.7 | 0.563 | 0.563 | 0.067 | 0.068 | 0.067 |
| B | B_standard_gated_s5_pen0.02 | hard@0.8 | 0.552 | 0.552 | 0.067 | 0.067 | 0.061 |
| B | B_standard_gated_s5_pen0.02 | hard@0.9 | 0.402 | 0.402 | 0.068 | 0.059 | 0.066 |
| B | B_standard_gated_s5_pen0.02 | hard@0.95 | 0.183 | 0.183 | 0.070 | 0.068 | 0.058 |
| B | B_standard_gated_s6_pen0.02 | soft | 1.000 | 1.000 | 0.063 | 0.060 | 0.063 |
| B | B_standard_gated_s6_pen0.02 | full | 1.000 | 1.000 | 0.454 | 0.051 | 0.048 |
| B | B_standard_gated_s6_pen0.02 | hard@0.3 | 0.686 | 0.686 | 0.060 | 0.059 | 0.059 |
| B | B_standard_gated_s6_pen0.02 | hard@0.5 | 0.500 | 0.500 | 0.066 | 0.067 | 0.070 |
| B | B_standard_gated_s6_pen0.02 | hard@0.7 | 0.500 | 0.500 | 0.060 | 0.067 | 0.070 |
| B | B_standard_gated_s6_pen0.02 | hard@0.8 | 0.500 | 0.500 | 0.060 | 0.067 | 0.071 |
| B | B_standard_gated_s6_pen0.02 | hard@0.9 | 0.375 | 0.375 | 0.060 | 0.067 | 0.070 |
| B | B_standard_gated_s6_pen0.02 | hard@0.95 | 0.375 | 0.375 | 0.060 | 0.067 | 0.070 |
| B | B_standard_gated_s7_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.994 | 0.003 | 0.004 |
| B | B_standard_gated_s7_pen0.02 | soft | 1.000 | 1.000 | 0.913 | 0.021 | 0.019 |
| B | B_standard_gated_s7_pen0.02 | full | 1.000 | 1.000 | 0.994 | 0.003 | 0.004 |
| B | B_standard_gated_s7_pen0.02 | hard@0.5 | 0.853 | 0.853 | 0.992 | 0.059 | 0.073 |
| B | B_standard_gated_s7_pen0.02 | hard@0.8 | 0.750 | 0.750 | 0.057 | 0.053 | 0.050 |
| B | B_standard_gated_s7_pen0.02 | hard@0.9 | 0.750 | 0.750 | 0.057 | 0.053 | 0.050 |
| B | B_standard_gated_s7_pen0.02 | hard@0.7 | 0.716 | 0.716 | 0.061 | 0.053 | 0.050 |
| B | B_standard_gated_s7_pen0.02 | hard@0.95 | 0.125 | 0.125 | 0.060 | 0.067 | 0.070 |
| B | B_standard_gated_s8_pen0.02 | soft | 1.000 | 1.000 | 0.910 | 0.018 | 0.012 |
| B | B_standard_gated_s8_pen0.02 | full | 1.000 | 1.000 | 0.998 | 0.002 | 0.004 |
| B | B_standard_gated_s8_pen0.02 | hard@0.3 | 0.961 | 0.961 | 0.998 | 0.002 | 0.004 |
| B | B_standard_gated_s8_pen0.02 | hard@0.5 | 0.809 | 0.808 | 0.982 | 0.064 | 0.051 |
| B | B_standard_gated_s8_pen0.02 | hard@0.8 | 0.718 | 0.717 | 0.069 | 0.068 | 0.067 |
| B | B_standard_gated_s8_pen0.02 | hard@0.7 | 0.693 | 0.693 | 0.069 | 0.068 | 0.071 |
| B | B_standard_gated_s8_pen0.02 | hard@0.9 | 0.692 | 0.692 | 0.069 | 0.059 | 0.065 |
| B | B_standard_gated_s8_pen0.02 | hard@0.95 | 0.360 | 0.360 | 0.070 | 0.063 | 0.064 |
| B | B_standard_gated_s9_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.996 | 0.001 | 0.001 |
| B | B_standard_gated_s9_pen0.02 | soft | 1.000 | 1.000 | 0.979 | 0.001 | 0.009 |
| B | B_standard_gated_s9_pen0.02 | full | 1.000 | 1.000 | 0.996 | 0.001 | 0.001 |
| B | B_standard_gated_s9_pen0.02 | hard@0.5 | 0.569 | 0.569 | 0.996 | 0.061 | 0.063 |
| B | B_standard_gated_s9_pen0.02 | hard@0.7 | 0.483 | 0.482 | 0.059 | 0.070 | 0.068 |
| B | B_standard_gated_s9_pen0.02 | hard@0.9 | 0.293 | 0.293 | 0.063 | 0.061 | 0.065 |
| B | B_standard_gated_s9_pen0.02 | hard@0.8 | 0.271 | 0.271 | 0.062 | 0.072 | 0.069 |
| B | B_standard_gated_s9_pen0.02 | hard@0.95 | 0.058 | 0.058 | 0.053 | 0.052 | 0.057 |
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
| D | D_mhc_gated_s1_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.998 | 0.001 | 0.001 |
| D | D_mhc_gated_s1_pen0.02 | soft | 1.000 | 1.000 | 0.996 | 0.001 | 0.001 |
| D | D_mhc_gated_s1_pen0.02 | full | 1.000 | 1.000 | 0.998 | 0.001 | 0.001 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.5 | 0.853 | 0.849 | 0.982 | 0.012 | 0.016 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.7 | 0.669 | 0.660 | 0.060 | 0.053 | 0.057 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.8 | 0.399 | 0.383 | 0.057 | 0.049 | 0.049 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.9 | 0.293 | 0.274 | 0.054 | 0.049 | 0.056 |
| D | D_mhc_gated_s1_pen0.02 | hard@0.95 | 0.060 | 0.035 | 0.060 | 0.058 | 0.057 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.996 | 0.006 | 0.004 |
| D | D_mhc_gated_s2_pen0.02 | soft | 1.000 | 1.000 | 0.974 | 0.006 | 0.004 |
| D | D_mhc_gated_s2_pen0.02 | full | 1.000 | 1.000 | 0.996 | 0.006 | 0.004 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.5 | 0.896 | 0.893 | 0.996 | 0.008 | 0.033 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.7 | 0.569 | 0.558 | 0.064 | 0.062 | 0.065 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.8 | 0.425 | 0.410 | 0.062 | 0.054 | 0.071 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.9 | 0.126 | 0.103 | 0.060 | 0.071 | 0.075 |
| D | D_mhc_gated_s2_pen0.02 | hard@0.95 | 0.026 | 0.000 | 0.062 | 0.063 | 0.055 |
| D | D_mhc_gated_s3_pen0.02 | soft | 1.000 | 1.000 | 0.980 | 0.006 | 0.019 |
| D | D_mhc_gated_s3_pen0.02 | full | 1.000 | 1.000 | 0.988 | 0.004 | 0.004 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.988 | 0.004 | 0.004 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.5 | 0.725 | 0.718 | 0.986 | 0.043 | 0.074 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.9 | 0.593 | 0.582 | 0.066 | 0.064 | 0.067 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.7 | 0.543 | 0.531 | 0.058 | 0.062 | 0.059 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.8 | 0.527 | 0.514 | 0.070 | 0.065 | 0.066 |
| D | D_mhc_gated_s3_pen0.02 | hard@0.95 | 0.026 | 0.000 | 0.058 | 0.067 | 0.070 |
| D | D_mhc_gated_s4_pen0.02 | soft | 1.000 | 1.000 | 0.927 | 0.037 | 0.014 |
| D | D_mhc_gated_s4_pen0.02 | full | 1.000 | 1.000 | 0.962 | 0.014 | 0.009 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.3 | 0.999 | 0.999 | 0.962 | 0.014 | 0.009 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.5 | 0.901 | 0.898 | 0.953 | 0.061 | 0.060 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.8 | 0.757 | 0.750 | 0.067 | 0.066 | 0.061 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.7 | 0.701 | 0.693 | 0.075 | 0.066 | 0.061 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.9 | 0.635 | 0.625 | 0.063 | 0.065 | 0.072 |
| D | D_mhc_gated_s4_pen0.02 | hard@0.95 | 0.181 | 0.159 | 0.064 | 0.059 | 0.067 |
| D | D_mhc_gated_s5_pen0.02 | soft | 1.000 | 1.000 | 0.934 | 0.060 | 0.060 |
| D | D_mhc_gated_s5_pen0.02 | full | 1.000 | 1.000 | 0.956 | 0.015 | 0.017 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.3 | 0.925 | 0.922 | 0.955 | 0.050 | 0.070 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.5 | 0.817 | 0.812 | 0.956 | 0.063 | 0.070 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.7 | 0.625 | 0.615 | 0.073 | 0.063 | 0.070 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.8 | 0.529 | 0.516 | 0.066 | 0.068 | 0.073 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.9 | 0.447 | 0.432 | 0.067 | 0.066 | 0.064 |
| D | D_mhc_gated_s5_pen0.02 | hard@0.95 | 0.251 | 0.232 | 0.065 | 0.060 | 0.066 |
| D | D_mhc_gated_s6_pen0.02 | soft | 1.000 | 1.000 | 0.894 | 0.043 | 0.046 |
| D | D_mhc_gated_s6_pen0.02 | full | 1.000 | 1.000 | 0.929 | 0.023 | 0.032 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.3 | 0.993 | 0.992 | 0.929 | 0.023 | 0.032 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.5 | 0.890 | 0.887 | 0.927 | 0.074 | 0.069 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.7 | 0.631 | 0.621 | 0.061 | 0.073 | 0.066 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.8 | 0.513 | 0.500 | 0.058 | 0.064 | 0.065 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.9 | 0.513 | 0.500 | 0.058 | 0.064 | 0.065 |
| D | D_mhc_gated_s6_pen0.02 | hard@0.95 | 0.191 | 0.170 | 0.057 | 0.061 | 0.059 |
| D | D_mhc_gated_s7_pen0.02 | soft | 1.000 | 1.000 | 0.915 | 0.029 | 0.019 |
| D | D_mhc_gated_s7_pen0.02 | full | 1.000 | 1.000 | 0.967 | 0.012 | 0.013 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.3 | 0.910 | 0.907 | 0.968 | 0.011 | 0.012 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.5 | 0.857 | 0.853 | 0.968 | 0.063 | 0.075 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.7 | 0.757 | 0.750 | 0.072 | 0.062 | 0.069 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.8 | 0.728 | 0.721 | 0.072 | 0.060 | 0.067 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.9 | 0.521 | 0.509 | 0.072 | 0.063 | 0.064 |
| D | D_mhc_gated_s7_pen0.02 | hard@0.95 | 0.026 | 0.000 | 0.062 | 0.065 | 0.064 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.3 | 1.000 | 1.000 | 0.945 | 0.016 | 0.020 |
| D | D_mhc_gated_s8_pen0.02 | soft | 1.000 | 1.000 | 0.930 | 0.019 | 0.019 |
| D | D_mhc_gated_s8_pen0.02 | full | 1.000 | 1.000 | 0.945 | 0.016 | 0.020 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.5 | 0.989 | 0.988 | 0.944 | 0.016 | 0.020 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.7 | 0.622 | 0.612 | 0.068 | 0.070 | 0.067 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.8 | 0.591 | 0.580 | 0.067 | 0.078 | 0.067 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.9 | 0.236 | 0.215 | 0.051 | 0.061 | 0.062 |
| D | D_mhc_gated_s8_pen0.02 | hard@0.95 | 0.029 | 0.004 | 0.058 | 0.068 | 0.069 |
| D | D_mhc_gated_s9_pen0.02 | soft | 1.000 | 1.000 | 0.932 | 0.026 | 0.043 |
| D | D_mhc_gated_s9_pen0.02 | full | 1.000 | 1.000 | 0.953 | 0.022 | 0.022 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.3 | 0.944 | 0.942 | 0.953 | 0.036 | 0.070 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.5 | 0.741 | 0.734 | 0.953 | 0.061 | 0.071 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.7 | 0.432 | 0.417 | 0.070 | 0.063 | 0.075 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.8 | 0.270 | 0.251 | 0.074 | 0.066 | 0.071 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.95 | 0.180 | 0.158 | 0.062 | 0.062 | 0.070 |
| D | D_mhc_gated_s9_pen0.02 | hard@0.9 | 0.148 | 0.125 | 0.071 | 0.062 | 0.070 |

## Accuracy loss vs. own full-compute backbone (mean ± std over seeds)

**id**

| group | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| A+fixed | +0.797 ± 0.104 | +0.697 ± 0.111 | +0.579 ± 0.113 | +0.384 ± 0.097 |
| A+random | +0.767 ± 0.035 | +0.676 ± 0.032 | +0.504 ± 0.026 | +0.252 ± 0.013 |
| B | +0.542 ± 0.246 | +0.420 ± 0.292 | +0.187 ± 0.176 | +0.001 ± 0.015 |
| C+fixed | +0.825 ± 0.048 | +0.747 ± 0.071 | +0.636 ± 0.088 | +0.439 ± 0.112 |
| C+random | +0.757 ± 0.028 | +0.674 ± 0.026 | +0.515 ± 0.022 | +0.258 ± 0.011 |
| D | +0.613 ± 0.284 | +0.390 ± 0.301 | +0.168 ± 0.193 | -0.002 ± 0.081 |

**near**

| group | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| A+fixed | -0.050 ± 0.021 | -0.044 ± 0.025 | -0.038 ± 0.024 | -0.027 ± 0.021 |
| A+random | -0.039 ± 0.015 | -0.036 ± 0.014 | -0.027 ± 0.011 | -0.014 ± 0.005 |
| B | -0.032 ± 0.019 | -0.026 ± 0.019 | -0.022 ± 0.023 | -0.012 ± 0.012 |
| C+fixed | -0.046 ± 0.009 | -0.042 ± 0.010 | -0.033 ± 0.018 | -0.021 ± 0.026 |
| C+random | -0.035 ± 0.011 | -0.032 ± 0.009 | -0.025 ± 0.007 | -0.013 ± 0.003 |
| D | -0.038 ± 0.013 | -0.033 ± 0.015 | -0.027 ± 0.019 | -0.008 ± 0.024 |

**far**

| group | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| A+fixed | -0.048 ± 0.020 | -0.041 ± 0.024 | -0.036 ± 0.024 | -0.026 ± 0.022 |
| A+random | -0.040 ± 0.015 | -0.037 ± 0.012 | -0.029 ± 0.008 | -0.014 ± 0.004 |
| B | -0.030 ± 0.019 | -0.025 ± 0.015 | -0.021 ± 0.019 | -0.012 ± 0.013 |
| C+fixed | -0.043 ± 0.012 | -0.038 ± 0.014 | -0.031 ± 0.020 | -0.021 ± 0.026 |
| C+random | -0.035 ± 0.012 | -0.033 ± 0.010 | -0.026 ± 0.007 | -0.013 ± 0.004 |
| D | -0.040 ± 0.011 | -0.038 ± 0.012 | -0.034 ± 0.017 | -0.018 ± 0.025 |

## 2x2 contrast: loss(standard) − loss(mHC), paired by seed (> 0: mHC loses less)

**router**

| split | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|
| id | -0.149 ± 0.428 (n=7) | +0.016 ± 0.521 (n=8) | +0.007 ± 0.341 (n=7) | -0.010 ± 0.096 (n=5) |
| near | +0.005 ± 0.026 (n=7) | +0.006 ± 0.027 (n=8) | +0.000 ± 0.033 (n=7) | -0.012 ± 0.030 (n=5) |
| far | +0.010 ± 0.029 (n=7) | +0.014 ± 0.026 (n=8) | +0.011 ± 0.031 (n=7) | -0.006 ± 0.033 (n=5) |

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
