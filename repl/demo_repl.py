"""
Demo: Python REPL Executor in Action
Shows practical examples of using the REPL for data science tasks
"""

from python_repl import PythonREPL
import json


def print_result(result, show_output=True):
    """Pretty print execution results"""
    print(f"\nExecution #{result['execution_count']}:")
    print(f"Success: {result['success']}")
    
    if result['success']:
        if show_output and result['output']:
            print(f"Output:\n{result['output']}")
        if result['result'] is not None:
            print(f"Result: {result['result']}")
    else:
        print(f"Error: {result['error']['type']}")
        print(f"Message: {result['error']['message']}")


def demo_basic_usage():
    """Demo 1: Basic REPL usage"""
    print("\n" + "="*60)
    print("DEMO 1: Basic Usage")
    print("="*60)
    
    repl = PythonREPL()
    
    # Simple calculations
    print("\n--- Simple calculations ---")
    result = repl.execute("2 + 2")
    print(f"Code: 2 + 2")
    print(f"Result: {result['result']}")
    
    result = repl.execute("import math; math.pi * 2")
    print(f"\nCode: import math; math.pi * 2")
    print(f"Result: {result['result']}")
    
    # State persistence
    print("\n--- State persistence ---")
    repl.execute("x = 10")
    repl.execute("y = 20")
    result = repl.execute("x + y")
    print(f"Set x=10, y=20")
    print(f"x + y = {result['result']}")


def demo_data_analysis():
    """Demo 2: Data analysis workflow"""
    print("\n" + "="*60)
    print("DEMO 2: Data Analysis Workflow")
    print("="*60)
    
    repl = PythonREPL()
    
    # Create sample dataset
    print("\n--- Creating sample dataset ---")
    code = """
sales_data = [
    {'product': 'Laptop', 'price': 1200, 'quantity': 5},
    {'product': 'Mouse', 'price': 25, 'quantity': 50},
    {'product': 'Keyboard', 'price': 75, 'quantity': 30},
    {'product': 'Monitor', 'price': 300, 'quantity': 15},
]
print(f"Created dataset with {len(sales_data)} products")
"""
    result = repl.execute(code)
    print(result['output'])
    
    # Calculate total revenue per product
    print("\n--- Calculating revenue ---")
    code = """
for item in sales_data:
    revenue = item['price'] * item['quantity']
    item['revenue'] = revenue
    print(f"{item['product']}: ${revenue:,}")
"""
    result = repl.execute(code)
    print(result['output'])
    
    # Calculate total revenue
    print("\n--- Total revenue ---")
    code = "total_revenue = sum(item['revenue'] for item in sales_data)"
    repl.execute(code)
    result = repl.execute("print(f'Total Revenue: ${total_revenue:,}')")
    print(result['output'])
    
    # Find best selling product
    print("\n--- Best selling product ---")
    code = """
best_seller = max(sales_data, key=lambda x: x['revenue'])
print(f"Best Seller: {best_seller['product']} (${best_seller['revenue']:,})")
"""
    result = repl.execute(code)
    print(result['output'])


def demo_statistical_analysis():
    """Demo 3: Statistical analysis"""
    print("\n" + "="*60)
    print("DEMO 3: Statistical Analysis")
    print("="*60)
    
    repl = PythonREPL()
    
    # Generate sample data
    print("\n--- Generating sample data ---")
    code = """
import random
random.seed(42)

# Simulate test scores
scores = [random.randint(60, 100) for _ in range(20)]
print(f"Generated {len(scores)} test scores")
print(f"Sample scores: {scores[:5]}...")
"""
    result = repl.execute(code)
    print(result['output'])
    
    # Calculate statistics
    print("\n--- Calculating statistics ---")
    code = """
mean = sum(scores) / len(scores)
sorted_scores = sorted(scores)
median = sorted_scores[len(scores)//2]
min_score = min(scores)
max_score = max(scores)

print(f"Mean: {mean:.2f}")
print(f"Median: {median}")
print(f"Min: {min_score}")
print(f"Max: {max_score}")
print(f"Range: {max_score - min_score}")
"""
    result = repl.execute(code)
    print(result['output'])
    
    # Grade distribution
    print("\n--- Grade distribution ---")
    code = """
def get_grade(score):
    if score >= 90: return 'A'
    elif score >= 80: return 'B'
    elif score >= 70: return 'C'
    elif score >= 60: return 'D'
    else: return 'F'

grade_counts = {}
for score in scores:
    grade = get_grade(score)
    grade_counts[grade] = grade_counts.get(grade, 0) + 1

print("Grade Distribution:")
for grade in ['A', 'B', 'C', 'D', 'F']:
    count = grade_counts.get(grade, 0)
    percentage = (count / len(scores)) * 100
    print(f"  {grade}: {count} students ({percentage:.1f}%)")
"""
    result = repl.execute(code)
    print(result['output'])


