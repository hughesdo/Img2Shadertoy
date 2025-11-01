#!/usr/bin/env python3
"""
SIREN Image to Shadertoy Converter - v0.3 (SIMPLE VERSION)
Trains a SIREN network on an image and exports it as Shadertoy-compatible GLSL code.

SQUARE IMAGES ONLY - Use prep_image.py first to create square images!

Changelog:
v0.3 - Fixed omega multiplication in GLSL export for all layers
v0.2 - Fixed Y-axis flip and aspect ratio in shader template
v0.1 - Removed non-standard skip connections
"""

import torch
from torch import nn
import numpy as np
from PIL import Image
from torchvision.transforms import Resize, Compose, ToTensor, Normalize
import argparse
import time


def get_mgrid(sidelen, dim=2, audio_reactive=False):
    """Generates a flattened grid of (x,y,...) coordinates in a range of -1 to 1.
    SQUARE ONLY - sidelen x sidelen grid.
    Args:
        sidelen: size of square grid
        dim: 2 for normal, 4 for audio-reactive (ignored if audio_reactive=True)
        audio_reactive: if True, creates 4D coords with z=y, w=x (swapped)
    """
    if audio_reactive:
        # Create 2D grid first
        x_coords = torch.linspace(-1, 1, steps=sidelen)
        y_coords = torch.linspace(-1, 1, steps=sidelen)
        mgrid = torch.stack(torch.meshgrid(x_coords, y_coords, indexing='xy'), dim=-1)
        # Create 4D: (x, y, z, w) where z=y, w=x
        mgrid_4d = torch.cat([
            mgrid,  # x, y
            torch.stack([mgrid[..., 1], mgrid[..., 0]], dim=-1)  # z=y, w=x
        ], dim=-1)
        mgrid_4d = mgrid_4d.reshape(-1, 4)
        return mgrid_4d
    else:
        tensors = tuple(dim * [torch.linspace(-1, 1, steps=sidelen)])
        mgrid = torch.stack(torch.meshgrid(*tensors, indexing='xy'), dim=-1)
        mgrid = mgrid.reshape(-1, dim)
        return mgrid


def get_mgrid_rect(width, height, dim=2, audio_reactive=False):
    """Generates a flattened rectangular grid of (x,y) or (x,y,z,w) coordinates in range -1 to 1.
    For non-square images like 16:9.
    Args:
        width: number of points in X direction
        height: number of points in Y direction
        dim: 2 for normal, 4 for audio-reactive (ignored if audio_reactive=True)
        audio_reactive: if True, creates 4D coords with z=y, w=x (swapped)
    Returns:
        Tensor of shape (width*height, 2) or (width*height, 4) with coordinates in [-1, 1]
    """
    x_coords = torch.linspace(-1, 1, steps=width)
    y_coords = torch.linspace(-1, 1, steps=height)
    # indexing='xy' means first dimension is X, second is Y
    mgrid = torch.stack(torch.meshgrid(x_coords, y_coords, indexing='xy'), dim=-1)

    if audio_reactive:
        # Create 4D coordinates: (x, y, z, w) where z=y, w=x (swapped, like AudioReactive.glsl)
        mgrid_4d = torch.cat([
            mgrid,  # x, y
            torch.stack([mgrid[..., 1], mgrid[..., 0]], dim=-1)  # z=y, w=x
        ], dim=-1)
        mgrid_4d = mgrid_4d.reshape(-1, 4)
        return mgrid_4d
    else:
        mgrid = mgrid.reshape(-1, dim)
        return mgrid


class SineLayer(nn.Module):
    def __init__(self, in_features, out_features, bias=True,
                 is_first=False, omega_0=30):
        super().__init__()
        self.omega_0 = omega_0
        self.is_first = is_first
        self.in_features = in_features
        self.linear = nn.Linear(in_features, out_features, bias=bias)
        self.init_weights()
    
    def init_weights(self):
        with torch.no_grad():
            if self.is_first:
                self.linear.weight.uniform_(-1. / self.in_features, 
                                             1. / self.in_features)      
            else:
                self.linear.weight.uniform_(-np.sqrt(6 / self.in_features) / self.omega_0, 
                                             np.sqrt(6 / self.in_features) / self.omega_0)
        
    def forward(self, input):
        return torch.sin(self.omega_0 * self.linear(input))


