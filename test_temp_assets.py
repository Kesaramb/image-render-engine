#!/usr/bin/env python3
"""
Test script for temporary asset management features.
"""
import requests
import base64
import json
from pathlib import Path


API_URL = "http://localhost:8000"


def encode_image(image_path):
    """Convert image to base64."""
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')


def test_save_temp_images():
    """Test saving base64 images as temp assets."""
    print("\n=== Test 1: Save Temporary Images ===")

    # Encode some test images
    logo_b64 = encode_image("assets/default_logo.png")
    hero_b64 = encode_image("assets/default_hero.jpg")

    payload = {
        "images": {
            "test_logo": logo_b64,
            "test_hero": hero_b64
        }
    }

    response = requests.post(f"{API_URL}/api/temp/save-images", json=payload)

    if response.status_code == 200:
        data = response.json()
        print(f"✓ Success! Saved {len(data['saved_images'])} temporary images")
        for name, info in data['saved_images'].items():
            print(f"  - {name}: {info['filepath']} ({info['size']} bytes, expires {info['delete_after'][:19]})")
        return data['saved_images']
    else:
        print(f"✗ Failed: {response.status_code}")
        print(response.text)
        return None


def test_render_with_temp(template_id="test_template"):
    """Test rendering with temporary images."""
    print(f"\n=== Test 2: Render with Temporary Images ({template_id}) ===")

    # Encode image
    product_b64 = encode_image("assets/default_product.png")

    payload = {
        "layers": {
            "test_layer": product_b64
        }
    }

    response = requests.post(f"{API_URL}/api/render/temp/{template_id}", json=payload)

    if response.status_code == 200:
        data = response.json()
        print(f"✓ Success!")
        print(f"  Template: {data['template_id']}")
        print(f"  Rendered size: {data['rendered_image_size']} bytes")
        print(f"  Temp assets created:")
        for name, info in data['temp_assets'].items():
            print(f"    - {name}: {info['filepath']} (expires: {info['delete_after'][:19]})")
        return data
    else:
        print(f"✗ Failed: {response.status_code}")
        print(response.text)
        return None


def test_list_temp_images():
    """Test listing temp images."""
    print("\n=== Test 3: List Temporary Images ===")

    response = requests.get(f"{API_URL}/api/temp/list")

    if response.status_code == 200:
        data = response.json()
        print(f"✓ Found {data['count']} temporary images")
        for img in data['temp_images']:
            print(f"  - {img['filename']}")
            print(f"    Layer: {img['layer_name']}")
            print(f"    Size: {img['size_bytes']} bytes")
            print(f"    Renders: {img['render_count']}")
            print(f"    Expires: {img['delete_after'][:19]}")
        return data
    else:
        print(f"✗ Failed: {response.status_code}")
        return None


def test_get_temp_stats():
    """Test getting temp image statistics."""
    print("\n=== Test 4: Get Temporary Image Statistics ===")

    response = requests.get(f"{API_URL}/api/temp/stats")

    if response.status_code == 200:
        data = response.json()
        print(f"✓ Statistics:")
        print(f"  Total temp images: {data['temp_images_count']}")
        print(f"  Total size: {data['temp_images_size_mb']} MB")
        print(f"  Expiring in 6h: {data['expiring_in_6h']}")
        print(f"  Last cleanup: {data['last_cleanup']}")
        print(f"  Stats: {data['statistics']}")
        return data
    else:
        print(f"✗ Failed: {response.status_code}")
        return None


def test_manual_cleanup():
    """Test manual cleanup trigger."""
    print("\n=== Test 5: Manual Cleanup (No Force) ===")

    response = requests.post(f"{API_URL}/api/temp/cleanup")

    if response.status_code == 200:
        data = response.json()
        print(f"✓ Cleanup result:")
        print(f"  Performed: {data['performed']}")
        if data['performed']:
            print(f"  Deleted: {data['deleted_count']} files")
            print(f"  Freed: {data['freed_mb']} MB")
        else:
            print(f"  Reason: {data.get('reason', 'N/A')}")
        return data
    else:
        print(f"✗ Failed: {response.status_code}")
        return None


def main():
    """Run all tests."""
    print("=" * 70)
    print("Temporary Asset Management - Test Suite")
    print("=" * 70)

    # Test 1: Save temp images
    saved = test_save_temp_images()

    # Test 2: Render with temp
    rendered = test_render_with_temp()

    # Test 3: List temps
    listed = test_list_temp_images()

    # Test 4: Get stats
    stats = test_get_temp_stats()

    # Test 5: Manual cleanup
    cleanup = test_manual_cleanup()

    print("\n" + "=" * 70)
    print("Tests Complete!")
    print("=" * 70)

    if all([saved, rendered, listed, stats, cleanup is not None]):
        print("\n✓ All tests passed!")
        print("\nTemp images are stored in: assets/temp/")
        print("Metadata tracked in: temp_images_metadata.json")
        print("Auto-cleanup: After 24 hours")
    else:
        print("\n✗ Some tests failed")


if __name__ == "__main__":
    main()
