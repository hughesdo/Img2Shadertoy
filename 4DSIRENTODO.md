# 4D SIREN Audio-Reactive Image Shader - TODO

## 🎯 Project Goal
Enhance `Img2Shadertoy.py` with `--audio-reactive` flag that trains SIREN networks with **4D input coordinates** (x, y, z, w) instead of 2D (x, y) to enable sophisticated audio-reactive effects where different parts of the image can react independently to audio.

**Single File, Two Modes:**
- **Default mode:** 2D SIREN training (current behavior, fast, simple)
- **`--audio-reactive` mode:** 4D SIREN training (spatial audio effects)

---

## 🧠 Core Concept

### Current Limitation (2D SIREN)
- **Img2Shadertoy.py** trains with 2D input: `getColor(vec2 p)` where `p = (x, y)`
- Audio reactivity can only affect the **entire image uniformly**:
  - Zoom: `uv *= 1.0 + audio` - whole image scales
  - Translation: `uv += audio` - whole image moves
  - Rotation: entire image rotates together
- **No spatial variation** - all pixels react the same way

### Desired Capability (4D SIREN)
- Train with 4D input: `getColor(vec4 p)` where `p = (x, y, z, w)`
- The extra dimensions (z, w) can be **audio-modulated coordinates**
- Different spatial regions can react differently to audio
- Enables:
  - **Spatial distortions** - waves, ripples, local warping
  - **Frequency-based effects** - bass affects one region, treble affects another
  - **Complex organic motion** - like the reference AudioReactive.glsl shader

---

## 📊 Reference Analysis: AudioReactive.glsl

### Key Insight from Original Shader
```glsl
vec4 r(vec2 pp, float t, vec2 q) {
    vec4 p = vec4(pp, q.yx*1.5);  // 4D input!
    p *= 1. + snd*1.3;             // Scale all dimensions
    
    // SIREN network uses all 4 dimensions
    vec4 f0_0 = sin(p.x*weights_x + p.y*weights_y + 
                    p.z*weights_z + p.w*weights_w + bias);
    
    f0_0 /= 1. + snd;              // Modulate first layer
    // ... rest of network
}

// In mainImage:
vec2 pn = uv.yx + vec2(snd*cos(iAmplifiedTime/2.), sin(iTime/3.));
fragColor = r(uv, iAmplifiedTime, pn);  // Pass audio-modulated coords as z,w
```

**What this achieves:**
- `pp` (x, y) = base image coordinates
- `q` (z, w) = audio-modulated coordinates that vary spatially
- The SIREN learns to use z,w dimensions for variation
- When z,w change with audio, different parts of the image react differently

---

## 🏗️ Architecture Design for Img2Shadertoy.py (with --audio-reactive)

### Training Phase Modifications

#### 1. Coordinate Grid Generation
**Current (2D):**
```python
# Create 2D coordinate grid
coords = torch.stack(torch.meshgrid(
    torch.linspace(-1, 1, height),
    torch.linspace(-1, 1, width),
    indexing='ij'
), dim=-1)  # Shape: [height, width, 2]
```

**New (4D):**
```python
# Create 4D coordinate grid
# Option A: z,w = copy of x,y (symmetric)
coords_xy = torch.stack(torch.meshgrid(
    torch.linspace(-1, 1, height),
    torch.linspace(-1, 1, width),
    indexing='ij'
), dim=-1)  # Shape: [height, width, 2]

coords_zw = coords_xy.clone()  # Or use different mapping

coords = torch.cat([coords_xy, coords_zw], dim=-1)  # Shape: [height, width, 4]

# Option B: z,w = transformed version (swapped, scaled, etc.)
coords_zw = torch.stack([
    coords_xy[..., 1],  # z = y
    coords_xy[..., 0]   # w = x
], dim=-1) * 1.5

coords = torch.cat([coords_xy, coords_zw], dim=-1)

# Option C: z,w = polar coordinates
r = torch.sqrt(coords_xy[..., 0]**2 + coords_xy[..., 1]**2)
theta = torch.atan2(coords_xy[..., 1], coords_xy[..., 0])
coords_zw = torch.stack([r, theta], dim=-1)
coords = torch.cat([coords_xy, coords_zw], dim=-1)
```

