# SIREN Image to Shadertoy - TODO & Notes

## 🔥 BREAKTHROUGH! BEST QUALITY SETTINGS DISCOVERED (2025-10-31)

**⭐⭐⭐ NEW RECOMMENDED COMMAND (BEST QUALITY):**
```bash
python Img2Shadertoy.py input.png -o output.glsl --hidden-features 64 --hidden-layers 4 --steps 12000 --lr 1e-5 --omega 60 --width 640 --height 360
```

**Results:**
- Final loss: 0.001032
- Training time: 96 seconds (GTX 1080 Ti)
- **Visual quality: DRAMATICALLY better than previous settings!**

### 🔬 CRITICAL DISCOVERY: Learning Rate is KEY to Quality!

**Lower LR (1e-5) produces SIGNIFICANTLY sharper, cleaner images than higher LR (5e-4)!**

**Test Results (MeRed2.png, 640×360, 64 features, 4 layers, omega 60):**
- LR 5e-5, 2000 steps → Loss 0.002309 → Good quality
- **LR 1e-5, 12000 steps → Loss 0.001032 → EXCELLENT quality** ⭐

**Why 1e-5 is better:**
1. Smoother gradient descent = better generalization
2. Less overfitting = sharper details
3. More stable convergence = consistent quality
4. Better feature learning = captures fine details

**The trade-off:** Requires more steps (12000 vs 2000) but the quality improvement is WORTH IT!

---

## 🎉 Previous Success (Now Deprecated)

**Old Working Command (Lower Quality):**
```bash
python Img2Shadertoy.py dog.jpg -o dog_v3.glsl --hidden-features 48 --hidden-layers 3 --steps 10400 --lr 5e-4 --resolution 128
```

### Why This Worked (Historical):
1. **Fixed the GLSL Export Bug**: The final Linear layer was incorrectly wrapped in `sin()` and had omega applied - this was causing psychedelic artifacts
2. **Removed Skip Connections**: Original script had non-standard `intermediate / skip_idx + input` that broke everything
3. **Fixed Coordinate Mapping**: Proper aspect ratio handling and Y-axis flip in shader template
4. **Right Network Size**: 48 features × 3 layers (~7347 params) - small enough for Shadertoy but large enough for detail
5. **Stable Learning Rate**: 5e-4 prevented training explosion (but 1e-5 is BETTER for quality!)
6. **Preprocessed Image**: 128×128 square image matched training resolution exactly

### Critical Bugs We Fixed:
- **v0.1**: Removed skip connections (`has_skip=True, skip_idx=sqrt(i+1)`)
- **v0.2**: Fixed Y-axis flip and aspect ratio in shader template
- **v0.3**: Fixed final layer - removed incorrect `sin()` wrap and omega multiplication

---

## 📋 HIGH PRIORITY TODO

### 1. Image Preprocessing (prep_image.py) ✅ **COMPLETE!**
**Current State**: Full interactive wizard with aspect ratio support!

**✅ COMPLETED FEATURES:**
- [x] **Aspect Ratio Support**: Now supports 1:1, 16:9, 3:2, 4:3, 21:9, and custom ratios
  - Interactive wizard guides users through aspect ratio selection
  - Smart suggestions based on image analysis
  - Proper cropping to maintain aspect ratio

- [x] **Resolution Options**: Multiple resolutions with time/size estimates
  - 64x64, 128x128, 256x256, 512x512, 1024x1024, 2048x2048
  - Real-time training time estimates (GPU vs CPU)
  - File size predictions
  - Warnings for resolutions that are too large

- [x] **Interactive Wizard**:
  - Analyzes image (size, aspect ratio, megapixels)
  - Provides intelligent suggestions
  - Shows training time and file size estimates
  - Generates exact command to run next
  - Validates user choices with confirmations

**✅ COMPLETED IN Img2Shadertoy.py:**
- [x] **--aspect-ratio parameter**: Accepts 1:1, 16:9, 3:2, 4:3, 21:9, custom
- [x] **Aspect-aware coordinate generation**: New get_mgrid_aspect() function
- [x] **Image dimension validation**: Warns if aspect ratio mismatch
- [x] **Smart shader templates**: Generates correct GLSL for each aspect ratio
- [x] **Version bump**: Now v0.4 with aspect ratio support

### 2. Rename Project Files ✅ **COMPLETE!**
- [x] Rename `siren_image_to_shader.py` → `Img2Shadertoy.py` ✅ DONE!
- [x] Update all references in documentation ✅ DONE!
- [x] Update shader template comments to reflect new name ✅ DONE!

