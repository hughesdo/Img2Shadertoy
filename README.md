# Img2Shadertoy

**Neural Image to GLSL Shader Converter using SIREN Networks**

Convert images into executable Shadertoy shaders using Sinusoidal Representation Networks (SIREN). Supports both static 2D shaders and audio-reactive 4D shaders with progressive effect automation.

🎵 **[Live Demo on Shadertoy](https://www.shadertoy.com/view/33lfDX)** - Audio-reactive shader with automated visual progression

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Generate static 2D shader (best quality)
python Img2Shadertoy.py image.png -o output.glsl \
  --hidden-features 64 --hidden-layers 4 --steps 12000 \
  --lr 1e-5 --omega 60 --width 640 --height 360

# Generate audio-reactive 4D shader (with automation)
python Img2Shadertoy.py image.png -o output.glsl \
  --hidden-features 64 --hidden-layers 4 --steps 12000 \
  --lr 1e-5 --omega 60 --width 640 --height 360 --audio-reactive
```

**Training time:** ~2 minutes on GTX 1080 Ti | **Quality:** Loss < 0.001 | **File size:** ~110-120 KB

---

## What is This?

**Img2Shadertoy** converts images into neural network-based GLSL shaders that run entirely on the GPU. Instead of storing pixel data, the shader learns a continuous function that reconstructs the image mathematically using sine waves.

### Why SIREN?

**SIREN (Sinusoidal Representation Networks)** uses periodic activation functions (sine) instead of ReLU, making them ideal for representing images, audio, and other signals as implicit neural representations.

**Key advantages:**
- ✅ **Continuous representation** - Infinite resolution, no pixelation
- ✅ **Compact storage** - 17K parameters vs millions of pixels
- ✅ **GPU-native** - Runs entirely in shader code
- ✅ **Audio-reactive** - 4D networks enable real-time audio modulation

**Learn more:** [SIREN: Implicit Neural Representations with Periodic Activation Functions](https://www.vincentsitzmann.com/siren/)

---

## Features

### 🎨 **2D Static Shaders**
- High-quality image reconstruction (loss < 0.001)
- Multiple aspect ratio support (1:1, 16:9, 3:2, 4:3)
- Adjustable sharpness via omega parameter (3-60)
- Compact file sizes (~110 KB for 64 features)

### 🎵 **4D Audio-Reactive Shaders**
- Real-time audio modulation using 4D SIREN (x, y, z, w)
- **Progressive automation system** - Effects build over time
- **Three automation modes:**
  - Manual - Full user control
  - Time-based - Fixed 5-second intervals
  - Audio-Smart - Hybrid time/bass triggering
- **Four audio-reactive effects:**
  - RED_TONE_MODULATION - Color-based oscilloscope (always on)
  - SPATIAL_WARP - Global coordinate warping
  - WAVE_DISTORTION - Spatial waves
  - RADIAL_PULSE - Center-based pulsing

### ⚡ **GPU Acceleration**
- CUDA support for NVIDIA GPUs (10-50x faster than CPU)
- Automatic device detection
- Optimized training pipeline

---

## Installation

### Requirements
- Python 3.8+
- NVIDIA GPU with CUDA support (recommended)
- 4GB+ GPU memory

### Setup

```bash
# Clone repository
git clone https://github.com/yourusername/Img2Shadertoy.git
cd Img2Shadertoy

# Install dependencies
pip install -r requirements.txt

# Verify GPU (optional)
check_gpu.bat
```

**Dependencies:**
- PyTorch (with CUDA)
- Pillow (image processing)
- NumPy

---

## Usage

### Basic Usage

```bash
# Simplest command (uses defaults)
python Img2Shadertoy.py input.png -o output.glsl

# Best quality settings (recommended)
python Img2Shadertoy.py input.png -o output.glsl \
  --hidden-features 64 --hidden-layers 4 --steps 12000 \
  --lr 1e-5 --omega 60 --width 640 --height 360
```

### Audio-Reactive Mode

```bash
# Generate audio-reactive shader with automation
python Img2Shadertoy.py input.png -o output.glsl \
  --hidden-features 64 --hidden-layers 4 --steps 12000 \
  --lr 1e-5 --omega 60 --width 640 --height 360 --audio-reactive
```

**Audio-reactive features:**
- Starts minimal (RED_TONE only)
- Progressively activates effects every 5 seconds
- Syncs with music structure (intro → verse → chorus)
- Fully customizable parameters in generated shader

---

## Parameters

### Core Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--hidden-features` | 64 | Network width (16-128) - Higher = more detail |
| `--hidden-layers` | 4 | Network depth (2-8) - Higher = more capacity |
| `--steps` | 12000 | Training iterations - More = better quality |
| `--lr` | 1e-5 | Learning rate - **1e-5 produces best quality!** |
| `--omega` | 60 | Frequency scaling (3-60) - Higher = sharper |
| `--width` | 640 | Target width (rescales image) |
| `--height` | 360 | Target height (rescales image) |
| `--audio-reactive` | False | Enable 4D audio-reactive mode |

### Quality vs Speed Trade-offs

| Preset | Features | Layers | Steps | Time | Quality | Use Case |
|--------|----------|--------|-------|------|---------|----------|
| **Fast** | 32 | 3 | 5000 | ~30s | Good | Testing, previews |
| **Balanced** | 48 | 4 | 8000 | ~60s | Very Good | General use |
| **Best** | 64 | 4 | 12000 | ~120s | Excellent | Final output ⭐ |
| **Maximum** | 128 | 6 | 15000 | ~300s | Best | Show-quality |

---

## Learning Rate Discovery 🔬

**Critical Finding:** Lower learning rate (1e-5) with more steps (12000) produces **significantly better visual quality** than higher learning rates, even when final loss values are similar.

### Test Results (MeRed2.png, 640×360, 64 features, 4 layers, omega 60)

| LR | Steps | Time | Final Loss | Visual Quality |
|----|-------|------|------------|----------------|
| 5e-4 | 2000 | 17s | 0.001770 | Good |
| 5e-5 | 2000 | 17s | 0.002309 | Good |
| 1e-5 | 2000 | 17s | 0.017067 | Poor (not enough steps) |
| 1e-5 | 8000 | 64s | 0.001180 | Very Good |
| **1e-5** | **12000** | **96s** | **0.000943** | **Excellent** ⭐ |

**Why 1e-5 is better:**
1. ✅ Smoother gradient descent = better generalization
2. ✅ Less overfitting = sharper details
3. ✅ More stable convergence = consistent quality
4. ✅ Better feature learning = captures fine details

**Recommendation:** Always use `--lr 1e-5` with `--steps 12000` for production shaders.

**Full analysis:** See [LEARNING_RATE_DISCOVERY.md](LEARNING_RATE_DISCOVERY.md)

---

## Audio-Reactive Automation System

The audio-reactive mode includes a sophisticated automation system that progressively activates effects over time, creating a musical build-up.

### Stage Progression (Time-Based Mode)

```
Time    Stage   Active Effects                  Description
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
0-5s    0       RED_TONE only                   Intro (minimal)
5-10s   1       RED_TONE + SPATIAL_WARP         Build (adding movement)
10-15s  2       RED_TONE + WAVE_DISTORTION      Verse (drops spatial, adds waves)
15-20s  3       RED_TONE + WAVE + RADIAL        Pre-Chorus (building intensity)
20-25s  4       RED_TONE + ALL 3 EFFECTS        Chorus (full intensity!)
25s+    5       RED_TONE + ALL 3 EFFECTS        Sustained (all effects on)
```

### Automation Modes

**Mode 0: MANUAL** - Full user control via manual toggles  
**Mode 1: TIME_BASED** - Fixed 5-second intervals (default)  
**Mode 2: AUDIO_SMART** - Hybrid time/bass triggering (advances on bass hits OR time)

### Customization

All parameters are adjustable in the generated shader:

```glsl
// Change automation mode
#define AUTOMATION_MODE 1  // 0=Manual, 1=Time, 2=Audio-Smart

// Adjust effect strengths
#define SPATIAL_WARP_Z_STRENGTH 0.02  // Subtle by default
#define WAVE_FREQUENCY 0.01           // Very gentle waves
#define RADIAL_STRENGTH 0.02          // Subtle pulsing

// Tune red tone modulation
#define RED_BASS_BRIGHTNESS 0.2       // Bass → red brightness
#define RED_DETECTION_THRESHOLD 0.07  // Red detection sensitivity
```

**Full documentation:** See [AUDIO_REACTIVE_AUTOMATION.md](AUDIO_REACTIVE_AUTOMATION.md)

---

## End-to-End Test Workflows

### Test 1: 2D Static SIREN

**Objective:** Generate high-quality static shader from MeRed2.png

**Command:**
```bash
python Img2Shadertoy.py MeRed2.png -o MeRed2_static.glsl \
  --hidden-features 64 --hidden-layers 4 --steps 12000 \
  --lr 1e-5 --omega 60 --width 640 --height 360
```

**Expected Results:**
- ✅ Image dimensions: 640×360 (1.78:1 aspect ratio)
- ✅ Network: 64 features, 4 layers, 17,027 parameters
- ✅ Training time: ~98 seconds (GTX 1080 Ti)
- ✅ Final loss: < 0.001 (0.000847 achieved)
- ✅ File size: ~108 KB
- ✅ Quality: Excellent sharpness and detail

**Actual Results (2025-11-01):**
```
✓ Training complete in 98.1s (1.6 minutes)
✓ Final loss: 0.000847
✓ File size: 108.21 KB (110,806 bytes)
✓ Network parameters: 17,027
```

---

### Test 2: 4D Audio-Reactive SIREN

**Objective:** Generate audio-reactive shader with automation system

**Command:**
```bash
python Img2Shadertoy.py MeRed2.png -o MeRed2_audio_reactive.glsl \
  --hidden-features 64 --hidden-layers 4 --steps 12000 \
  --lr 1e-5 --omega 60 --width 640 --height 360 --audio-reactive
```

**Expected Results:**
- ✅ Image dimensions: 640×360 (1.78:1 aspect ratio)
- ✅ Network: 64 features, 4 layers, 17,155 parameters (4D input)
- ✅ Training time: ~125 seconds (GTX 1080 Ti)
- ✅ Final loss: < 0.001 (0.000962 achieved)
- ✅ File size: ~118 KB
- ✅ Features: Automation system, 4 audio effects, 3 modes

**Actual Results (2025-11-01):**
```
🎵 Audio-reactive mode: Training 4D SIREN (x, y, z, w) with z=y, w=x
✓ Training complete in 124.6s (2.1 minutes)
✓ Final loss: 0.000962
✓ File size: 118.47 KB (121,309 bytes)
✓ Network parameters: 17,155
```

**Automation Features:**
- ✅ AUTOMATION_MODE 1 (Time-based) - Default
- ✅ Stage progression every 5 seconds
- ✅ RED_TONE_MODULATION always active
- ✅ Subtle, refined effect strengths
- ✅ Fully customizable parameters

---

## Using Generated Shaders

### On Shadertoy

1. Go to https://www.shadertoy.com/new
2. Copy contents of generated `.glsl` file
3. Paste into Shadertoy editor
4. **For audio-reactive shaders:** Add audio input to iChannel0
   - Click "iChannel0" → Select "Misc" → Choose any audio track
   - Or use microphone input
5. Click play button

### Local Testing

Generated shaders are standard GLSL and can run in any WebGL environment that supports:
- Fragment shaders
- `iTime` uniform (elapsed time)
- `iChannel0` texture (for audio-reactive mode)

---

## Image Preparation

**Recommended workflow:**

1. **Start with high-quality source** (PNG, JPG)
2. **Resize to 640×360** for optimal quality/speed balance
3. **Use prep_image.py** for automatic preprocessing:

```bash
python prep_image.py input.jpg -o output.png -s 640x360
```

**Why 640×360?**
- ✅ Good balance of quality vs training time
- ✅ 16:9 aspect ratio (standard for Shadertoy)
- ✅ 230,400 training points (manageable for GPU)
- ✅ Produces excellent results with 12000 steps

**Other supported resolutions:**
- 512×512 (1:1 square)
- 960×640 (3:2 aspect)
- 800×600 (4:3 aspect)

---

## Documentation

- **[TODO.md](TODO.md)** - Main development notes and feature documentation
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Quick command reference
- **[BEST_COMMANDS.md](BEST_COMMANDS.md)** - Recommended command-line configurations
- **[LEARNING_RATE_DISCOVERY.md](LEARNING_RATE_DISCOVERY.md)** - Detailed LR=1e-5 analysis
- **[AUDIO_REACTIVE_AUTOMATION.md](AUDIO_REACTIVE_AUTOMATION.md)** - Complete automation system guide
- **[ASPECT_RATIO_UPDATE.md](ASPECT_RATIO_UPDATE.md)** - Multi-aspect ratio support details

---

## Credits & Attribution

### Inspiration & References

**Blackle Mori** ([@BlackleMori](https://twitter.com/BlackleMori))
- Original audio-reactive SIREN shader: https://www.shadertoy.com/view/wtVyWK
- Jupyter notebook and training methodology
- Pioneer in creative shader coding

**Mario Klingemann** ([@Quasimondo](https://twitter.com/Quasimondo))
- SIREN model training and customization techniques
- Neural art and generative systems research

**Vincent Sitzmann et al.**
- SIREN paper and architecture: https://www.vincentsitzmann.com/siren/
- Foundational research on implicit neural representations

### Project Development

**@OneHung** - Command-line implementation, audio-reactive automation system, learning rate optimization

This project started as an attempt to follow Blackle Mori's Jupyter notebook but evolved into a standalone command-line tool with additional features like progressive automation and optimized training parameters.

---

## License

**CC0 1.0 Universal** - https://creativecommons.org/publicdomain/zero/1.0/

This work is dedicated to the public domain. You can copy, modify, distribute and perform the work, even for commercial purposes, all without asking permission.

---

## Technical Notes

### Network Architecture

**2D SIREN (Static):**
- Input: (x, y) coordinates normalized to [-1, 1]
- Hidden layers: Sine activation with omega scaling
- Output: RGB values in [-1, 1] range
- First layer: Uniform(-1/2, 1/2) initialization
- Hidden layers: Uniform(-√6/n, √6/n) initialization

**4D SIREN (Audio-Reactive):**
- Input: (x, y, z, w) coordinates
- Training: z=y, w=x (swapped mode)
- Runtime: z,w modulated by audio for spatial variation
- Same architecture as 2D but with 4D input layer

### Training Details

- **Optimizer:** Adam (lr=1e-5, default betas)
- **Loss:** MSE (Mean Squared Error)
- **Batch:** Full image (all pixels at once)
- **Device:** CUDA if available, else CPU
- **Precision:** FP32

### File Size Considerations

Shadertoy has shader size limits (~256 KB). Our shaders are typically 108-120 KB, well within limits.

**To reduce file size:**
- Decrease `--hidden-features` (64 → 48 or 32)
- Decrease `--hidden-layers` (4 → 3)
- Trade-off: Lower quality/detail

---

## Troubleshooting

**Issue: Training is slow**
- Check GPU detection: `check_gpu.bat`
- Verify CUDA installation
- Reduce image resolution or network size

**Issue: Loss not decreasing**
- Increase `--steps` (try 15000-20000)
- Verify learning rate is 1e-5
- Check image quality (avoid very noisy images)

**Issue: Shader too large for Shadertoy**
- Reduce `--hidden-features` to 48 or 32
- Reduce `--hidden-layers` to 3
- Use smaller image resolution

**Issue: Audio effects too strong/weak**
- Edit parameters in generated shader
- Adjust `*_STRENGTH` values
- Change `AUTOMATION_MODE` for different behavior

---

## Future Enhancements

- [ ] Video support (temporal SIREN)
- [ ] Interactive parameter tuning GUI
- [ ] Automatic hyperparameter optimization
- [ ] Multi-image training (style transfer)
- [ ] WebGL viewer for local testing
- [ ] Shader minification for smaller files

---

**Made with ❤️ for the shader community**

If you create something cool with this tool, share it! Tag @OneHung on X (Twitter) or submit a PR with your examples.

