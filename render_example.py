#!/usr/bin/env python3
"""
Simple example script to render templates with custom images.
"""
import requests
import base64
import sys
from pathlib import Path


API_URL = "http://localhost:8000"


def encode_image(image_path):
    """Convert image file to base64."""
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')


def render_template(template_id, layer_overrides=None, output_path=None):
    """
    Render a template with optional layer overrides.

    Args:
        template_id: The template ID to render
        layer_overrides: Dict of {layer_name: base64_image} or {layer_name: image_path}
        output_path: Where to save the output (default: {template_id}_output.png)
    """
    url = f"{API_URL}/api/render/{template_id}"

    # Convert file paths to base64 if needed
    payload = {}
    if layer_overrides:
        for layer_name, value in layer_overrides.items():
            # Check if it's a file path or already base64
            if Path(value).exists():
                print(f"  Encoding {value}...")
                payload[layer_name] = encode_image(value)
            else:
                # Assume it's already base64
                payload[layer_name] = value

    print(f"Rendering template: {template_id}")
    if payload:
        print(f"  Overriding layers: {list(payload.keys())}")

    # Make request
    response = requests.post(url, json=payload)

    if response.status_code == 200:
        # Save output
        if not output_path:
            output_path = f"{template_id}_output.png"

        with open(output_path, 'wb') as f:
            f.write(response.content)

        print(f"✓ Success! Image saved to: {output_path}")
        print(f"  Size: {len(response.content)} bytes")
        return output_path
    else:
        print(f"✗ Error: {response.status_code}")
        print(f"  {response.text}")
        return None


def list_templates():
    """List all available templates."""
    response = requests.get(f"{API_URL}/api/templates")
    data = response.json()

    print(f"\nAvailable templates ({data['count']}):")
    for template in data['templates']:
        print(f"  • {template['template_id']}")
        print(f"    Canvas: {template['canvas_size'][0]}x{template['canvas_size'][1]}")
        print(f"    Layers: {', '.join(template['layers'])}")
    print()


def list_assets():
    """List all available assets."""
    response = requests.get(f"{API_URL}/api/assets")
    data = response.json()

    print(f"\nAvailable assets ({data['count']}):")
    for asset in data['assets']:
        size_kb = asset['size'] / 1024
        print(f"  • {asset['filename']} ({size_kb:.1f} KB)")
    print()


def main():
    """Main demo function."""
    print("=" * 60)
    print("ImageLayerRender - Example Script")
    print("=" * 60)

    # List available templates
    list_templates()

    # List available assets
    list_assets()

    # Example 1: Render with defaults
    print("\n--- Example 1: Render with default images ---")
    render_template("test_template", output_path="example1_defaults.png")

    # Example 2: Render with custom image (using existing asset)
    print("\n--- Example 2: Render with custom image ---")
    render_template(
        "test_template",
        layer_overrides={"test_layer": "assets/default_product.png"},
        output_path="example2_custom.png"
    )

    # Example 3: Render promo template with multiple layers
    print("\n--- Example 3: Render promo template with multiple layers ---")
    render_template(
        "promo_template_01",
        layer_overrides={
            "logo": "assets/default_logo.png",
            "hero_image": "assets/default_hero.jpg",
            "product": "assets/default_product.png"
        },
        output_path="example3_promo.png"
    )

    print("\n" + "=" * 60)
    print("Done! Check the generated PNG files.")
    print("=" * 60)


if __name__ == "__main__":
    # If image path provided as argument, use it
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        template_id = sys.argv[2] if len(sys.argv) > 2 else "test_template"
        layer_name = sys.argv[3] if len(sys.argv) > 3 else "test_layer"

        print(f"Rendering {template_id} with custom image: {image_path}")
        render_template(
            template_id,
            layer_overrides={layer_name: image_path}
        )
    else:
        # Run demo
        main()
