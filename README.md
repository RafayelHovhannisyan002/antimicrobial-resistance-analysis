# Antimicrobial resistance analysis

An exploratory, AI-assisted Python project investigating reported resistance in bloodstream infections across countries and years. It compares third-generation cephalosporin-resistant E. coli and methicillin-resistant S. aureus (MRSA), using WHO GLASS indicators for SDG 3.d.2.

## Run

From the project directory:

```sh
python -m pip install -r requirements.txt
python analysis.py
```

The script requests WHO GHO API records, saves the raw data, validates country-year observations, and generates descriptive statistics, a median trend plot, a paired-country heatmap and a Spearman correlation for the latest paired year when sufficient observations exist. Edit `start_year` and `min_countries` near the top of the script to change the analysis.

## Interpretation

Country medians are unweighted summaries of reporting countries, not global prevalence estimates. Reporting coverage may change between years. Differences in sampling, testing and surveillance can affect comparability. The two indicators have different organism-specific denominators. Correlation is exploratory, not evidence of causation. Missing values are not treated as zero. Duplicate estimates are flagged for review rather than averaged blindly.

## Sources

- WHO GLASS: https://www.who.int/initiatives/glass
- WHO indicator metadata: https://www.who.int/data/gho/indicator-metadata-registry/imr-details/5751/
- UN SDG metadata: https://unstats.un.org/sdgs/metadata/files/Metadata-03-0D-02.pdf

## Status

The analysis code is a learning project developed with AI assistance. The live API retrieval has not been verified in the development environment; no empirical results are included yet. Run locally and inspect the source data before interpreting outputs.