**Key Decision:** How to initialize z,w during training?
- **Symmetric (z=x, w=y)**: Network learns z,w as "alternative view" of same space
- **Swapped (z=y, w=x)**: Like AudioReactive.glsl - creates natural variation
- **Polar (z=r, w=θ)**: Radial effects, good for centered images
- **Random/Noise**: Maximum flexibility, but harder to train

#### 2. SIREN Network Modification
**Current:**
```python
class SineLayer(nn.Module):
    def __init__(self, in_features, out_features, ...):
        # in_features = 2 (x, y)
```

**New:**
```python
class SineLayer(nn.Module):
    def __init__(self, in_features, out_features, ...):
        # in_features = 4 (x, y, z, w) for first layer
```

**Network architecture:**
```python
model = Siren(
    in_features=4,        # Changed from 2!
    hidden_features=64,   # Same
    hidden_layers=3,      # Same
    out_features=3,       # RGB output (same)
    omega=30.0
)
```

#### 3. Training Loop (Minimal Changes)
```python
# Training remains mostly the same
for step in range(steps):
    # coords is now [batch, 4] instead of [batch, 2]
    pred_colors = model(coords)  # SIREN handles 4D input
    loss = mse_loss(pred_colors, target_colors)
    # ... backprop
```

---

### GLSL Export Phase Modifications

#### 1. Function Signature
**Current:**
```glsl
vec3 getColor(vec2 p) {
    // p.x, p.y only
}
```

**New:**
```glsl
vec3 getColor(vec4 p) {
    // p.x, p.y, p.z, p.w
}
```

#### 2. Weight Export
**Current weights:**
```python
# First layer: [2, hidden_features]
# Uses p.x and p.y
```

**New weights:**
```python
# First layer: [4, hidden_features]
# Uses p.x, p.y, p.z, p.w
```

**GLSL generation:**
```glsl
// First layer now uses all 4 dimensions
vec4 f0_0 = sin(
    p.x * vec4(w00, w01, w02, w03) +
    p.y * vec4(w10, w11, w12, w13) +
    p.z * vec4(w20, w21, w22, w23) +  // NEW!
    p.w * vec4(w30, w31, w32, w33) +  // NEW!
    vec4(b0, b1, b2, b3)
);
```

#### 3. mainImage() Function
**This is where the magic happens!**

```glsl
void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    // Create base coordinates (x, y)
    vec2 uv = (2.0 * fragCoord - iResolution.xy) / iResolution.y;
    
    // Sample audio
    float snd = 0.;
    for(int i = 1; i < AUDIO_MAX_FREQ; i++) {
        snd += FFT(i) * float(i);
    }
    snd /= float(AUDIO_MAX_FREQ * 20);
    
    // Create audio-modulated coordinates (z, w)
    // This is the KEY to spatial variation!
    vec2 zw = uv.yx + vec2(
        snd * cos(iTime / 2.0),
        sin(iTime / 3.0)
    );
    
    // Combine into 4D input
    vec4 p = vec4(uv, zw * 1.5);
    
    // Optional: scale all dimensions by audio
    p *= 1.0 + snd * AUDIO_ZOOM_STRENGTH;
    
    // Get color from 4D SIREN
    vec3 col = getColor(p);
    
    // Optional: modulate first layer output
    // (This requires exporting intermediate layers - advanced)
    
    // Convert from [-1, 1] to [0, 1]
    col = col * 0.5 + 0.5;
    
    // Add brightness pulse
    col += snd * AUDIO_BRIGHTNESS_STRENGTH;
    
    // Clamp
    col = clamp(col, 0.0, 1.0);
    
    fragColor = vec4(col, 1.0);
}
```

---

## 🎛️ User-Facing Design

