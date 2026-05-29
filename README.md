# Vendor Analysis Project

A data analysis project for analyzing vendor data including inventory, purchases, and sales information.

## Project Structure
- `data/` - CSV files containing inventory, purchase, and sales data
- `*.ipynb` - Jupyter notebooks for exploratory analysis
- `get_vendor_summary.py` - Script to generate vendor summaries
- `ingestion_db.py` - Database ingestion logic

## Setup
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

## Running Analysis
1. Open Jupyter notebooks in the root directory
2. Or run Python scripts directly: `python get_vendor_summary.py`

## Dependencies
See `requirements.txt` for required packages
