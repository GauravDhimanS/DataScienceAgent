"""
Test suite for Python REPL Executor
Tests all core functionality including execution, state management, and error handling
"""

from python_repl import PythonREPL
import json


def test_basic_execution():
    """Test basic code execution"""
    print("\n=== Test: Basic Execution ===")
    repl = PythonREPL()
    
    # Test simple expression
    result = repl.execute("2 + 2")
    assert result['success'], "Execution should succeed"
    assert result['result'] == 4, "Result should be 4"
    print("✓ Simple expression: 2 + 2 =", result['result'])
    
    # Test print statement
    result = repl.execute("print('Hello, World!')")
    assert result['success'], "Execution should succeed"
    assert 'Hello, World!' in result['output'], "Output should contain message"
    print("✓ Print statement:", result['output'].strip())


def test_state_persistence():
    """Test that variables persist across executions"""
    print("\n=== Test: State Persistence ===")
    repl = PythonREPL()
    
    # Set a variable
    result = repl.execute("x = 10")
    assert result['success'], "Variable assignment should succeed"
    print("✓ Set x = 10")
    
    # Use the variable
    result = repl.execute("y = x * 2")
    assert result['success'], "Using previous variable should succeed"
    print("✓ Set y = x * 2")
    
    # Verify both variables exist
    result = repl.execute("print(f'x={x}, y={y}')")
    assert 'x=10, y=20' in result['output'], "Both variables should be accessible"
    print("✓ State persisted:", result['output'].strip())


def test_error_handling():
    """Test error handling and traceback capture"""
    print("\n=== Test: Error Handling ===")
    repl = PythonREPL()
    
    # Test division by zero
    result = repl.execute("1 / 0")
    assert not result['success'], "Should fail"
    assert result['error']['type'] == 'ZeroDivisionError', "Should catch ZeroDivisionError"
    print("✓ Caught ZeroDivisionError:", result['error']['message'])
    
    # Test undefined variable
    result = repl.execute("undefined_variable")
    assert not result['success'], "Should fail"
    assert result['error']['type'] == 'NameError', "Should catch NameError"
    print("✓ Caught NameError:", result['error']['message'])
    
    # Verify REPL continues after error
    result = repl.execute("2 + 2")
    assert result['success'], "REPL should continue after error"
    print("✓ REPL continues after error")


def test_multiline_code():
    """Test execution of multi-line code blocks"""
    print("\n=== Test: Multi-line Code ===")
    repl = PythonREPL()
    
    code = """
def greet(name):
    return f"Hello, {name}!"

result = greet("Alice")
print(result)
"""
    
    result = repl.execute(code)
    assert result['success'], "Multi-line code should execute"
    assert 'Hello, Alice!' in result['output'], "Function should execute"
    print("✓ Multi-line code executed:", result['output'].strip())


def test_data_structures():
    """Test working with data structures"""
    print("\n=== Test: Data Structures ===")
    repl = PythonREPL()
    
    # Create a list
    result = repl.execute("numbers = [1, 2, 3, 4, 5]")
    assert result['success'], "List creation should succeed"
    print("✓ Created list")
    
    # List comprehension
    result = repl.execute("squares = [x**2 for x in numbers]")
    assert result['success'], "List comprehension should succeed"
    print("✓ List comprehension executed")
    
    # Verify results
    result = repl.execute("squares")
    assert result['result'] == [1, 4, 9, 16, 25], "Squares should be calculated"
    print("✓ Squares calculated:", result['result'])


def test_imports():
    """Test importing and using modules"""
    print("\n=== Test: Imports ===")
    repl = PythonREPL()
    
    # Import standard library
    result = repl.execute("import math")
    assert result['success'], "Import should succeed"
    print("✓ Imported math module")
    
    # Use imported module
    result = repl.execute("math.sqrt(16)")
    assert result['success'], "Using module should succeed"
    assert result['result'] == 4.0, "sqrt(16) should be 4.0"
    print("✓ Used math.sqrt(16) =", result['result'])
    
    # Import with alias
    result = repl.execute("import json as j")
    assert result['success'], "Import with alias should succeed"
    print("✓ Imported with alias")


def test_namespace_operations():
    """Test namespace manipulation"""
    print("\n=== Test: Namespace Operations ===")
    repl = PythonREPL()
    
    # Set variables
    repl.execute("a = 1")
    repl.execute("b = 2")
    repl.execute("c = 3")
    
    # List variables
    vars_list = repl.list_variables()
    assert 'a' in vars_list, "Variable 'a' should be listed"
    assert 'b' in vars_list, "Variable 'b' should be listed"
    assert 'c' in vars_list, "Variable 'c' should be listed"
    print("✓ Listed variables:", vars_list)
    
    # Get variable
    value = repl.get_variable('a')
    assert value == 1, "Should retrieve correct value"
    print("✓ Retrieved variable 'a' =", value)
    
    # Set variable directly
    repl.set_variable('d', 42)
    result = repl.execute("d")
    assert result['result'] == 42, "Should access set variable"
    print("✓ Set and accessed variable 'd' =", result['result'])


