"""
SIMPLE CSV LOADER - Copy and use this!
Just change the file path and run.
"""

from data_science_agent import DataScienceAgent
import os

# ============================================================
# CONFIGURATION - Change these values
# ============================================================
CSV_FILE = 'D:\Learnings\AIML\DataScienceAgent\repl\Data_1.csv'  # <-- PUT YOUR FILE PATH HERE
# Examples:
# CSV_FILE = 'sales.csv'
# CSV_FILE = 'C:/Users/YourName/data.csv'  (Windows)
# CSV_FILE = '/home/user/data.csv'  (Linux/Mac)
# CSV_FILE = 'D:/Learnings/data/myfile.csv'

# ============================================================
# Main Script - Don't change below unless you want to
# ============================================================

def main():
    print("="*60)
    print("CSV DATA LOADER")
    print("="*60)
    
    # Step 1: Check file exists
    print(f"\n[1/4] Checking file: {CSV_FILE}")
    
    if not os.path.exists(CSV_FILE):
        print(f"✗ ERROR: File not found!")
        print(f"   Looking for: {CSV_FILE}")
        print(f"   Current directory: {os.getcwd()}")
        print(f"\n   CSV files in current directory:")
        csv_files = [f for f in os.listdir('.') if f.endswith('.csv')]
        if csv_files:
            for f in csv_files:
                print(f"      - {f}")
        else:
            print("      (no CSV files found)")
        print(f"\n   Please update CSV_FILE variable at top of script")
        return
    
    print(f"✓ File found")
    
    # Step 2: Initialize agent
    print(f"\n[2/4] Starting agent...")
    agent = DataScienceAgent(verbose=False)  # Set to True for more info
    print(f"✓ Agent ready")
    
    # Step 3: Load the CSV
    print(f"\n[3/4] Loading data...")
    result = agent.load_data(CSV_FILE, 'df')
    
    if not result['success']:
        print(f"✗ ERROR: Failed to load file")
        print(f"   {result['error']}")
        return
    
    # Get info safely
    info = result.get('result', {})
    shape = info.get('shape', (0, 0))
    columns = info.get('columns', [])
    
    print(f"✓ Data loaded successfully!")
    print(f"   Rows: {shape[0]}")
    print(f"   Columns: {shape[1]}")
    print(f"   Column names: {', '.join(columns)}")
    
    # Step 4: Quick exploration
    print(f"\n[4/4] Quick data exploration...")
    
    print("\n--- First 5 Rows ---")
    response = agent.query("Show df.head()")
    if response['success']:
        print(response['answer'])
    
    print("\n--- Data Types ---")
    response = agent.query("Show df.dtypes")
    if response['success']:
        print(response['answer'])
    
    print("\n--- Summary Statistics ---")
    response = agent.query("Show df.describe()")
    if response['success']:
        print(response['answer'])
    
    print("\n" + "="*60)
    print("SUCCESS! Data is loaded and ready.")
    print("="*60)
    print("\nNow you can query the data. Examples:")
    print("  agent.query('What is the average price?')")
    print("  agent.query('Show rows where quantity > 100')")
    print("  agent.query('Create a bar chart of sales by category')")
    print("  agent.query('Calculate correlation between price and quantity')")
    
    # Return agent so you can continue using it
    return agent


if __name__ == "__main__":
    # Run the loader
    agent = main()
    
    # If successful, agent is available for more queries
    if agent:
        print("\n✓ Agent is ready! You can now use it:")
        print("   agent.query('your question here')")
        
        # Interactive mode (optional)
        print("\n" + "="*60)
        response = input("Want to try a query now? (y/n): ")
        
        if response.lower() == 'y':
            while True:
                query = input("\nYour query (or 'quit'): ")
                if query.lower() in ['quit', 'exit', 'q']:
                    break
                
                response = agent.query(query)
                if response['success']:
                    print(f"\n✓ {response['answer']}")
                else:
                    print(f"\n✗ {response['answer']}")
        
        print("\nGoodbye!")