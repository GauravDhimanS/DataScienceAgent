from data_science_agent import DataScienceAgent

# Create agent
agent = DataScienceAgent()

# Load data
agent.load_data('Data_1.csv', variable_name='df')

# Ask questions - be clear and specific
response = agent.query("""
The DataFrame 'df' has columns: ID, Age, CustomerSince, HighestSpend, ZipCode, HiddenScore, MonthlyAverageSpend, Level.
Create a classifier ML model for column 'Level' and present the confusion matrix along with recall f1 and accuracy scores. Iterate among various models
to reach a maximum f1 score. Also, you can try to perform hyperparameter tuning if the model permits. Towards the end explain the code as well as the results generated.
The most important requirement is that ***I need f1 score of more than 0.9.*** THIS IS IMPERATIVE! Try as many models as many times to reach this f1 score!                       
""")

print("\n" + "="*60)
print("ANSWER:", response['answer'])
print("="*60)

if response.get('result') is not None:
    print("\nRESULT:")
    print(response['result'])

if response.get('code'):
    print("\nCODE GENERATED:")
    print(response['code'])

print("\n" + "="*60)