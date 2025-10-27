"""
Utility script to create sample assets for testing.
Run this once to generate placeholder images.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


def create_gradient_background(width, height, color1, color2, output_path):
    """Create a gradient background image."""
    base = Image.new('RGB', (width, height), color1)
    draw = ImageDraw.Draw(base)

    for y in range(height):
        r = int(color1[0] + (color2[0] - color1[0]) * y / height)
        g = int(color1[1] + (color2[1] - color1[1]) * y / height)
        b = int(color1[2] + (color2[2] - color1[2]) * y / height)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    base.save(output_path)
    print(f"Created: {output_path}")


def create_placeholder_image(width, height, bg_color, text, output_path):
    """Create a placeholder image with text."""
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)

    # Try to use a default font, fall back to basic if not available
    try:
        font_size = min(width, height) // 8
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        font = ImageFont.load_default()

    # Calculate text position (centered)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = (width - text_width) // 2
    y = (height - text_height) // 2

    # Draw text
    draw.text((x, y), text, fill='white', font=font)

    img.save(output_path)
    print(f"Created: {output_path}")


def main():
    """Generate all sample assets."""
    assets_dir = Path(__file__).parent / "assets"
    assets_dir.mkdir(exist_ok=True)

    # Create background
    create_gradient_background(
        1280, 720,
        (41, 128, 185),  # Blue
        (142, 68, 173),  # Purple
        assets_dir / "bg.png"
    )

    # Create default hero image
    create_placeholder_image(
        800, 600,
        (52, 152, 219),  # Light blue
        "HERO IMAGE",
        assets_dir / "default_hero.jpg"
    )

    # Create default logo
    create_placeholder_image(
        300, 150,
        (231, 76, 60),  # Red
        "LOGO",
        assets_dir / "default_logo.png"
    )

    # Create additional placeholder for product image
    create_placeholder_image(
        400, 400,
        (46, 204, 113),  # Green
        "PRODUCT",
        assets_dir / "default_product.png"
    )

    print("\nSample assets created successfully!")
    print(f"Location: {assets_dir}")


if __name__ == "__main__":
    main()
