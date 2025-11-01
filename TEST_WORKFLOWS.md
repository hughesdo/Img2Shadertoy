# End-to-End Test Workflows

**Date:** 2025-11-01  
**Purpose:** Comprehensive testing documentation for Img2Shadertoy  
**Test Image:** MeRed2.png (640×360)

---

## Overview

This document provides complete end-to-end test workflows for both 2D static and 4D audio-reactive shader generation. These tests verify the entire pipeline from image preparation through shader generation and validate optimal quality settings.

---

## Test Environment

**Hardware:**
- GPU: NVIDIA GeForce GTX 1080 Ti
- GPU Memory: 11.0 GB
- CUDA: Enabled

**Software:**
- Python: 3.11
- PyTorch: 2.x with CUDA support
- Pillow: Latest

**Test Image:**
- Filename: MeRed2.png
- Dimensions: 640×360 pixels
- Aspect Ratio: 1.78:1 (16:9)
- Format: PNG
- Content: Portrait with red hair (ideal for RED_TONE_MODULATION testing)

---

## Test 1: 2D Static SIREN (Standard Image Conversion)

### Objective

Generate a high-quality static shader from MeRed2.png using optimal parameters discovered through systematic testing. Verify that the 2D SIREN architecture produces excellent image reconstruction with loss < 0.001.

### Prerequisites

1. ✅ MeRed2.png exists in workspace (640×360)
2. ✅ Img2Shadertoy.py is up to date
3. ✅ GPU is detected and CUDA is available
4. ✅ All dependencies installed

### Command

```bash
python Img2Shadertoy.py MeRed2.png -o MeRed2_static.glsl \
  --hidden-features 64 \
  --hidden-layers 4 \
  --steps 12000 \
  --lr 1e-5 \
  --omega 60 \
  --width 640 \
  --height 360
```

### Parameter Breakdown

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `input` | MeRed2.png | Test image (640×360) |
| `-o` | MeRed2_static.glsl | Output filename |
| `--hidden-features` | 64 | Optimal balance of quality/size |
| `--hidden-layers` | 4 | Sufficient depth for detail |
| `--steps` | 12000 | Ensures convergence to loss < 0.001 |
| `--lr` | 1e-5 | **CRITICAL:** Best quality (see LEARNING_RATE_DISCOVERY.md) |
| `--omega` | 60 | Maximum sharpness |
| `--width` | 640 | Native resolution (no rescaling) |
| `--height` | 360 | Native resolution (no rescaling) |

**Note:** No `--audio-reactive` flag = 2D SIREN mode

### Expected Output

**Console Output:**
```
==================================================
Device Detection
==================================================
✓ GPU detected: NVIDIA GeForce GTX 1080 Ti
✓ GPU memory: 11.0 GB
✓ Training will be 10-50x faster than CPU!
==================================================

Loading image: MeRed2.png
Image dimensions: 640×360 (aspect: 1.78:1)
Coordinate grid: 230400 points (640×360)
Creating SIREN: 64 features, 4 layers
Total parameters: 17,027

Training for 12000 steps...
--------------------------------------------------
Step     1/12000 | Loss: ~0.78 | ...
Step  6000/12000 | Loss: ~0.002 | ...
Step 12000/12000 | Loss: < 0.001 | ...
--------------------------------------------------
✓ Training complete in ~98s (1.6 minutes)
✓ Final loss: < 0.001

==================================================
Exporting to GLSL
==================================================
✓ Shader exported successfully!
✓ Output file: MeRed2_static.glsl
✓ File size: ~108 KB
✓ Network parameters: 17,027
✓ Omega (frequency): 60.0
```

### Actual Results (2025-11-01)

**Training Metrics:**
```
✓ Training complete in 98.1s (1.6 minutes)
✓ Final loss: 0.000847
✓ File size: 108.21 KB (110,806 bytes)
✓ Network parameters: 17,027
✓ Omega (frequency): 60.0 (higher = sharper details)
```

**Loss Progression:**
```
Step     1/12000 | Loss: 0.785126
Step   500/12000 | Loss: 0.280971
Step  1000/12000 | Loss: 0.107329
Step  2000/12000 | Loss: 0.022754
Step  4000/12000 | Loss: 0.006146
Step  6000/12000 | Loss: 0.002434
Step  8000/12000 | Loss: 0.001224
Step 10000/12000 | Loss: 0.001071
Step 12000/12000 | Loss: 0.000847 ✅
```

