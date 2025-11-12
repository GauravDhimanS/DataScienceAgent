# Python REPL Executor - Complete Documentation

## Overview

A stateful Python REPL (Read-Eval-Print Loop) executor designed for data science agents. This REPL maintains execution context across multiple code executions, captures output, handles errors gracefully, and provides comprehensive state management.

## Key Features

✅ **Stateful Execution** - Variables and imports persist across executions  
✅ **Output Capture** - Captures stdout, stderr, and expression results  
✅ **Error Handling** - Graceful error handling with full tracebacks  
✅ **History Tracking** - Maintains execution history  
✅ **Namespace Management** - Inspect and manipulate variables  
✅ **File Execution** - Execute Python scripts in the REPL context  
✅ **Package Installation** - Install packages on-the-fly  

---

## Installation

No external dependencies required! Uses only Python standard library.

```python
from python_repl import PythonREPL
```

---

## Quick Start

```python
# Create REPL instance
repl = PythonREPL()

# Execute code
result = repl.execute("2 + 2")
print(result['result'])  # Output: 4

# State persists
repl.execute("x = 10")
repl.execute("y = 20")
result = repl.execute("x + y")
print(result['result'])  # Output: 30
```

---

## API Reference

### Class: `PythonREPL`

#### Constructor

```python
repl = PythonREPL()
```

Creates a new REPL instance with an isolated namespace.

---

#### Method: `execute(code, timeout=None)`

Execute Python code and return results.

**Parameters:**
- `code` (str): Python code to execute
- `timeout` (float, optional): Timeout in seconds (not implemented yet)

**Returns:** Dictionary with the following keys:
- `success` (bool): Whether execution succeeded
- `output` (str): Captured stdout/stderr
- `error` (dict|None): Error information if execution failed
  - `type` (str): Exception type name
  - `message` (str): Exception message
  - `traceback` (str): Full traceback
- `result` (Any): Result of last expression (if any)
- `execution_count` (int): Execution number
- `code` (str): The executed code

**Example:**
```python
result = repl.execute("import math; math.sqrt(16)")

if result['success']:
    print(f"Result: {result['result']}")  # Result: 4.0
    print(f"Output: {result['output']}")
else:
    print(f"Error: {result['error']['message']}")
```

---

#### Method: `execute_file(filepath)`

Execute a Python file in the REPL namespace.

**Parameters:**
- `filepath` (str): Path to Python file

**Returns:** Same dictionary format as `execute()`

**Example:**
```python
result = repl.execute_file('analysis.py')
if result['success']:
    print("File executed successfully")
```

---

#### Method: `get_variable(name)`

Retrieve a variable from the namespace.

**Parameters:**
- `name` (str): Variable name

**Returns:** Variable value

**Example:**
```python
repl.execute("data = [1, 2, 3]")
data = repl.get_variable('data')
print(data)  # [1, 2, 3]
```

---

#### Method: `set_variable(name, value)`

Set a variable in the namespace.

**Parameters:**
- `name` (str): Variable name
- `value` (Any): Value to set

**Example:**
```python
repl.set_variable('config', {'debug': True})
result = repl.execute("config")
print(result['result'])  # {'debug': True}
```

---

#### Method: `list_variables()`

List all user-defined variables in the namespace.

**Returns:** Dictionary mapping variable names to type strings

**Example:**
```python
repl.execute("x = 10")
repl.execute("y = 'hello'")
repl.execute("z = [1, 2, 3]")

vars = repl.list_variables()
print(vars)
# Output: {'x': 'int', 'y': 'str', 'z': 'list'}
```

---

#### Method: `get_history(n=None)`

Get execution history.

**Parameters:**
- `n` (int, optional): Number of recent entries (None for all)

**Returns:** List of history entries

**Example:**
```python
repl.execute("x = 1")
repl.execute("y = 2")
repl.execute("x + y")

history = repl.get_history(2)  # Get last 2
for entry in history:
    print(f"[{entry['execution_count']}] {entry['code']}")
```

---

#### Method: `reset()`

Reset the REPL namespace, clearing all variables and history.

**Example:**
```python
repl.execute("x = 100")
repl.reset()
result = repl.execute("x")  # NameError: x is not defined
```

---

#### Method: `install_package(package)`

Install a Python package using pip.

**Parameters:**
- `package` (str): Package name

**Returns:** Dictionary with:
- `success` (bool): Whether installation succeeded
- `output` (str): Installation output
- `error` (str|None): Error message if failed

**Example:**
```python
result = repl.install_package('numpy')
if result['success']:
    repl.execute("import numpy as np")
```

---

## Usage Patterns

### Pattern 1: Data Analysis Workflow

```python
repl = PythonREPL()

# Load data
repl.execute("""
data = [
    {'name': 'Alice', 'score': 85},
    {'name': 'Bob', 'score': 92},
    {'name': 'Charlie', 'score': 78}
]
""")

# Calculate average
repl.execute("avg = sum(d['score'] for d in data) / len(data)")

# Get result
result = repl.execute("avg")
print(f"Average score: {result['result']}")
```

### Pattern 2: Interactive Data Exploration

```python
repl = PythonREPL()

# Import libraries
repl.execute("import json")

# Load data from file
repl.execute("""
with open('data.json', 'r') as f:
    dataset = json.load(f)
""")

# Explore data
result = repl.execute("len(dataset)")
print(f"Dataset size: {result['result']}")

result = repl.execute("list(dataset[0].keys())")
print(f"Columns: {result['result']}")
```

### Pattern 3: Multi-step Processing

