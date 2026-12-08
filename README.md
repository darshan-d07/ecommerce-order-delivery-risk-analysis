# E-commerce Order Delivery & Risk Analysis System

## Project Overview
An interactive data analytics application built using Python, Pandas, SQLite, and Streamlit to analyse historical e-commerce order data.

The project helps understand delivery performance, seller operations, payment behaviour, customer reviews, and potential order risks through an interactive dashboard.

## Business Problem
E-commerce businesses handle thousands of orders. Analysing order delivery delays, seller performance, payment patterns, and customer feedback manually can be difficult.

This project brings these different aspects together in one dashboard to make historical business performance easier to understand.

## Key Features

### 1. Dashboard Overview
- Total and delivered orders
- Delivery performance KPIs
- Order status distribution
- Monthly order trends
- Key business observations

### 2. Delivery Analysis
- On-time and late delivery analysis
- Delivery delay distribution
- Monthly late delivery rate
- Date-based filtering
- Delayed order details

### 3. Seller Performance
- Seller-wise order analysis
- State-wise delivery performance
- City-wise performance
- Top sellers by order volume
- Seller late delivery rates

### 4. Payment Analysis
- Total payment value
- Payment method analysis
- Transaction volume
- Installment analysis
- Payment method comparison

### 5. Customer Reviews
- Average customer rating
- Review score distribution
- Low-rating customer feedback
- Ratings compared with delivery performance

### 6. Risk Analysis
- Rule-based order risk scoring
- High, medium, and low risk categories
- Risk reason breakdown
- Risk analysis by order status
- Detailed risk records

## Technologies Used
- Python
- Pandas
- SQLite
- Streamlit
- SQL
- VS Code

## Dataset
Olist Brazilian E-Commerce Public Dataset.

The dataset contains anonymised historical e-commerce records, primarily from 2016–2018.

The project uses seven tables:
- Orders
- Order Items
- Sellers
- Customers
- Payments
- Products
- Reviews

## Project Structure

```text
order_inventory_system/
│
├── Data/
├── database/
│   └── ecommerce.db
├── main.py
├── app.py
├── requirements.txt
└── README.md
```

## How to Run

1. Clone or download this repository.
2. Install the required libraries:

```bash
pip install -r requirements.txt
```

3. Ensure the dataset CSV files are inside the `Data` folder.
4. Run the database preparation script:

```bash
python main.py
```

5. Launch the Streamlit application:

```bash
python -m streamlit run app.py
```

## Project Limitations
- Uses historical data, not live e-commerce transactions.
- Risk scoring is rule-based, not machine-learning prediction.
- The application analyses business performance but does not directly resolve delivery issues.

## Project Goal
To demonstrate practical skills in data cleaning, data analysis, SQL database operations, data visualization, and interactive dashboard development.