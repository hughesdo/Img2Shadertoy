#!/usr/bin/env python3
"""
Smart Image Preprocessor for Img2Shadertoy
Interactive wizard that guides users through aspect ratio and resolution selection
"""

from PIL import Image, ImageEnhance
import argparse
import os
import sys


def detect_aspect_ratio(width, height):
    """Detect common aspect ratios."""
    ratio = width / height

    # Check common ratios (with tolerance)
    if abs(ratio - 1.0) < 0.05:
        return "1:1", 1.0, "square"
    elif abs(ratio - 16/9) < 0.05:
        return "16:9", 16/9, "widescreen"
    elif abs(ratio - 3/2) < 0.05:
        return "3:2", 3/2, "photo"
    elif abs(ratio - 4/3) < 0.05:
        return "4:3", 4/3, "classic"
    else:
        return f"{ratio:.2f}:1", ratio, "custom"


def calculate_dimensions(aspect_ratio, height):
    """Calculate width from aspect ratio and height."""
    width = int(round(height * aspect_ratio))
    return width, height


def estimate_training_time(points, hidden_features=56):
    """Estimate training time based on points and hidden features."""
    # Based on GTX 1080 Ti benchmarks
    # h48: ~190 steps/s at 116K points
    # h56: ~75 steps/s at 466K points, ~365 steps/s at 7K points
    # h64: ~68 steps/s at 466K points, ~305 steps/s at 29K points

    # Rough formula: steps_per_sec decreases with more points and features
    base_speed = 400 - (hidden_features - 48) * 3  # h48=400, h56=376, h64=352
    speed = base_speed / (1 + points / 50000)

    # Estimate steps needed (more points = more steps to converge)
    steps_needed = max(5000, min(15000, points // 30))

    time_seconds = steps_needed / speed

    if time_seconds < 60:
        return f"~{int(time_seconds)}s", steps_needed
    else:
        return f"~{int(time_seconds / 60)} min", steps_needed


def estimate_file_size(hidden_features):
    """Estimate shader file size based on hidden features."""
    # Based on actual measurements from testing:
    # h48: 46.65 KB (actual: ME640x360_256px_h48.glsl)
    # h56: ~62 KB (estimated based on parameter count)
    # h64: 80.65 KB (actual: multiple test files)
    # h96: 176.73 KB (actual: ME1536x1024_h96.glsl)
    # h128: 310.84 KB (actual: ME1536x1024_512px_h128_omega65.glsl)

    if hidden_features <= 48:
        return "~47 KB", False
    elif hidden_features <= 56:
        return "~62 KB", False
    elif hidden_features <= 64:
        return "~81 KB", False
    elif hidden_features <= 96:
        return "~177 KB", True  # Large file warning
    else:
        return "~311 KB", True  # Very large file warning


def get_resolution_options(aspect_name, aspect_ratio):
    """Get resolution options for a given aspect ratio."""
    options = []

    if aspect_name == "1:1":
        options = [
            (128, 128, "Fast testing (low quality)"),
            (256, 256, "Balanced"),
            (512, 512, "Good quality"),
            (768, 768, "High quality"),
            (1024, 1024, "Very high quality"),
        ]
    elif aspect_name == "16:9":
        options = [
            (227, 128, "Fast testing (low quality)"),
            (455, 256, "Balanced"),
            (910, 512, "Good quality"),
            (1365, 768, "High quality"),
            (1820, 1024, "Very high quality"),
        ]
    elif aspect_name == "3:2":
        options = [
            (192, 128, "Fast testing (low quality)"),
            (384, 256, "Balanced"),
            (768, 512, "Good quality"),
            (1152, 768, "High quality"),
            (1536, 1024, "Very high quality"),
        ]
    elif aspect_name == "4:3":
        options = [
            (171, 128, "Fast testing (low quality)"),
            (341, 256, "Balanced"),
            (683, 512, "Good quality"),
            (1024, 768, "High quality"),
            (1365, 1024, "Very high quality"),
        ]
    else:
        # Custom aspect ratio - provide height options
        for h in [128, 256, 512, 768, 1024]:
            w = int(round(h * aspect_ratio))
            desc = ["Fast testing (low quality)", "Balanced", "Good quality", "High quality", "Very high quality"][{128:0, 256:1, 512:2, 768:3, 1024:4}[h]]
            options.append((w, h, desc))

    return options


def interactive_prep():
    """Interactive image preparation wizard."""
    print("=" * 60)
    print("Img2Shadertoy - Smart Image Preprocessor")
    print("=" * 60)
    print()

    # Get input file
    if len(sys.argv) < 2:
        print("Usage: python prep_image.py <input_image>")
        print("Example: python prep_image.py ME640x360.png")
        sys.exit(1)

    input_path = sys.argv[1]

    if not os.path.exists(input_path):
        print(f"❌ Error: File not found: {input_path}")
        sys.exit(1)

    # Load and analyze image
    print(f"Analyzing {os.path.basename(input_path)}...")
    img = Image.open(input_path)
    width, height = img.size
    pixels = width * height
    file_size = os.path.getsize(input_path) / 1024  # KB

    aspect_name, aspect_ratio, aspect_desc = detect_aspect_ratio(width, height)

    print(f"✓ Size: {width}×{height} ({pixels:,} pixels)")
    print(f"✓ Aspect ratio: {aspect_name} ({aspect_desc})")
    print(f"✓ File size: {file_size:.1f} KB")
    print()

    # Step 1: Choose aspect ratio
    print("─" * 60)
    print("STEP 1: Choose aspect ratio")
    print("─" * 60)
    print(f"Your image is {width}×{height} ({aspect_name} - {aspect_desc})")
    print(f"NOTE: Shadertoy default is 640×360 (16:9 widescreen)")
    print()

    # Build aspect ratio options with current first, then conversions
    all_aspect_ratios = [
        ("1:1", 1.0, "square"),
        ("16:9", 16/9, "widescreen"),
        ("3:2", 3/2, "photo"),
        ("4:3", 4/3, "classic"),
    ]

    # Put current aspect ratio first
    aspect_options = []
    current_ratio = width / height

    # First option: Keep current (no stretch)
    aspect_options.append((aspect_name, aspect_ratio, aspect_desc, "KEEP"))

    # Other options: Convert (with stretch info)
    for name, ratio, desc in all_aspect_ratios:
        if name != aspect_name:  # Skip current (already added)
            # Calculate stretch percentage
            width_change = ((ratio / current_ratio) - 1) * 100
            height_change = ((current_ratio / ratio) - 1) * 100

            if abs(width_change) > abs(height_change):
                # Wider/narrower change is dominant
                if width_change > 0:
                    stretch_info = f"image will be {abs(width_change):.0f}% wider"
                else:
                    stretch_info = f"image will be {abs(width_change):.0f}% narrower"
            else:
                # Taller/shorter change is dominant
                if height_change > 0:
                    stretch_info = f"image will be {abs(height_change):.0f}% taller"
                else:
                    stretch_info = f"image will be {abs(height_change):.0f}% shorter"

            aspect_options.append((name, ratio, desc, stretch_info))

    # Display options
    for i, option in enumerate(aspect_options, 1):
        name, ratio, desc, info = option
        if info == "KEEP":
            print(f"{i}. Keep {name} ({desc}) ⭐ RECOMMENDED")
        else:
            print(f"{i}. Convert to {name} ({desc}) - {info}")

    print()
    choice = input(f"Choice (1-{len(aspect_options)}): ").strip()

    idx = int(choice) - 1
    target_aspect_name = aspect_options[idx][0]
    target_aspect_ratio = aspect_options[idx][1]

    print(f"✓ Selected: {target_aspect_name}")
    print()

    # Step 2: Choose resolution
    print("─" * 60)
    print("STEP 2: Choose resolution")
    print("─" * 60)
    print()

    options = get_resolution_options(target_aspect_name, target_aspect_ratio)

    for i, (w, h, desc) in enumerate(options, 1):
        marker = " ⭐ RECOMMENDED" if i == 3 else ""  # 512px is recommended
        print(f"{i}. {h}px ({w}×{h}) - {desc}{marker}")

    print(f"{len(options) + 1}. Custom height (you specify)")
    print()

    res_choice = input(f"Choice (1-{len(options) + 1}): ").strip()

    if res_choice == str(len(options) + 1):
        custom_height = int(input("Enter height in pixels: ").strip())
        target_width, target_height = calculate_dimensions(target_aspect_ratio, custom_height)
    else:
        idx = int(res_choice) - 1
        target_width, target_height = options[idx][0], options[idx][1]

    points = target_width * target_height
    print(f"✓ Selected: {target_width}×{target_height} ({points:,} points)")
    print()

    # Step 3: Choose hidden features (quality vs file size tradeoff)
    print("─" * 60)
    print("STEP 3: Network size (quality vs file size)")
    print("─" * 60)
    print("Higher = better quality but larger shader file")
    print()

    hidden_options = [
        (48, "Smallest file (~47 KB), lower quality"),
        (56, "Small file (~62 KB), good quality"),
        (64, "Medium file (~81 KB), better quality"),
        (96, "Large file (~177 KB), high quality"),
        (128, "Very large file (~311 KB), highest quality"),
    ]

    for i, (h, desc) in enumerate(hidden_options, 1):
        marker = " ⭐ RECOMMENDED" if h == 64 else ""
        time_est, _ = estimate_training_time(points, h)
        print(f"{i}. {h} features - {desc} ({time_est} training){marker}")

    print()
    hf_choice = input(f"Choice (1-{len(hidden_options)}): ").strip()
    hidden_features = hidden_options[int(hf_choice) - 1][0]

    # Calculate optimal steps
    time_est, optimal_steps = estimate_training_time(points, hidden_features)
    file_size_est, is_large = estimate_file_size(hidden_features)

    print(f"✓ Selected: {hidden_features} features")
    print(f"  Estimated training time: {time_est}")
    print(f"  Estimated shader size: {file_size_est}")
    if is_large:
        print(f"  ⚠️  Large file - may be slow to compile on Shadertoy!")
    print()

    # Step 4: Choose omega (frequency/sharpness)
    print("─" * 60)
    print("STEP 4: Omega (frequency/sharpness)")
    print("─" * 60)
    print("Controls sine wave frequency - higher = sharper details")
    print("NOTE: Does NOT affect file size or training time significantly")
    print()

    # Recommend omega based on resolution
    # 910×512 = 465,920 points (threshold for small vs large)
    is_small_image = points <= 465920
    recommended_omega = 30 if is_small_image else 65

    omega_options = [
        (15, "Very low frequency (smooth/blurry)"),
        (30, "Standard frequency (balanced)"),
        (65, "High frequency (sharper details)"),
        (130, "Very high frequency (maximum sharpness)"),
    ]

    for i, (omega, desc) in enumerate(omega_options, 1):
        marker = " ⭐ RECOMMENDED" if omega == recommended_omega else ""
        print(f"{i}. Omega {omega} - {desc}{marker}")

    print()
    omega_choice = input(f"Choice (1-{len(omega_options)}): ").strip()
    omega = omega_options[int(omega_choice) - 1][0]

    print(f"✓ Selected: omega={omega}")
    print()

    # Step 5: Enhancement
    print("─" * 60)
    print("STEP 5: Image enhancement")
    print("─" * 60)
    print("Enhance image? (sharpen, boost contrast)")
    print("1. Yes (recommended) ⭐")
    print("2. No (keep original)")
    print()

    enhance_choice = input("Choice (1-2): ").strip()
    enhance = enhance_choice != "2"

    print()
    print("=" * 60)
    print("Processing...")
    print("=" * 60)

    # Process image
    if img.mode != 'RGB':
        img = img.convert('RGB')
        print("✓ Converted to RGB")

    # Resize (stretch to fit target aspect ratio)
    img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
    print(f"✓ Resized to {target_width}×{target_height}")

    # Enhance
    if enhance:
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.2)
        enhancer = ImageEnhance.Sharpness(img)
        img = enhancer.enhance(1.3)
        print("✓ Enhanced contrast and sharpness")



    # Generate output filename
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    aspect_suffix = target_aspect_name.replace(":", "-")
    output_path = f"{base_name}_{target_width}x{target_height}_{aspect_suffix}.jpg"

    # Save
    img.save(output_path, 'JPEG', quality=95)
    output_size = os.path.getsize(output_path) / 1024
    print(f"✓ Saved: {output_path} ({output_size:.1f} KB)")

    print()
    print("=" * 60)
    print("✅ SUCCESS!")
    print("=" * 60)
    print(f"Output: {output_path}")
    print(f"Size: {target_width}×{target_height} ({target_aspect_name})")
    print()

    # Generate suggested command
    print("─" * 60)
    print("📋 Suggested command:")
    print("─" * 60)

    output_shader = f"{base_name}.glsl"

    if target_aspect_name == "1:1":
        cmd = f"python Img2Shadertoy.py {output_path} -o {output_shader} --hidden-features {hidden_features} --hidden-layers 3 --steps {optimal_steps} --lr 5e-4 --omega {omega} --resolution {target_height}"
    else:
        cmd = f"python Img2Shadertoy.py {output_path} -o {output_shader} --hidden-features {hidden_features} --hidden-layers 3 --steps {optimal_steps} --lr 5e-4 --omega {omega} --width {target_width} --height {target_height}"

    print(cmd)
    print()

    # Tips
    print("─" * 60)
    print("💡 Tips:")
    print("─" * 60)
    print(f"• Estimated training time: {time_est} on GTX 1080 Ti")
    print(f"• Estimated shader size: {file_size_est}")
    print(f"• Omega (frequency): {omega} - higher = sharper details")
    print(f"• Steps auto-calculated: {optimal_steps} (adjust if loss doesn't converge)")
    print("• Watch the loss during training - target: <0.001")
    print("• If loss plateaus early, you can stop training (Ctrl+C)")
    if is_large:
        print("• ⚠️  Large shader file - may be slow to compile on Shadertoy!")
    print()


if __name__ == '__main__':
    # Check if running in interactive mode
    if len(sys.argv) == 1 or (len(sys.argv) == 2 and not sys.argv[1].startswith('-')):
        # Interactive mode
        interactive_prep()
    else:
        # Legacy command-line mode (for backwards compatibility)
        parser = argparse.ArgumentParser(
            description='Prepare images for SIREN training (legacy mode)'
        )
        parser.add_argument('input', type=str, help='Input image path')
        parser.add_argument('-o', '--output', type=str, default='prepped.jpg',
                           help='Output image path (default: prepped.jpg)')
        parser.add_argument('-s', '--size', type=int, default=128,
                           help='Output size (square, default: 128)')
        parser.add_argument('--no-enhance', action='store_true',
                           help='Skip contrast/sharpness enhancement')

        args = parser.parse_args()

        # Simple square prep (legacy)
        print(f"Loading: {args.input}")
        img = Image.open(args.input)

        if img.mode != 'RGB':
            img = img.convert('RGB')

        width, height = img.size
        if width != height:
            min_dim = min(width, height)
            left = (width - min_dim) // 2
            top = (height - min_dim) // 2
            img = img.crop((left, top, left + min_dim, top + min_dim))

        img = img.resize((args.size, args.size), Image.Resampling.LANCZOS)

        if not args.no_enhance:
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.2)
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(1.3)

        img.save(args.output, quality=95)
        print(f"Saved to: {args.output}")