def test_history():
    """Test execution history tracking"""
    print("\n=== Test: History ===")
    repl = PythonREPL()
    
    # Execute multiple commands
    repl.execute("x = 1")
    repl.execute("y = 2")
    repl.execute("z = x + y")
    
    # Get history
    history = repl.get_history()
    assert len(history) == 3, "Should have 3 history entries"
    print("✓ History has", len(history), "entries")
    
    # Get last 2 entries
    recent = repl.get_history(2)
    assert len(recent) == 2, "Should return 2 recent entries"
    print("✓ Retrieved last 2 entries")
    
    # Verify history content
    assert history[0]['code'] == "x = 1", "First command should be recorded"
    print("✓ History content verified")


def test_reset():
    """Test namespace reset"""
    print("\n=== Test: Reset ===")
    repl = PythonREPL()
    
    # Set some variables
    repl.execute("x = 100")
    repl.execute("y = 200")
    
    # Verify they exist
    result = repl.execute("x + y")
    assert result['success'], "Variables should exist"
    print("✓ Variables exist before reset")
    
    # Reset
    repl.reset()
    print("✓ Reset executed")
    
    # Verify variables are gone
    result = repl.execute("x")
    assert not result['success'], "Variables should be cleared"
    assert result['error']['type'] == 'NameError', "Should get NameError"
    print("✓ Variables cleared after reset")
    
    # Verify history cleared
    assert len(repl.get_history()) == 0, "History should be cleared"
    print("✓ History cleared")


def test_file_execution():
    """Test executing Python files"""
    print("\n=== Test: File Execution ===")
    repl = PythonREPL()
    
    # Create a test file
    test_code = """
# Test file
import math

def calculate():
    return math.pi * 2

result = calculate()
print(f"Result: {result}")
"""
    
    with open('/tmp/test_script.py', 'w') as f:
        f.write(test_code)
    
    # Execute the file
    result = repl.execute_file('/tmp/test_script.py')
    assert result['success'], "File execution should succeed"
    assert 'Result:' in result['output'], "Should contain output"
    print("✓ File executed successfully")
    print("  Output:", result['output'].strip())
    
    # Verify function is available in namespace
    result = repl.execute("calculate()")
    assert result['success'], "Function from file should be accessible"
    print("✓ Function from file accessible")


def test_complex_data_science_operations():
    """Test operations typical in data science"""
    print("\n=== Test: Data Science Operations ===")
    repl = PythonREPL()
    
    # Create sample data
    code = """
data = {
    'name': ['Alice', 'Bob', 'Charlie'],
    'age': [25, 30, 35],
    'score': [85, 90, 88]
}
"""
    result = repl.execute(code)
    assert result['success'], "Data creation should succeed"
    print("✓ Created sample data")
    
    # Perform calculations
    result = repl.execute("avg_age = sum(data['age']) / len(data['age'])")
    assert result['success'], "Calculation should succeed"
    print("✓ Calculated average age")
    
    # Verify result
    result = repl.execute("avg_age")
    assert result['result'] == 30.0, "Average should be 30.0"
    print("✓ Average age =", result['result'])


def test_output_capture():
    """Test capturing different types of output"""
    print("\n=== Test: Output Capture ===")
    repl = PythonREPL()
    
    # Test multiple print statements
    code = """
print("Line 1")
print("Line 2")
print("Line 3")
"""
    result = repl.execute(code)
    assert result['success'], "Should execute successfully"
    assert result['output'].count('\n') >= 3, "Should capture all lines"
    print("✓ Captured multiple print statements")
    
    # Test expression result vs print
    result = repl.execute("5 * 5")
    assert result['result'] == 25, "Should capture expression result"
    assert '25' in result['output'], "Should also print result"
    print("✓ Captured both result and output")


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("Python REPL Executor - Test Suite")
    print("=" * 60)
    
    tests = [
        test_basic_execution,
        test_state_persistence,
        test_error_handling,
        test_multiline_code,
        test_data_structures,
        test_imports,
        test_namespace_operations,
        test_history,
        test_reset,
        test_file_execution,
        test_complex_data_science_operations,
        test_output_capture,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"\n✗ FAILED: {test.__name__}")
            print(f"  {e}")
            failed += 1
        except Exception as e:
            print(f"\n✗ ERROR: {test.__name__}")
            print(f"  {type(e).__name__}: {e}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
