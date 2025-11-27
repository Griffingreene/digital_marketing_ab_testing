"""
Main Analysis Pipeline - A/B Testing for Marketing Campaigns

Author: Griffin Greene
Date: November 2025
"""

import src.data_exploration as de
import src.statistical_analysis as sa


def main():
    """Execute A/B testing analysis."""

    # Configuration
    DATA_PATH = 'data/raw/digital_marketing_campaign_dataset.csv'
    DB_PATH = 'data/processed/digital_marketing.db'
    TABLE_NAME = 'marketing_results'

    INDEPENDENT_VARS = ['CampaignChannel', 'CampaignType']
    DEPENDENT_VARS = ['ClickThroughRate', 'ConversionRate']
    ID_COLUMN = 'CustomerID'

    # ========== DATA LOADING ==========
    print("=" * 50)
    print("LOADING DATA")
    print("=" * 50)
    conn, df = de.load_data(DATA_PATH, DB_PATH, TABLE_NAME)
    print("✓ Data loaded successfully\n")

    # ========== EXPLORATORY ANALYSIS ==========
    print("=" * 50)
    print("EXPLORATORY ANALYSIS")
    print("=" * 50)
    de.get_table_info(conn)
    de.show_sample_data(conn, TABLE_NAME)

    print("\n--- Independent Variables ---")
    de.ind_var_summary(conn, INDEPENDENT_VARS, TABLE_NAME)

    print("\n--- Dependent Variables ---")
    de.dep_var_summary(conn, DEPENDENT_VARS, TABLE_NAME)

    # ========== DATA QUALITY CHECKS ==========
    print("\n" + "=" * 50)
    print("DATA QUALITY ASSESSMENT")
    print("=" * 50)
    de.null_proportion(conn, DEPENDENT_VARS, TABLE_NAME)
    de.logic_check(conn, TABLE_NAME, DEPENDENT_VARS[1], DEPENDENT_VARS[0], ID_COLUMN)

    # ========== ANOVA ASSUMPTIONS TESTING ==========
    print("\n" + "=" * 50)
    print("ANOVA ASSUMPTIONS TESTING")
    print("=" * 50)

    print("\n--- Normality Test ---")
    sa.test_normality(conn, INDEPENDENT_VARS[0], DEPENDENT_VARS[1], TABLE_NAME)

    print("\n--- Homogeneity of Variance ---")
    sa.test_equal_variances(conn, INDEPENDENT_VARS[0], DEPENDENT_VARS[1], TABLE_NAME)

    # ========== STATISTICAL TESTING ==========
    print("\n" + "=" * 50)
    print("ONE-WAY ANOVA")
    print("=" * 50)
    sa.one_way_anova(conn, INDEPENDENT_VARS[0], DEPENDENT_VARS[1], TABLE_NAME)

    # ========== CLEANUP ==========
    conn.close()
    print("\n" + "=" * 50)
    print("ANALYSIS COMPLETE")
    print("=" * 50)


if __name__ == "__main__":
    main()