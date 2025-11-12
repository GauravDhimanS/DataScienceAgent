# Data Science Agent - Setup Guide

Complete installation guide for your local AI-powered data science agent.

## 🎯 What You're Building

A privacy-focused, local data science agent that:
- Runs entirely on your machine (8GB VRAM + 128GB RAM)
- Uses DeepSeek Coder V2 16B for code generation
- Executes Python code in a stateful REPL
- Handles data analysis, visualization, and statistics
- Zero API costs, complete data privacy

---

## 📋 Prerequisites

### Hardware Requirements ✅
- **Your specs are perfect!**
- 8GB VRAM GPU ✓
- 128GB CPU RAM ✓
- ~20GB disk space for models

### Software Requirements
- Linux/macOS/Windows (WSL2)
- Python 3.8+
- CUDA-capable GPU (NVIDIA)

---

## 🚀 Installation Steps

### Step 1: Install Ollama

Ollama is the easiest way to run local LLMs.

**Linux/macOS:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows (WSL2 or native):**
Download from: https://ollama.com/download

**Verify installation:**
```bash
ollama --version
```

---

### Step 2: Pull the Model

Download DeepSeek Coder V2 16B (quantized, ~9GB):

```bash
ollama pull deepseek-coder-v2:16b
```

**Alternative models you can try:**
```bash
# Qwen2.5 Coder 14B (also excellent)
ollama pull qwen2.5-coder:14b

# Smaller/faster option (Llama 3.1 8B)
ollama pull llama3.1:8b

# Larger/more accurate (if you want to use CPU offloading)
ollama pull qwen2.5-coder:32b
```

**Check downloaded models:**
```bash
ollama list
```

---

### Step 3: Start Ollama Server

**Start the server:**
```bash
ollama serve
```

The server will run on `http://localhost:11434`

**Test the server:**
```bash
# In another terminal
curl http://localhost:11434/api/tags
```

You should see JSON with your installed models.

**Keep this terminal open** or run as a service (see below).

---

### Step 4: Install Python Dependencies

**Required packages:**
```bash
pip install requests numpy pandas matplotlib scikit-learn --break-system-packages
```

**Optional (recommended for data science):**
```bash
pip install scipy seaborn plotly jupyter --break-system-packages
```

---

### Step 5: Setup Agent Files

Place these files in your project directory:
- `python_repl.py` - REPL executor
- `llm_manager.py` - LLM interface
- `data_science_agent.py` - Main agent

---

### Step 6: Test the Setup

**Test 1: Check Ollama**
```bash
python3 llm_manager.py
```

Expected output:
```
✓ Ollama is running
✓ Model available: deepseek-coder-v2:16b
```

**Test 2: Run Agent Demo**
```bash
python3 data_science_agent.py
```

Expected output:
```
✓ Agent ready!
Model: deepseek-coder-v2:16b
Environment: numpy, pandas, matplotlib loaded
```

**Test 3: Run Full Test Suite**
```bash
python3 test_agent.py
```

---

## ⚙️ Configuration

### Ollama as a Service (Recommended)

**Linux (systemd):**
```bash
# Ollama usually installs as a service automatically
# Check status
systemctl status ollama

# Enable on boot
sudo systemctl enable ollama
```

**macOS:**
Ollama runs as a service by default when installed.

**Windows:**
Run Ollama from Start Menu or create a scheduled task.

---

### GPU Configuration

**Check GPU is being used:**
```bash
# While Ollama is running
nvidia-smi
```

You should see `ollama` process using GPU memory (~6-8GB).

**If GPU not detected:**
```bash
# Reinstall Ollama with GPU support
curl -fsSL https://ollama.com/install.sh | sh
```

---

### Model Selection

Edit `data_science_agent.py` to change models:

```python
@dataclass
class AgentConfig:
    llm_model: str = "deepseek-coder-v2:16b"  # Change this
    # ...
```

**Model options:**
- `deepseek-coder-v2:16b` - Best for code (recommended)
- `qwen2.5-coder:14b` - Alternative, excellent
- `qwen2.5-coder:32b` - More accurate, needs CPU offload
- `llama3.1:8b` - Faster, less accurate

---

### Performance Tuning

**Adjust temperature (in `llm_manager.py`):**
```python
@dataclass
class LLMConfig:
    temperature: float = 0.1  # Lower = more deterministic code
```

**Adjust max tokens:**
```python
    max_tokens: int = 2048  # Increase for longer code generation
```

**GPU layers (for larger models):**

For 32B+ models that don't fit in VRAM:
```bash
# Set in Ollama
export OLLAMA_NUM_GPU_LAYERS=20  # Adjust based on VRAM
ollama serve
```

---

## 🔥 Quick Start Usage

### Method 1: Interactive Mode

```bash
python3 data_science_agent.py
```

Then type queries:
```
You: Create a list of numbers 1 to 100 and calculate the mean
You: Load data from sales.csv and show summary statistics
You: Plot a histogram of the age column
```

### Method 2: Python Script

```python
from data_science_agent import DataScienceAgent

# Create agent
agent = DataScienceAgent()

# Ask questions
response = agent.query("Calculate the sum of numbers 1 to 1000")

if response['success']:
    print(response['answer'])
    print(response['code'])
```

### Method 3: Load Data and Analyze

