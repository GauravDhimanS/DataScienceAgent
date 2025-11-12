# Data Science Agent - Usage Examples

Real-world examples of using your local AI data science agent.

---

## 📊 Basic Data Analysis

### Example 1: Quick Statistics

```python
from data_science_agent import DataScienceAgent

agent = DataScienceAgent()

# Create sample data and analyze
response = agent.query("""
Create a list of test scores: [85, 92, 78, 95, 88, 76, 91, 89]
Calculate mean, median, and standard deviation
""")

print(response['answer'])
```

**Expected output:**
```
Mean: 86.75
Median: 88.5
Standard Deviation: 6.5
```

---

### Example 2: Working with DataFrames

```python
agent = DataScienceAgent()

# Create DataFrame
agent.query("""
Create a pandas DataFrame with:
- columns: name, age, department, salary
- 5 rows of employee data
- show the first 3 rows
""")

# Analyze it
response = agent.query("Calculate average salary by department")
print(response['answer'])

response = agent.query("Find the oldest employee")
print(response['answer'])
```

---

## 📁 Loading and Analyzing Real Data

### Example 3: CSV Analysis

```python
agent = DataScienceAgent()

# Load CSV file
result = agent.load_data('sales_data.csv', variable_name='sales')

print(f"Loaded: {result['result']['shape'][0]} rows")
print(f"Columns: {result['result']['columns']}")

# Analyze
queries = [
    "What are the top 5 products by total sales?",
    "Calculate monthly revenue trends",
    "Show average order value by customer segment",
    "Identify products with declining sales"
]

for query in queries:
    response = agent.query(query)
    print(f"\n{query}")
    print(response['answer'])
```

---

### Example 4: Multiple Data Sources

```python
agent = DataScienceAgent()

# Load multiple files
agent.load_data('customers.csv', 'customers')
agent.load_data('orders.csv', 'orders')
agent.load_data('products.csv', 'products')

# Analyze relationships
response = agent.query("""
Merge customers and orders DataFrames on customer_id.
Calculate total spending per customer.
Show top 10 customers by spending.
""")

print(response['answer'])
```

---

## 📈 Data Visualization

### Example 5: Create Charts

```python
agent = DataScienceAgent()

# Load data
agent.load_data('stock_prices.csv', 'stocks')

# Create visualizations
queries = [
    "Create a line plot of closing prices over time",
    "Create a histogram of daily returns",
    "Create a box plot of prices by month",
    "Create a scatter plot of volume vs price change"
]

for query in queries:
    response = agent.query(query)
    
    if response['success']:
        print(f"✓ {query}")
        # Save the plot
        agent.execute_raw("plt.savefig('plot.png')")
        print("  Saved to plot.png")
```

---

### Example 6: Advanced Plotting

```python
agent = DataScienceAgent()

agent.execute_raw("""
# Create sample data
dates = pd.date_range('2024-01-01', periods=100)
values = np.cumsum(np.random.randn(100)) + 100
df = pd.DataFrame({'date': dates, 'value': values})
""")

response = agent.query("""
Create a professional-looking plot with:
- Line plot of value over time
- 7-day moving average overlay
- Title, labels, and grid
- Save as 'analysis.png'
""")

print(response['answer'])
```

---

## 🔬 Statistical Analysis

### Example 7: Hypothesis Testing

```python
agent = DataScienceAgent()

response = agent.query("""
Create two groups:
- Group A: [23, 25, 27, 29, 31, 33, 35]
- Group B: [19, 21, 23, 25, 27, 29, 31]

Perform independent t-test.
Report t-statistic and p-value.
Interpret results (α=0.05).
""")

print(response['answer'])
```

---

### Example 8: Correlation Analysis

```python
agent = DataScienceAgent()

agent.load_data('marketing_data.csv', 'marketing')

response = agent.query("""
Calculate correlation matrix for:
- ad_spend, impressions, clicks, conversions, revenue

Create a heatmap of correlations.
Identify strongest correlations.
""")

print(response['answer'])
```

---

## 🤖 Machine Learning

### Example 9: Simple Regression

```python
agent = DataScienceAgent()

response = agent.query("""
Create sample data:
- X: house sizes [1000, 1500, 2000, 2500, 3000]
- y: prices [150000, 200000, 250000, 300000, 350000]

Fit a linear regression model.
Predict price for 2200 sq ft house.
Calculate R² score.
""")

print(response['answer'])
```

---

### Example 10: Classification

```python
agent = DataScienceAgent()

agent.load_data('customer_churn.csv', 'customers')

response = agent.query("""
Split data into train/test (80/20).
Train a logistic regression model to predict churn.
Show accuracy, precision, and recall.
Identify top 3 features.
""")

print(response['answer'])
```

