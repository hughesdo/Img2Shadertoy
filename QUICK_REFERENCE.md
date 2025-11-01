# ⚡ QUICK REFERENCE - Img2Shadertoy

## 🎯 THE COMMAND THAT WORKS

```bash
# Step 1: Prep
python prep_image.py dog.jpg -o dog_prepped.jpg -s 128

# Step 2: Train (THESE PARAMS!)
python Img2Shadertoy.py dog_prepped.jpg -o dog.glsl --hidden-features 48 --hidden-layers 3 --steps 10400 --lr 5e-4 --resolution 128

# Step 3: Upload to Shadertoy.com
```

---

## 📊 PARAMETER QUICK GUIDE

| Parameter | Value | Why |
|-----------|-------|-----|
| `--hidden-features` | **64** | Best quality for high-res images |
| `--hidden-layers` | **4** | Optimal depth for detail |
| `--steps` | **12000** | Enough for loss ~0.001 with 1e-5 LR |
| `--lr` | **1e-5** | ⭐ BEST QUALITY - Sharpest images! (NEW DEFAULT) |
| `--omega` | **60** | High frequency = sharp details |
| `--width` / `--height` | **640×360** | Native resolution (no rescaling) |

---

## 🎮 PRESETS

### Fast Test (30 sec, ~3KB)
```bash
--hidden-features 32 --hidden-layers 2 --steps 5000 --lr 5e-4 --resolution 128
```

### **BEST QUALITY** (96 sec, ~114KB) ⭐⭐⭐ **NEW RECOMMENDED!**
```bash
--hidden-features 64 --hidden-layers 4 --steps 12000 --lr 1e-5 --omega 60 --width 640 --height 360
```
**Final loss: 0.001032 | SHARPEST IMAGE QUALITY | Tested 2025-10-31**

### Audio-Reactive Best Quality (96 sec, ~114KB)
```bash
--hidden-features 64 --hidden-layers 4 --steps 12000 --lr 1e-5 --omega 60 --width 640 --height 360 --audio-reactive
```

---

## ⚠️ TROUBLESHOOTING

| Problem | Solution |
|---------|----------|
| **Training explodes** (loss jumps to 0.16) | Lower `--lr` to 1e-5 |
| **Blurry output** | Use `--lr 1e-5` with `--steps 12000` (CRITICAL!) |
| **Image not sharp enough** | Increase `--omega` to 60-65 AND use `--lr 1e-5` |
| **File too big** | Reduce `--hidden-features` to 48 or 32 |
| **Slow training** | Run `check_gpu.bat` - enable GPU! |
| **Loss not improving** | With `--lr 1e-5`, increase `--steps` to 12000+ |

---

## 📝 CHECKLIST

Before training:
- [ ] Image is preprocessed (`prep_image.py`)
- [ ] Using v0.3 of script (check file header)
- [ ] GPU is working (`check_gpu.bat`)

After training:
- [ ] Loss is < 0.001
- [ ] File size < 20KB
- [ ] Test in Shadertoy before celebrating

---

## 🐛 BUG FIX VERSIONS

- **v0.1**: Removed skip connections
- **v0.2**: Fixed Y-axis flip + aspect ratio  
- **v0.3**: Fixed final layer sin() bug ⭐ **USE THIS!**

---

## 📚 FILES YOU NEED

| File | Purpose |
|------|---------|
| `Img2Shadertoy.py` | Main script (trains SIREN and exports to GLSL) |
| `prep_image.py` | Image preprocessor |
| `install.bat` | Setup script (Windows) |
| `check_gpu.bat` | GPU checker |
| `requirements.txt` | Dependencies |
| `TODO.md` | Full project notes |

---

## 🎯 NEXT TIME

1. ✅ Rename script to `Img2Shadertoy.py` - DONE!
2. Test 16:9 aspect ratios
3. Write full README.md
4. Create example gallery
5. Publish to GitHub

---

## 💡 REMEMBER

✅ **Always prep images first**  
✅ **Use GPU for 20-50x speedup**  
✅ **48 features is the sweet spot**  
✅ **Check version (use v0.3)**  
✅ **Loss < 0.001 = good result**  

❌ Don't skip preprocessing  
❌ Don't increase learning rate  
❌ Don't make network huge  
❌ Don't use old script versions  

---

**That's it! Simple once you know what works. 🚀**