### Command-Line Arguments
```bash
# Regular 2D SIREN (default, current behavior)
python Img2Shadertoy.py image.jpg -o shader.glsl \
    --hidden-features 64 \
    --hidden-layers 3 \
    --omega 30

# Audio-reactive 4D SIREN (new!)
python Img2Shadertoy.py image.jpg -o shader.glsl \
    --hidden-features 64 \
    --hidden-layers 3 \
    --omega 30 \
    --audio-reactive              # Triggers 4D SIREN training!
```

### Z,W Initialization Strategy
**For initial implementation:** Use **swapped mode** (z=y, w=x) based on AudioReactive.glsl
- Simple, proven to work
- Creates natural spatial variation
- Can add more modes later if needed

**Future enhancement (optional):**
```python
parser.add_argument('--zw-mode', choices=['symmetric', 'swapped', 'polar', 'scaled'],
                    default='swapped',
                    help='How to initialize z,w coordinates during training')
```

---

## 🧪 Experimental Questions to Explore

### 1. Training Stability
**Question:** Does 4D input make training harder?
- More parameters in first layer (2x weights)
- Potentially more complex loss landscape
- May need more training steps?

**Test:** Train same image with 2D and 4D, compare:
- Convergence speed
- Final loss
- Visual quality

### 2. Z,W Initialization Strategy
**Question:** What's the best way to set z,w during training?

**Options to test:**
1. **Static mapping** (z=y, w=x): Simple, deterministic
2. **Random perturbation** (z=x+noise, w=y+noise): More flexible?
3. **Time-varying** (z=x+sin(t), w=y+cos(t)): Train with motion?
4. **Multiple samples** (train with different z,w values): Generalization?

**Hypothesis:** Swapped (z=y, w=x) is good because:
- Creates natural asymmetry
- Similar to AudioReactive.glsl
- Not too different from x,y (easier to learn)

### 3. Audio Modulation Strategies
**Question:** How should z,w be modulated by audio in the shader?

**Options:**
```glsl
// Option A: Simple offset (AudioReactive.glsl style)
vec2 zw = uv.yx + vec2(snd * cos(iTime/2.), sin(iTime/3.));

// Option B: Frequency-based
float bass = FFT(5);
float treble = FFT(95);
vec2 zw = uv.yx + vec2(bass * 0.2, treble * 0.2);

// Option C: Spatial variation
vec2 zw = uv.yx * (1.0 + snd * length(uv));

// Option D: Wave distortion
vec2 zw = uv.yx + vec2(
    sin(uv.y * 10.0 + iTime) * snd,
    cos(uv.x * 10.0 + iTime) * snd
);
```

### 4. First Layer Modulation
**Question:** Should we modulate intermediate layers like AudioReactive.glsl?

```glsl
// AudioReactive.glsl does this:
f0_0 /= 1. + snd;
```

**Challenge:** This requires exporting intermediate layer values
- More complex GLSL generation
- Larger file size
- But potentially more dramatic effects

**Decision:** Start without this, add later if needed

---

## 📝 Implementation Checklist (Progressive Build)

### Phase 1: Setup
- [ ] Add `--audio-reactive` argument to Img2Shadertoy.py
- [ ] Add conditional logic: if audio_reactive, use 4D; else use 2D

### Phase 2: 4D Training
- [ ] Modify coordinate generation: create 4D coords when --audio-reactive
- [ ] Use swapped mode: z=y, w=x (based on AudioReactive.glsl)
- [ ] Update SIREN initialization: `in_features=4` when --audio-reactive
- [ ] Test training convergence with 4D input

### Phase 3: 4D GLSL Export (Static First)
- [ ] Modify `export_to_glsl()` to handle 4D weights when --audio-reactive
- [ ] Generate `vec3 getColor(vec4 p)` signature
- [ ] Export first layer with p.x, p.y, p.z, p.w terms
- [ ] In mainImage, call with `getColor(vec4(uv, uv.yx))` (no audio yet)
- [ ] **USER TEST:** Verify static 4D shader looks correct on Shadertoy