---

## 🔄 Data Cleaning

### Example 11: Handle Missing Data

```python
agent = DataScienceAgent()

agent.load_data('messy_data.csv', 'df')

response = agent.query("""
Analyze missing data:
1. Count missing values per column
2. Calculate percentage missing
3. Fill numeric columns with median
4. Fill categorical columns with mode
5. Show before/after summary
""")

print(response['answer'])
```

---

### Example 12: Outlier Detection

```python
agent = DataScienceAgent()

response = agent.query("""
Create dataset with outliers:
- Generate 100 random numbers from normal distribution
- Add 5 extreme outliers

Detect outliers using:
1. IQR method
2. Z-score method (threshold=3)

Show count and percentage of outliers.
""")

print(response['answer'])
```

---

## 🔄 Data Transformation

### Example 13: Feature Engineering

```python
agent = DataScienceAgent()

agent.load_data('transactions.csv', 'trans')

response = agent.query("""
Create new features:
1. Extract year, month, day from date column
2. Calculate transaction_hour from timestamp
3. Create is_weekend binary column
4. Calculate days_since_last_transaction
5. Show summary of new features
""")

print(response['answer'])
```

---

### Example 14: Aggregation and Grouping

```python
agent = DataScienceAgent()

agent.load_data('sales.csv', 'sales')

response = agent.query("""
Create summary report:
1. Total sales by product category
2. Average order value by region
3. Customer count by acquisition channel
4. Month-over-month growth rate
5. Format as a nice table
""")

print(response['answer'])
```

---

## 📊 Time Series Analysis

### Example 15: Trend Analysis

```python
agent = DataScienceAgent()

agent.load_data('daily_sales.csv', 'daily')

response = agent.query("""
Analyze time series:
1. Calculate 7-day moving average
2. Calculate 30-day moving average
3. Detect trend (increasing/decreasing/stable)
4. Calculate month-over-month growth
5. Plot sales with moving averages
""")

print(response['answer'])
```

---

### Example 16: Seasonality Detection

```python
agent = DataScienceAgent()

response = agent.query("""
Generate 2 years of daily data with:
- Weekly seasonality (weekend spike)
- Monthly seasonality (end-of-month spike)
- Upward trend

Decompose into trend, seasonal, and residual components.
Plot each component.
""")

print(response['answer'])
```

---

## 🎯 Advanced Queries

### Example 17: Multi-step Analysis

```python
agent = DataScienceAgent()

agent.load_data('ecommerce_data.csv', 'ecom')

response = agent.query("""
Perform customer segmentation:
1. Calculate RFM scores (Recency, Frequency, Monetary)
2. Normalize scores to 0-1 range
3. Use K-means clustering (k=4)
4. Characterize each cluster
5. Visualize clusters in 2D (use PCA if needed)
6. Recommend actions for each segment
""")

print(response['answer'])
```

---

### Example 18: A/B Test Analysis

```python
agent = DataScienceAgent()

agent.load_data('ab_test_results.csv', 'results')

response = agent.query("""
Analyze A/B test:
1. Calculate conversion rate for each variant
2. Calculate sample sizes
3. Perform chi-square test
4. Calculate confidence intervals
5. Determine if difference is significant (α=0.05)
6. Estimate uplift and recommend decision
""")

print(response['answer'])
```

---

## 🔧 Error Recovery Examples

### Example 19: Automatic Error Fixing

```python
from data_science_agent import DataScienceAgent, AgentConfig

# Enable auto-fix
config = AgentConfig(auto_fix_errors=True, max_retries=3)
agent = DataScienceAgent(config)

# This might fail initially but agent will fix
response = agent.query("""
Calculate the square root of each value in 'numbers' list.
Handle negative numbers by taking absolute value first.
""")

# Agent will:
# 1. Generate code
# 2. If 'numbers' doesn't exist, create it
# 3. Retry with corrected code
# 4. Return result

print(response['answer'])
```

---

## 💡 Interactive Workflows

### Example 20: Iterative Analysis

```python
agent = DataScienceAgent()

# Step 1: Load and explore
agent.load_data('dataset.csv', 'df')
agent.query("Show basic statistics and data types")

# Step 2: Clean
agent.query("Remove rows with any missing values")
agent.query("Convert date column to datetime")

# Step 3: Analyze
agent.query("Calculate correlation between price and quantity")

# Step 4: Visualize
agent.query("Create scatter plot with trend line")

# Step 5: Model
agent.query("Predict quantity using linear regression on price")

# Step 6: Get explanation
explanation = agent.explain()  # Explains last code
print(explanation)
```

