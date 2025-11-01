# 🎵 Audio-Reactive Automation System

**Date:** 2025-10-31  
**Feature:** Progressive effect activation with hybrid time/audio triggering  
**Status:** PRODUCTION READY ✅

---

## 🎯 OVERVIEW

The audio-reactive automation system creates a **progressive visual experience** that builds in complexity over time, syncing with music. Instead of having all effects active at once, the shader starts minimal and gradually escalates, creating a more deliberate and musical experience.

### **Key Features:**
- ✅ **Progressive Effect Activation** - Effects turn on/off in stages
- ✅ **Hybrid Triggering** - Time-based OR bass-hit triggered (whichever comes later)
- ✅ **Three Automation Modes** - Manual, Time-based, Audio-Smart
- ✅ **Always-On RED_TONE** - Oscilloscope effect active in all modes
- ✅ **Musical Progression** - Syncs with song structure (intro, verse, chorus)

---

## 🎚️ AUTOMATION MODES

### **Mode 0: MANUAL**
```glsl
#define AUTOMATION_MODE 0
```
- **Behavior:** No automatic progression
- **Control:** User manually sets effect toggles
- **Use case:** Full creative control, custom effect combinations

**Manual Toggles:**
```glsl
#define MANUAL_SPATIAL_WARP 0       // 0=off, 1=on
#define MANUAL_WAVE_DISTORTION 0    // 0=off, 1=on
#define MANUAL_RADIAL_PULSE 0       // 0=off, 1=on
```

---

### **Mode 1: TIME_BASED**
```glsl
#define AUTOMATION_MODE 1
```
- **Behavior:** Effects activate at fixed time intervals
- **Trigger:** `STAGE_MIN_DURATION` (default: 5 seconds per stage)
- **Use case:** Predictable progression, testing, demos

**Stage Timing:**
- Stage 0: 0-5s
- Stage 1: 5-10s
- Stage 2: 10-15s
- Stage 3: 15-20s
- Stage 4: 20-25s
- Stage 5: 25s+

---

### **Mode 2: AUDIO_SMART (Hybrid)** ⭐ **RECOMMENDED**
```glsl
#define AUTOMATION_MODE 2
```
- **Behavior:** Stages advance when EITHER condition is met:
  1. Time threshold reached (minimum duration), OR
  2. Strong bass hit detected (bass > `BASS_TRIGGER_THRESHOLD`)
  
- **Smart Logic:** Uses whichever comes **LATER** to prevent premature triggering in quiet intros
- **Use case:** Musical responsiveness, live performances, dynamic content

**Parameters:**
```glsl
#define BASS_TRIGGER_THRESHOLD 0.25     // Bass level to advance stage (0.0-1.0)
#define STAGE_MIN_DURATION 5.0          // Minimum seconds before stage can advance
#define ENABLE_BASS_ACCELERATION 1      // Allow bass hits to skip ahead (0=off, 1=on)
```

---

## 📊 STAGE PROGRESSION

### **Visual Timeline:**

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

### **Stage Details:**

**Stage 0 (0-5s): Intro**
- Effects: RED_TONE_MODULATION only
- Purpose: Minimal, clean start
- Visual: Red tones pulse with music

**Stage 1 (5-10s): Build**
- Effects: + SPATIAL_WARP
- Purpose: Add global movement
- Visual: Whole image breathes/warps with audio

**Stage 2 (10-15s): Verse**
- Effects: WAVE_DISTORTION only (drops spatial)
- Purpose: Change character, add spatial variation
- Visual: Waves ripple across image

**Stage 3 (15-20s): Pre-Chorus**
- Effects: WAVE + RADIAL
- Purpose: Build intensity
- Visual: Waves + center pulsing

**Stage 4 (20-25s): Chorus**
- Effects: ALL 3 (SPATIAL + WAVE + RADIAL)
- Purpose: Maximum intensity
- Visual: Full audio-reactive experience

**Stage 5 (25s+): Sustained**
- Effects: ALL 3 (sustained)
- Purpose: Maintain energy
- Visual: All effects continue

---

## 🎛️ EFFECT DESCRIPTIONS

