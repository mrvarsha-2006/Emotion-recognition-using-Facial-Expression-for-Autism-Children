# Setup & Installation Guide - Emotion Detection Therapy System Research Edition

## Quick Start

### 1. Install Python (if not already installed)
- Download Python 3.8+ from https://www.python.org/downloads/
- During installation, check "Add Python to PATH"

### 2. Navigate to Project Directory
```bash
cd C:\Users\USER\OneDrive\Desktop\M4\dataset
```

### 3. Create Virtual Environment (Recommended)
```bash
python -m venv venv
```

Activate virtual environment:
- **Windows CMD**: `venv\Scripts\activate.bat`
- **Windows PowerShell**: `venv\Scripts\Activate.ps1`
- **Mac/Linux**: `source venv/bin/activate`

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

Or install individual packages:
```bash
pip install flask==2.3.0 tensorflow==2.13.0 opencv-python==4.8.0.76 pillow==10.0.0 numpy==1.24.3 scipy==1.11.2 pandas==2.0.3
```

### 5. Run the Application
```bash
python app.py
```

### 6. Open in Browser
Navigate to: **http://localhost:5000**

---

## Troubleshooting Installation

### Issue: "pip not found" or "python not found"
**Solution**: 
- Verify Python is installed: `python --version`
- Add Python to PATH (Windows):
  - Open System Properties → Environment Variables
  - Add Python installation path to PATH variable
  - Restart terminal and try again

### Issue: Permission Denied on Mac/Linux
**Solution**:
```bash
chmod +x venv/bin/activate
source venv/bin/activate
```

### Issue: TensorFlow Download is Very Slow
**Solution**: TensorFlow is large (~500MB+). Consider:
- Using a stable internet connection
- Installing from a wheel file if available
- Patience! This is normal for first-time installation.

### Issue: "ModuleNotFoundError" When Running app.py
**Solution**:
1. Ensure virtual environment is activated
2. Run `pip install -r requirements.txt` again
3. Check all packages installed: `pip list`

### Issue: Port 5000 Already in Use
**Solution**:
Edit app.py and change the port:
```python
if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Use different port
```

### Issue: Camera Permission Denied
**Solution**:
- Windows: Allow browser access to camera in Settings
- Mac: Grant terminal access in Security & Privacy settings
- Linux: Ensure user is in video group: `sudo usermod -a -G video $USER`

---

## Verifying Installation

After installation, verify all packages are working:

```bash
python -c "import flask; import tensorflow; import cv2; import numpy; print('All packages installed successfully!')"
```

You should see: `All packages installed successfully!`

---

## System Requirements

| Requirement | Minimum | Recommended |
|---|---|---|
| Python Version | 3.8 | 3.10+ |
| RAM | 4GB | 8GB+ |
| Disk Space | 5GB | 10GB+ |
| Processor | Dual-core | i5/Ryzen 5+ |
| GPU | Not required | NVIDIA with CUDA (10x faster) |

---

## Optional: GPU Acceleration (NVIDIA CUDA)

For faster emotion detection (10x+ speedup):

1. Install NVIDIA CUDA Toolkit (https://developer.nvidia.com/cuda-downloads)
2. Install cuDNN (https://developer.nvidia.com/cudnn)
3. Install TensorFlow GPU:
   ```bash
   pip install tensorflow[and-cuda]==2.13.0
   ```

---

## For Development/Contribution

If you want to modify the code:

1. Install additional development tools:
   ```bash
   pip install black flake8 pytest
   ```

2. Format code with Black:
   ```bash
   black app.py templates/
   ```

3. Check code quality:
   ```bash
   flake8 app.py
   ```

---

## Docker Installation (Alternative)

For consistent environment across machines:

1. Install Docker (https://www.docker.com/products/docker-desktop)
2. Run:
   ```bash
   docker build -t emotion-detection .
   docker run -p 5000:5000 emotion-detection
   ```

---

## Production Deployment

For running on a server:

1. Install Gunicorn:
   ```bash
   pip install gunicorn
   ```

2. Run with Gunicorn (multiple workers):
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

3. Use Nginx as reverse proxy (https://nginx.org/)

---

## Getting Help

- Check the README.md for feature documentation
- Review RESEARCH_PAPER_OUTLINE.md for research methodology
- Check app.py comments for code-level details
- Browser console (F12) shows JavaScript errors

---

**Need More Help?**
Refer to:
- Flask Documentation: https://flask.palletsprojects.com/
- TensorFlow Documentation: https://www.tensorflow.org/
- Python Documentation: https://docs.python.org/3/
