"""
Test script to verify the rendering engine works correctly.
"""
import base64
from pathlib import Path
from render_engine import render_template


def image_to_base64(image_path):
    """Convert an image file to base64 string."""
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')


def test_render_with_defaults():
    """Test rendering with default images (no overrides)."""
    print("\n=== Test 1: Render with default images ===")
    template_path = Path("templates/promo_template_01.json")

    try:
        output_path = render_template(template_path, {}, return_as_bytes=False)
        print(f"✓ Success! Output saved to: {output_path}")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_render_with_overrides():
    """Test rendering with layer overrides."""
    print("\n=== Test 2: Render with custom layer images ===")
    template_path = Path("templates/promo_template_01.json")

    # Use existing assets as override examples
    assets_dir = Path("assets")

    # Convert images to base64
    custom_logo = image_to_base64(assets_dir / "default_product.png")
    custom_hero = image_to_base64(assets_dir / "default_logo.png")

    inputs = {
        "logo": custom_logo,
        "hero_image": custom_hero
    }

    try:
        output_path = render_template(template_path, inputs, return_as_bytes=False)
        print(f"✓ Success! Output with overrides saved to: {output_path}")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_render_as_bytes():
    """Test rendering and returning as bytes."""
    print("\n=== Test 3: Render as bytes (API mode) ===")
    template_path = Path("templates/promo_template_01.json")

    try:
        output_bytes = render_template(template_path, {}, return_as_bytes=True)
        print(f"✓ Success! Generated {len(output_bytes)} bytes")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_social_media_template():
    """Test the social media post template."""
    print("\n=== Test 4: Social media template ===")
    template_path = Path("templates/social_media_post.json")

    try:
        output_path = render_template(template_path, {}, return_as_bytes=False)
        print(f"✓ Success! Output saved to: {output_path}")
        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("ImageLayerRender - Rendering Engine Test Suite")
    print("=" * 60)

    tests = [
        test_render_with_defaults,
        test_render_with_overrides,
        test_render_as_bytes,
        test_social_media_template
    ]

    results = [test() for test in tests]

    print("\n" + "=" * 60)
    print(f"Test Results: {sum(results)}/{len(results)} passed")
    print("=" * 60)

    if all(results):
        print("\n✓ All tests passed! The rendering engine is working correctly.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Start the API server: python main.py")
        print("3. Test the API at: http://localhost:8000")
    else:
        print("\n✗ Some tests failed. Please check the errors above.")


if __name__ == "__main__":
    main()
