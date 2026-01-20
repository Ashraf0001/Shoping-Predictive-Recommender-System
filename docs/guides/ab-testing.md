# A/B Testing Guide

This guide explains how to perform A/B testing analysis in this project.

## Overview

The A/B testing module provides comprehensive statistical analysis for experiments, including:

- Hypothesis testing (t-tests, chi-square tests)
- Effect size calculations
- Power analysis
- Confidence intervals
- Visualization

## Basic Usage

### Initialize Analyzer

```python
from shopping_app_ds.analysis.ab_testing import ABTestAnalyzer

analyzer = ABTestAnalyzer(alpha=0.05)
```

### Analyze Continuous Metrics

For continuous metrics (e.g., engagement score, session duration):

```python
results = analyzer.analyze_test(
    df,
    group_col='variant',
    metric_col='engagement_score',
    is_binary=False
)

print(f"P-value: {results['t_test']['p_value']}")
print(f"Lift: {results['t_test']['lift_percentage']:.2f}%")
print(f"Significant: {results['t_test']['is_significant']}")
```

### Analyze Binary Metrics

For binary metrics (e.g., conversion):

```python
results = analyzer.analyze_test(
    df,
    group_col='variant',
    metric_col='converted',
    is_binary=True
)

print(f"P-value: {results['p_value']}")
print(f"Conversion Rate - Control: {results['control_rate']:.2%}")
print(f"Conversion Rate - Treatment: {results['treatment_rate']:.2%}")
```

## Statistical Tests

### T-Test

Two-sample t-test for comparing means:

```python
t_results = analyzer.t_test(control_data, treatment_data)
```

### Chi-Square Test

Chi-square test for conversion rates:

```python
chi2_results = analyzer.chi_square_test(
    control_conversions, control_total,
    treatment_conversions, treatment_total
)
```

### Mann-Whitney Test

Non-parametric alternative to t-test:

```python
mw_results = analyzer.mann_whitney_test(control_data, treatment_data)
```

## Effect Size

Calculate Cohen's d:

```python
effect_size = analyzer.calculate_effect_size(control_data, treatment_data)
print(f"Cohen's d: {effect_size['cohens_d']:.2f}")
print(f"Interpretation: {effect_size['interpretation']}")
```

## Power Analysis

Calculate statistical power:

```python
power = analyzer.calculate_statistical_power(control_data, treatment_data)
print(f"Power: {power['power']:.2%}")
```

## Visualization

Create visualizations of test results:

```python
analyzer.plot_test_results(
    df,
    group_col='variant',
    metric_col='engagement_score',
    save_path='ab_test_results.png'
)
```

## Best Practices

1. **Sample Size**: Ensure adequate sample size for statistical power
2. **Randomization**: Ensure proper random assignment to groups
3. **Duration**: Run tests long enough to capture full effects
4. **Multiple Testing**: Adjust for multiple comparisons if needed
5. **Effect Size**: Consider practical significance, not just statistical

## Next Steps

- Learn about [ML Models](ml-models.md)
- See [Usage Examples](../examples/usage-examples.md)

