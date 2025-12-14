# Server Deployment Guide

## Quick Start Checklist

Before running CompanyKG on your server:

- [ ] Python 3.8+ installed
- [ ] 16+ GB RAM available (8 GB minimum)
- [ ] 5+ GB disk space
- [ ] Internet access (for Zenodo download)
- [ ] GPU with CUDA (optional, but recommended)

## Step-by-Step Setup

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/CompanyKG2.git
cd CompanyKG2

# OR if using your improved branch locally
# Copy your local repository to the server
```

### 2. Create Virtual Environment

```bash
# Create venv
python3 -m venv venv

# Activate
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate     # Windows Server
```

### 3. Install Dependencies

```bash
# Install core package
pip install -e .

# Install benchmarks (if training models)
cd benchmarks
pip install -e .
cd ..

# Install dev tools (optional but recommended)
pip install -r requirements-dev.txt
```

### 4. Run Validation Tests

**IMPORTANT: Run this first to catch issues early!**

```bash
python server_test.py
```

This will check:
- ✓ All dependencies installed
- ✓ GPU availability
- ✓ Data directory writable
- ✓ Input validation works
- ✓ Configuration loads
- ✓ Available RAM

### 5. Test Data Download

```bash
# Quick test - will download minimal data
python -c "
from companykg.kg import CompanyKG
print('Testing data download...')
kg = CompanyKG(nodes_feature_type='msbert')
print(f'Loaded {kg.n_nodes} nodes and {kg.n_edges} edges')
"
```

**Note**: First run will download ~2-5 GB from Zenodo. Be patient!

## Common Issues & Solutions

### Issue 1: CUDA Not Available on GPU Server

**Symptom**: `torch.cuda.is_available()` returns `False` despite having GPU

**Solutions**:
```bash
# Check NVIDIA driver
nvidia-smi

# Check CUDA version
nvcc --version

# Reinstall PyTorch with correct CUDA version
# For CUDA 11.8:
pip uninstall torch
pip install torch --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1:
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

### Issue 2: Out of Memory

**Symptom**: `RuntimeError: CUDA out of memory` or system hangs

**Solutions**:
```python
# Option 1: Reduce batch size in config/hyperparameters.yaml
edge_prediction:
  training:
    batch_size: 32  # Reduce from 64

# Option 2: Use CPU inference
# The code will automatically fall back, but you can force it:
import torch
torch.cuda.is_available = lambda: False

# Option 3: Use Metis partitioning (GraphMAE)
# Already enabled by default for large graphs
```

### Issue 3: Download Fails/Timeout

**Symptom**: Connection timeout downloading from Zenodo

**Solutions**:
```bash
# Option 1: Download manually
mkdir -p data
cd data
wget https://zenodo.org/record/11391315/files/edges.pt
wget https://zenodo.org/record/11391315/files/nodes_feature_msbert.pt
wget https://zenodo.org/record/11391315/files/edges_weight.pt
# ... download other files as needed
cd ..

# Option 2: Set download timeout (if using custom code)
# Modify src/companykg/utils.py download function

# Option 3: Use proxy
export http_proxy="http://proxy:port"
export https_proxy="https://proxy:port"
```

### Issue 4: Permission Denied

**Symptom**: Cannot write to data directory

**Solutions**:
```bash
# Use custom data directory
export COMPANYKG_DATA="/scratch/$USER/companykg_data"
mkdir -p $COMPANYKG_DATA

# In Python:
from companykg.kg import CompanyKG
kg = CompanyKG(data_root_folder="/scratch/$USER/companykg_data")
```

### Issue 5: Module Import Errors

**Symptom**: `ModuleNotFoundError: No module named 'companykg'`

**Solutions**:
```bash
# Make sure you installed with -e flag
pip install -e .

# Check PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/CompanyKG2/src"

# Verify installation
python -c "import companykg; print(companykg.__file__)"
```

## Performance Optimization

### GPU Training

If you have GPU, verify it's being used:

```python
import torch
from companykg.kg import CompanyKG

print(f"CUDA available: {torch.cuda.is_available()}")
print(f"Current device: {torch.cuda.current_device()}")

# During training, you should see:
# Using device: cuda
```

### Memory Management

Tune these in `config/hyperparameters.yaml`:

