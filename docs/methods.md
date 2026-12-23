# Methods and interpretation

| Calculation | Definition | Limitations |
|---|---|---|
| Descriptive statistics | Mean, median, sample SD (n−1), min/max among observed finite numbers | Report n and missingness |
| Reverse score | Lower bound + upper bound − response | Reverse only items required by the instrument |
| Scale scores | Sum or mean after direction correction | Default requires all items; a partial observed sum is not a full-scale total |
| Raw alpha | k/(k−1) × [1 − sum(item sample variances)/variance(sum of items)] | Complete cases; undefined if total score variance is zero; negative values are retained |
| Pearson r | Correlation among complete pairs | Undefined for constant vectors or fewer than two pairs; association is not causation |
| Paired change | After − before; mean difference, sample SD of differences, dz = mean/SD | Complete pairs only; dz undefined for zero SD; not a causal claim |
| Reliable change | difference / sqrt(SEM_before² + SEM_after²), 95% threshold 1.95996 × SE | Assumes comparable scale and independent normally distributed error, with no practice-effect correction |

A blank CSV field denotes missing data; invalid numbers (including NaN and infinity) are errors. Missing-answer thresholds should follow the instrument manual. The paired command requires one unique, non-empty participant code per row, with both scores on the same row; it cannot check that the underlying real measurement is valid.

**Reliable change example**: If both SEMs are 5, the difference error is approximately 7.07 and the illustrative absolute threshold is 13.86. A change of 3 does not exceed that threshold, while 18 does, under the stated assumptions. Neither establishes causation or a clinical outcome. Use instrument-specific error estimates and applicable longitudinal evidence.

## References for the methods

- Cronbach, L. J. (1951). Coefficient alpha and the internal structure of tests. *Psychometrika, 16*, 297–334. https://doi.org/10.1007/BF02310555
- Jacobson, N. S., & Truax, P. (1991). Clinical significance: A statistical approach to defining meaningful change in psychotherapy research. *Journal of Consulting and Clinical Psychology, 59*, 12–19. https://doi.org/10.1037/0022-006X.59.1.12
- Lakens, D. (2013). Calculating and reporting effect sizes to facilitate cumulative science. *Frontiers in Psychology, 4*, 863. https://doi.org/10.3389/fpsyg.2013.00863

This toolkit is educational software, not an authorized substitute for a measurement manual. It intentionally does not implement significance tests, missing-value imputation, or diagnostic labels.
