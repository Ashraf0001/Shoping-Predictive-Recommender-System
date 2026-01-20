"""A/B testing analysis module with statistical tests."""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, Tuple, Optional
import matplotlib.pyplot as plt
import seaborn as sns


class ABTestAnalyzer:
    """Analyzes A/B test results with statistical rigor."""
    
    def __init__(self, alpha: float = 0.05):
        """
        Initialize the A/B test analyzer.
        
        Args:
            alpha: Significance level (default 0.05)
        """
        self.alpha = alpha
    
    def calculate_conversion_rate(self, df: pd.DataFrame, group_col: str, 
                                  conversion_col: str) -> pd.DataFrame:
        """
        Calculate conversion rates for each group.
        
        Args:
            df: DataFrame with test data
            group_col: Column name for test groups
            conversion_col: Column name for conversion indicator
            
        Returns:
            DataFrame with conversion rates
        """
        results = df.groupby(group_col).agg({
            conversion_col: ['sum', 'count', 'mean']
        }).reset_index()
        
        results.columns = [group_col, 'conversions', 'total', 'conversion_rate']
        results['non_conversions'] = results['total'] - results['conversions']
        
        return results
    
    def chi_square_test(self, control_conversions: int, control_total: int,
                        treatment_conversions: int, treatment_total: int) -> Dict:
        """
        Perform chi-square test for conversion rates.
        
        Args:
            control_conversions: Number of conversions in control group
            control_total: Total users in control group
            treatment_conversions: Number of conversions in treatment group
            treatment_total: Total users in treatment group
            
        Returns:
            Dictionary with test results
        """
        contingency_table = np.array([
            [control_conversions, control_total - control_conversions],
            [treatment_conversions, treatment_total - treatment_conversions]
        ])
        
        chi2, p_value = stats.chi2_contingency(contingency_table)[:2]
        
        control_rate = control_conversions / control_total
        treatment_rate = treatment_conversions / treatment_total
        lift = (treatment_rate - control_rate) / control_rate if control_rate > 0 else 0
        
        return {
            'chi_square': chi2,
            'p_value': p_value,
            'is_significant': p_value < self.alpha,
            'control_rate': control_rate,
            'treatment_rate': treatment_rate,
            'lift': lift,
            'lift_percentage': lift * 100
        }
    
    def t_test(self, control_data: pd.Series, treatment_data: pd.Series) -> Dict:
        """
        Perform two-sample t-test.
        
        Args:
            control_data: Control group data
            treatment_data: Treatment group data
            
        Returns:
            Dictionary with test results
        """
        t_stat, p_value = stats.ttest_ind(control_data, treatment_data)
        
        control_mean = control_data.mean()
        treatment_mean = treatment_data.mean()
        lift = (treatment_mean - control_mean) / control_mean if control_mean > 0 else 0
        
        return {
            't_statistic': t_stat,
            'p_value': p_value,
            'is_significant': p_value < self.alpha,
            'control_mean': control_mean,
            'treatment_mean': treatment_mean,
            'lift': lift,
            'lift_percentage': lift * 100,
            'control_std': control_data.std(),
            'treatment_std': treatment_data.std()
        }
    
    def mann_whitney_test(self, control_data: pd.Series, treatment_data: pd.Series) -> Dict:
        """
        Perform Mann-Whitney U test (non-parametric alternative to t-test).
        
        Args:
            control_data: Control group data
            treatment_data: Treatment group data
            
        Returns:
            Dictionary with test results
        """
        u_stat, p_value = stats.mannwhitneyu(control_data, treatment_data, alternative='two-sided')
        
        control_median = control_data.median()
        treatment_median = treatment_data.median()
        lift = (treatment_median - control_median) / control_median if control_median > 0 else 0
        
        return {
            'u_statistic': u_stat,
            'p_value': p_value,
            'is_significant': p_value < self.alpha,
            'control_median': control_median,
            'treatment_median': treatment_median,
            'lift': lift,
            'lift_percentage': lift * 100
        }
    
    def calculate_confidence_interval(self, data: pd.Series, confidence: float = 0.95) -> Tuple[float, float]:
        """
        Calculate confidence interval for a sample.
        
        Args:
            data: Sample data
            confidence: Confidence level (default 0.95)
            
        Returns:
            Tuple of (lower_bound, upper_bound)
        """
        n = len(data)
        mean = data.mean()
        std_err = stats.sem(data)
        
        h = std_err * stats.t.ppf((1 + confidence) / 2, n - 1)
        
        return (mean - h, mean + h)
    
    def calculate_effect_size(self, control_data: pd.Series, treatment_data: pd.Series) -> Dict:
        """
        Calculate effect size (Cohen's d).
        
        Args:
            control_data: Control group data
            treatment_data: Treatment group data
            
        Returns:
            Dictionary with effect size metrics
        """
        control_mean = control_data.mean()
        treatment_mean = treatment_data.mean()
        
        pooled_std = np.sqrt(
            ((len(control_data) - 1) * control_data.var() + 
             (len(treatment_data) - 1) * treatment_data.var()) /
            (len(control_data) + len(treatment_data) - 2)
        )
        
        cohens_d = (treatment_mean - control_mean) / pooled_std if pooled_std > 0 else 0
        
        # Interpret effect size
        if abs(cohens_d) < 0.2:
            interpretation = "negligible"
        elif abs(cohens_d) < 0.5:
            interpretation = "small"
        elif abs(cohens_d) < 0.8:
            interpretation = "medium"
        else:
            interpretation = "large"
        
        return {
            'cohens_d': cohens_d,
            'interpretation': interpretation,
            'control_mean': control_mean,
            'treatment_mean': treatment_mean,
            'pooled_std': pooled_std
        }
    
    def calculate_statistical_power(self, control_data: pd.Series, treatment_data: pd.Series,
                                   effect_size: Optional[float] = None) -> Dict:
        """
        Calculate statistical power of the test.
        
        Args:
            control_data: Control group data
            treatment_data: Treatment group data
            effect_size: Optional effect size (Cohen's d), calculated if not provided
            
        Returns:
            Dictionary with power analysis results
        """
        if effect_size is None:
            effect_size_result = self.calculate_effect_size(control_data, treatment_data)
            effect_size = effect_size_result['cohens_d']
        
        n1 = len(control_data)
        n2 = len(treatment_data)
        
        # Approximate power calculation
        # This is a simplified version; for production, use power analysis libraries
        pooled_n = (n1 + n2) / 2
        power = 1 - stats.norm.cdf(
            stats.norm.ppf(1 - self.alpha / 2) - abs(effect_size) * np.sqrt(pooled_n / 2)
        )
        
        return {
            'power': power,
            'effect_size': effect_size,
            'sample_size_control': n1,
            'sample_size_treatment': n2,
            'total_sample_size': n1 + n2
        }
    
    def analyze_test(self, df: pd.DataFrame, group_col: str, metric_col: str,
                    is_binary: bool = False) -> Dict:
        """
        Comprehensive A/B test analysis.
        
        Args:
            df: DataFrame with test data
            group_col: Column name for test groups
            metric_col: Column name for metric to analyze
            is_binary: Whether the metric is binary (conversion) or continuous
            
        Returns:
            Dictionary with comprehensive test results
        """
        control_data = df[df[group_col] == 'control'][metric_col]
        treatment_data = df[df[group_col] == 'treatment'][metric_col]
        
        results = {
            'metric': metric_col,
            'is_binary': is_binary,
            'sample_sizes': {
                'control': len(control_data),
                'treatment': len(treatment_data)
            }
        }
        
        if is_binary:
            # Binary metric analysis
            control_conversions = control_data.sum()
            treatment_conversions = treatment_data.sum()
            
            chi2_results = self.chi_square_test(
                control_conversions, len(control_data),
                treatment_conversions, len(treatment_data)
            )
            results.update(chi2_results)
        else:
            # Continuous metric analysis
            t_test_results = self.t_test(control_data, treatment_data)
            mw_test_results = self.mann_whitney_test(control_data, treatment_data)
            effect_size_results = self.calculate_effect_size(control_data, treatment_data)
            power_results = self.calculate_statistical_power(control_data, treatment_data)
            
            results.update({
                't_test': t_test_results,
                'mann_whitney_test': mw_test_results,
                'effect_size': effect_size_results,
                'power_analysis': power_results,
                'confidence_intervals': {
                    'control': self.calculate_confidence_interval(control_data),
                    'treatment': self.calculate_confidence_interval(treatment_data)
                }
            })
        
        return results
    
    def plot_test_results(self, df: pd.DataFrame, group_col: str, metric_col: str,
                         save_path: Optional[str] = None):
        """
        Create visualization of A/B test results.
        
        Args:
            df: DataFrame with test data
            group_col: Column name for test groups
            metric_col: Column name for metric to visualize
            save_path: Optional path to save the plot
        """
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        control_data = df[df[group_col] == 'control'][metric_col]
        treatment_data = df[df[group_col] == 'treatment'][metric_col]
        
        # Distribution plot
        axes[0, 0].hist(control_data, alpha=0.5, label='Control', bins=30)
        axes[0, 0].hist(treatment_data, alpha=0.5, label='Treatment', bins=30)
        axes[0, 0].set_xlabel(metric_col)
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Distribution Comparison')
        axes[0, 0].legend()
        
        # Box plot
        data_for_box = [control_data, treatment_data]
        axes[0, 1].boxplot(data_for_box, labels=['Control', 'Treatment'])
        axes[0, 1].set_ylabel(metric_col)
        axes[0, 1].set_title('Box Plot Comparison')
        
        # Bar plot of means
        means = [control_data.mean(), treatment_data.mean()]
        stds = [control_data.std(), treatment_data.std()]
        axes[1, 0].bar(['Control', 'Treatment'], means, yerr=stds, capsize=5, alpha=0.7)
        axes[1, 0].set_ylabel(metric_col)
        axes[1, 0].set_title('Mean Comparison with Error Bars')
        
        # Confidence intervals
        ci_control = self.calculate_confidence_interval(control_data)
        ci_treatment = self.calculate_confidence_interval(treatment_data)
        axes[1, 1].errorbar([0, 1], [control_data.mean(), treatment_data.mean()],
                           yerr=[[control_data.mean() - ci_control[0], 
                                  treatment_data.mean() - ci_treatment[0]],
                                 [ci_control[1] - control_data.mean(),
                                  ci_treatment[1] - treatment_data.mean()]],
                           fmt='o', capsize=5)
        axes[1, 1].set_xticks([0, 1])
        axes[1, 1].set_xticklabels(['Control', 'Treatment'])
        axes[1, 1].set_ylabel(metric_col)
        axes[1, 1].set_title('Confidence Intervals')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()