---

## 🎨 Custom Workflows

### Example 21: Report Generation

```python
agent = DataScienceAgent()

def generate_report(data_file):
    """Generate comprehensive data report"""
    
    # Load data
    agent.load_data(data_file, 'df')
    
    sections = [
        ("Data Overview", "Show shape, columns, data types, and memory usage"),
        ("Missing Data", "Count and percentage of missing values per column"),
        ("Descriptive Statistics", "Calculate mean, median, std, min, max for numeric columns"),
        ("Correlation Analysis", "Create correlation matrix for numeric columns"),
        ("Distribution Analysis", "Describe skewness and kurtosis of numeric columns"),
    ]
    
    report = []
    for title, query in sections:
        print(f"\nGenerating: {title}")
        response = agent.query(query)
        report.append(f"## {title}\n\n{response['answer']}\n")
    
    # Save report
    with open('data_report.txt', 'w') as f:
        f.write("\n".join(report))
    
    print("\n✓ Report saved to data_report.txt")

# Use it
generate_report('my_dataset.csv')
```

---

### Example 22: Automated Quality Checks

```python
agent = DataScienceAgent()

def data_quality_check(data_file):
    """Run quality checks on data"""
    
    agent.load_data(data_file, 'df')
    
    checks = [
        "Count duplicate rows",
        "Identify columns with >50% missing values",
        "Find numeric columns with outliers (IQR method)",
        "Check for constant columns (single unique value)",
        "Verify date columns have valid dates",
        "Check string columns for excessive whitespace",
    ]
    
    results = []
    for check in checks:
        response = agent.query(check)
        results.append({
            'check': check,
            'result': response['answer'],
            'passed': 'found 0' in response['answer'].lower() or 'no' in response['answer'].lower()
        })
    
    # Summary
    passed = sum(r['passed'] for r in results)
    print(f"\nQuality Check: {passed}/{len(checks)} passed")
    
    return results

# Use it
results = data_quality_check('data.csv')
```

---

## 🚀 Production Tips

### Example 23: Batch Processing

```python
agent = DataScienceAgent()

def batch_analyze(file_list, query):
    """Run same query on multiple files"""
    
    results = {}
    for file in file_list:
        print(f"\nProcessing: {file}")
        agent.reset()  # Fresh state for each file
        agent.load_data(file, 'df')
        response = agent.query(query)
        results[file] = response['answer']
    
    return results

# Use it
files = ['sales_jan.csv', 'sales_feb.csv', 'sales_mar.csv']
results = batch_analyze(files, "Calculate total revenue and average order value")

for file, result in results.items():
    print(f"\n{file}:")
    print(result)
```

---

### Example 24: Save and Load State

```python
agent = DataScienceAgent()

# Do some work
agent.load_data('data.csv', 'df')
agent.query("Create derived column: profit = revenue - cost")
agent.query("Filter to profitable products only")

# Save state
variables = agent.get_variables()
history = agent.get_history()

import json
with open('agent_state.json', 'w') as f:
    json.dump({
        'variables': variables,
        'history': [{'question': h['question']} for h in history]
    }, f)

# Later: reload
with open('agent_state.json', 'r') as f:
    state = json.load(f)

print(f"Saved {len(state['variables'])} variables")
print(f"Saved {len(state['history'])} queries")
```

---

## 📚 Best Practices

### Tips for Better Results

1. **Be Specific:**
   ```python
   # ❌ Bad
   response = agent.query("analyze data")
   
   # ✅ Good
   response = agent.query("Calculate mean, median, and mode of the 'price' column")
   ```

2. **Provide Context:**
   ```python
   # ❌ Bad
   response = agent.query("group by category")
   
   # ✅ Good
   response = agent.query("Using the sales DataFrame, group by category and calculate total revenue")
   ```

3. **Chain Queries:**
   ```python
   # Step-by-step is often better than one complex query
   agent.query("Load sales.csv as df")
   agent.query("Add month column from date")
   agent.query("Calculate monthly totals")
   agent.query("Plot monthly trend")
   ```

4. **Use Variable Names:**
   ```python
   # Agent remembers variables!
   agent.query("Create a list called 'values' with numbers 1 to 100")
   agent.query("Calculate mean of values")  # Uses existing variable
   ```

5. **Handle Errors Gracefully:**
   ```python
   response = agent.query("Some complex query")
   
   if not response['success']:
       # Try simpler version
       response = agent.query("Simpler version of the query")
   ```

---

**You now have everything you need to use your local data science agent! 🎉**

Start with simple queries and gradually increase complexity as you get comfortable.
