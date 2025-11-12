"""
Python REPL Executor for Data Science Agent
Handles code execution with state persistence, output capture, and error handling
"""

import sys
import io
import traceback
from contextlib import redirect_stdout, redirect_stderr
from typing import Dict, Any, Tuple, Optional
import json


class PythonREPL:
    """
    A stateful Python REPL that executes code and captures output.
    Maintains execution context across multiple calls.
    """
    
    def __init__(self):
        """Initialize REPL with a persistent execution namespace"""
        self.namespace: Dict[str, Any] = {
            '__builtins__': __builtins__,
            '__name__': '__main__',
            '__doc__': None,
        }
        self.execution_count = 0
        self.history = []
        
    def execute(self, code: str, timeout: Optional[float] = None) -> Dict[str, Any]:
        """
        Execute Python code and return results
        
        Args:
            code: Python code to execute
            timeout: Optional timeout in seconds (not implemented yet)
            
        Returns:
            Dictionary containing:
                - success: bool
                - output: captured stdout
                - error: error message if any
                - result: result of last expression
                - execution_count: number of executions
        """
        self.execution_count += 1
        
        # Capture stdout and stderr
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        result = {
            'success': False,
            'output': '',
            'error': None,
            'result': None,
            'execution_count': self.execution_count,
            'code': code
        }
        
        try:
            # Redirect output streams
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                # Try to evaluate as expression first (for REPL-like behavior)
                try:
                    # Compile to check if it's an expression
                    compiled = compile(code, '<repl>', 'eval')
                    exec_result = eval(compiled, self.namespace)
                    
                    # If evaluation succeeds and returns non-None, capture it
                    if exec_result is not None:
                        result['result'] = exec_result
                        print(exec_result)  # Print to stdout like a REPL
                        
                except SyntaxError:
                    # Not an expression, execute as statement(s)
                    exec(code, self.namespace)
            
            # If no explicit expression result, try common result variables
            if result['result'] is None:
                for var_name in ('answer', 'result', '_result'):
                    if var_name in self.namespace:
                        result['result'] = self.namespace[var_name]
                        break

            # Capture outputs
            result['output'] = stdout_capture.getvalue()
            stderr_output = stderr_capture.getvalue()
            if stderr_output:
                result['output'] += '\n' + stderr_output
                
            result['success'] = True
            
            # Store in history
            self.history.append({
                'code': code,
                'output': result['output'],
                'result': result['result'],
                'execution_count': self.execution_count
            })
            
        except Exception as e:
            # Capture full traceback
            result['error'] = {
                'type': type(e).__name__,
                'message': str(e),
                'traceback': traceback.format_exc()
            }
            result['output'] = stderr_capture.getvalue()
            
        return result
    
    def execute_file(self, filepath: str) -> Dict[str, Any]:
        """
        Execute a Python file in the REPL namespace
        
        Args:
            filepath: Path to Python file
            
        Returns:
            Execution result dictionary
        """
        try:
            with open(filepath, 'r') as f:
                code = f.read()
            return self.execute(code)
        except FileNotFoundError:
            return {
                'success': False,
                'output': '',
                'error': {
                    'type': 'FileNotFoundError',
                    'message': f'File not found: {filepath}',
                    'traceback': ''
                },
                'result': None,
                'execution_count': self.execution_count
            }
    
    def get_variable(self, name: str) -> Any:
        """Get a variable from the namespace"""
        return self.namespace.get(name)
    
    def set_variable(self, name: str, value: Any) -> None:
        """Set a variable in the namespace"""
        self.namespace[name] = value
    
    def list_variables(self) -> Dict[str, str]:
        """
        List all user-defined variables in namespace
        
        Returns:
            Dictionary of variable names to their type strings
        """
        user_vars = {}
        for name, value in self.namespace.items():
            # Filter out built-ins and private variables
            if not name.startswith('_'):
                user_vars[name] = type(value).__name__
        return user_vars
    
    def reset(self) -> None:
        """Reset the REPL namespace"""
        self.namespace = {
            '__builtins__': __builtins__,
            '__name__': '__main__',
            '__doc__': None,
        }
        self.execution_count = 0
        self.history = []
    
    def get_history(self, n: Optional[int] = None) -> list:
        """
        Get execution history
        
        Args:
            n: Number of recent entries to return (None for all)
            
        Returns:
            List of execution history entries
        """
        if n is None:
            return self.history
        return self.history[-n:]
    
    def install_package(self, package: str) -> Dict[str, Any]:
        """
        Install a package using pip
        
        Args:
            package: Package name to install
            
        Returns:
            Result dictionary
        """
        import subprocess
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '--break-system-packages', package],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout + result.stderr,
                'error': None if result.returncode == 0 else result.stderr
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': str(e)
            }


def main():
    """Interactive REPL demo"""
    repl = PythonREPL()
    
    print("Python REPL Executor")
    print("=" * 50)
    print("Type 'exit' or 'quit' to exit")
    print("Type 'reset' to reset namespace")
    print("Type 'vars' to list variables")
    print("Type 'history' to see execution history")
    print("=" * 50)
    print()
    
    while True:
        try:
            # Get input
            code = input(f"[{repl.execution_count + 1}] >>> ")
            
            # Handle special commands
            if code.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
            elif code.lower() == 'reset':
                repl.reset()
                print("Namespace reset.")
                continue
            elif code.lower() == 'vars':
                vars_list = repl.list_variables()
                print("Variables:")
                for name, type_str in vars_list.items():
                    print(f"  {name}: {type_str}")
                continue
            elif code.lower() == 'history':
                for entry in repl.get_history():
                    print(f"[{entry['execution_count']}] {entry['code']}")
                    if entry['output']:
                        print(f"    Output: {entry['output']}")
                continue
            elif not code.strip():
                continue
            
            # Execute code
            result = repl.execute(code)
            
            # Display results
            if result['success']:
                if result['output']:
                    print(result['output'])
            else:
                print(f"Error: {result['error']['type']}")
                print(result['error']['message'])
                if result['error']['traceback']:
                    print(result['error']['traceback'])
                    
        except KeyboardInterrupt:
            print("\nKeyboardInterrupt")
            continue
        except EOFError:
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