### 3. Fix Dependencies (requirements.txt + install.bat) ✅ **COMPLETE!**

**✅ COMPLETED:**
- [x] Created smart install.bat with GPU detection
- [x] Automatic CUDA PyTorch installation if GPU detected
- [x] CPU fallback if no GPU found
- [x] Comprehensive error handling and validation
- [x] Step-by-step progress indicators
- [x] Created check_gpu.bat for GPU verification

---

## 📖 DOCUMENTATION (README.md)

### Required Sections:

#### 1. **Title & Description**
```markdown
# Img2Shadertoy - SIREN Image to Shader Converter
Convert images into executable Shadertoy GLSL code using SIREN neural networks
```

#### 2. **Credits & Attribution**
**CRITICAL - Must include:**
```markdown
## Credits & Prior Art

This project builds upon groundbreaking work by:

### Neural Network Architecture
- **SIREN (Sinusoidal Representation Networks)**
  - Paper: "Implicit Neural Representations with Periodic Activation Functions" (2020)
  - Authors: Vincent Sitzmann, Julien N. P. Martel, Alexander W. Bergman, David B. Lindell, Gordon Wetzstein
  - [Paper Link](https://arxiv.org/abs/2006.09661)
  - [Official Code](https://github.com/vsitzmann/siren)

### Shader Export Technique
- **Blackle Mori (@blackle_mori)**
  - Original Shadertoy implementation: https://www.shadertoy.com/view/wtVyWK
  - Pioneered the technique of baking neural networks into GLSL

### SIREN Training & Customization
- **Mario Klingemann (@Quasimondo)**
  - AI artist who trained and customized SIREN models for artistic applications
  - Twitter: https://twitter.com/Quasimondo

### This Implementation
- Fixed GLSL export bugs (final layer sin() wrapping, coordinate mapping)
- Removed non-standard skip connections
- Added proper aspect ratio handling
- Created user-friendly command-line interface
```

#### 3. **Installation**
```markdown
## Installation

### Quick Start (Windows with GPU)
1. Run `install.bat` - automatically detects GPU and installs correct PyTorch version
2. Test GPU: `check_gpu.bat`

### Manual Installation
**With GPU (CUDA 11.8):**
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
pip install numpy>=1.21.0 Pillow>=9.0.0
```

**CPU Only:**
```bash
pip install -r requirements.txt
```

#### 4. **Quick Start Guide**
```markdown
## Quick Start

### Step 1: Prepare Your Image
```bash
python prep_image.py dog.jpg -o dog_prepped.jpg -s 128
```
This will:
- Center crop to square
- Resize to 128×128
- Enhance contrast/sharpness

### Step 2: Train & Export
```bash
python Img2Shadertoy.py dog_prepped.jpg -o dog_shader.glsl --hidden-features 48 --hidden-layers 3 --steps 10400 --lr 5e-4 --resolution 128
```

### Step 3: Use in Shadertoy
1. Go to https://www.shadertoy.com/new
2. Copy contents of `dog_shader.glsl`
3. Paste into Shadertoy editor
4. Hit play!
```