### Phase 4: Audio-Reactive Integration
- [ ] Add FFT macro and audio sampling code
- [ ] Implement z,w audio modulation: `vec2 zw = uv.yx + audio_offset`
- [ ] Add tweakable parameters (AUDIO_ZOOM_STRENGTH, etc.)
- [ ] **USER TEST:** Test audio-reactive shader on Shadertoy with audio

### Phase 5: Refinement
- [ ] Adjust modulation strategies based on user feedback
- [ ] Fine-tune default parameters
- [ ] Add comments/documentation in shader

---

## 🎨 User's Interests & Goals

### What You Want
1. **Generic audio-reactive shaders** that work for ANY image
2. **Spatial variation** - different parts of image react differently
3. **Not just uniform zoom/pan** - more organic, interesting motion
4. **Inspired by AudioReactive.glsl** but applicable to any image
5. **Tweakable parameters** so users can adjust audio reactivity

### What You DON'T Want
1. Image-specific artistic effects (like the original AudioReactive.glsl)
2. Overly chaotic/kaleidoscope effects
3. Effects that completely destroy the original image
4. Non-generic solutions

### Design Philosophy
- **Separate concerns:** Keep Img2Shadertoy.py simple (2D, no audio)
- **Specialized tool:** Img2ShadertoyAudio.py for audio-reactive (4D)
- **User control:** Provide tweakable parameters, not hardcoded effects
- **Quality first:** Ensure 4D training produces good static images before adding audio

---

## 🔬 Research Questions

### Training Strategy
1. Should we train with **static z,w** or **varying z,w**?
   - Static: z,w fixed during training (e.g., z=y, w=x always)
   - Varying: z,w changes each batch (simulate audio modulation)
   
2. Does training with varying z,w help the network generalize to audio modulation?

3. What's the optimal omega for 4D SIREN? Same as 2D (30-65)?

### Audio Modulation Strategy
1. How much should z,w deviate from x,y?
   - Small deviation (±0.1): Subtle effects
   - Large deviation (±1.0): Dramatic effects
   
2. Should z,w modulation be:
   - Additive: `zw = uv.yx + audio_offset`
   - Multiplicative: `zw = uv.yx * (1.0 + audio_scale)`
   - Both?

3. Should we use time-based animation even without audio?
   - Gentle drift/breathing effect
   - Makes shader more dynamic

### File Size Considerations
4D SIREN has 2x parameters in first layer:
- 2D first layer: `[2, hidden_features]` = 2×64 = 128 weights
- 4D first layer: `[4, hidden_features]` = 4×64 = 256 weights

**Impact:**
- ~2KB additional file size for first layer
- Negligible compared to total shader size (47-311 KB)
- **Not a concern**

---

## 💡 Key Insights

### Why 4D Works for Audio Reactivity
1. **Learned spatial relationships:** Network learns how z,w relate to image features
2. **Smooth interpolation:** SIREN naturally interpolates between coordinate values
3. **Continuous function:** Small changes in z,w create smooth visual changes
4. **Spatial variation:** Different (x,y) positions can react differently to same (z,w) change

### Analogy
Think of it like a **4D lookup table**:
- (x, y) = "where in the image"
- (z, w) = "which variation of that location"
- Audio modulates (z, w) → different variations appear
- Network learned smooth transitions between variations

### Why This is Better Than Post-Processing
**Post-processing approach** (what we tried):
```glsl
uv *= 1.0 + audio;  // Just scale coordinates
col = getColor(uv);
```
- Only affects sampling position
- Whole image moves together
- No spatial variation

**4D SIREN approach:**
```glsl
vec4 p = vec4(uv, zw_with_audio);
col = getColor(p);  // Network uses all 4 dimensions
```
- Network has learned to use z,w for variation
- Different parts can react differently
- Organic, complex motion

---

## 📚 References & Inspiration