```yaml
edge_prediction:
  training:
    batch_size: 32        # Reduce if OOM
    max_epochs: 50        # Reduce for faster iterations

benchmarks:
  graphmae:
    drop_edge_rate: 0.5   # Higher = less memory
```

### Parallel Processing

For multi-GPU setups:

```bash
# Set visible GPUs
export CUDA_VISIBLE_DEVICES=0,1,2,3

# PyTorch will use DataParallel automatically if coded
```

## Running Experiments

### Interactive Testing

```bash
# Start Python/IPython
python
>>> from companykg.kg import CompanyKG
>>> kg = CompanyKG(nodes_feature_type='msbert')
>>> kg.describe()
```

### Batch Jobs (SLURM Example)

```bash
#!/bin/bash
#SBATCH --job-name=companykg
#SBATCH --time=24:00:00
#SBATCH --mem=32G
#SBATCH --gres=gpu:1
#SBATCH --output=companykg_%j.log

# Load modules (if needed)
module load python/3.8
module load cuda/11.8

# Activate environment
source venv/bin/activate

# Run training
python benchmarks/train_graphmae.py \
    --input_dim 768 \
    --hidden_dim 512 \
    --num_layers 2 \
    --output_path ./results

# Evaluate
python -c "
from companykg.kg import CompanyKG
kg = CompanyKG()
results = kg.evaluate(embeddings_file='./results/embeddings.pt')
print(results)
"
```

### Monitoring

```bash
# GPU usage
watch -n 1 nvidia-smi

# CPU/Memory
htop

# Disk space
df -h data/

# Process info
ps aux | grep python
```

## Checkpointing

The improved code includes early stopping and model saving:

```python
# Training automatically saves best model
# Look for files like:
# - ./results/model_best.pt
# - ./results/embeddings.pt
# - ./results/training.log

# Resume from checkpoint (if implemented)
# model.load_state_dict(torch.load('checkpoint.pt'))
```

## Logging

Redirect logs for long-running jobs:

```bash
# Option 1: Output to file
python train.py > output.log 2>&1

# Option 2: Tee (see and save)
python train.py 2>&1 | tee output.log

# Option 3: nohup for background
nohup python train.py > output.log 2>&1 &

# Follow logs
tail -f output.log
```

## Resource Requirements

### Minimum Configuration
- **CPU**: 4 cores
- **RAM**: 8 GB
- **Disk**: 10 GB
- **Time**: 2-4 hours (first run with download)

### Recommended Configuration
- **CPU**: 8+ cores
- **RAM**: 32 GB
- **GPU**: 1x NVIDIA GPU with 8+ GB VRAM
- **Disk**: 20 GB
- **Time**: 1-2 hours

### Large-Scale Experiments
- **CPU**: 16+ cores
- **RAM**: 64 GB
- **GPU**: Multiple GPUs with 16+ GB VRAM each
- **Disk**: 50+ GB
- **Time**: Variable based on experiments

## Security Considerations

1. **Data Privacy**: CompanyKG downloads from public Zenodo
2. **API Keys**: None required
3. **Network**: Only HTTPS to zenodo.org
4. **File Permissions**: Set appropriate permissions on data directory

```bash
# Restrict data directory
chmod 700 data/

# Verify no sensitive data in logs
grep -i "password\|secret\|key" *.log
```

## Testing Your Setup

After setup, run all validation:

```bash
# 1. Server validation
python server_test.py

# 2. Unit tests
pytest tests/ -v

# 3. Example script
python examples/demonstrate_improvements.py

# 4. Quick training test
python -c "
from companykg.kg import CompanyKG
import torch
kg = CompanyKG()
# Generate random embeddings for testing
test_embed = torch.randn(kg.n_nodes, 768)
result = kg.evaluate_sp(test_embed)
print(f'SP AUC: {result}')
"
```

## Getting Help

If issues persist:

1. Check logs carefully
2. Run `python server_test.py` to diagnose
3. Verify environment: `pip list | grep -E "torch|numpy|pandas"`
4. Check system: `nvidia-smi`, `free -h`, `df -h`
5. Review error messages - our improvements provide helpful context!

## Summary

**Before first run:**
```bash
python server_test.py
```

**For production:**
```bash
# Set up environment
source venv/bin/activate

# Run with logging
python your_script.py 2>&1 | tee run.log

# Monitor
watch -n 1 nvidia-smi  # In another terminal
```

Good luck with your server deployment! 🚀