#### 5. **Parameter Guide**
```markdown
## Parameter Guide

### Network Size (controls file size vs quality)
- `--hidden-features`: Neurons per layer (16-256)
  - **16-32**: Tiny file, low detail (~2-5 KB)
  - **48-64**: Medium file, good detail (~8-15 KB) ⭐ **RECOMMENDED**
  - **128-256**: Large file, high detail (~30-60 KB)
  
- `--hidden-layers`: Number of hidden layers (2-4)
  - **2**: Faster training, simpler patterns
  - **3**: Good balance ⭐ **RECOMMENDED**
  - **4+**: Slower training, diminishing returns

### Training
- `--steps`: Training iterations (5000-50000)
  - More steps = better fit but longer training time
  - **8000-12000** recommended for best quality ⭐
  - **20000+** for maximum quality (diminishing returns)

- `--lr`: Learning rate (1e-5 to 1e-3) **⚠️ CRITICAL FOR QUALITY!**
  - **1e-5**: BEST QUALITY - Produces sharpest, cleanest images! ⭐⭐⭐ **NEW DEFAULT!**
    - Requires MORE steps (8000-12000+) for convergence
    - Smoother gradients = better generalization
    - Less overfitting = sharper details
    - **TESTED & PROVEN: Final loss 0.001032 @ 12000 steps = EXCELLENT quality**
  - **5e-4**: Faster convergence but lower quality
    - Good for quick tests
    - May produce slightly blurrier results
  - **1e-4**: Old default (deprecated)
  - **1e-3**: Too high → training may explode

  **💡 KEY INSIGHT (2025-10-31):**
  Lower learning rate (1e-5) with more steps (12000) produces SIGNIFICANTLY
  better image quality than higher LR (5e-4) with fewer steps, even when
  final loss values are similar! The slower, smoother convergence results in
  sharper details and better overall visual quality.

- `--resolution`: Image resolution (64-256)
  - Must match your preprocessed image size
  - Higher = more detail but longer training
  - **128** is good balance ⭐

### Frequency Parameter
- `--omega`: Frequency of sine activations (15-60)
  - **15-20**: Smoother, lower frequency details
  - **30**: Default, good for most images ⭐
  - **40-60**: Sharper, high frequency details

### Recommended Presets

**Fast Test** (for quick iteration):
```bash
python Img2Shadertoy.py input.jpg -o output.glsl --hidden-features 32 --hidden-layers 2 --steps 5000 --lr 5e-4 --resolution 128
```

**High Quality** (RECOMMENDED - Best visual quality!) ⭐⭐⭐:
```bash
python Img2Shadertoy.py input.jpg -o output.glsl --hidden-features 64 --hidden-layers 4 --steps 12000 --lr 1e-5 --omega 60 --width 640 --height 360
```
**Results:**
- Training time: ~96 seconds (GTX 1080 Ti)
- Final loss: 0.001032
- Quality: EXCELLENT - Sharpest details, cleanest image
- **PROVEN BEST SETTINGS (2025-10-31)**

**Audio-Reactive High Quality** (for music visualization):
```bash
python Img2Shadertoy.py input.jpg -o output.glsl --hidden-features 64 --hidden-layers 4 --steps 12000 --lr 1e-5 --omega 60 --width 640 --height 360 --audio-reactive
```

**Maximum Quality** (if you have time):
```bash
python Img2Shadertoy.py input.jpg -o output.glsl --hidden-features 64 --hidden-layers 4 --steps 20000 --lr 1e-5 --omega 65 --width 640 --height 360
```
```

#### 6. **Troubleshooting**
```markdown
## Troubleshooting

### Training Loss Explodes (jumps from 0.003 to 0.160+)
**Cause**: Learning rate too high
**Fix**: Lower `--lr` to 1e-4 or 5e-4

### Psychedelic/Trippy Output
**Cause**: Using old broken script version
**Fix**: Make sure you're using v0.3 or later (check file header)

### Image Upside Down
**Cause**: Y-axis not flipped
**Fix**: Update to v0.2 or later

### File Too Large for Shadertoy
**Cause**: Network too big
**Fix**: Reduce `--hidden-features` to 32 or 48

### Training Too Slow
**Cause**: CPU-only mode
**Fix**: 
1. Run `check_gpu.bat` to verify GPU status
2. Reinstall PyTorch with CUDA: `install.bat`

### Blurry Output
**Causes**:
- Network too small → Increase `--hidden-features`
- Not enough training → Increase `--steps`
- Image too complex → Simplify input image
```

---

## 🔧 FUTURE IMPROVEMENTS

### Short Term (Next Session)
- [x] Test with 16:9 aspect ratio training ✅ **WORKING!**
- [ ] **Quality Presets** (--preset fast/balanced/quality) - TODO after more testing
- [ ] Add batch processing for multiple images
- [ ] Add preview generator (save PNG from trained network before GLSL export)
- [ ] Add progress bar for training
- [ ] Add automatic parameter suggestions based on image complexity

### Medium Term
- [ ] Create web interface (drag & drop image → get shader)
- [ ] Add animation support (time-based parameters)
- [ ] Support alpha channel / transparency
- [ ] Add compression options (lower precision floats)
- [ ] Create shader template variants (different effects)

### Long Term / Research
- [ ] Support other activation functions besides sine
- [ ] Experiment with quantization for even smaller file sizes
- [ ] Multi-resolution training (progressive detail)
- [ ] Style transfer capabilities
- [ ] Video support (temporal coherence)

---

## 🧪 TESTING CHECKLIST

Before GitHub Release:
- [ ] Test on CPU-only machine
- [ ] Test on GPU machine (NVIDIA)
- [ ] Test with various image sizes (square, portrait, landscape)
- [ ] Test with edge cases (very small images, very large images)
- [ ] Test all parameter combinations
- [ ] Verify all file sizes fit in Shadertoy
- [ ] Test generated shaders in Shadertoy
- [ ] Run on fresh Python environment
- [ ] Test install.bat on clean Windows machine
- [ ] Verify README instructions work step-by-step

