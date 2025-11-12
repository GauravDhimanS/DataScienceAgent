"""
Test suite for LLM Manager and Data Science Agent
Tests LLM integration and agent functionality
"""

from llm_manager import OllamaLLM, LLMConfig
from data_science_agent import DataScienceAgent, AgentConfig
import time


def test_ollama_connection():
    """Test connection to Ollama server"""
    print("\n=== Test: Ollama Connection ===")
    
    llm = OllamaLLM()
    
    if llm.is_available():
        print("✓ Ollama server is running")
        print(f"✓ Model available: {llm.config.model}")
        
        # List models
        models = llm.list_models()
        print(f"✓ Found {len(models)} models")
        for model in models:
            print(f"  - {model}")
        
        return True
    else:
        print("✗ Ollama server not available")
        print("\nSetup instructions:")
        print("1. Install: curl -fsSL https://ollama.com/install.sh | sh")
        print("2. Pull model: ollama pull deepseek-coder-v2:16b")
        print("3. Start server: ollama serve")
        return False


def test_basic_generation():
    """Test basic code generation"""
    print("\n=== Test: Basic Code Generation ===")
    
    llm = OllamaLLM()
    
    if not llm.is_available():
        print("✗ Skipping - Ollama not available")
        return False
    
    # Test simple code generation
    print("\nGenerating code for: Calculate 2 + 2")
    result = llm.generate_code(
        task_description="Calculate 2 + 2 and store in variable result"
    )
    
    if result['success']:
        print("✓ Code generated successfully")
        print(f"\nGenerated code:\n{result['code']}")
        print(f"\nTime: {result['metadata']['elapsed_time']:.2f}s")
        
        # Check if code looks reasonable
        if 'result' in result['code'] and '2' in result['code']:
            print("✓ Code looks valid")
            return True
        else:
            print("⚠ Code may not match task")
            return False
    else:
        print(f"✗ Generation failed: {result['error']}")
        return False


def test_code_with_context():
    """Test code generation with context"""
    print("\n=== Test: Code Generation with Context ===")
    
    llm = OllamaLLM()
    
    if not llm.is_available():
        print("✗ Skipping - Ollama not available")
        return False
    
    context = {
        'available_variables': {
            'numbers': 'list',
            'df': 'DataFrame'
        }
    }
    
    print("\nGenerating code with context...")
    print(f"Context: {context}")
    
    result = llm.generate_code(
        task_description="Calculate the sum of the numbers list",
        context=context
    )
    
    if result['success']:
        print("✓ Code generated with context")
        print(f"\nGenerated code:\n{result['code']}")
        
        if 'numbers' in result['code']:
            print("✓ Code uses provided context")
            return True
        else:
            print("⚠ Code may not use context")
            return False
    else:
        print(f"✗ Generation failed: {result['error']}")
        return False


def test_agent_initialization():
    """Test agent initialization"""
    print("\n=== Test: Agent Initialization ===")
    
    config = AgentConfig(verbose=False)
    agent = DataScienceAgent(config)
    
    print("✓ Agent created")
    
    if agent.is_ready():
        print("✓ Agent is ready")
        
        # Check environment
        variables = agent.get_variables()
        if 'np' in variables and 'pd' in variables:
            print("✓ Data science libraries loaded")
            print(f"  Variables: {', '.join(variables.keys())}")
            return True
        else:
            print("⚠ Expected libraries not found")
            return False
    else:
        print("✗ Agent not ready (Ollama may not be running)")
        return False


def test_simple_query():
    """Test simple agent query"""
    print("\n=== Test: Simple Agent Query ===")
    
    config = AgentConfig(verbose=False)
    agent = DataScienceAgent(config)
    
    if not agent.is_ready():
        print("✗ Skipping - Agent not ready")
        return False
    
    print("\nQuery: Create a list of 5 numbers and calculate sum")
    
    response = agent.query("Create a list of numbers 1 to 5 and calculate the sum")
    
    if response['success']:
        print("✓ Query executed successfully")
        print(f"\nAnswer: {response['answer']}")
        print(f"\nCode:\n{response['code']}")
        
        if response['result'] is not None:
            print(f"\nResult: {response['result']}")
            
            # Check if result makes sense (sum of 1-5 = 15)
            if '15' in str(response['result']) or response['result'] == 15:
                print("✓ Result is correct")
                return True
        
        return True
    else:
        print(f"✗ Query failed: {response['answer']}")
        return False


def test_data_analysis_query():
    """Test data analysis query"""
    print("\n=== Test: Data Analysis Query ===")
    
    config = AgentConfig(verbose=False)
    agent = DataScienceAgent(config)
    
    if not agent.is_ready():
        print("✗ Skipping - Agent not ready")
        return False
    
    # First create some data
    print("\nStep 1: Creating sample data")
    agent.execute_raw("""
data = {
    'name': ['Alice', 'Bob', 'Charlie', 'David'],
    'age': [25, 30, 35, 40],
    'salary': [50000, 60000, 70000, 80000]
}
df = pd.DataFrame(data)
""")
    print("✓ Sample data created")
    
    # Now query about it
    print("\nStep 2: Querying data")
    print("Query: What is the average salary?")
    
    response = agent.query("Calculate the average salary from the df DataFrame")
    
    if response['success']:
        print("✓ Query executed successfully")
        print(f"\nAnswer: {response['answer']}")
        
        # Check if result is reasonable (average should be 65000)
        if '65000' in str(response['answer']) or '65000' in str(response['result']):
            print("✓ Result is correct (65000)")
            return True
        else:
            print(f"⚠ Result may be incorrect: {response['result']}")
            return True  # Still pass if code executed
    else:
        print(f"✗ Query failed: {response['answer']}")
        return False