**Training Speed:**
- Initial: 1.4 steps/s (warmup)
- Steady state: 120-122 steps/s
- Average: 122.4 steps/s

### Validation Checklist

- [x] GPU detected and utilized
- [x] Image loaded correctly (640×360)
- [x] Network created: 64 features, 4 layers, 17,027 parameters
- [x] Training completed: 12000 steps in ~98 seconds
- [x] Final loss: 0.000847 (< 0.001 threshold) ✅
- [x] File generated: MeRed2_static.glsl (108.21 KB)
- [x] File size within Shadertoy limits (< 256 KB)
- [x] No errors or warnings (size warning is informational)

### Generated Shader Structure

**File:** MeRed2_static.glsl

**Contents:**
1. Header comments (attribution, parameters)
2. Network architecture (getColor function)
3. Weight matrices (17,027 parameters as GLSL code)
4. mainImage function (coordinate setup, color sampling)
5. Aspect ratio support (1:1, 16:9, 3:2, 4:3)

**Key Features:**
- 2D input: `vec3 getColor(vec2 p)`
- Sine activation with omega=60
- RGB output in [0, 1] range
- Centered coordinates [-1, 1]

### Shadertoy Testing

**Steps:**
1. Open https://www.shadertoy.com/new
2. Copy entire contents of MeRed2_static.glsl
3. Paste into Shadertoy editor
4. Click play button
5. Verify image renders correctly

**Expected Visual:**
- Sharp, detailed reconstruction of MeRed2.png
- No visible artifacts or blurriness
- Correct colors and contrast
- Smooth gradients

### Success Criteria

✅ **PASS** if all conditions met:
1. Training completes without errors
2. Final loss < 0.001
3. File size < 256 KB
4. Shader renders correctly on Shadertoy
5. Visual quality is excellent (sharp, detailed)

---

## Test 2: 4D Audio-Reactive SIREN (Audio-Reactive with Automation)

### Objective

Generate an audio-reactive shader with the progressive automation system. Verify that 4D SIREN training works correctly and that all automation features are properly exported to the shader.

### Prerequisites

1. ✅ MeRed2.png exists in workspace (640×360)
2. ✅ Img2Shadertoy.py includes automation system
3. ✅ GPU is detected and CUDA is available
4. ✅ All dependencies installed

### Command

```bash
python Img2Shadertoy.py MeRed2.png -o MeRed2_audio_reactive.glsl \
  --hidden-features 64 \
  --hidden-layers 4 \
  --steps 12000 \
  --lr 1e-5 \
  --omega 60 \
  --width 640 \
  --height 360 \
  --audio-reactive
```

### Parameter Breakdown

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `input` | MeRed2.png | Test image (640×360) |
| `-o` | MeRed2_audio_reactive.glsl | Output filename |
| `--hidden-features` | 64 | Optimal balance of quality/size |
| `--hidden-layers` | 4 | Sufficient depth for detail |
| `--steps` | 12000 | Ensures convergence to loss < 0.001 |
| `--lr` | 1e-5 | **CRITICAL:** Best quality |
| `--omega` | 60 | Maximum sharpness |
| `--width` | 640 | Native resolution (no rescaling) |
| `--height` | 360 | Native resolution (no rescaling) |
| `--audio-reactive` | ✅ | **Enables 4D SIREN + automation** |

### Expected Output

**Console Output:**
```
==================================================
Device Detection
==================================================
✓ GPU detected: NVIDIA GeForce GTX 1080 Ti
✓ GPU memory: 11.0 GB
✓ Training will be 10-50x faster than CPU!
==================================================

Loading image: MeRed2.png
Image dimensions: 640×360 (aspect: 1.78:1)
Coordinate grid: 230400 points (640×360)
🎵 Audio-reactive mode: Training 4D SIREN (x, y, z, w) with z=y, w=x
Creating SIREN: 64 features, 4 layers
Total parameters: 17,155

Training for 12000 steps...
--------------------------------------------------
Step     1/12000 | Loss: ~0.78 | ...
Step  6000/12000 | Loss: ~0.002 | ...
Step 12000/12000 | Loss: < 0.001 | ...
--------------------------------------------------
✓ Training complete in ~125s (2.1 minutes)
✓ Final loss: < 0.001

==================================================
Exporting to GLSL
==================================================
✓ Shader exported successfully!
✓ Output file: MeRed2_audio_reactive.glsl
✓ File size: ~118 KB
✓ Network parameters: 17,155
✓ Omega (frequency): 60.0
```