class Siren(nn.Module):
    def __init__(self, in_features, hidden_features, hidden_layers, out_features, 
                 outermost_linear=False, omega=30):
        super().__init__()
        self.omega = omega
        self.in_features = in_features
        self.out_features = out_features
        self.hidden_layers = hidden_layers
        self.hidden_features = hidden_features
        
        self.net = []
        self.net.append(SineLayer(in_features, hidden_features, 
                              is_first=True, omega_0=omega))

        for i in range(hidden_layers):
            self.net.append(SineLayer(hidden_features, hidden_features, 
                                      is_first=False, omega_0=omega))

        if outermost_linear:
            final_linear = nn.Linear(hidden_features, out_features)
            with torch.no_grad():
                final_linear.weight.uniform_(-np.sqrt(6 / hidden_features) / omega, 
                                              np.sqrt(6 / hidden_features) / omega)
            self.net.append(final_linear)
        else:
            self.net.append(SineLayer(hidden_features, out_features, 
                                      is_first=False, omega_0=omega))
        
        self.net = nn.Sequential(*self.net)
    
    def forward(self, coords):
        coords = coords.clone().detach().requires_grad_(True)
        output = self.net(coords)
        return output, coords


def serialize_to_shadertoy(model, function_name="f", omega=30):
    """Convert trained SIREN to Shadertoy GLSL code."""
    output = []
    
    layer_idx = 0
    for i, layer in enumerate(model.net):
        if isinstance(layer, SineLayer):
            linear = layer.linear
            is_first = layer.is_first
        elif isinstance(layer, nn.Linear):
            linear = layer
            is_first = (i == 0)
        else:
            continue
        
        weight = linear.weight.data.cpu().numpy()
        bias = linear.bias.data.cpu().numpy()
        
        in_features = weight.shape[1]
        out_features = weight.shape[0]
        
        # Generate variable names
        if layer_idx == 0:
            input_var = "p"
        else:
            input_var = f"{function_name}{layer_idx-1}"
        
        output_var = f"{function_name}{layer_idx}"
        
        # Build the layer computation
        if in_features == 2:  # First layer with 2D input
            lines = []
            for j in range(0, out_features, 4):
                end_idx = min(j + 4, out_features)
                vec_size = end_idx - j

                w_x = weight[j:end_idx, 0]
                w_y = weight[j:end_idx, 1]
                b = bias[j:end_idx]

                if is_first:
                    w_x *= omega
                    w_y *= omega
                    b *= omega

                vec_type = f"vec{vec_size}" if vec_size > 1 else "float"
                w_x_str = format_vector(w_x, vec_size)
                w_y_str = format_vector(w_y, vec_size)
                b_str = format_vector(b, vec_size)

                line = f"{vec_type} {output_var}_{j//4}=sin(p.x*{w_x_str}+p.y*{w_y_str}+{b_str});"
                lines.append(line)

            output.append('\n'.join(lines))

        elif in_features == 4:  # First layer with 4D input (audio-reactive)
            lines = []
            for j in range(0, out_features, 4):
                end_idx = min(j + 4, out_features)
                vec_size = end_idx - j

                w_x = weight[j:end_idx, 0]
                w_y = weight[j:end_idx, 1]
                w_z = weight[j:end_idx, 2]
                w_w = weight[j:end_idx, 3]
                b = bias[j:end_idx]

                if is_first:
                    w_x *= omega
                    w_y *= omega
                    w_z *= omega
                    w_w *= omega
                    b *= omega

                vec_type = f"vec{vec_size}" if vec_size > 1 else "float"
                w_x_str = format_vector(w_x, vec_size)
                w_y_str = format_vector(w_y, vec_size)
                w_z_str = format_vector(w_z, vec_size)
                w_w_str = format_vector(w_w, vec_size)
                b_str = format_vector(b, vec_size)

                line = f"{vec_type} {output_var}_{j//4}=sin(p.x*{w_x_str}+p.y*{w_y_str}+p.z*{w_z_str}+p.w*{w_w_str}+{b_str});"
                lines.append(line)

            output.append('\n'.join(lines))
        
        else:  # Hidden layers
            num_input_vecs = (in_features + 3) // 4
            num_output_vecs = (out_features + 3) // 4
            
            # Check if this layer should have sin() applied (SineLayer vs final Linear)
            is_sine_layer = isinstance(layer, SineLayer)
            
            lines = []
            for out_vec_idx in range(num_output_vecs):
                out_start = out_vec_idx * 4
                out_end = min(out_start + 4, out_features)
                out_size = out_end - out_start
                
                vec_type = f"vec{out_size}" if out_size > 1 else "float"
                parts = []
                
                for in_vec_idx in range(num_input_vecs):
                    in_start = in_vec_idx * 4
                    in_end = min(in_start + 4, in_features)
                    in_size = in_end - in_start
                    
                    # Extract weight submatrix
                    w = weight[out_start:out_end, in_start:in_end]
                    
                    # Only apply omega to SineLayer (not final Linear layer)
                    if is_sine_layer:
                        w = w * omega
                    
                    mat_str = format_matrix(w, out_size, in_size)
                    parts.append(f"{mat_str}*{input_var}_{in_vec_idx}")
                
                b = bias[out_start:out_end]
                # Only apply omega to SineLayer (not final Linear layer)
                if is_sine_layer:
                    b = b * omega
                
                b_str = format_vector(b, out_size)
                computation = "+".join(parts) + f"+{b_str}"
                
                # Only wrap in sin() for SineLayer
                if is_sine_layer:
                    line = f"{vec_type} {output_var}_{out_vec_idx}=sin({computation});"
                else:
                    line = f"{vec_type} {output_var}_{out_vec_idx}={computation};"
                
                lines.append(line)
            
            output.append('\n'.join(lines))
        
        layer_idx += 1
    
    # Final output layer
    last_layer_idx = layer_idx - 1
    num_output_vecs = (model.out_features + 3) // 4
    
    if model.out_features == 1:
        output.append(f"return {function_name}{last_layer_idx}_0;")
    elif model.out_features == 3:
        parts = []
        for i in range(num_output_vecs):
            parts.append(f"{function_name}{last_layer_idx}_{i}")
        output.append(f"return vec3({','.join(parts)});")
    else:
        parts = []
        for i in range(num_output_vecs):
            parts.append(f"{function_name}{last_layer_idx}_{i}")
        output.append(f"return vec{model.out_features}({','.join(parts)});")
    
    return '\n'.join(output)


