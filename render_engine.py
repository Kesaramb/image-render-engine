"""
Core rendering engine for ImageLayerRender.
Handles template loading, layer compositing, and image generation.
"""
from PIL import Image
import base64
import json
from io import BytesIO
from pathlib import Path
from typing import Dict, Optional, Union


def decode_base64_image(base64_string: str) -> Image.Image:
    """
    Decode a base64-encoded image string to a PIL Image.

    Args:
        base64_string: Base64-encoded image data

    Returns:
        PIL Image object in RGBA mode
    """
    try:
        image_data = base64.b64decode(base64_string)
        return Image.open(BytesIO(image_data)).convert("RGBA")
    except Exception as e:
        raise ValueError(f"Failed to decode base64 image: {str(e)}")


def load_template(template_path: Union[str, Path]) -> dict:
    """
    Load and validate a template JSON file.

    Args:
        template_path: Path to the template JSON file

    Returns:
        Parsed template dictionary
    """
    template_path = Path(template_path)

    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")

    with open(template_path, 'r') as f:
        template = json.load(f)

    # Basic validation
    required_fields = ["template_id", "canvas_size", "background", "layers"]
    for field in required_fields:
        if field not in template:
            raise ValueError(f"Template missing required field: {field}")

    return template


def render_template(
    template_path: Union[str, Path],
    inputs: Optional[Dict[str, str]] = None,
    return_as_bytes: bool = False
) -> Union[bytes, str]:
    """
    Render a template with optional layer overrides.

    Args:
        template_path: Path to the template JSON file
        inputs: Dictionary mapping layer names to base64-encoded images
        return_as_bytes: If True, return PNG as bytes; otherwise save to file

    Returns:
        If return_as_bytes=True: PNG image as bytes
        If return_as_bytes=False: Path to saved output file
    """
    if inputs is None:
        inputs = {}

    # Load template
    template = load_template(template_path)
    template_dir = Path(template_path).parent.parent  # Go up to project root

    # Create canvas
    canvas_size = tuple(template["canvas_size"])
    canvas = Image.new("RGBA", canvas_size, (255, 255, 255, 0))

    # Render background
    bg_path = template_dir / template["background"]
    if not bg_path.exists():
        raise FileNotFoundError(f"Background image not found: {bg_path}")

    bg = Image.open(bg_path).convert("RGBA").resize(canvas_size, Image.Resampling.LANCZOS)
    canvas.paste(bg, (0, 0))

    # Render layers
    for layer in template["layers"]:
        name = layer["name"]
        position = tuple(layer["position"])
        size = tuple(layer["size"])

        # Get layer image (from input or default)
        if name in inputs:
            try:
                layer_img = decode_base64_image(inputs[name])
            except Exception as e:
                print(f"Warning: Failed to decode input for layer '{name}': {e}")
                print(f"Falling back to default image")
                layer_img = Image.open(template_dir / layer["default_image"]).convert("RGBA")
        else:
            default_path = template_dir / layer["default_image"]
            if not default_path.exists():
                raise FileNotFoundError(f"Default image not found for layer '{name}': {default_path}")
            layer_img = Image.open(default_path).convert("RGBA")

        # Resize to match template specification
        layer_img = layer_img.resize(size, Image.Resampling.LANCZOS)

        # Paste with alpha channel for transparency support
        canvas.paste(layer_img, position, layer_img)

    # Return result
    if return_as_bytes:
        buffer = BytesIO()
        canvas.save(buffer, format="PNG")
        return buffer.getvalue()
    else:
        output_dir = template_dir / "rendered_output"
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / f"{template['template_id']}_output.png"
        canvas.save(output_path, format="PNG")
        return str(output_path)


def create_template(
    template_id: str,
    canvas_size: tuple,
    background_path: str,
    layers: list,
    output_path: Union[str, Path]
) -> None:
    """
    Create a new template JSON file.

    Args:
        template_id: Unique identifier for the template
        canvas_size: Tuple of (width, height)
        background_path: Relative path to background image
        layers: List of layer dictionaries
        output_path: Path where template JSON should be saved
    """
    template = {
        "template_id": template_id,
        "canvas_size": list(canvas_size),
        "background": background_path,
        "layers": layers
    }

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w') as f:
        json.dump(template, f, indent=2)

    print(f"Template created: {output_path}")
