@echo off
echo ========================================
echo GPU Detection and PyTorch Test
echo ========================================
echo.

echo [1/3] Checking for NVIDIA GPU Hardware...
nvidia-smi >nul 2>&1
if %errorlevel% == 0 (
    echo [32m✓ NVIDIA GPU found![0m
    echo.
    nvidia-smi --query-gpu=name,driver_version,memory.total,memory.free --format=csv,noheader
    echo.
) else (
    echo [33m✗ No NVIDIA GPU detected[0m
    echo   Either no GPU present or drivers not installed
    echo.
)

echo ========================================
echo [2/3] Checking PyTorch Installation...
echo ========================================
echo.
python -c "import sys; import torch; cuda = torch.cuda.is_available(); print('Python version:', sys.version.split()[0]); print('PyTorch version:', torch.__version__); print('CUDA available:', cuda); print('CUDA version:', torch.version.cuda if cuda else 'N/A'); print('Device:', torch.cuda.get_device_name(0) if cuda else 'CPU only')" 2>nul
if %errorlevel% neq 0 (
    echo [31m✗ PyTorch not installed or import failed[0m
    echo   Run install.bat to install dependencies
    echo.
) else (
    echo.
)

echo ========================================
echo [3/3] Recommendation
echo ========================================
echo.
python -c "import subprocess; import torch; has_gpu = subprocess.run(['nvidia-smi'], capture_output=True, shell=True).returncode == 0; cuda_available = torch.cuda.is_available(); print('Hardware Status:'); print('  GPU Present:', 'Yes' if has_gpu else 'No'); print('  PyTorch CUDA:', 'Yes' if cuda_available else 'No'); print(); if cuda_available: print('Status: ✓ Ready for GPU-accelerated training!'); print('        Training will be 10-50x faster than CPU'); elif has_gpu: print('Status: ⚠ GPU detected but PyTorch not configured for CUDA'); print('        Run install.bat to enable GPU support'); else: print('Status: ℹ CPU-only mode'); print('        Training will be slow but functional'); print('        Consider using Google Colab for faster results')" 2>nul

echo.
echo ========================================
echo Performance Estimates (128x128 image)
echo ========================================
python -c "import torch; cuda = torch.cuda.is_available(); print('Training 10,000 steps:'); print('  GPU (GTX 1080 Ti): ~2-3 minutes' if cuda else '  GPU: Not available'); print('  CPU (8-core):      ~30-45 minutes')" 2>nul
echo.
pause