def format_vector(arr, size):
    """Format a numpy array as a GLSL vector."""
    formatted = [f"{x:.2f}" for x in arr]
    if size == 1:
        return formatted[0]
    return f"vec{size}({','.join(formatted)})"


def format_matrix(mat, rows, cols):
    """Format a numpy matrix as a GLSL matrix."""
    if rows == 1 and cols == 1:
        return f"{mat[0,0]:.2f}"
    elif rows == 1:
        vec = mat[0, :]
        return format_vector(vec, cols)
    elif cols == 1:
        vec = mat[:, 0]
        return format_vector(vec, rows)
    else:
        mat_t = mat.T
        values = ','.join([f"{x:.2f}" for x in mat_t.flatten()])
        return f"mat{cols}x{rows}({values})" if rows != cols else f"mat{rows}({values})"


def load_image(image_path, sidelength=256, target_width=None, target_height=None):
    """Load and preprocess an image.
    Args:
        image_path: path to image
        sidelength: for square images (used if target_width/height not specified)
        target_width: specific width for non-square images
        target_height: specific height for non-square images
    """
    img = Image.open(image_path)

    if img.mode != 'RGB':
        img = img.convert('RGB')

    # Determine target size
    # IMPORTANT: torchvision Resize() expects (height, width), NOT (width, height)!
    if target_width is not None and target_height is not None:
        target_size = (target_height, target_width)  # Swap to (H, W) for Resize()
    else:
        target_size = (sidelength, sidelength)

    transform = Compose([
        Resize(target_size),
        ToTensor(),
        Normalize(torch.Tensor([0.5, 0.5, 0.5]), torch.Tensor([0.5, 0.5, 0.5]))
    ])

    img = transform(img)
    return img