### **1. RED_TONE_MODULATION** ⭐ ALWAYS ON
```glsl
// Color-based oscilloscope effect
// Detects red tones and modulates brightness with audio
```

**Parameters:**
```glsl
#define RED_BASS_BRIGHTNESS 0.3      // Bass → red brightness
#define RED_MID_BRIGHTNESS 0.2       // Mid → red brightness
#define RED_TREBLE_BRIGHTNESS 0.1    // Treble → red brightness
#define RED_DETECTION_THRESHOLD 0.1  // Minimum red to detect
#define RED_DETECTION_SHARPNESS 0.3  // Detection sharpness
```

**Behavior:**
- Samples base color from SIREN
- Detects red intensity: `red_intensity = col.r - max(col.g, col.b)`
- Creates mask: `smoothstep(threshold, sharpness, red_intensity)`
- Modulates red channel only: `col.r += mask * (bass*0.3 + mid*0.2 + treble*0.1)`

---

### **2. SPATIAL_WARP**
```glsl
// Global z,w coordinate warping
// Whole image breathes together
```

**Parameters:**
```glsl
#define SPATIAL_WARP_Z_STRENGTH 0.1
#define SPATIAL_WARP_W_STRENGTH 0.1
#define SPATIAL_WARP_Z_FREQUENCY 2.0
#define SPATIAL_WARP_W_FREQUENCY 3.0
```

**Behavior:**
- Modulates z,w coordinates globally
- Bass affects z-axis, mid affects w-axis
- Creates breathing/warping effect

---

### **3. WAVE_DISTORTION**
```glsl
// Spatial waves - different regions react differently
// Creates rippling, flowing motion
```

**Parameters:**
```glsl
#define WAVE_FREQUENCY 4.0           // Number of waves
#define WAVE_SPEED 0.7               // Animation speed
#define WAVE_BASS_STRENGTH 0.1       // Bass → horizontal waves
#define WAVE_MID_STRENGTH 0.2        // Mid → vertical waves
#define WAVE_TREBLE_STRENGTH 0.1     // Treble → diagonal waves
```

**Behavior:**
- Creates spatial waves across image
- Bass → horizontal, Mid → vertical, Treble → diagonal
- Different regions react independently

---

### **4. RADIAL_PULSE**
```glsl
// Center-based pulsing
// Radiates outward from center
```

**Parameters:**
```glsl
#define RADIAL_STRENGTH 0.1          // Pulse strength
#define RADIAL_FREQUENCY 3.2         // Pulse speed
```

**Behavior:**
- Calculates distance from center
- Creates radial waves
- Pulses outward with audio

---

## 🔧 CUSTOMIZATION GUIDE

### **Adjusting Stage Timing:**

**Make stages longer:**
```glsl
#define STAGE_MIN_DURATION 8.0  // 8 seconds per stage instead of 5
```

**Make bass triggering more sensitive:**
```glsl
#define BASS_TRIGGER_THRESHOLD 0.15  // Lower = more sensitive
```

**Make bass triggering less sensitive:**
```glsl
#define BASS_TRIGGER_THRESHOLD 0.4   // Higher = only strong hits
```

**Disable bass acceleration:**
```glsl
#define ENABLE_BASS_ACCELERATION 0   // Pure time-based
```

---

### **Custom Stage Progression:**

Want different effects at different stages? Edit the stage logic in `mainImage`:

```glsl
if (stage == 1) {
    enable_spatial_warp = true;
} else if (stage == 2) {
    enable_wave_distortion = true;  // Change this!
} else if (stage == 3) {
    enable_wave_distortion = true;
    enable_radial_pulse = true;     // Or this!
} else if (stage >= 4) {
    enable_spatial_warp = true;
    enable_wave_distortion = true;
    enable_radial_pulse = true;
}
```

**Example: All effects from stage 2 onward:**
```glsl
if (stage >= 2) {
    enable_spatial_warp = true;
    enable_wave_distortion = true;
    enable_radial_pulse = true;
}
```

---

## 🎵 USAGE EXAMPLES

### **Example 1: Default (Hybrid Mode)**
```glsl
#define AUTOMATION_MODE 2              // Audio-Smart
#define BASS_TRIGGER_THRESHOLD 0.25
#define STAGE_MIN_DURATION 5.0
```
- Effects activate every 5 seconds OR on strong bass hits
- Perfect for most music