### AudioReactive.glsl Analysis
- **Author:** Modified by ArthurTent, based on Quasimondo and Blackle Mori
- **Original:** https://www.shadertoy.com/view/7sSSDd
- **Key technique:** 4D SIREN input with audio-modulated z,w coordinates
- **Network:** 16 layers, 4 features per layer (very deep!)
- **Our approach:** Shallower network (3 layers, 64 features) for faster training

### SIREN Paper
- **Title:** "Implicit Neural Representations with Periodic Activation Functions"
- **Authors:** Sitzmann et al., 2020
- **Key insight:** Sine activations enable high-frequency detail
- **Omega parameter:** Controls frequency - higher = sharper details

### Blackle Mori's Work
- **Shadertoy:** https://www.shadertoy.com/view/wtVyWK
- **Jupyter notebook:** SIREN image encoding
- **Inspiration:** Showed that SIREN can encode images efficiently

---

## 🚀 Next Steps (Tomorrow's Session)

### 1. Start Simple
- Copy Img2Shadertoy.py → Img2ShadertoyAudio.py
- Change `in_features=2` to `in_features=4`
- Implement `swapped` mode (z=y, w=x)
- Train a test image, verify it works

### 2. Test Static 4D
- Export GLSL with `vec3 getColor(vec4 p)`
- In mainImage, call with `getColor(vec4(uv, uv.yx))`
- Verify image looks correct (should be identical to 2D version)

### 3. Add Audio Modulation
- Add FFT sampling
- Modulate z,w: `vec2 zw = uv.yx + audio_offset`
- Test on Shadertoy with audio

### 4. Iterate & Refine
- Try different z,w modulation strategies
- Adjust parameters for best visual effect
- Document what works well

---

## ⚠️ Potential Pitfalls

### 1. Training Instability
**Risk:** 4D input might make training harder
**Mitigation:** 
- Start with same hyperparameters as 2D
- Monitor loss curves
- Increase steps if needed

### 2. Overfitting to Z,W
**Risk:** Network might overfit to specific z,w values used in training
**Mitigation:**
- Use simple, symmetric z,w initialization
- Test with different z,w values in shader
- Consider training with multiple z,w samples

### 3. Audio Modulation Too Extreme
**Risk:** Large z,w changes might produce garbage output
**Mitigation:**
- Start with small modulation (±0.1)
- Add tweakable strength parameters
- Clamp z,w to reasonable range

### 4. File Size Explosion
**Risk:** 4D might create huge shaders
**Reality:** Only first layer doubles, negligible impact
**Not a real concern**

---

## 🎯 Success Criteria

### Minimum Viable Product (MVP)
- [ ] 4D SIREN trains successfully
- [ ] Exported shader compiles in Shadertoy
- [ ] Static 4D shader looks identical to 2D version
- [ ] Audio modulation creates visible spatial variation
- [ ] Different parts of image react differently to audio

### Stretch Goals
- [ ] Multiple z,w modulation modes
- [ ] Frequency-band separation
- [ ] Preset audio-reactive styles
- [ ] Documentation with examples
- [ ] Side-by-side comparison video (2D vs 4D audio reactivity)

---

## 📊 Testing Plan

### Test Images
1. **Simple geometric** (circles, squares) - easy to see distortion
2. **Face/portrait** - test if features stay recognizable
3. **Landscape** - test spatial variation across image
4. **Abstract/colorful** - test color preservation

### Test Metrics
1. **Training convergence:** Does 4D reach same loss as 2D?
2. **Visual quality:** Does static 4D look as good as 2D?
3. **Audio reactivity:** Do different regions react differently?
4. **File size:** How much larger are 4D shaders?
5. **Compile time:** Do 4D shaders compile slower in Shadertoy?

---

## 🤔 Open Questions for Tomorrow

1. Should z,w be initialized the same for all images, or image-dependent?
2. What's the best default audio modulation strategy?
3. Should we provide multiple preset "styles" of audio reactivity?
4. How do we document/explain 4D SIREN to users?
5. Should Img2ShadertoyAudio.py also support non-audio 4D effects?

---

**END OF TODO - Ready for tomorrow's implementation session! 🚀**