def train_siren_on_image(image_path, hidden_features=256, hidden_layers=3,
                         steps=5000, batch_size=4096, lr=1e-4,
                         omega=30, sidelength=256, target_width=None, target_height=None,
                         audio_reactive=False, device='cuda'):
    """Train a SIREN network on an image. Supports both square and rectangular images.
    Args:
        target_width, target_height: For non-square images (e.g., 227x128 for 16:9)
        sidelength: For square images (used if target_width/height not specified)
        audio_reactive: If True, train 4D SIREN (x,y,z,w) for audio-reactive effects
    """

    start_time = time.time()

    print(f"Loading image: {image_path}")
    img = load_image(image_path, sidelength=sidelength, target_width=target_width, target_height=target_height)

    img = img.unsqueeze(0).to(device)
    pixels = img.permute(0, 2, 3, 1).view(-1, 3)

    # Get actual image dimensions from loaded tensor
    # PyTorch shape: [batch, channels, height, width]
    img_height = img.shape[2]
    img_width = img.shape[3]

    # Determine input dimensions based on audio_reactive mode
    in_dims = 4 if audio_reactive else 2

    # Create coordinate grid matching ACTUAL image dimensions
    if target_width is not None and target_height is not None:
        # Non-square image - use actual loaded dimensions
        coords = get_mgrid_rect(img_width, img_height, 2, audio_reactive=audio_reactive).to(device)
        print(f"Image dimensions: {img_width}×{img_height} (aspect: {img_width/img_height:.2f}:1)")
        print(f"Coordinate grid: {coords.shape[0]} points ({img_width}×{img_height})")
    else:
        # Square image
        coords = get_mgrid(sidelength, 2, audio_reactive=audio_reactive).to(device)
        print(f"Image dimensions: {img_width}×{img_height} (square)")
        print(f"Coordinate grid: {coords.shape[0]} points")

    if audio_reactive:
        print(f"🎵 Audio-reactive mode: Training 4D SIREN (x, y, z, w) with z=y, w=x")

    print(f"Creating SIREN: {hidden_features} features, {hidden_layers} layers")
    model = Siren(
        in_features=in_dims,
        hidden_features=hidden_features,
        hidden_layers=hidden_layers,
        out_features=3,
        outermost_linear=True,
        omega=omega
    ).to(device)

    total_params = sum(p.numel() for p in model.parameters())
    print(f"Total parameters: {total_params:,}")

    optim = torch.optim.Adam(lr=lr, params=model.parameters())

    print(f"\nTraining for {steps} steps...")
    print("-" * 50)
    num_pixels = coords.shape[0]

    for step in range(steps):
        idx = torch.randperm(num_pixels)[:batch_size]
        coords_batch = coords[idx]
        pixels_batch = pixels[idx]

        pred, _ = model(coords_batch)
        loss = ((pred - pixels_batch) ** 2).mean()

        optim.zero_grad()
        loss.backward()
        optim.step()

        if (step + 1) % 500 == 0 or step == 0:
            elapsed = time.time() - start_time
            steps_per_sec = (step + 1) / elapsed if elapsed > 0 else 0
            eta = (steps - step - 1) / steps_per_sec if steps_per_sec > 0 else 0
            print(f"Step {step + 1:5d}/{steps} | Loss: {loss.item():.6f} | {steps_per_sec:.1f} steps/s | ETA: {eta:.0f}s")

    training_time = time.time() - start_time
    print("-" * 50)
    print(f"✓ Training complete in {training_time:.1f}s ({training_time/60:.1f} minutes)")
    print(f"✓ Final loss: {loss.item():.6f}")

    return model


