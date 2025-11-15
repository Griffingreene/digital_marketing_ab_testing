# A/B Testing Analysis: Digital Marketing Campaign Performance

## Project Status
🚧 **In Progress** - Currently iterating on dataset and methodology

## Overview
A portfolio project demonstrating A/B testing methodology using SQL and Python to analyze marketing campaign effectiveness.

## Current Analysis
- **Dataset**: Digital Marketing Campaign Dataset
- **Question**: Do different campaign channels/types affect conversion rates?
- **Methods**: One-way ANOVA, Tukey's HSD post-hoc tests

## Project Structure
```
├── src/
│   ├── data_loading.py          # Database setup and data loading
│   ├── data_exploration.py      # SQL-based exploratory analysis
│   └── statistical_analysis.py  # ANOVA and post-hoc testing
└── main.py                      # Main analysis workflow
```

## Technologies Used
- **Python 3.x**
- **SQL (SQLite3)** - Data querying and manipulation
- **pandas** - Data handling
- **scipy.stats** - Statistical testing
- **statsmodels** - Post-hoc analysis

## Methodology

### 1. Data Exploration
- Dataset summary statistics
- Data quality assessment
- Missing value analysis

### 2. ANOVA Assumptions Testing
- ✅ Independence (assumed)
- ⚠️ Normality (violated, but robust with n>1500)
- ✅ Homogeneity of variance (Levene's test)

### 3. Statistical Testing
- One-way ANOVA to test group differences
- Tukey's HSD for pairwise comparisons

## Current Results
- **ANOVA Results**: No significant differences detected between campaign channels (p > 0.05)
- **Conclusion**: All channels show similar performance metrics
- **Next Steps**: Exploring alternative datasets with more pronounced effects

## Setup Instructions

### Prerequisites
```bash
pip install -r requirements.txt
```

### Running the Analysis
```bash
python main.py
```

## Future Improvements
- [ ] Find dataset with significant group differences
- [ ] Add data visualization functions
- [ ] Implement effect size calculations
- [ ] Add confidence interval visualizations

## Learning Outcomes
- SQL data manipulation and aggregation
- Statistical assumption testing
- ANOVA methodology
- Multiple comparison corrections
- Professional code organization

## Contact
Griffin Greene
griffincgreene@gmail.com