### Actual Results (2025-11-01)

**Training Metrics:**
```
🎵 Audio-reactive mode: Training 4D SIREN (x, y, z, w) with z=y, w=x
✓ Training complete in 124.6s (2.1 minutes)
✓ Final loss: 0.000962
✓ File size: 118.47 KB (121,309 bytes)
✓ Network parameters: 17,155
✓ Omega (frequency): 60.0 (higher = sharper details)
```

**Loss Progression:**
```
Step     1/12000 | Loss: 0.787613
Step   500/12000 | Loss: 0.270168
Step  1000/12000 | Loss: 0.105625
Step  2000/12000 | Loss: 0.025203
Step  4000/12000 | Loss: 0.006221
Step  6000/12000 | Loss: 0.002597
Step  8000/12000 | Loss: 0.001714
Step 10000/12000 | Loss: 0.001253
Step 12000/12000 | Loss: 0.000962 ✅
```

**Training Speed:**
- Initial: 3.4 steps/s (warmup, 4D is slower)
- Steady state: 95-120 steps/s
- Average: 96.3 steps/s

**Note:** 4D training is ~20% slower than 2D due to larger input layer (4 inputs vs 2)

### Validation Checklist

- [x] GPU detected and utilized
- [x] Image loaded correctly (640×360)
- [x] 4D mode activated: "Training 4D SIREN (x, y, z, w) with z=y, w=x"
- [x] Network created: 64 features, 4 layers, 17,155 parameters (128 more than 2D)
- [x] Training completed: 12000 steps in ~125 seconds
- [x] Final loss: 0.000962 (< 0.001 threshold) ✅
- [x] File generated: MeRed2_audio_reactive.glsl (118.47 KB)
- [x] File size within Shadertoy limits (< 256 KB)

### Generated Shader Structure

**File:** MeRed2_audio_reactive.glsl

**Contents:**
1. Header comments (attribution, parameters)
2. **Automation system documentation** (modes, stages, parameters)
3. **Automation parameters** (AUTOMATION_MODE, thresholds, effect strengths)
4. **calculateStage() function** (stage progression logic)
5. Network architecture (getColor function with vec4 input)
6. Weight matrices (17,155 parameters as GLSL code)
7. mainImage function with:
   - Audio sampling (bass, mid, treble)
   - Stage calculation
   - Dynamic effect toggling
   - 4 audio-reactive effects
   - RED_TONE_MODULATION (always on)

**Key Features:**
- 4D input: `vec3 getColor(vec4 p)`
- Audio sampling from iChannel0
- Progressive automation (3 modes)
- 4 audio-reactive effects
- Fully customizable parameters

### Automation System Verification

**Check generated shader contains:**

- [x] AUTOMATION_MODE parameter (default: 1 = Time-based)
- [x] BASS_TRIGGER_THRESHOLD (0.25)
- [x] STAGE_MIN_DURATION (5.0 seconds)
- [x] ENABLE_BASS_ACCELERATION (1)
- [x] Manual mode toggles (MANUAL_SPATIAL_WARP, etc.)
- [x] Effect strength parameters (toned down defaults)
- [x] calculateStage() function
- [x] Stage progression logic in mainImage
- [x] Dynamic effect toggling (enable_spatial_warp, etc.)
- [x] RED_TONE_MODULATION always active (no toggle)

**Default Effect Strengths (Toned Down):**
```glsl
SPATIAL_WARP_Z_STRENGTH: 0.02 (subtle)
SPATIAL_WARP_W_STRENGTH: 0.02 (subtle)
WAVE_FREQUENCY: 0.01 (very gentle)
WAVE_BASS_STRENGTH: 0.03 (subtle)
RADIAL_STRENGTH: 0.02 (subtle)
RED_BASS_BRIGHTNESS: 0.2 (moderate)
```

### Shadertoy Testing

**Steps:**
1. Open https://www.shadertoy.com/new
2. Copy entire contents of MeRed2_audio_reactive.glsl
3. Paste into Shadertoy editor
4. **Add audio input:**
   - Click "iChannel0" slot
   - Select "Misc" tab
   - Choose any audio track (or use microphone)