```python
from data_science_agent import DataScienceAgent

agent = DataScienceAgent()

# Load CSV
agent.load_data('sales_data.csv', variable_name='df')

# Analyze
response = agent.query("What are the top 5 products by revenue?")
print(response['answer'])

response = agent.query("Create a bar chart of sales by category")
print(response['answer'])
```

---

## 🐛 Troubleshooting

### Issue: "Ollama not available"

**Check if running:**
```bash
curl http://localhost:11434/api/tags
```

**Restart Ollama:**
```bash
# Kill existing
pkill ollama

# Start fresh
ollama serve
```

---

### Issue: "Model not found"

**List installed models:**
```bash
ollama list
```

**Pull the model:**
```bash
ollama pull deepseek-coder-v2:16b
```

---

### Issue: Slow inference

**Check GPU usage:**
```bash
nvidia-smi
```

**If not using GPU:**
1. Verify CUDA is installed: `nvidia-smi`
2. Reinstall Ollama with GPU support
3. Check model is quantized (should be Q5_K_M or Q4_K_M)

**Expected speeds:**
- First token: 2-5 seconds
- Inference: 20-50 tokens/second
- Full query: 10-30 seconds

---

### Issue: Out of memory

**For 8GB VRAM:**
- Use Q5_K_M or Q4_K_M quantization
- Stick to 16B models max
- Close other GPU applications

**If still issues:**
```bash
# Pull a smaller quantized version
ollama pull deepseek-coder-v2:16b-q4_K_M
```

---

### Issue: Code generation quality

**Tips for better results:**
1. Be specific in queries
2. Mention variable names if they exist
3. Use context: "Using the df DataFrame, calculate..."
4. Iterate: Ask agent to fix/optimize if needed

**Use temperature adjustment:**
```python
config = AgentConfig(
    llm_model="deepseek-coder-v2:16b",
    temperature=0.05  # Even more deterministic
)
```

---

## 📊 Performance Expectations

### Your Hardware (8GB VRAM + 128GB RAM)

**DeepSeek Coder V2 16B:**
- VRAM usage: 6-7GB
- Inference speed: 30-50 tokens/sec
- Code quality: 85-90% accuracy
- Query time: 10-30 seconds

**Qwen2.5-Coder 32B (with offloading):**
- VRAM usage: 7GB (20 layers)
- CPU RAM usage: 20-25GB (remaining layers)
- Inference speed: 15-25 tokens/sec
- Code quality: 90-92% accuracy
- Query time: 20-60 seconds

---

## 🔐 Privacy & Security

**Your agent is fully private:**
- ✅ All processing happens locally
- ✅ No data sent to external servers
- ✅ No API keys needed
- ✅ No telemetry (unless you enable Ollama telemetry)

**Ollama telemetry (optional):**
```bash
# Disable telemetry
export OLLAMA_DISABLE_TELEMETRY=1
ollama serve
```

---

## 🎨 Customization

### Add Custom System Prompts

Edit `llm_manager.py` in `generate_code()`:

```python
system_prompt = """You are an expert Python data scientist.

Additional rules:
- Use type hints
- Add docstrings
- Prefer pandas over loops
- Use matplotlib for plots
"""
```

### Add More Libraries

Edit `data_science_agent.py` in `_setup_environment()`:

```python
setup_code = """
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns  # Add this
import plotly.express as px  # Add this
import scipy.stats as stats  # Add this
"""
```

---

## 📈 Upgrading

### Update Ollama
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Update Models
```bash
ollama pull deepseek-coder-v2:16b  # Re-pull to update
```

### Switch Models
```bash
# Try a newer model
ollama pull qwen2.5-coder:latest

# Update agent config
# Edit data_science_agent.py:
# llm_model: str = "qwen2.5-coder:latest"
```

---

## 🚀 Production Tips

### For Selling This Product

1. **Package as Desktop App:**
   - Use PyInstaller or Electron
   - Include Ollama installer
   - Auto-download models on first run

2. **Simplify Setup:**
   - Create one-click installer
   - Auto-configure GPU
   - Check requirements automatically

3. **Add Features:**
   - GUI interface (Streamlit, Gradio)
   - Export to Jupyter notebooks
   - Save/load sessions
   - Result visualization

4. **Documentation:**
   - Video tutorials
   - Example queries
   - Troubleshooting guide
   - FAQ

---

## 📚 Next Steps

1. ✅ **Complete setup** (you're here)
2. **Test thoroughly** - Run all tests
3. **Try real queries** - Use your own data
4. **Customize prompts** - Tune for your use case
5. **Add features** - GUI, exports, etc.
6. **Package** - Create distributable version
7. **Launch** - Start selling!

---

## 🆘 Support

**Ollama Issues:**
- GitHub: https://github.com/ollama/ollama
- Discord: https://discord.gg/ollama

**Model Issues:**
- DeepSeek: https://github.com/deepseek-ai/DeepSeek-Coder
- Qwen: https://github.com/QwenLM/Qwen2.5-Coder

---

## ✅ Verification Checklist

Before considering setup complete:

- [ ] Ollama installed and running
- [ ] DeepSeek Coder V2 16B downloaded
- [ ] Python dependencies installed
- [ ] GPU being utilized (check nvidia-smi)
- [ ] Agent demo runs successfully
- [ ] Can execute simple queries
- [ ] Can load and analyze data
- [ ] Performance is acceptable (20-50 tokens/sec)

---

**You're ready to build and sell your local data science agent! 🎉**

Any issues? Check troubleshooting section or run: `python test_agent.py`