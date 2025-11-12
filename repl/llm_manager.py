"""
LLM Manager for Data Science Agent
Handles communication with local Ollama server running DeepSeek Coder V2
"""

import requests
import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import time


@dataclass
class LLMConfig:
    """Configuration for LLM"""
    model: str = "deepseek-coder-v2:16b"
    base_url: str = "http://localhost:11434"
    temperature: float = 0.1  # Low temperature for code generation
    max_tokens: int = 2048
    timeout: int = 120  # 2 minutes timeout


class OllamaLLM:
    """
    Interface to Ollama server for local LLM inference
    Optimized for code generation with DeepSeek Coder V2
    """
    
    def __init__(self, config: Optional[LLMConfig] = None):
        """Initialize Ollama LLM client"""
        self.config = config or LLMConfig()
        self.conversation_history: List[Dict[str, str]] = []
        
    def is_available(self) -> bool:
        """Check if Ollama server is running and model is available"""
        try:
            response = requests.get(
                f"{self.config.base_url}/api/tags",
                timeout=5
            )
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m.get('name', '') for m in models]
                return any(self.config.model in name for name in model_names)
            return False
        except requests.exceptions.RequestException:
            return False
    
    def list_models(self) -> List[str]:
        """List all available models in Ollama"""
        try:
            response = requests.get(
                f"{self.config.base_url}/api/tags",
                timeout=5
            )
            if response.status_code == 200:
                models = response.json().get('models', [])
                return [m.get('name', '') for m in models]
            return []
        except requests.exceptions.RequestException:
            return []
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Generate completion from Ollama
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt to set context
            temperature: Override default temperature
            max_tokens: Override default max tokens
            stream: Whether to stream the response
            
        Returns:
            Dictionary with:
                - success: bool
                - response: str (generated text)
                - error: str (if failed)
                - metadata: dict (timing, tokens, etc.)
        """
        start_time = time.time()
        
        # Build the full prompt with system context
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        payload = {
            'model': self.config.model,
            'prompt': full_prompt,
            'stream': stream,
            'options': {
                'temperature': temperature or self.config.temperature,
                'num_predict': max_tokens or self.config.max_tokens,
            }
        }
        
        try:
            response = requests.post(
                f"{self.config.base_url}/api/generate",
                json=payload,
                timeout=self.config.timeout,
                stream=stream
            )
            
            if response.status_code == 200:
                if stream:
                    # Handle streaming response
                    full_response = ""
                    for line in response.iter_lines():
                        if line:
                            chunk = json.loads(line)
                            if 'response' in chunk:
                                full_response += chunk['response']
                            if chunk.get('done', False):
                                break
                    
                    result_text = full_response
                else:
                    # Handle non-streaming response
                    result = response.json()
                    result_text = result.get('response', '')
                
                elapsed_time = time.time() - start_time
                
                return {
                    'success': True,
                    'response': result_text,
                    'error': None,
                    'metadata': {
                        'model': self.config.model,
                        'elapsed_time': elapsed_time,
                        'prompt_length': len(prompt),
                        'response_length': len(result_text)
                    }
                }
            else:
                return {
                    'success': False,
                    'response': '',
                    'error': f"HTTP {response.status_code}: {response.text}",
                    'metadata': {}
                }
                
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'response': '',
                'error': 'Request timed out',
                'metadata': {}
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'response': '',
                'error': f"Request failed: {str(e)}",
                'metadata': {}
            }
        except Exception as e:
            return {
                'success': False,
                'response': '',
                'error': f"Unexpected error: {str(e)}",
                'metadata': {}
            }
    
    def generate_code(
        self,
        task_description: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate Python code for a data science task
        
        Args:
            task_description: Natural language description of the task
            context: Optional context (variables, data info, etc.)
            
        Returns:
            Dictionary with generated code and metadata
        """
        # Build system prompt for code generation
        system_prompt = """You are an expert Python data scientist. Generate clean, efficient Python code.

Rules:
1. Generate ONLY executable Python code, no markdown, no explanations
2. Use pandas, numpy, matplotlib as needed
3. For machine learning, use scikit-learn (import as: from sklearn.xxx import yyy)
4. Assume common data science libraries are imported (numpy as np, pandas as pd, matplotlib.pyplot as plt)
5. Code should be production-ready and handle errors
6. Include brief comments only for complex logic
7. Do not use print() unless specifically asked
8. Always assign the final answer to a variable named 'answer'. If an expression suffices, also make it the last expression so a REPL can capture it.
9. Use the EXACT variable names provided in context (especially DataFrame names). Do NOT assume a variable named 'df' unless it is explicitly provided."""

        # Build the prompt with context
        prompt_parts = []
        
        if context:
            if 'available_variables' in context:
                vars_info = ', '.join(f"{k} ({v})" for k, v in context['available_variables'].items())
                prompt_parts.append(f"Available variables: {vars_info}")

            if 'dataframes' in context and context['dataframes']:
                df_names = ', '.join(context['dataframes'])
                prompt_parts.append(f"DataFrame variables: {df_names}")
            
            if 'dataframe_info' in context:
                prompt_parts.append(f"DataFrame info: {context['dataframe_info']}")
            
            if 'previous_code' in context:
                prompt_parts.append(f"Previous code context:\n{context['previous_code']}")
        
        prompt_parts.append(f"\nTask: {task_description}")
        prompt_parts.append("\nGenerate Python code:")
        
        full_prompt = "\n".join(prompt_parts)
        
        # Generate the code
        result = self.generate(
            prompt=full_prompt,
            system_prompt=system_prompt,
            temperature=0.1  # Very low temperature for consistent code
        )
        
        if result['success']:
            # Clean up the response
            code = self._extract_code(result['response'])
            result['code'] = code
            result['raw_response'] = result['response']
        
        return result
    
    def _extract_code(self, response: str) -> str:
        """
        Extract clean Python code from LLM response
        Removes markdown code blocks, explanations, etc.
        """
        # Remove markdown code blocks
        if '```python' in response:
            # Extract code between ```python and ```
            parts = response.split('```python')
            if len(parts) > 1:
                code_part = parts[1].split('```')[0]
                return code_part.strip()
        elif '```' in response:
            # Extract code between ``` and ```
            parts = response.split('```')
            if len(parts) >= 3:
                return parts[1].strip()
        
        # If no code blocks, try to extract Python code
        lines = response.split('\n')
        code_lines = []
        in_code = False
        
        for line in lines:
            # Skip explanation lines
            if line.strip().startswith('#') and not in_code:
                continue
            if line.strip().startswith('Here') or line.strip().startswith('This'):
                continue
            
            # Detect Python code
            if any(keyword in line for keyword in ['import ', 'def ', 'class ', '=', 'for ', 'if ', 'while ']):
                in_code = True
            
            if in_code or line.strip().startswith('    '):
                code_lines.append(line)
        
        if code_lines:
            return '\n'.join(code_lines).strip()
        
        # Fallback: return as-is if we can't extract
        return response.strip()
    
    def explain_code(self, code: str) -> Dict[str, Any]:
        """
        Get explanation of Python code
        
        Args:
            code: Python code to explain
            
        Returns:
            Dictionary with explanation
        """
        system_prompt = """You are an expert Python teacher. Explain code clearly and concisely."""
        
        prompt = f"""Explain this Python code in simple terms:

```python
{code}
```

Provide:
1. What the code does (1-2 sentences)
2. Key steps
3. Expected output"""

        return self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.3  # Slightly higher for explanations
        )
    
    def fix_code_error(
        self,
        code: str,
        error: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Fix Python code that produced an error
        
        Args:
            code: The code that failed
            error: The error message
            context: Optional context
            
        Returns:
            Dictionary with fixed code
        """
        system_prompt = """You are an expert Python debugger. Fix code errors efficiently.

Rules:
1. Generate ONLY the corrected Python code
2. No explanations unless asked
3. Keep changes minimal
4. Maintain original intent"""

        prompt = f"""This code produced an error:

```python
{code}
```

Error:
{error}

Generate the corrected code:"""

        result = self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.1
        )
        
        if result['success']:
            result['code'] = self._extract_code(result['response'])
        
        return result
    
    def optimize_code(self, code: str) -> Dict[str, Any]:
        """
        Optimize Python code for performance
        
        Args:
            code: Python code to optimize
            
        Returns:
            Dictionary with optimized code
        """
        system_prompt = """You are an expert Python performance engineer.

Rules:
1. Generate ONLY the optimized Python code
2. Focus on pandas/numpy optimizations
3. Maintain functionality
4. Add brief comment explaining optimization"""

        prompt = f"""Optimize this Python code for better performance:

```python
{code}
```

Generate optimized code:"""

        result = self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.1
        )
        
        if result['success']:
            result['code'] = self._extract_code(result['response'])
        
        return result
    
    def chat(self, message: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Have a conversation with the LLM (maintains history)
        
        Args:
            message: User message
            system_prompt: Optional system prompt
            
        Returns:
            Dictionary with response
        """
        # Add user message to history
        self.conversation_history.append({
            'role': 'user',
            'content': message
        })
        
        # Build prompt with history
        prompt_parts = []
        for msg in self.conversation_history:
            prompt_parts.append(f"{msg['role']}: {msg['content']}")
        
        full_prompt = "\n".join(prompt_parts) + "\nassistant:"
        
        result = self.generate(
            prompt=full_prompt,
            system_prompt=system_prompt,
            temperature=0.3
        )
        
        if result['success']:
            # Add assistant response to history
            self.conversation_history.append({
                'role': 'assistant',
                'content': result['response']
            })
        
        return result
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history"""
        return self.conversation_history.copy()


def main():
    """Demo of LLM manager"""
    print("=" * 60)
    print("Ollama LLM Manager - Demo")
    print("=" * 60)
    
    # Initialize LLM
    llm = OllamaLLM()
    
    # Check if Ollama is available
    print("\nChecking Ollama availability...")
    if llm.is_available():
        print("✓ Ollama is running")
        print(f"✓ Model available: {llm.config.model}")
    else:
        print("✗ Ollama not available")
        print("\nTo start Ollama:")
        print("1. Install: curl -fsSL https://ollama.com/install.sh | sh")
        print(f"2. Pull model: ollama pull {llm.config.model}")
        print("3. Start server: ollama serve")
        return
    
    # List available models
    print("\nAvailable models:")
    models = llm.list_models()
    for model in models:
        print(f"  - {model}")
    
    # Test code generation
    print("\n" + "=" * 60)
    print("Test: Generate code to calculate mean")
    print("=" * 60)
    
    result = llm.generate_code(
        task_description="Create a list of numbers from 1 to 10 and calculate the mean",
        context=None
    )
    
    if result['success']:
        print("\n✓ Code generated successfully!")
        print(f"\nGenerated code:\n{result['code']}")
        print(f"\nTime: {result['metadata']['elapsed_time']:.2f}s")
    else:
        print(f"\n✗ Error: {result['error']}")


if __name__ == "__main__":
    main()