### **Example 2: Slow Build (Long Stages)**
```glsl
#define AUTOMATION_MODE 2
#define BASS_TRIGGER_THRESHOLD 0.3     // Less sensitive
#define STAGE_MIN_DURATION 10.0        // 10 seconds per stage
```
- Slower progression
- Good for ambient/downtempo music

### **Example 3: Aggressive (Fast + Sensitive)**
```glsl
#define AUTOMATION_MODE 2
#define BASS_TRIGGER_THRESHOLD 0.15    // Very sensitive
#define STAGE_MIN_DURATION 3.0         // 3 seconds per stage
```
- Fast progression
- Good for EDM/high-energy music

### **Example 4: Manual Control**
```glsl
#define AUTOMATION_MODE 0              // Manual
#define MANUAL_SPATIAL_WARP 1          // ON
#define MANUAL_WAVE_DISTORTION 1       // ON
#define MANUAL_RADIAL_PULSE 0          // OFF
```
- Full control
- Good for custom combinations

---

## 🧠 TECHNICAL DETAILS

### **Stage Calculation Function:**

```glsl
int calculateStage(float time, float bass_level) {
    #if AUTOMATION_MODE == 0
        return -1;  // Manual mode
    #elif AUTOMATION_MODE == 1
        return int(time / STAGE_MIN_DURATION);  // Time-based
    #else
        // Hybrid mode
        int time_stage = int(time / STAGE_MIN_DURATION);
        
        #if ENABLE_BASS_ACCELERATION
            float time_in_stage = mod(time, STAGE_MIN_DURATION);
            if (time_in_stage > 2.0 && bass_level > BASS_TRIGGER_THRESHOLD) {
                return time_stage + 1;  // Bass hit advances stage
            }
        #endif
        
        return time_stage;  // Default: time-based
    #endif
}
```

**Logic:**
1. Calculate time-based stage: `int(time / STAGE_MIN_DURATION)`
2. Check if we've been in current stage for at least 2 seconds
3. If yes AND bass > threshold, advance to next stage
4. Otherwise, use time-based stage

**Why 2-second minimum?**
- Prevents rapid stage switching
- Ensures each stage is visible for at least 2 seconds
- Avoids jarring transitions

---

## 📋 BEST PRACTICES

### **For Live Performances:**
- Use Mode 2 (Audio-Smart) with `BASS_TRIGGER_THRESHOLD = 0.25`
- Adjust threshold during soundcheck
- Test with actual music beforehand

### **For Demos/Videos:**
- Use Mode 1 (Time-based) for predictable timing
- Set `STAGE_MIN_DURATION` to match your content

### **For Creative Work:**
- Use Mode 0 (Manual) to experiment
- Find combinations you like
- Then automate with Mode 2

---

## 🎓 TROUBLESHOOTING

**Problem: Effects activate too early**
- Increase `BASS_TRIGGER_THRESHOLD` (try 0.3 or 0.4)
- Increase `STAGE_MIN_DURATION` (try 8.0 or 10.0)

**Problem: Effects never activate**
- Decrease `BASS_TRIGGER_THRESHOLD` (try 0.15 or 0.2)
- Check audio is connected to iChannel0
- Verify `AUTOMATION_MODE` is not 0

**Problem: Too many effects at once**
- Edit stage progression logic
- Reduce number of active effects per stage

**Problem: Not enough effects**
- Lower `STAGE_MIN_DURATION` (try 3.0)
- Lower `BASS_TRIGGER_THRESHOLD` (try 0.15)

---

## 🚀 FUTURE ENHANCEMENTS

Potential improvements for future versions:

1. **Intensity Modulation** - Vary effect strength based on audio
2. **Effect Cycling** - Rotate effects in/out after Stage 5
3. **Adaptive Thresholds** - Auto-calibrate based on average bass level
4. **Keyboard Controls** - Toggle effects with keypresses (if Shadertoy supports)
5. **Custom Stage Timings** - Per-stage duration settings

---

**Last Updated:** 2025-10-31  
**Status:** PRODUCTION READY ✅  
**Default Mode:** AUDIO_SMART (Hybrid)