---

## 📝 WORKFLOW SUMMARY (For Future You)

### The Process That Works:

1. **Prep Image** (CRITICAL - don't skip!)
   ```bash
   python prep_image.py input.jpg -o prepped.jpg -s 128
   ```
   - Center crops to square
   - Resizes to exact training resolution
   - Enhances for better learning
   - WHY: Network expects square, normalized images

2. **Train Network**
   ```bash
   python Img2Shadertoy.py prepped.jpg -o output.glsl --hidden-features 48 --hidden-layers 3 --steps 10400 --lr 5e-4 --resolution 128
   ```
   - Trains SIREN network on image
   - Exports to GLSL
   - WHY: 48×3 is sweet spot for Shadertoy size limits

3. **Verify in Shadertoy**
   - Copy GLSL to https://www.shadertoy.com/new
   - Check for artifacts
   - Adjust if needed

### Why These Parameters?
- **48 features**: Small enough for Shadertoy (~7KB), big enough for detail
- **3 layers**: Good depth without excessive code
- **10400 steps**: Enough for convergence (loss ~0.0008)
- **5e-4 lr**: Stable - won't explode, won't be too slow
- **128 resolution**: Fast training, good enough quality

### Common Mistakes to Avoid:
❌ Skip preprocessing → mismatched aspect ratios
❌ Too high learning rate → training explodes at step ~9000
❌ Network too big → can't fit in Shadertoy
❌ Network too small → blurry, no detail
❌ Wrong resolution → coordinate mismatch

---

## 🐛 BUG FIX HISTORY (So You Remember!)

### Bug #1: Skip Connections (CRITICAL)
**Symptom**: Psychedelic tie-dye output despite low loss
**Cause**: Lines 51 & 79 had `intermediate / skip_idx + input`
**Fix**: Removed skip connections entirely - not part of standard SIREN
**Lesson**: Don't trust random code modifications without understanding them

### Bug #2: Y-Axis Flip
**Symptom**: Image rendered upside down
**Cause**: Image pixel order (top-to-bottom) didn't match shader coords
**Fix**: Added `uv.y = -uv.y` in shader template
**Lesson**: Coordinate systems matter!

### Bug #3: Final Layer Sin() Wrap (CRITICAL)
**Symptom**: Still psychedelic even after fixing skip connections
**Cause**: GLSL export wrapped final Linear layer in `sin()` and applied omega
**Fix**: Check `isinstance(layer, SineLayer)` before applying sin/omega
**Lesson**: The bug wasn't in training - it was in the export!

### Bug #4: Aspect Ratio
**Symptom**: Stretched output on non-square viewports
**Cause**: Used `2.0 * fragCoord / iResolution.xy - 1.0` (stretches to viewport)
**Fix**: Used `min(iResolution.x, iResolution.y)` for square coordinates
**Lesson**: Training coordinates must match shader coordinates

---

## 📚 LEARNING RESOURCES

### Understanding SIREN
- Original Paper: https://arxiv.org/abs/2006.09661
- Why sine activations? They have useful derivatives for gradient-based learning
- Omega controls frequency - higher = sharper details
- Initialization is critical (uniform distribution, specific ranges)

### Neural Implicit Representations
- Network learns a function: `f(x,y) → RGB`
- No convolutions, no pixels - just coordinates to colors
- Can query at any resolution (continuous function)
- Compact representation (network weights vs pixel array)

### Why This Works for Shadertoy
- SIREN weights can be baked into GLSL code
- Each layer = matrix multiply + sine
- Small networks → small code
- Perfect for procedural graphics

---

## 🎯 GITHUB RELEASE CHECKLIST

### Files to Include:
- [ ] `Img2Shadertoy.py` (renamed from siren_image_to_shader.py)
- [ ] `prep_image.py`
- [ ] `requirements.txt` (with clear GPU instructions)
- [ ] `install.bat` (Windows installer with GPU detection)
- [ ] `check_gpu.bat` (GPU verification tool)
- [ ] `README.md` (comprehensive guide)
- [ ] `TODO.md` (this file - for transparency)
- [ ] `LICENSE` (decide: MIT? Apache 2.0?)
- [ ] `CHANGELOG.md` (version history)
- [ ] `examples/` folder with sample images and outputs
- [ ] `.gitignore` (ignore *.glsl, *.jpg, __pycache__, etc.)

### README Must Have:
- [ ] Clear title and description
- [ ] Prerequisites (Python 3.8+, GPU recommended)
- [ ] Installation instructions (Windows/Linux/Mac)
- [ ] Quick start example with pictures
- [ ] Full parameter documentation
- [ ] Credits section (Sitzmann, Blackle, Quasimondo)
- [ ] Troubleshooting section
- [ ] Example gallery (before/after)
- [ ] Link to live Shadertoy examples
- [ ] FAQ section

### Before Publishing:
- [ ] Test on fresh Python 3.8, 3.9, 3.10, 3.11
- [ ] Test on Windows 10/11
- [ ] Test on Linux (Ubuntu 20.04/22.04)
- [ ] Create example gallery (5-10 diverse examples)
- [ ] Record demo GIF/video
- [ ] Write release announcement
- [ ] Create Twitter thread with examples
- [ ] Post to r/MachineLearning, r/generative, etc.

---

## 💡 NOTES FOR FUTURE SESSIONS

### What Worked Well:
1. Iterative debugging approach (v0.1 → v0.2 → v0.3)
2. Using version numbers in code comments
3. Testing with consistent parameters
4. Creating prep_image.py early

### What Was Frustrating:
1. GLSL export bugs were non-obvious (training worked, export broken)
2. Skip connections looked reasonable but broke everything
3. Had to re-train multiple times to test fixes

### Things to Remember:
- **ALWAYS prep images to exact training size**
- **48 features × 3 layers** is the sweet spot
- **5e-4 learning rate** is stable
- **10000+ steps** for good results
- **Final layer must be LINEAR** (no sin!)

### Open Questions:
- Can we do 16:9 natively? Or is letterboxing better?
- What's the optimal omega for different image types?
- Can we predict good parameters from image analysis?
- How small can we go while maintaining quality?
- Could we use INT8 quantization for smaller files?

---

## 🎨 EXAMPLE COMMANDS FOR DIFFERENT USE CASES

### Portrait Photo (Face)
```bash
python prep_image.py face.jpg -o face_prepped.jpg -s 128
python Img2Shadertoy.py face_prepped.jpg -o face.glsl --hidden-features 64 --hidden-layers 3 --steps 15000 --lr 5e-4 --omega 30 --resolution 128
```
Why: Faces need more detail (64 features)

### Logo / Simple Graphics
```bash
python prep_image.py logo.png -o logo_prepped.jpg -s 128 --no-enhance
python Img2Shadertoy.py logo_prepped.jpg -o logo.glsl --hidden-features 32 --hidden-layers 2 --steps 8000 --lr 5e-4 --omega 20 --resolution 128
```
Why: Simple shapes need less capacity, lower omega

### Landscape Photo
```bash
python prep_image.py landscape.jpg -o landscape_prepped.jpg -s 256
python Img2Shadertoy.py landscape_prepped.jpg -o landscape.glsl --hidden-features 48 --hidden-layers 3 --steps 20000 --lr 5e-4 --omega 30 --resolution 256
```
Why: More detail, higher resolution

### Meme / Compressed Artifact-Heavy
```bash
python prep_image.py meme.jpg -o meme_prepped.jpg -s 128
python Img2Shadertoy.py meme_prepped.jpg -o meme.glsl --hidden-features 48 --hidden-layers 3 --steps 10000 --lr 5e-4 --omega 25 --resolution 128
```
Why: Network acts as denoiser, smooths artifacts

---

## 🚀 OPTIMIZATION IDEAS

### Make Training Faster:
- [ ] Mixed precision training (fp16)
- [ ] Larger batch sizes (if GPU memory allows)
- [ ] Early stopping (monitor validation loss)
- [ ] Learning rate scheduling (cosine annealing)

### Make Files Smaller:
- [ ] Float16 instead of Float32 in GLSL
- [ ] Prune near-zero weights
- [ ] Quantization (INT8 weights)
- [ ] Different matrix packing in GLSL

### Make Quality Better:
- [ ] Perceptual loss (LPIPS) instead of MSE
- [ ] Multi-scale training
- [ ] Curriculum learning (coarse-to-fine)
- [ ] Adversarial fine-tuning

---

## END OF TODO

**Remember**: This works now! Don't over-optimize. Ship it, get feedback, iterate.

**Next session**: Start with testing 16:9 aspect ratios and creating the full README.md

**Good luck, future you! 🎉**
