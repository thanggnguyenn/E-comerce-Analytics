# E-commerce Analytics

An end-to-end ecommerce analytics project built with **dbt**, **DuckDB**, and **Streamlit**. Raw CSV data is loaded into DuckDB, transformed using dbt staging/intermediate/mart models, and visualized through an interactive Streamlit dashboard.

## Features

- Ecommerce order, revenue, cost, and gross-profit metrics
- Website session and repeat-session analysis
- UTM source, campaign, and content reporting
- Conversion-funnel and landing-page analysis
- Order-item and product performance reporting
- Interactive Streamlit dashboards
- Automated dbt data tests

## Technology Stack

- **Python 3.13+**
- **dbt-duckdb**
- **DuckDB**
- **Streamlit**
- **Altair**
- **Pandas**
- **uv** for dependency management

## Project Structure

```text
.
├── data/                               # Raw ecommerce CSV files
├── ecommerce_analytics/
│   ├── dbt_project.yml
│   ├── models/
│   │   ├── staging/                    # Source-level cleaned models
│   │   ├── intermediate/               # Business-logic transformations
│   │   └── marts/reporting/            # Dashboard-ready reporting models
│   └── tests/                          # dbt data tests
├── source/
│   ├── dashboard.py                    # Streamlit application entry point
│   └── app_pages/                      # Individual dashboard pages
├── ecommerce_analytics.duckdb           # DuckDB database
├── pyproject.toml
└── uv.lock
```

## Data Sources

The raw data is stored in CSV files under `data/`:

- `orders.csv`
- `order_items.csv`
- `order_item_refunds.csv`
- `products.csv`
- `website_sessions.csv`
- `website_pageviews.csv`

dbt exposes these tables through the `raw_data` source in the `prod` schema.

You can download the raw data from these sources:

- [Maven Analytics](https://mavenanalytics.io/data-playground/toy-store-e-commerce-database)


- [Kaggle](https://www.kaggle.com/datasets/sonalisingh1411/fuzzy-factory-e-commerce-and-marketing-database/data)

## Installation

This project requires Python 3.13 or newer.

Install dependencies:

```bash
uv sync
```

## DuckDB Setup

Create the DuckDB database and load the CSV files into the `prod` schema:

```bash
uv run python ./source/ingest.py
```

## dbt Configuration

Create `~/.dbt/profiles.yml` with a DuckDB profile:

```yaml
ecommerce_analytics:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: ../ecommerce_analytics.duckdb
      schema: dev
      threads: 4
```

The `path` value is relative to the dbt project directory.

## Running dbt

Run dbt models:

```bash
cd ecommerce_analytics
uv run dbt run
```

Run dbt tests:

```bash
uv run dbt test
```

Run all models and tests:

```bash
uv run dbt build
```

Generated dbt files, including the documentation website, are stored in `target/`.

## dbt Model Layers

### Staging

Staging models expose raw source tables:

- `stg_orders`
- `stg_order_items`
- `stg_products`
- `stg_website_sessions`
- `stg_website_pageviews`

### Intermediate

Intermediate models add derived fields and standardize source data:

- `int_orders`
- `int_order_items`
- `int_website_sessions`

### Reporting marts

Reporting models provide dashboard-ready datasets:

- `orders_metrics`
- `session_metrics`
- `utm_metrics`
- `order_items_report`
- `conversion_funnel`
- `conversion_funnel_path`
- `conversion_funnel_order_path`

## Running the Dashboard

After loading the raw data and running dbt:

```bash
uv run streamlit run source/dashboard.py
```

Open the local URL printed by Streamlit. The dashboard contains:

- Order metrics
- Order items and product performance
- Session metrics
- UTM metrics
- Monthly conversion funnel
- Conversion-funnel path analysis

## Tests

The project includes dbt tests for model uniqueness and data quality. The custom test `assert_unique_product_per_order` validates that each product is unique within an order.

Run tests with:

```bash
cd ecommerce_analytics
uv run dbt test
```

## dbt Documentation

Generate and open local dbt documentation:

```bash
cd ecommerce_analytics
uv run dbt docs generate
uv run dbt docs serve
```

## Notes

- dbt marts are configured as tables.
- Dashboard reporting queries read models from the DuckDB `dev` schema.
- Re-run dbt after changing SQL models or refreshing source data.

## References

- Learn more about dbt [in the docs](https://docs.getdbt.com/docs/introduction)
- [Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp)