def main():
    parser = argparse.ArgumentParser(
        description='Train a SIREN on an image and export to Shadertoy GLSL (FIXED VERSION)'
    )
    parser.add_argument('input_image', type=str, help='Path to input image (jpg/png)')
    parser.add_argument('-o', '--output', type=str, default='shader_output.glsl',
                       help='Output GLSL file (default: shader_output.glsl)')
    parser.add_argument('--hidden-features', type=int, default=256,
                       help='Number of hidden features (default: 256)')
    parser.add_argument('--hidden-layers', type=int, default=3,
                       help='Number of hidden layers (default: 3)')
    parser.add_argument('--steps', type=int, default=5000,
                       help='Training steps (default: 5000)')
    parser.add_argument('--batch-size', type=int, default=4096,
                       help='Batch size (default: 4096)')
    parser.add_argument('--lr', type=float, default=1e-5,
                       help='Learning rate (default: 1e-5) - Lower LR produces sharper, higher quality images!')
    parser.add_argument('--omega', type=float, default=30.0,
                       help='Omega_0 frequency parameter (default: 30)')
    parser.add_argument('--resolution', type=int, default=256,
                       help='Image resolution for training (default: 256, for SQUARE images)')
    parser.add_argument('--width', type=int, default=None,
                       help='Image width for NON-SQUARE images (e.g., 227 for 16:9)')
    parser.add_argument('--height', type=int, default=None,
                       help='Image height for NON-SQUARE images (e.g., 128 for 16:9)')
    parser.add_argument('--cpu', action='store_true',
                       help='Use CPU instead of GPU')
    parser.add_argument('--audio-reactive', action='store_true',
                       help='Train 4D SIREN for audio-reactive effects (different parts of image react independently to audio)')

    args = parser.parse_args()

    # Device selection with informative messages
    print("\n" + "="*50)
    print("Device Detection")
    print("="*50)

    if args.cpu:
        device = 'cpu'
        print("⚙️  CPU mode forced by --cpu flag")
        print("⚠️  Training will be slower (10-50x slower than GPU)")
    elif not torch.cuda.is_available():
        device = 'cpu'
        print("⚠️  No GPU detected - using CPU")
        print("⚠️  Training will be slower (10-50x slower than GPU)")
        print("\nTo enable GPU:")
        print("  1. Install NVIDIA GPU drivers")
        print("  2. Run: install.bat")
        print("  3. Or use Google Colab for free GPU access")
    else:
        device = 'cuda'
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"✓ GPU detected: {gpu_name}")
        print(f"✓ GPU memory: {gpu_memory:.1f} GB")
        print("✓ Training will be 10-50x faster than CPU!")

    print("="*50 + "\n")
    
    model = train_siren_on_image(
        args.input_image,
        hidden_features=args.hidden_features,
        hidden_layers=args.hidden_layers,
        steps=args.steps,
        batch_size=args.batch_size,
        lr=args.lr,
        omega=args.omega,
        sidelength=args.resolution,
        target_width=args.width,
        target_height=args.height,
        audio_reactive=args.audio_reactive,
        device=device
    )
    
    print("\n" + "="*50)
    print("Exporting to GLSL")
    print("="*50)

    glsl_code = serialize_to_shadertoy(model, function_name="f", omega=args.omega)

    # Determine aspect ratio for shader template
    if args.width is not None and args.height is not None:
        aspect_ratio = args.width / args.height
        aspect_str = f"{args.width}×{args.height} ({aspect_ratio:.2f}:1)"

        # Generate coordinate code for non-square aspect ratio
        if abs(aspect_ratio - 16/9) < 0.01:  # 16:9
            coord_code = """vec2 uv = (2.0 * fragCoord - iResolution.xy) / iResolution.y;
    uv.x *= 9.0/16.0;  // Scale to 16:9 aspect ratio"""
            aspect_comment = "16:9 widescreen"
        elif abs(aspect_ratio - 3/2) < 0.01:  # 3:2
            coord_code = """vec2 uv = (2.0 * fragCoord - iResolution.xy) / iResolution.y;
    uv.x *= 2.0/3.0;  // Scale to 3:2 aspect ratio"""
            aspect_comment = "3:2 photo"
        elif abs(aspect_ratio - 4/3) < 0.01:  # 4:3
            coord_code = """vec2 uv = (2.0 * fragCoord - iResolution.xy) / iResolution.y;
    uv.x *= 3.0/4.0;  // Scale to 4:3 aspect ratio"""
            aspect_comment = "4:3 classic"
        else:
            # Generic non-square
            coord_code = f"""vec2 uv = (2.0 * fragCoord - iResolution.xy) / iResolution.y;
    uv.x *= {args.height}.0/{args.width}.0;  // Scale to {aspect_ratio:.2f}:1 aspect ratio"""
            aspect_comment = f"{aspect_ratio:.2f}:1"
    else:
        # Square
        aspect_str = f"{args.resolution}×{args.resolution} (1:1 square)"
        coord_code = "vec2 uv = (2.0 * fragCoord - iResolution.xy) / min(iResolution.x, iResolution.y);"
        aspect_comment = "1:1 square"

    # Load comments.txt if it exists
    comments_block = ""
    try:
        with open('comments.txt', 'r', encoding='utf-8') as f:
            comments_content = f.read().strip()
            if comments_content:
                comments_block = f"\n{comments_content}\n"
    except FileNotFoundError:
        pass  # No comments.txt, skip it
    except UnicodeDecodeError:
        print("⚠️  Warning: comments.txt contains invalid UTF-8 characters, skipping...")
        pass

    # Determine function signature and call based on audio_reactive mode
    if args.audio_reactive:
        func_signature = "vec3 getColor(vec4 p)"
        mode_note = "// Mode: 4D SIREN (audio-reactive) - trained with (x, y, z, w) coordinates"

        # Audio-reactive mainImage with automation system
        audio_params = """
// ============================================================
// AUDIO-REACTIVE AUTOMATION SYSTEM
// ============================================================
// This shader progressively activates effects over time, syncing with music!
//
// 🎵 AUTOMATION MODES:
//   0 = MANUAL      - You control effect toggles manually (edit ENABLE_* below)
//   1 = TIME_BASED  - Effects activate at fixed time intervals
//   2 = AUDIO_SMART - Effects activate based on bass hits OR time (HYBRID) ⭐
//
// 📊 STAGE PROGRESSION (Mode 1 or 2):
//   Stage 0 (0-5s):     RED_TONE only (intro)
//   Stage 1 (5-10s):    + SPATIAL_WARP (build)
//   Stage 2 (10-15s):   WAVE_DISTORTION only (verse - drops spatial)
//   Stage 3 (15-20s):   WAVE + RADIAL (pre-chorus)
//   Stage 4 (20-25s):   All 3 effects (chorus - full intensity!)
//   Stage 5 (25s+):     All 3 effects, sustained
//
// 🎚️ HYBRID MODE (Mode 2): Stages advance when EITHER:
//   - Time threshold reached (minimum duration), OR
//   - Strong bass hit detected (bass > BASS_TRIGGER_THRESHOLD)
//   Whichever comes LATER (prevents premature triggering in quiet intros)
//
// ============================================================

// --- AUTOMATION SETTINGS ---
#define AUTOMATION_MODE 1              // 0=Manual, 1=Time-based, 2=Audio-Smart (Hybrid) ⭐
#define BASS_TRIGGER_THRESHOLD 0.25    // Bass level to advance stage (0.0-1.0)
#define STAGE_MIN_DURATION 5.0         // Minimum seconds before stage can advance
#define ENABLE_BASS_ACCELERATION 1     // Allow bass hits to skip ahead (0=off, 1=on)

// --- MANUAL MODE TOGGLES (Only used when AUTOMATION_MODE = 0) ---
#define MANUAL_SPATIAL_WARP 0          // Manual control: Spatial warp
#define MANUAL_WAVE_DISTORTION 0       // Manual control: Wave distortion
#define MANUAL_RADIAL_PULSE 0          // Manual control: Radial pulse
// Note: RED_TONE_MODULATION is ALWAYS ON regardless of mode

// --- SPATIAL WARP (Global coordinate modulation) ---
#define SPATIAL_WARP_Z_STRENGTH 0.02
#define SPATIAL_WARP_W_STRENGTH 0.02
#define SPATIAL_WARP_Z_FREQUENCY 0.8
#define SPATIAL_WARP_W_FREQUENCY 0.8

// --- WAVE DISTORTION (Local spatial waves) ---
#define WAVE_FREQUENCY 0.01           // Number of waves across image (higher = more waves)
#define WAVE_SPEED 0.7               // Speed of wave animation
#define WAVE_BASS_STRENGTH 0.03       // How much bass affects waves
#define WAVE_MID_STRENGTH 0.0005        // How much mid affects waves
#define WAVE_TREBLE_STRENGTH 0.0005     // How much treble affects waves

// --- RADIAL PULSE (Center-based pulsing) ---
#define RADIAL_STRENGTH 0.02          // Strength of radial effect
#define RADIAL_FREQUENCY 1.2         // Speed of radial pulsing

// --- RED TONE MODULATION (Color-based oscilloscope effect) ---
#define RED_BASS_BRIGHTNESS 0.2      // How much bass affects red brightness (0.0 - 1.0)
#define RED_MID_BRIGHTNESS 0.1       // How much mid affects red brightness (0.0 - 1.0)
#define RED_TREBLE_BRIGHTNESS 0.1    // How much treble affects red brightness (0.0 - 1.0)
#define RED_DETECTION_THRESHOLD 0.07  // Minimum red intensity to detect (0.0 - 1.0)
#define RED_DETECTION_SHARPNESS 0.4  // Sharpness of red detection (higher = more selective)

// --- AUDIO SAMPLING ---
#define AUDIO_BASS_BOOST 2.0         // Amplify bass frequencies (1.0 - 10.0)
#define AUDIO_THRESHOLD 0.05         // Noise floor threshold (silence detection)

// ============================================================

// FFT macro - samples audio from iChannel0
#define FFT(a) pow(texelFetch(iChannel0, ivec2(a, 0), 0).x, AUDIO_BASS_BOOST)

// ============================================================
// STAGE CALCULATION FUNCTION
// ============================================================
int calculateStage(float time, float bass_level) {{
    #if AUTOMATION_MODE == 0
        // Manual mode - no automatic progression
        return -1;
    #elif AUTOMATION_MODE == 1
        // Time-based mode - fixed intervals
        return int(time / STAGE_MIN_DURATION);
    #else
        // Audio-smart mode (Hybrid) - time OR bass triggers
        int time_stage = int(time / STAGE_MIN_DURATION);

        #if ENABLE_BASS_ACCELERATION
            // Check if bass hit is strong enough to advance
            // But only if we've been in current stage for at least 2 seconds
            float time_in_stage = mod(time, STAGE_MIN_DURATION);
            if (time_in_stage > 2.0 && bass_level > BASS_TRIGGER_THRESHOLD) {{
                // Bass hit detected - advance to next stage
                return time_stage + 1;
            }}
        #endif

        // Default: use time-based stage
        return time_stage;
    #endif
}}
"""

        main_image_code = f"""void mainImage(out vec4 fragColor, in vec2 fragCoord) {{
    // Create {aspect_comment} coordinates centered on screen
    {coord_code}

    // Flip Y to match image coordinates (images load top-down)
    uv.y = -uv.y;

    // AUDIO SAMPLING (iChannel0 = audio input)
    // Threshold audio to remove noise floor (prevents constant red boost when silent)
    float bass = max(0.0, FFT(2) - AUDIO_THRESHOLD);      // Low frequencies
    float mid = max(0.0, FFT(10) - AUDIO_THRESHOLD);      // Mid frequencies
    float treble = max(0.0, FFT(20) - AUDIO_THRESHOLD);   // High frequencies
    float snd = (bass + mid + treble) / 3.0;  // Average

    // ============================================================
    // AUTOMATION: Calculate current stage and determine active effects
    // ============================================================
    int stage = calculateStage(iTime, bass);

    // Determine which effects are active based on mode and stage
    bool enable_spatial_warp = false;
    bool enable_wave_distortion = false;
    bool enable_radial_pulse = false;

    #if AUTOMATION_MODE == 0
        // Manual mode - use manual toggles
        enable_spatial_warp = (MANUAL_SPATIAL_WARP == 1);
        enable_wave_distortion = (MANUAL_WAVE_DISTORTION == 1);
        enable_radial_pulse = (MANUAL_RADIAL_PULSE == 1);
    #else
        // Automated mode - activate effects based on stage
        // Stage 0 (0-5s):     None (RED_TONE only)
        // Stage 1 (5-10s):    SPATIAL_WARP
        // Stage 2 (10-15s):   WAVE_DISTORTION (drop spatial)
        // Stage 3 (15-20s):   WAVE + RADIAL
        // Stage 4 (20-25s):   All 3 effects
        // Stage 5+ (25s+):    All 3 effects (sustained)

        if (stage == 1) {{
            enable_spatial_warp = true;
        }} else if (stage == 2) {{
            enable_wave_distortion = true;
        }} else if (stage == 3) {{
            enable_wave_distortion = true;
            enable_radial_pulse = true;
        }} else if (stage >= 4) {{
            enable_spatial_warp = true;
            enable_wave_distortion = true;
            enable_radial_pulse = true;
        }}
    #endif

    // Initialize z,w coordinates (trained with z=y, w=x swapped)
    vec2 zw = uv.yx;

    // ============================================================
    // EFFECT 1: SPATIAL WARP (Global coordinate modulation)
    // ============================================================
    if (enable_spatial_warp) {{
        zw.x += sin(iTime * SPATIAL_WARP_Z_FREQUENCY) * bass * SPATIAL_WARP_Z_STRENGTH;
        zw.y += cos(iTime * SPATIAL_WARP_W_FREQUENCY) * mid * SPATIAL_WARP_W_STRENGTH;
    }}

    // ============================================================
    // EFFECT 2: WAVE DISTORTION (Spatial waves - different regions react differently!)
    // ============================================================
    if (enable_wave_distortion) {{
        // Create spatial waves that vary across the image
        // Bass affects horizontal waves, mid affects vertical, treble affects diagonal
        float wave_x = sin(uv.y * WAVE_FREQUENCY + iTime * WAVE_SPEED) * bass * WAVE_BASS_STRENGTH;
        float wave_y = cos(uv.x * WAVE_FREQUENCY + iTime * WAVE_SPEED * 1.3) * mid * WAVE_MID_STRENGTH;
        float wave_diag = sin((uv.x + uv.y) * WAVE_FREQUENCY * 0.7 + iTime * WAVE_SPEED * 0.8) * treble * WAVE_TREBLE_STRENGTH;

        zw.x += wave_x + wave_diag;
        zw.y += wave_y + wave_diag;
    }}

    // ============================================================
    // EFFECT 3: RADIAL PULSE (Center-based pulsing)
    // ============================================================
    if (enable_radial_pulse) {{
        float dist = length(uv);
        float radial = sin(dist * 5.0 - iTime * RADIAL_FREQUENCY) * snd * RADIAL_STRENGTH;
        zw += normalize(uv) * radial;
    }}

    // Get color from 4D SIREN (x, y, z_modulated, w_modulated)
    vec3 col = getColor(vec4(uv, zw));

    // Convert from [-1, 1] to [0, 1]
    col = col * 0.5 + 0.5;

    // Clamp to valid range
    col = clamp(col, 0.0, 1.0);

    // ============================================================
    // EFFECT 4: RED TONE MODULATION (Color-based oscilloscope effect)
    // ⭐ ALWAYS ON - This effect is active in all modes and stages!
    // ============================================================
    // Detect red intensity (how much more red than green/blue)
    float red_intensity = col.r - max(col.g, col.b);
    float red_mask = smoothstep(RED_DETECTION_THRESHOLD, RED_DETECTION_SHARPNESS, red_intensity);

    // Calculate brightness modulation based on audio (oscilloscope-style)
    float brightness_mod = bass * RED_BASS_BRIGHTNESS +
                           mid * RED_MID_BRIGHTNESS +
                           treble * RED_TREBLE_BRIGHTNESS;

    // Apply modulation only to red channel (keeps it in shades of red)
    col.r += red_mask * brightness_mod;

    // Re-clamp after modulation
    col = clamp(col, 0.0, 1.0);

    fragColor = vec4(col, 1.0);
}}"""

    else:
        func_signature = "vec3 getColor(vec2 p)"
        mode_note = "// Mode: 2D SIREN (standard) - trained with (x, y) coordinates"
        audio_params = ""

        main_image_code = f"""void mainImage(out vec4 fragColor, in vec2 fragCoord) {{
    // Create {aspect_comment} coordinates centered on screen
    {coord_code}

    // Flip Y to match image coordinates (images load top-down)
    uv.y = -uv.y;

    // Get color from SIREN (already in [-1,1] range from training)
    vec3 col = getColor(uv);

    // Convert from [-1, 1] to [0, 1]
    col = col * 0.5 + 0.5;

    // Clamp to valid range
    col = clamp(col, 0.0, 1.0);

    fragColor = vec4(col, 1.0);
}}"""

    shader_template = f"""// Img2Shadertoy
// Generated from: {args.input_image}
// Network: {args.hidden_features} features, {args.hidden_layers} layers, omega={args.omega}
// Parameters: {sum(p.numel() for p in model.parameters())} total
// Training: {args.steps} steps, lr={args.lr}
// Image size: {aspect_str}
// Aspect ratios supported: 1:1, 16:9, 3:2, 4:3
// NOTE: Omega controls frequency - higher = sharper details (range: 3-60)
{mode_note}
{comments_block}{audio_params}
{func_signature} {{
{glsl_code}
}}

{main_image_code}
"""

    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(shader_template)

    # Calculate file size
    import os
    file_size = os.path.getsize(args.output)
    file_size_kb = file_size / 1024

    print(f"✓ Shader exported successfully!")
    print(f"✓ Output file: {args.output}")
    print(f"✓ File size: {file_size_kb:.2f} KB ({file_size:,} bytes)")
    print(f"✓ Network parameters: {sum(p.numel() for p in model.parameters()):,}")
    print(f"✓ Omega (frequency): {args.omega} (higher = sharper details)")

    # Shadertoy size warning
    if file_size_kb > 50:
        print(f"\n⚠️  Warning: File size is large ({file_size_kb:.2f} KB)")
        print("   Shadertoy may have issues with very large shaders.")
        print("   Consider reducing --hidden-features or --hidden-layers")
    elif file_size_kb > 30:
        print(f"\n⚠️  Note: File size is {file_size_kb:.2f} KB")
        print("   This should work in Shadertoy but may be slow to compile.")
    else:
        print(f"\n✓ File size is good for Shadertoy!")

    print("\n" + "="*50)
    print("Next Steps")
    print("="*50)
    print("1. Go to https://www.shadertoy.com/new")
    print(f"2. Copy the contents of {args.output}")
    print("3. Paste into the Shadertoy editor")
    print("4. Click the play button to see your image!")
    print("="*50 + "\n")


if __name__ == '__main__':
    main()