5. Click play button
6. Observe progressive effect activation

**Expected Visual Progression:**

**Stage 0 (0-5s):**
- Image renders correctly
- RED_TONE pulses subtly with audio
- No other effects active

**Stage 1 (5-10s):**
- SPATIAL_WARP activates
- Gentle breathing/warping motion
- Still subtle

**Stage 2 (10-15s):**
- SPATIAL_WARP drops
- WAVE_DISTORTION activates
- Very gentle waves (frequency 0.01)

**Stage 3 (15-20s):**
- WAVE continues
- RADIAL_PULSE adds
- Building intensity

**Stage 4 (20-25s):**
- All 3 effects active
- Full audio-reactive experience
- Still refined and tasteful

**Stage 5 (25s+):**
- All effects sustained
- Continuous audio reactivity

### Success Criteria

✅ **PASS** if all conditions met:
1. Training completes without errors
2. Final loss < 0.001
3. File size < 256 KB
4. 4D mode activated (17,155 parameters vs 17,027)
5. Automation system present in shader
6. Shader renders correctly on Shadertoy
7. Audio reactivity works (RED_TONE pulses with music)
8. Stage progression works (effects activate over time)
9. Visual quality is excellent (sharp, detailed)
10. Effects are subtle and refined (not overwhelming)

---

## Comparison: 2D vs 4D

| Metric | 2D Static | 4D Audio-Reactive | Difference |
|--------|-----------|-------------------|------------|
| **Parameters** | 17,027 | 17,155 | +128 (4D input layer) |
| **Training Time** | 98.1s | 124.6s | +27% (4D overhead) |
| **Final Loss** | 0.000847 | 0.000962 | Similar quality |
| **File Size** | 108.21 KB | 118.47 KB | +10 KB (automation code) |
| **Training Speed** | 122 steps/s | 96 steps/s | -21% (4D slower) |
| **Features** | Static image | Audio-reactive + automation | |

**Key Takeaways:**
- 4D training is ~27% slower but still fast (~2 minutes)
- Quality is comparable (both < 0.001 loss)
- File size increase is minimal (+10 KB for automation)
- 4D provides significantly more functionality

---

## Troubleshooting

### Issue: Loss not converging

**Symptoms:** Final loss > 0.01 after 12000 steps

**Solutions:**
1. Verify learning rate is 1e-5 (not 1e-4 or 1e-3)
2. Increase steps to 15000-20000
3. Check image quality (avoid very noisy images)
4. Verify GPU is being used (not CPU)

### Issue: Training too slow

**Symptoms:** < 50 steps/s on GPU

**Solutions:**
1. Check GPU utilization (should be near 100%)
2. Verify CUDA is installed correctly
3. Close other GPU-intensive applications
4. Reduce image resolution if necessary

### Issue: Shader doesn't render on Shadertoy

**Symptoms:** Black screen or error

**Solutions:**
1. Check file size (must be < 256 KB)
2. Verify entire shader was copied (check for truncation)
3. For audio-reactive: Ensure iChannel0 has audio input
4. Check browser console for errors

### Issue: Audio effects not working

**Symptoms:** No audio reactivity in 4D shader

**Solutions:**
1. Verify iChannel0 has audio input connected
2. Check AUDIO_THRESHOLD (0.05) - may need adjustment
3. Increase effect strengths if too subtle
4. Verify AUTOMATION_MODE is not 0 (manual with all effects off)

---

## Conclusion

Both test workflows completed successfully with excellent results:

✅ **Test 1 (2D Static):** Loss 0.000847, 98.1s, 108.21 KB  
✅ **Test 2 (4D Audio-Reactive):** Loss 0.000962, 124.6s, 118.47 KB

**Quality:** Both shaders achieve loss < 0.001, indicating excellent reconstruction quality.

**Performance:** Training times are reasonable (~2 minutes) on GTX 1080 Ti.

**Functionality:** All features working as expected:
- 2D SIREN: Sharp, detailed static image
- 4D SIREN: Audio-reactive with progressive automation
- Automation system: Time-based progression with customizable parameters
- Effect strengths: Subtle and refined (toned down from aggressive defaults)

**Recommendation:** These workflows and parameters are production-ready and should be used as the standard for all future shader generation.

---

**Test Date:** 2025-11-01  
**Test Status:** ✅ PASSED  
**Tested By:** @OneHung  
**Next Review:** Before major releases

