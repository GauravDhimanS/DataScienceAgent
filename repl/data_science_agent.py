"""
Data Science Agent - Complete Integration
Combines Python REPL with Local LLM (DeepSeek Coder via Ollama)
"""

from python_repl import PythonREPL
from llm_manager import OllamaLLM, LLMConfig
import pandas as pd
from typing import Dict, Any, Optional, List
import json
from dataclasses import dataclass, asdict
import time


@dataclass
class AgentConfig:
    """Configuration for Data Science Agent"""
    llm_model: str = "deepseek-coder-v2:16b"
    max_retries: int = 3
    auto_fix_errors: bool = True
    verbose: bool = True


class DataScienceAgent:
    """
    AI-powered Data Science Agent
    Uses local LLM for code generation and Python REPL for execution
    """
    
    def __init__(self, config: Optional[AgentConfig] = None):
        """Initialize the agent"""
        self.config = config or AgentConfig()
        
        # Initialize REPL
        self.repl = PythonREPL()
        
        # Initialize LLM
        llm_config = LLMConfig(model=self.config.llm_model)
        self.llm = OllamaLLM(llm_config)
        
        # Setup data science environment
        self._setup_environment()
        
        # Track conversation and results
        self.query_history: List[Dict[str, Any]] = []
        
    def _setup_environment(self):
        """Pre-load common data science libraries"""
        if self.config.verbose:
            print("Setting up data science environment...")
        
        # First, try to install scikit-learn if not available
        try:
            import sklearn
        except ImportError:
            if self.config.verbose:
                print("Installing scikit-learn...")
            install_result = self.repl.install_package('scikit-learn')
            if install_result['success']:
                if self.config.verbose:
                    print("✓ scikit-learn installed")
            else:
                if self.config.verbose:
                    print("⚠ Could not install scikit-learn")
        
        setup_code = """
# Import common data science libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import json
import math
from typing import List, Dict, Any, Optional

# Try to import scikit-learn (sklearn is the import name for scikit-learn package)
try:
    import sklearn
    from sklearn.model_selection import train_test_split
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_squared_error, r2_score
except ImportError:
    sklearn = None
    print("Note: scikit-learn not available. Install with: pip install scikit-learn --break-system-packages")

# Configure matplotlib for non-interactive backend
plt.switch_backend('Agg')

# Pandas display options
pd.set_option('display.max_rows', 100)
pd.set_option('display.max_columns', 20)
pd.set_option('display.width', None)
"""
        result = self.repl.execute(setup_code)
        
        if result['success']:
            if self.config.verbose:
                print(" Environment ready (numpy, pandas, matplotlib, sklearn)")
        else:
            if self.config.verbose:
                print(f" Warning: Environment setup had issues: {result['error']}")
    
    def is_ready(self) -> bool:
        """Check if agent is ready (LLM and REPL working)"""
        # Check LLM
        if not self.llm.is_available():
            return False
        
        # Check REPL
        test_result = self.repl.execute("1 + 1")
        return test_result['success']
    
    def query(self, question: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a natural language query
        
        Args:
            question: User's natural language question
            context: Optional context (data info, constraints, etc.)
            
        Returns:
            Dictionary with:
                - success: bool
                - answer: str (formatted answer)
                - code: str (generated code)
                - result: Any (computation result)
                - execution_details: dict
        """
        start_time = time.time()
        
        if self.config.verbose:
            print(f"\n{'='*60}")
            print(f"Query: {question}")
            print(f"{'='*60}")
        
        # Build context from REPL state
        full_context = self._build_context(context)
        
        # Generate code using LLM
        if self.config.verbose:
            print("\n[1/3] Generating code with LLM...")
        
        llm_result = self.llm.generate_code(
            task_description=question,
            context=full_context
        )
        
        if not llm_result['success']:
            return {
                'success': False,
                'answer': f"Failed to generate code: {llm_result['error']}",
                'code': None,
                'result': None,
                'execution_details': {
                    'llm_error': llm_result['error']
                }
            }
        
        generated_code = llm_result['code']
        
        if self.config.verbose:
            print(f"✓ Code generated ({len(generated_code)} chars)")
            print(f"\nGenerated code:\n{generated_code}\n")
        
        # Execute code with retry logic
        if self.config.verbose:
            print("[2/3] Executing code in REPL...")
        
        execution_result = self._execute_with_retry(generated_code, question, full_context)
        
        # Format response
        if self.config.verbose:
            print("[3/3] Formatting response...")
        
        response = self._format_response(
            question=question,
            code=generated_code,
            execution_result=execution_result,
            llm_result=llm_result
        )
        
        # Add to history
        elapsed_time = time.time() - start_time
        response['execution_details']['total_time'] = elapsed_time
        
        self.query_history.append({
            'question': question,
            'response': response,
            'timestamp': time.time()
        })
        
        if self.config.verbose:
            print(f"\n✓ Query completed in {elapsed_time:.2f}s")
        
        return response
    
    def _build_context(self, custom_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Build context for LLM from REPL state"""
        context = {
            'available_variables': self.repl.list_variables()
        }
        
        # Add custom context
        if custom_context:
            context.update(custom_context)
        
        # Try to get DataFrame info if df exists
        df_result = self.repl.execute("df if 'df' in dir() else None")
        if df_result['success'] and df_result['result'] is not None:
            # Get basic info about the dataframe
            info_result = self.repl.execute("""
if 'df' in dir():
    info = {
        'shape': df.shape,
        'columns': list(df.columns),
        'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()}
    }
    info
else:
    None
""")
            if info_result['success'] and info_result['result']:
                context['dataframe_info'] = info_result['result']
        
        return context
    
    def _execute_with_retry(
        self,
        code: str,
        original_question: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute code with automatic error fixing and retry
        
        Args:
            code: Python code to execute
            original_question: Original user question
            context: Execution context
            
        Returns:
            Execution result from REPL
        """
        attempts = 0
        current_code = code
        
        while attempts < self.config.max_retries:
            attempts += 1
            
            if self.config.verbose and attempts > 1:
                print(f"\n  Retry attempt {attempts}/{self.config.max_retries}...")
            
            # Execute the code
            result = self.repl.execute(current_code)
            
            # If successful, return
            if result['success']:
                if self.config.verbose:
                    print(f"✓ Execution successful")
                return result
            
            # If failed and we should auto-fix
            if self.config.auto_fix_errors and attempts < self.config.max_retries:
                if self.config.verbose:
                    print(f"✗ Execution failed: {result['error']['message']}")
                    print(f"  Attempting to fix...")
                
                # Ask LLM to fix the error
                fix_result = self.llm.fix_code_error(
                    code=current_code,
                    error=result['error']['message'],
                    context=context
                )
                
                if fix_result['success'] and 'code' in fix_result:
                    current_code = fix_result['code']
                    if self.config.verbose:
                        print(f"  Generated fix, retrying...")
                else:
                    # Can't fix, return the error
                    if self.config.verbose:
                        print(f"  Could not generate fix")
                    return result
            else:
                # No more retries or auto-fix disabled
                return result
        
        # All retries exhausted
        return result
    
    def _format_response(
        self,
        question: str,
        code: str,
        execution_result: Dict[str, Any],
        llm_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Format the final response to user"""
        
        if execution_result['success']:
            # Successful execution
            answer_parts = []
            
            # Add output if any
            if execution_result['output']:
                answer_parts.append(execution_result['output'])
            
            # Add result if any
            if execution_result['result'] is not None:
                answer_parts.append(f"Result: {execution_result['result']}")
            
            answer = "\n".join(answer_parts) if answer_parts else "Code executed successfully"
            
            return {
                'success': True,
                'answer': answer,
                'code': code,
                'result': execution_result['result'],
                'output': execution_result['output'],
                'execution_details': {
                    'execution_count': execution_result['execution_count'],
                    'llm_time': llm_result['metadata']['elapsed_time'],
                    'attempts': 1
                }
            }
        else:
            # Failed execution
            return {
                'success': False,
                'answer': f"Execution failed: {execution_result['error']['message']}",
                'code': code,
                'result': None,
                'output': execution_result['output'],
                'execution_details': {
                    'error': execution_result['error'],
                    'llm_time': llm_result['metadata']['elapsed_time']
                }
            }
    
    def load_data(self, filepath: str, variable_name: str = 'df') -> Dict[str, Any]:
        """
        Load data file into REPL
        
        Args:
            filepath: Path to data file (csv, json, etc.)
            variable_name: Variable name to store data
            
        Returns:
            Result dictionary with:
                - success: bool
                - result: dict with shape, columns, dtypes (if success)
                - error: str (if failed)
                - output: str (loading message)
        """
        import os
        
        # Check if file exists
        if not os.path.exists(filepath):
            return {
                'success': False,
                'result': None,
                'error': f"File not found: {filepath}",
                'output': f"Current directory: {os.getcwd()}"
            }
        
        # Detect and read file using local pandas, then inject into REPL namespace
        try:
            if filepath.endswith('.csv'):
                df_obj = pd.read_csv(filepath)
            elif filepath.endswith('.json'):
                df_obj = pd.read_json(filepath)
            elif filepath.endswith('.xlsx') or filepath.endswith('.xls'):
                df_obj = pd.read_excel(filepath)
            else:
                return {
                    'success': False,
                    'result': None,
                    'error': f"Unsupported file type: {filepath}. Supported: .csv, .json, .xlsx, .xls"
                }
        except Exception as e:
            return {
                'success': False,
                'result': None,
                'error': f"Failed to read file: {e}"
            }

        # Inject into REPL namespace
        self.repl.set_variable(variable_name, df_obj)
        if variable_name != 'df':
            self.repl.set_variable('df', df_obj)

        # Prepare info
        info = {
            'shape': df_obj.shape,
            'columns': list(df_obj.columns),
            'dtypes': {col: str(dtype) for col, dtype in df_obj.dtypes.items()}
        }

        return {
            'success': True,
            'result': info,
            'error': None,
            'output': f"Loaded data: {info['shape'][0]} rows, {info['shape'][1]} columns"
        }
    
    def explain(self, code: Optional[str] = None) -> str:
        """
        Explain code (last executed code if not provided)
        
        Args:
            code: Optional code to explain
            
        Returns:
            Explanation string
        """
        if code is None:
            # Get last executed code
            history = self.repl.get_history(1)
            if not history:
                return "No code to explain"
            code = history[0]['code']
        
        result = self.llm.explain_code(code)
        
        if result['success']:
            return result['response']
        else:
            return f"Could not generate explanation: {result['error']}"
    
    def optimize(self, code: Optional[str] = None) -> Dict[str, Any]:
        """
        Optimize code (last executed code if not provided)
        
        Args:
            code: Optional code to optimize
            
        Returns:
            Dictionary with optimized code
        """
        if code is None:
            # Get last executed code
            history = self.repl.get_history(1)
            if not history:
                return {'success': False, 'error': 'No code to optimize'}
            code = history[0]['code']
        
        result = self.llm.optimize_code(code)
        
        if result['success']:
            return {
                'success': True,
                'original_code': code,
                'optimized_code': result['code'],
                'explanation': result.get('response', '')
            }
        else:
            return {
                'success': False,
                'error': result['error']
            }
    
    def chat(self, message: str) -> str:
        """
        Have a conversation with the agent
        
        Args:
            message: User message
            
        Returns:
            Agent response
        """
        result = self.llm.chat(message)
        
        if result['success']:
            return result['response']
        else:
            return f"Error: {result['error']}"
    
    def get_variables(self) -> Dict[str, str]:
        """Get all variables in REPL namespace"""
        return self.repl.list_variables()
    
    def get_history(self, n: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get query history"""
        if n is None:
            return self.query_history
        return self.query_history[-n:]
    
    def reset(self):
        """Reset the agent (clear REPL and conversation history)"""
        self.repl.reset()
        self.llm.clear_history()
        self.query_history = []
        self._setup_environment()
        
        if self.config.verbose:
            print("✓ Agent reset complete")
    
    def execute_raw(self, code: str) -> Dict[str, Any]:
        """
        Execute raw Python code directly (bypass LLM)
        
        Args:
            code: Python code to execute
            
        Returns:
            Execution result
        """
        return self.repl.execute(code)


def main():
    """Interactive demo of the Data Science Agent"""
    print("\n" + "="*60)
    print("DATA SCIENCE AGENT - Interactive Demo")
    print("="*60)
    print("\nInitializing agent...")
    
    # Create agent
    agent = DataScienceAgent()
    
    # Check if ready
    if not agent.is_ready():
        print("\n✗ Agent not ready!")
        print("\nPlease ensure:")
        print("1. Ollama is installed and running")
        print("2. Model is pulled: ollama pull deepseek-coder-v2:16b")
        print("\nCommands:")
        print("  Install: curl -fsSL https://ollama.com/install.sh | sh")
        print("  Pull model: ollama pull deepseek-coder-v2:16b")
        print("  Start server: ollama serve")
        return
    
    print("\n✓ Agent ready!")
    print(f"\nModel: {agent.config.llm_model}")
    print("Environment: numpy, pandas, matplotlib loaded")
    
    # Demo queries
    print("\n" + "="*60)
    print("Running Demo Queries")
    print("="*60)
    
    demo_queries = [
        "Create a list of numbers from 1 to 10 and calculate the mean",
        "Create a pandas DataFrame with columns 'name', 'age', 'salary' and 3 rows of sample data",
    ]
    
    for i, query in enumerate(demo_queries, 1):
        print(f"\n--- Demo Query {i} ---")
        input(f"Press Enter to run: '{query}'")
        
        response = agent.query(query)
        
        print(f"\n{'='*60}")
        print("RESPONSE:")
        print(f"{'='*60}")
        print(f"Success: {response['success']}")
        print(f"\nAnswer:\n{response['answer']}")
        print(f"\nCode:\n{response['code']}")
        
        if response['result'] is not None:
            print(f"\nResult:\n{response['result']}")
    
    # Interactive mode
    print("\n" + "="*60)
    print("Interactive Mode")
    print("="*60)
    print("Type your questions (or 'quit' to exit)")
    print("Commands: 'reset', 'variables', 'history', 'explain'")
    print("="*60)
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break
            
            elif user_input.lower() == 'reset':
                agent.reset()
                print("✓ Agent reset")
                continue
            
            elif user_input.lower() == 'variables':
                vars_dict = agent.get_variables()
                print("\nVariables:")
                for name, type_str in vars_dict.items():
                    print(f"  {name}: {type_str}")
                continue
            
            elif user_input.lower() == 'history':
                history = agent.get_history(5)
                print("\nRecent queries:")
                for entry in history:
                    print(f"  Q: {entry['question']}")
                    print(f"  A: {entry['response']['answer'][:100]}...")
                continue
            
            elif user_input.lower() == 'explain':
                explanation = agent.explain()
                print(f"\nExplanation:\n{explanation}")
                continue
            
            # Process as query
            response = agent.query(user_input)
            
            print(f"\n{'='*60}")
            if response['success']:
                print(f"✓ {response['answer']}")
                if response['result'] is not None:
                    print(f"\nResult: {response['result']}")
            else:
                print(f"✗ {response['answer']}")
            print(f"{'='*60}")
            
        except KeyboardInterrupt:
            print("\n\nInterrupted. Type 'quit' to exit.")
            continue
        except Exception as e:
            print(f"\nError: {e}")
            continue


if __name__ == "__main__":
    main()