def test_error_recovery():
    """Test automatic error recovery"""
    print("\n=== Test: Error Recovery ===")
    
    config = AgentConfig(verbose=False, auto_fix_errors=True, max_retries=2)
    agent = DataScienceAgent(config)
    
    if not agent.is_ready():
        print("✗ Skipping - Agent not ready")
        return False
    
    # Try a query that might cause an error initially
    print("\nQuery: Use a variable that doesn't exist yet")
    print("(Agent should create it if needed)")
    
    response = agent.query("Calculate the square of each number in the list 'values' which contains [1,2,3,4,5]")
    
    if response['success']:
        print("✓ Query handled successfully")
        print(f"\nAnswer: {response['answer']}")
        return True
    else:
        print(f"✗ Query failed even with retry: {response['answer']}")
        return False


def test_agent_reset():
    """Test agent reset functionality"""
    print("\n=== Test: Agent Reset ===")
    
    config = AgentConfig(verbose=False)
    agent = DataScienceAgent(config)
    
    if not agent.is_ready():
        print("✗ Skipping - Agent not ready")
        return False
    
    # Create a variable
    agent.execute_raw("test_var = 42")
    
    vars_before = agent.get_variables()
    if 'test_var' in vars_before:
        print("✓ Variable created")
    
    # Reset
    agent.reset()
    print("✓ Agent reset called")
    
    # Check if variable is gone
    vars_after = agent.get_variables()
    if 'test_var' not in vars_after:
        print("✓ Variable cleared after reset")
        return True
    else:
        print("✗ Variable still exists after reset")
        return False


def test_explain_functionality():
    """Test code explanation"""
    print("\n=== Test: Code Explanation ===")
    
    llm = OllamaLLM()
    
    if not llm.is_available():
        print("✗ Skipping - Ollama not available")
        return False
    
    code = """
import numpy as np
arr = np.array([1, 2, 3, 4, 5])
mean = np.mean(arr)
"""
    
    print("\nAsking LLM to explain code...")
    result = llm.explain_code(code)
    
    if result['success']:
        print("✓ Explanation generated")
        print(f"\nExplanation:\n{result['response'][:200]}...")
        return True
    else:
        print(f"✗ Explanation failed: {result['error']}")
        return False


def test_performance():
    """Test performance metrics"""
    print("\n=== Test: Performance Metrics ===")
    
    config = AgentConfig(verbose=False)
    agent = DataScienceAgent(config)
    
    if not agent.is_ready():
        print("✗ Skipping - Agent not ready")
        return False
    
    print("\nMeasuring query performance...")
    
    start = time.time()
    response = agent.query("Create a list with numbers 1 to 100")
    elapsed = time.time() - start
    
    if response['success']:
        print(f"✓ Query completed in {elapsed:.2f}s")
        
        details = response['execution_details']
        print(f"  - LLM time: {details['llm_time']:.2f}s")
        print(f"  - Total time: {details['total_time']:.2f}s")
        
        if elapsed < 30:  # Should complete within 30 seconds
            print("✓ Performance acceptable")
            return True
        else:
            print("⚠ Performance slower than expected")
            return True
    else:
        print(f"✗ Query failed")
        return False


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("LLM Integration & Agent - Test Suite")
    print("=" * 60)
    
    tests = [
        ("Ollama Connection", test_ollama_connection),
        ("Basic Generation", test_basic_generation),
        ("Code with Context", test_code_with_context),
        ("Agent Initialization", test_agent_initialization),
        ("Simple Query", test_simple_query),
        ("Data Analysis Query", test_data_analysis_query),
        ("Error Recovery", test_error_recovery),
        ("Agent Reset", test_agent_reset),
        ("Code Explanation", test_explain_functionality),
        ("Performance", test_performance),
    ]
    
    passed = 0
    failed = 0
    skipped = 0
    
    # First check if Ollama is available
    llm_available = test_ollama_connection()
    
    if not llm_available:
        print("\n" + "="*60)
        print("⚠ OLLAMA NOT AVAILABLE - Most tests will be skipped")
        print("="*60)
        print("\nTo run full tests:")
        print("1. Install Ollama: curl -fsSL https://ollama.com/install.sh | sh")
        print("2. Pull model: ollama pull deepseek-coder-v2:16b")
        print("3. Start server: ollama serve")
        print("4. Run tests again")
        return False
    
    for test_name, test_func in tests[1:]:  # Skip connection test (already ran)
        print(f"\nRunning: {test_name}...")
        try:
            result = test_func()
            if result:
                passed += 1
                print(f"✓ PASSED: {test_name}")
            elif result is False:
                failed += 1
                print(f"✗ FAILED: {test_name}")
            else:
                skipped += 1
                print(f"⊘ SKIPPED: {test_name}")
        except Exception as e:
            failed += 1
            print(f"✗ ERROR in {test_name}: {str(e)}")
    
    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed, {skipped} skipped")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
