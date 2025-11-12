"""
Safe CSV Loading Example with Proper Error Handling
"""

from data_science_agent import DataScienceAgent

# Initialize agent
agent = DataScienceAgent()

# Path to your CSV file
csv_file = 'D:\Learnings\AIML\DataScienceAgent\repl\Data_1.csv'  # Change this to your actual file path

print(f"\nAttempting to load: {csv_file}")
print("="*60)

# Load the CSV
result = agent.load_data(csv_file, 'df')

# Proper error handling
if result['success']:
    # Check if we got the result info
    if result.get('result') and isinstance(result['result'], dict):
        shape = result['result'].get('shape', (0, 0))
        columns = result['result'].get('columns', [])
        
        print(f"✓ Successfully loaded!")
        print(f"  Rows: {shape[0]}")
        print(f"  Columns: {shape[1]}")
        print(f"  Column names: {', '.join(columns)}")
    else:
        # File loaded but didn't get metadata
        print("✓ File loaded successfully")
        
        # Get info manually
        info_response = agent.query("Show df.shape and df.columns")
        print(info_response['answer'])
else:
    # Loading failed
    print(f"✗ Failed to load file")
    print(f"  Error: {result.get('error', 'Unknown error')}")
    print("\nTroubleshooting:")
    print("1. Check if file path is correct")
    print("2. Make sure file exists")
    print("3. Verify file is a valid CSV")
    exit(1)

print("\n" + "="*60)
print("Data loaded! Now you can query it...")
print("="*60)

# Example queries
print("\n--- Basic Exploration ---")

response = agent.query("Show the first 5 rows of df")
print(f"\nFirst 5 rows:")
print(response['answer'])

response = agent.query("Show df.info()")
print(f"\nData info:")
print(response['answer'])

response = agent.query("Show df.describe()")
print(f"\nSummary statistics:")
print(response['answer'])

print("\n✓ Done! You can now continue querying your data.")