```python
repl = PythonREPL()

steps = [
    "raw_data = [1, 2, 3, 4, 5]",
    "processed = [x * 2 for x in raw_data]",
    "filtered = [x for x in processed if x > 5]",
    "result = sum(filtered)"
]

for step in steps:
    result = repl.execute(step)
    if not result['success']:
        print(f"Error at step: {step}")
        break

final = repl.execute("result")
print(f"Final result: {final['result']}")
```

### Pattern 4: Error Recovery

```python
repl = PythonREPL()

# Set up initial state
repl.execute("valid_data = [1, 2, 3]")

# Try risky operation
result = repl.execute("invalid_operation()")

if not result['success']:
    print(f"Error: {result['error']['message']}")
    print("Recovering...")
    
    # State is preserved, can continue
    result = repl.execute("sum(valid_data)")
    print(f"Recovered: {result['result']}")
```

---

## Best Practices

### 1. Always Check Success

```python
result = repl.execute(code)
if result['success']:
    # Use result
    pass
else:
    # Handle error
    print(result['error']['message'])
```

### 2. Use Multi-line Strings for Complex Code

```python
code = """
def analyze_data(values):
    return {
        'mean': sum(values) / len(values),
        'max': max(values),
        'min': min(values)
    }

results = analyze_data([1, 2, 3, 4, 5])
"""
repl.execute(code)
```

### 3. Separate Setup from Computation

```python
# Setup phase
repl.execute("import pandas as pd")
repl.execute("import numpy as np")

# Computation phase
result = repl.execute("pd.DataFrame({'A': [1,2,3]}).describe()")
```

### 4. Use Variables for Large Data

```python
# Don't pass large data in code strings
# Instead, use set_variable
repl.set_variable('large_dataset', my_data)

# Then operate on it
repl.execute("processed = process_data(large_dataset)")
```

---

## Integration with Data Science Agent

### Example: Agent Code Executor

```python
class DataScienceAgent:
    def __init__(self):
        self.repl = PythonREPL()
        self.setup_environment()
    
    def setup_environment(self):
        """Install and import common libraries"""
        # Install packages
        packages = ['numpy', 'pandas', 'matplotlib']
        for pkg in packages:
            self.repl.install_package(pkg)
        
        # Import commonly used libraries
        self.repl.execute("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
        """)
    
    def execute_analysis(self, code):
        """Execute analysis code and return results"""
        result = self.repl.execute(code)
        return result
    
    def load_data(self, filepath):
        """Load data into REPL"""
        code = f"df = pd.read_csv('{filepath}')"
        return self.repl.execute(code)
    
    def get_dataframe_info(self):
        """Get information about loaded dataframe"""
        results = {}
        
        # Shape
        r = self.repl.execute("df.shape")
        results['shape'] = r['result']
        
        # Columns
        r = self.repl.execute("list(df.columns)")
        results['columns'] = r['result']
        
        return results

# Usage
agent = DataScienceAgent()
agent.load_data('sales.csv')
info = agent.get_dataframe_info()
print(f"Data shape: {info['shape']}")
print(f"Columns: {info['columns']}")
```

---

## Advanced Features

### Accessing Execution History

```python
# Get all history
history = repl.get_history()

# Get last N entries
recent = repl.get_history(5)

# Replay history
for entry in repl.get_history():
    print(f"[{entry['execution_count']}] {entry['code']}")
    if entry.get('output'):
        print(f"Output: {entry['output']}")
```

### Namespace Inspection

```python
# List all variables
variables = repl.list_variables()
for name, type_name in variables.items():
    value = repl.get_variable(name)
    print(f"{name} ({type_name}): {value}")
```

### Expression vs Statement Handling

The REPL intelligently handles both expressions and statements:

```python
# Expression - returns result
result = repl.execute("2 + 2")
print(result['result'])  # 4

# Statement - no result
result = repl.execute("x = 10")
print(result['result'])  # None

# Expression with side effects
result = repl.execute("print('hello'); 2 + 2")
print(result['output'])  # hello
print(result['result'])  # None (because of print)
```

---

## Testing

Run the test suite:

```bash
python test_repl.py
```

Run the interactive demo:

```bash
python demo_repl.py
```

Run the interactive REPL:

```bash
python python_repl.py
```

---

## Limitations & Future Enhancements

### Current Limitations
- No timeout mechanism (can run indefinitely)
- No resource limits (memory, CPU)
- No async execution support
- Package installation doesn't check compatibility

### Planned Enhancements
- [ ] Execution timeout with configurable limits
- [ ] Resource monitoring and limits
- [ ] Async execution support
- [ ] Better package management
- [ ] Execution sandboxing for security
- [ ] Support for interactive input
- [ ] Code formatting and linting integration
- [ ] Profiling and performance metrics

---

## Security Considerations

⚠️ **Important:** This REPL executes arbitrary code. Use appropriate security measures:

1. **Input Validation**: Validate code before execution
2. **Sandboxing**: Run in isolated environment (container/VM)
3. **Resource Limits**: Implement timeout and memory limits
4. **Access Control**: Restrict filesystem and network access
5. **Audit Logging**: Log all executions for security review

---

## Contributing

This REPL is designed to be the foundation for a data science agent. Contributions welcome!

---

## License

Open source - use freely in your projects!

---

## Questions?

The REPL is ready to be integrated into your data science agent. Next steps:
1. Integrate with LLM for code generation
2. Add data visualization capture
3. Implement result caching
4. Add security sandboxing

Happy coding! 🚀
