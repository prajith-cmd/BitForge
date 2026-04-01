# BitForge - Dynamic Form Builder

BitForge is a Streamlit web application that allows users to create custom forms dynamically and submit data through them.

## Features

- **Form Creation**: Create custom forms with fields of different types (text, number, date, select)
- **Dynamic Form Submission**: Select any created form and submit data
- **Low Stock Alert**: Automatically alerts when a "stock" field value is less than 5
- **Dashboard**: View all submissions in a table and analyze stock data with interactive charts
- **SQL Database**: All form schemas and submissions are stored in a SQLite database

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the Streamlit app:
```bash
streamlit run app.py
```

2. The app will open in your browser. Use the sidebar to navigate between:
   - **Create Form**: Build new forms with custom fields
   - **Submit Data**: Select a form and submit data
   - **Dashboard**: View all submissions and stock analysis

## Database

The app uses SQLite database (`bitforge.db`) to store:
- Form schemas (as JSON)
- All form submissions

## Requirements

- Python 3.7+
- Streamlit
- Pandas
- Plotly
- SQLite3 (included with Python)