def demo_file_execution():
    """Demo 4: Executing Python files"""
    print("\n" + "="*60)
    print("DEMO 4: File Execution")
    print("="*60)
    
    # Create a Python script
    script_content = """
# Data processing script
import math

def process_data(values):
    \"\"\"Process a list of values\"\"\"
    results = {
        'count': len(values),
        'sum': sum(values),
        'mean': sum(values) / len(values),
        'std_dev': math.sqrt(sum((x - sum(values)/len(values))**2 for x in values) / len(values))
    }
    return results

# Sample data
data = [10, 20, 30, 40, 50]
results = process_data(data)

print("Data Processing Results:")
print(f"  Count: {results['count']}")
print(f"  Sum: {results['sum']}")
print(f"  Mean: {results['mean']:.2f}")
print(f"  Std Dev: {results['std_dev']:.2f}")
"""
    
    # Write script to file
    with open('/tmp/data_processor.py', 'w') as f:
        f.write(script_content)
    
    print("\n--- Executing Python file ---")
    repl = PythonREPL()
    result = repl.execute_file('/tmp/data_processor.py')
    print(result['output'])
    
    # Use functions from the file
    print("\n--- Using functions from file ---")
    result = repl.execute("process_data([100, 200, 300])")
    print(f"Result: {result['result']}")


def demo_error_handling():
    """Demo 5: Error handling"""
    print("\n" + "="*60)
    print("DEMO 5: Error Handling & Recovery")
    print("="*60)
    
    repl = PythonREPL()
    
    # Successful execution
    print("\n--- Before error ---")
    repl.execute("valid_var = 42")
    result = repl.execute("valid_var")
    print(f"valid_var = {result['result']}")
    
    # Trigger an error
    print("\n--- Triggering error ---")
    result = repl.execute("1 / 0")
    print(f"Error Type: {result['error']['type']}")
    print(f"Error Message: {result['error']['message']}")
    
    # Continue after error
    print("\n--- After error (REPL continues) ---")
    result = repl.execute("valid_var * 2")
    print(f"valid_var * 2 = {result['result']}")
    print("✓ REPL state preserved after error!")


def demo_namespace_inspection():
    """Demo 6: Namespace inspection"""
    print("\n" + "="*60)
    print("DEMO 6: Namespace Inspection")
    print("="*60)
    
    repl = PythonREPL()
    
    # Create various variables
    print("\n--- Creating variables ---")
    repl.execute("name = 'Alice'")
    repl.execute("age = 30")
    repl.execute("scores = [85, 90, 88]")
    repl.execute("import math")
    repl.execute("def greet(): return 'Hello'")
    
    # List all variables
    print("\n--- Listing variables ---")
    variables = repl.list_variables()
    for var_name, var_type in variables.items():
        value = repl.get_variable(var_name)
        print(f"  {var_name} ({var_type}): {value}")
    
    # Show execution history
    print("\n--- Execution history ---")
    history = repl.get_history()
    for i, entry in enumerate(history, 1):
        print(f"  [{i}] {entry['code']}")


def main():
    """Run all demos"""
    print("\n" + "="*60)
    print("PYTHON REPL EXECUTOR - COMPREHENSIVE DEMO")
    print("="*60)
    
    demos = [
        demo_basic_usage,
        demo_data_analysis,
        demo_statistical_analysis,
        demo_file_execution,
        demo_error_handling,
        demo_namespace_inspection,
    ]
    
    for demo in demos:
        demo()
        input("\n[Press Enter to continue to next demo...]")
    
    print("\n" + "="*60)
    print("DEMO COMPLETE!")
    print("="*60)
    print("\nThe REPL is ready for your data science agent!")


if __name__ == "__main__":
    main()
