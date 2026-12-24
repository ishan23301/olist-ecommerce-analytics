# Olist E-commerce Sales and Customer Analytics

An end-to-end Tableau analytics project built from the Brazilian E-Commerce Public Dataset by Olist.

Repository: https://github.com/ishan23301/olist-ecommerce-analytics

## Project goal

Analyze sales, customer retention, logistics performance, category performance, and the relationship between delivery delays and review scores.

## Project structure

- `data/raw/` - source CSV files downloaded from Kaggle
- `data/processed/` - modeled star-schema and analytical CSV files
- `notebooks/build_olist_star_schema.py` - data preparation and analytical modeling
- `sql/` - MySQL schema and validation queries
- `tableau/` - Tableau build instructions and data connection files
- `findings/FINDINGS.md` - measured findings

## Setup

```bash
python3 -m pip install -r requirements.txt
python3 notebooks/build_olist_star_schema.py
```

## Tableau build

1. Open Tableau Desktop for macOS.
2. Connect to `data/processed/fact_orders.csv`.
3. Add the processed CSV files as separate or related data sources.
4. Build Executive, Customer, Logistics, Product, and Recommendations dashboards.
5. Publish the finished workbook to Tableau Public.

Project documentation, data dictionary, and dashboard wireframes:

- [Olist project guide](docs/olist_project_guide.html)

## Data source

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

## License

The source dataset is licensed CC BY-NC-SA 4.0. This repository should be used for a non-commercial portfolio project.
