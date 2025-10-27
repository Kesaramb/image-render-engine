"""
Simple API test client for ImageLayerRender.
Run this after starting the server with: python main.py
"""
import requests
import base64
from pathlib import Path


BASE_URL = "http://localhost:8000"


def image_to_base64(image_path):
    """Convert an image file to base64."""
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')


def test_health_check():
    """Test the health check endpoint."""
    print("\n=== Testing Health Check ===")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200


def test_list_templates():
    """Test listing all templates."""
    print("\n=== Testing List Templates ===")
    response = requests.get(f"{BASE_URL}/api/templates")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {data['count']} templates:")
    for template in data['templates']:
        print(f"  - {template['template_id']}: {template['layers']}")
    return response.status_code == 200


def test_get_template(template_id="promo_template_01"):
    """Test getting a specific template."""
    print(f"\n=== Testing Get Template: {template_id} ===")
    response = requests.get(f"{BASE_URL}/api/templates/{template_id}")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Template ID: {data['template_id']}")
        print(f"Canvas Size: {data['canvas_size']}")
        print(f"Layers: {[layer['name'] for layer in data['layers']]}")
    return response.status_code == 200


def test_render_default(template_id="promo_template_01"):
    """Test rendering with default images."""
    print(f"\n=== Testing Render (Default Images): {template_id} ===")

    response = requests.post(
        f"{BASE_URL}/api/render/{template_id}",
        json={}
    )

    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        output_path = Path(f"test_output_{template_id}_default.png")
        with open(output_path, 'wb') as f:
            f.write(response.content)
        print(f"✓ Image saved to: {output_path}")
        print(f"✓ Image size: {len(response.content)} bytes")
        return True

    return False


def test_render_custom(template_id="promo_template_01"):
    """Test rendering with custom images."""
    print(f"\n=== Testing Render (Custom Images): {template_id} ===")

    # Use existing assets as test data
    assets_dir = Path("assets")

    # Create custom overrides (swap images for demo)
    custom_data = {
        "logo": image_to_base64(assets_dir / "default_product.png"),
        "hero_image": image_to_base64(assets_dir / "default_logo.png")
    }

    response = requests.post(
        f"{BASE_URL}/api/render/{template_id}",
        json=custom_data
    )

    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        output_path = Path(f"test_output_{template_id}_custom.png")
        with open(output_path, 'wb') as f:
            f.write(response.content)
        print(f"✓ Image saved to: {output_path}")
        print(f"✓ Image size: {len(response.content)} bytes")
        return True

    return False


def test_render_partial_override(template_id="promo_template_01"):
    """Test rendering with partial layer overrides."""
    print(f"\n=== Testing Render (Partial Override): {template_id} ===")

    # Only override one layer
    assets_dir = Path("assets")
    custom_data = {
        "logo": image_to_base64(assets_dir / "default_product.png")
    }

    response = requests.post(
        f"{BASE_URL}/api/render/{template_id}",
        json=custom_data
    )

    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        output_path = Path(f"test_output_{template_id}_partial.png")
        with open(output_path, 'wb') as f:
            f.write(response.content)
        print(f"✓ Image saved to: {output_path}")
        print(f"✓ Only 'logo' was overridden, other layers use defaults")
        return True

    return False


def main():
    """Run all API tests."""
    print("=" * 70)
    print("ImageLayerRender - API Test Client")
    print("=" * 70)
    print("\nMake sure the server is running: python main.py")
    print("Server should be at:", BASE_URL)

    try:
        tests = [
            ("Health Check", test_health_check),
            ("List Templates", test_list_templates),
            ("Get Template", test_get_template),
            ("Render Default", test_render_default),
            ("Render Custom", test_render_custom),
            ("Render Partial", test_render_partial_override),
        ]

        results = []
        for name, test_func in tests:
            try:
                result = test_func()
                results.append((name, result))
            except requests.exceptions.ConnectionError:
                print(f"\n✗ Connection Error: Could not connect to {BASE_URL}")
                print("Make sure the server is running: python main.py")
                return
            except Exception as e:
                print(f"\n✗ Error in {name}: {e}")
                results.append((name, False))

        print("\n" + "=" * 70)
        print("Test Results:")
        print("=" * 70)

        for name, passed in results:
            status = "✓ PASS" if passed else "✗ FAIL"
            print(f"{status} - {name}")

        passed_count = sum(1 for _, passed in results if passed)
        print(f"\n{passed_count}/{len(results)} tests passed")
        print("=" * 70)

    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")


if __name__ == "__main__":
    main()
