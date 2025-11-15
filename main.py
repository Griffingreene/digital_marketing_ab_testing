"""
Main Analysis Pipeline - A/B Testing for Marketing Campaigns

Author: Griffin Greene
Date: November 2025
"""

import src.data_exploration as de
import src.statistical_analysis as sa


def main():
    """Execute A/B testing analysis."""

    # Load data
    print("Loading data...")
    conn, df = de.load_data()

    # Explore data
    print("\nExploratory Analysis...")
    de.get_table_info(conn)
    de.show_sample_data(conn)

    # Test assumptions
    print("\nTesting ANOVA assumptions...")
    sa.test_normality(conn, 'CampaignChannel', 'ConversionRate', 'marketing_results')
    sa.test_equal_variances(conn, 'CampaignChannel', 'ConversionRate', 'marketing_results')

    # Run ANOVA
    print("\nRunning ANOVA...")
    sa.one_way_anova(conn, 'CampaignChannel', 'ConversionRate', 'marketing_results')

    conn.close()
    print("\nAnalysis complete!")


if __name__ == "__main__":
    main()