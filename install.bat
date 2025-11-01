@echo off
setlocal enabledelayedexpansion

echo ========================================
echo Img2Shadertoy - Installation Script
echo ========================================
echo.
echo This script will:
echo   1. Detect your GPU (if available)
echo   2. Install PyTorch with GPU support (if possible)
echo   3. Install all required dependencies
echo   4. Verify the installation
echo.
echo ========================================
echo [Step 1/4] Detecting GPU support...
echo ========================================
echo.

REM Check Python installation first
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [31mERROR: Python not found![0m
    echo.
    echo Please install Python 3.8 or later from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo Python detected:
python --version
echo.

REM Check if pip is available
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [31mERROR: pip not found![0m
    echo.
    echo Please reinstall Python with pip included.
    echo.
    pause
    exit /b 1
)

echo pip detected:
pip --version
echo.

REM Check if NVIDIA GPU is available
nvidia-smi >nul 2>&1
if %errorlevel% == 0 (
    echo [32m✓ NVIDIA GPU detected![0m
    echo.
    echo GPU Information:
    nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
    echo.
    set GPU_AVAILABLE=1
) else (
    echo [33m✗ No NVIDIA GPU detected[0m
    echo.
    echo This could mean:
    echo   - No NVIDIA GPU is installed
    echo   - NVIDIA drivers are not installed
    echo   - GPU is disabled in BIOS
    echo.
    set GPU_AVAILABLE=0
)

echo.
echo ========================================
echo [Step 2/4] Installing PyTorch...
echo ========================================
echo.

if !GPU_AVAILABLE! == 1 (
    echo Installing PyTorch with CUDA 11.8 support...
    echo This will enable 10-50x faster training!
    echo.
    echo This may take a few minutes...
    echo.
    pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

    if !errorlevel! neq 0 (
        echo.
        echo [33mWarning: CUDA installation failed![0m
        echo Falling back to CPU-only version...
        echo.
        pip install torch torchvision

        if !errorlevel! neq 0 (
            echo.
            echo [31mERROR: Failed to install PyTorch![0m
            echo.
            echo Please check your internet connection and try again.
            echo.
            pause
            exit /b 1
        )
    )
) else (
    echo Installing CPU-only PyTorch...
    echo.
    echo [33mNote: Training will be slower on CPU (10-50x slower than GPU)[0m
    echo Consider using Google Colab or a cloud GPU for faster results.
    echo.
    echo This may take a few minutes...
    echo.
    pip install torch torchvision

    if !errorlevel! neq 0 (
        echo.
        echo [31mERROR: Failed to install PyTorch![0m
        echo.
        echo Please check your internet connection and try again.
        echo.
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo [Step 3/4] Installing other dependencies...
echo ========================================
echo.

pip install "numpy>=1.21.0" "Pillow>=9.0.0"

if %errorlevel% neq 0 (
    echo.
    echo [31mERROR: Failed to install dependencies![0m
    echo.
    echo Please check your internet connection and try again.
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo [Step 4/4] Verifying installation...
echo ========================================
echo.

python -c "import sys; import torch; import numpy; import PIL; cuda = torch.cuda.is_available(); print('✓ Python version:', sys.version.split()[0]); print('✓ PyTorch version:', torch.__version__); print('✓ NumPy version:', numpy.__version__); print('✓ Pillow version:', PIL.__version__); print(); print('GPU Status:'); print('  CUDA available:', cuda); print('  Device:', torch.cuda.get_device_name(0) if cuda else 'CPU only'); print('  CUDA version:', torch.version.cuda if cuda else 'N/A')" 2>nul

if %errorlevel% neq 0 (
    echo [31mERROR: Installation verification failed![0m
    echo.
    echo Some packages may not have installed correctly.
    echo Please try running this script again.
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo [32m✓ Installation Complete![0m
echo ========================================
echo.

if exist check_gpu.bat (
    echo For detailed GPU diagnostics, run: check_gpu.bat
    echo.
)

echo ========================================
echo Quick Start Guide
echo ========================================
echo.
echo 1. Prepare your image (recommended: 640x360):
echo    python prep_image.py input.jpg -o output.png -s 640x360
echo.
echo 2. Generate static 2D shader (BEST QUALITY):
echo    python Img2Shadertoy.py output.png -o output.glsl --hidden-features 64 --hidden-layers 4 --steps 12000 --lr 1e-5 --omega 60 --width 640 --height 360
echo.
echo 3. Generate audio-reactive 4D shader:
echo    python Img2Shadertoy.py output.png -o output.glsl --hidden-features 64 --hidden-layers 4 --steps 12000 --lr 1e-5 --omega 60 --width 640 --height 360 --audio-reactive
echo.
echo 4. Copy the .glsl file to https://www.shadertoy.com/new
echo.
echo For more examples, see README.md
echo.
echo ========================================
echo.
echo Installation log saved. Press any key to exit...
pause >nul
