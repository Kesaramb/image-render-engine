# ImageLayerRender - Complete API Usage Guide

## Where Your Templates Are Saved

All templates created in the visual editor are saved as JSON files in:
```
/Users/mac/Projects/Image Render Engine/templates/
```

Each template is saved as `{template_id}.json`

Current templates:
- `test_template.json` - Your newly created template (800x600)
- `promo_template_01.json` - Demo promotional banner (1280x720)
- `social_media_post.json` - Demo social media post (1080x1080)

## How to Use the API

### 1. List All Templates

```bash
curl http://localhost:8000/api/templates
```

Response:
```json
{
  "templates": [
    {
      "template_id": "test_template",
      "canvas_size": [800, 600],
      "layers": ["test_layer"]
    }
  ],
  "count": 3
}
```

### 2. Get Template Details

```bash
curl http://localhost:8000/api/templates/test_template
```

This shows the complete template structure including all layers, positions, sizes, and default images.

### 3. Render Template with Default Images

The simplest way - just render using all default images:

```bash
curl -X POST http://localhost:8000/api/render/test_template \
  -H "Content-Type: application/json" \
  -d '{}' \
  --output my_rendered_image.png
```

### 4. Render Template with Custom Images

Replace specific layers with your own images:

**Step 1: Convert your image to base64**
```bash
# On Mac/Linux
IMAGE_BASE64=$(base64 -i /path/to/your/image.png)

# Or using Python
python3 -c "import base64; print(base64.b64encode(open('/path/to/your/image.png', 'rb').read()).decode())"
```

**Step 2: Render with custom image**
```bash
curl -X POST http://localhost:8000/api/render/test_template \
  -H "Content-Type: application/json" \
  -d "{\"test_layer\": \"$IMAGE_BASE64\"}" \
  --output custom_rendered.png
```

### 5. Complete Python Example

```python
import requests
import base64
from pathlib import Path

# API endpoint
API_URL = "http://localhost:8000"

# Read and encode your image
def encode_image(image_path):
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')

# Render template with custom images
def render_template(template_id, layer_overrides=None):
    url = f"{API_URL}/api/render/{template_id}"

    # Prepare payload
    payload = layer_overrides if layer_overrides else {}

    # Make request
    response = requests.post(url, json=payload)

    if response.status_code == 200:
        # Save rendered image
        output_path = f"{template_id}_output.png"
        with open(output_path, 'wb') as f:
            f.write(response.content)
        print(f"✓ Rendered image saved to: {output_path}")
        return output_path
    else:
        print(f"✗ Error: {response.status_code}")
        print(response.json())
        return None

# Example 1: Render with defaults
print("Rendering with default images...")
render_template("test_template")

# Example 2: Render with custom image
print("\nRendering with custom image...")
custom_image_base64 = encode_image("path/to/your/image.png")
render_template("test_template", {
    "test_layer": custom_image_base64
})

# Example 3: Render multiple layers
print("\nRendering promo template with multiple custom images...")
render_template("promo_template_01", {
    "logo": encode_image("my_logo.png"),
    "hero_image": encode_image("my_hero.png"),
    "product": encode_image("my_product.png")
})
```

### 6. JavaScript/Node.js Example

```javascript
const fs = require('fs');
const fetch = require('node-fetch');

// Convert image to base64
function encodeImage(imagePath) {
    const imageBuffer = fs.readFileSync(imagePath);
    return imageBuffer.toString('base64');
}

// Render template
async function renderTemplate(templateId, layerOverrides = {}) {
    const response = await fetch(`http://localhost:8000/api/render/${templateId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(layerOverrides)
    });

    if (response.ok) {
        const buffer = await response.buffer();
        const outputPath = `${templateId}_output.png`;
        fs.writeFileSync(outputPath, buffer);
        console.log(`✓ Rendered image saved to: ${outputPath}`);
    } else {
        console.error('✗ Error:', response.status);
    }
}

// Example usage
(async () => {
    // Render with defaults
    await renderTemplate('test_template');

    // Render with custom image
    const customImage = encodeImage('path/to/your/image.png');
    await renderTemplate('test_template', {
        test_layer: customImage
    });
})();
```

### 7. cURL Complete Examples

**Render with defaults:**
```bash
curl -X POST http://localhost:8000/api/render/test_template \
  -H "Content-Type: application/json" \
  -d '{}' \
  --output output.png
```

**Render with custom image:**
```bash
# Encode image
IMAGE=$(base64 -i my_image.png | tr -d '\n')

# Render
curl -X POST http://localhost:8000/api/render/test_template \
  -H "Content-Type: application/json" \
  -d "{\"test_layer\": \"$IMAGE\"}" \
  --output output.png
```

**Render promo template with multiple layers:**
```bash
LOGO=$(base64 -i logo.png | tr -d '\n')
HERO=$(base64 -i hero.png | tr -d '\n')
PRODUCT=$(base64 -i product.png | tr -d '\n')

curl -X POST http://localhost:8000/api/render/promo_template_01 \
  -H "Content-Type: application/json" \
  -d "{
    \"logo\": \"$LOGO\",
    \"hero_image\": \"$HERO\",
    \"product\": \"$PRODUCT\"
  }" \
  --output promo_output.png
```

## Advanced API Features

### Upload New Assets

Upload images to use as defaults in your templates:

```bash
curl -X POST http://localhost:8000/api/assets/upload \
  -F "file=@my_image.png" \
  -F "filename=custom_image.png"
```

Response:
```json
{
  "message": "File uploaded successfully",
  "filename": "custom_image.png",
  "path": "assets/custom_image.png",
  "size": 12345
}
```

Now you can use `assets/custom_image.png` in your templates!

### List All Assets

```bash
curl http://localhost:8000/api/assets
```

### Get Asset as Base64

```bash
curl http://localhost:8000/api/assets/bg.png
```

Returns the image as base64 (useful for previews or reusing existing assets).

### Create Template Programmatically

```bash
curl -X POST http://localhost:8000/api/templates \
  -H "Content-Type: application/json" \
  -d '{
    "template_id": "api_created_template",
    "canvas_size": [1920, 1080],
    "background": "assets/bg.png",
    "layers": [
      {
        "name": "main_image",
        "position": [100, 100],
        "size": [800, 600],
        "default_image": "assets/default_hero.jpg"
      },
      {
        "name": "logo",
        "position": [50, 50],
        "size": [200, 100],
        "default_image": "assets/default_logo.png"
      }
    ]
  }'
```

### Update Existing Template

```bash
curl -X PUT http://localhost:8000/api/templates/test_template \
  -H "Content-Type: application/json" \
  -d '{
    "template_id": "test_template",
    "canvas_size": [1000, 800],
    "background": "assets/bg.png",
    "layers": [
      {
        "name": "test_layer",
        "position": [150, 150],
        "size": [400, 300],
        "default_image": "assets/default_hero.jpg"
      }
    ]
  }'
```

### Delete Template

```bash
curl -X DELETE http://localhost:8000/api/templates/test_template
```

## Real-World Use Cases

### 1. Social Media Automation

Generate personalized social media posts:

```python
import requests
import base64

def create_social_post(user_avatar, post_image):
    # Encode images
    avatar_b64 = base64.b64encode(user_avatar).decode()
    image_b64 = base64.b64encode(post_image).decode()

    # Render
    response = requests.post(
        'http://localhost:8000/api/render/social_media_post',
        json={
            'profile_image': avatar_b64,
            'main_content': image_b64
        }
    )

    return response.content  # PNG bytes

# Use in your app
post_png = create_social_post(user_avatar_bytes, content_image_bytes)
# Upload to Twitter/Instagram/etc
```

### 2. E-commerce Product Cards

Generate product cards dynamically:

```python
def generate_product_card(product_image, logo_image):
    response = requests.post(
        'http://localhost:8000/api/render/promo_template_01',
        json={
            'product': encode_image(product_image),
            'logo': encode_image(logo_image)
        }
    )
    return response.content

# Generate cards for all products
for product in products:
    card = generate_product_card(product.image, brand_logo)
    save_to_cdn(f"{product.id}_card.png", card)
```

### 3. Email Marketing

Generate personalized email banners:

```python
def create_email_banner(user_name, promo_image):
    # Use your template
    banner = render_template('email_banner', {
        'user_avatar': get_user_avatar(user_name),
        'promo_content': promo_image
    })

    # Include in email
    return banner
```

### 4. Batch Processing

Process multiple images:

```bash
#!/bin/bash

# Batch render multiple products
for image in products/*.png; do
    echo "Processing $image..."
    PRODUCT_B64=$(base64 -i "$image" | tr -d '\n')

    curl -X POST http://localhost:8000/api/render/promo_template_01 \
      -H "Content-Type: application/json" \
      -d "{\"product\": \"$PRODUCT_B64\"}" \
      --output "output/$(basename "$image")"
done

echo "Batch processing complete!"
```

## API Response Codes

- **200 OK** - Success
- **400 Bad Request** - Invalid JSON or parameters
- **404 Not Found** - Template or asset not found
- **409 Conflict** - Template already exists (use PUT to update)
- **500 Internal Server Error** - Server error

## Performance Tips

1. **Caching**: Template JSON is loaded fresh each time. For high-performance scenarios, consider caching.

2. **Image Size**: Smaller base64 images = faster requests. Resize images before encoding.

3. **Batch Processing**: Use parallel requests for batch operations:
   ```python
   from concurrent.futures import ThreadPoolExecutor

   with ThreadPoolExecutor(max_workers=5) as executor:
       results = executor.map(render_template, template_ids)
   ```

4. **Compression**: The API returns PNG. For smaller file sizes, convert to JPEG after receiving.

## Security Considerations

**Current Setup** (Development):
- No authentication required
- Open CORS policy
- All endpoints publicly accessible

**For Production**, add:
- API key authentication
- Rate limiting
- Input validation
- File size limits
- Virus scanning for uploads

## Troubleshooting

**Issue**: "Template not found"
- Solution: Check template exists with `GET /api/templates`

**Issue**: "Invalid base64"
- Solution: Ensure base64 is properly encoded and doesn't include data URI prefix (`data:image/png;base64,`)

**Issue**: "Rendering error"
- Solution: Check that default_image paths exist in assets folder

**Issue**: Empty response
- Solution: Verify Content-Type header is set to `application/json`

## Interactive API Documentation

For interactive testing and complete API schema:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Need Help?

Check the server logs for detailed error messages:
```bash
# Server output shows all requests and errors
# Look for ERROR or WARNING messages
```

## Summary

Your template is saved in: `/Users/mac/Projects/Image Render Engine/templates/test_template.json`

To use it via API:
```bash
# Simple render with defaults
curl -X POST http://localhost:8000/api/render/test_template \
  -d '{}' --output result.png

# Or with custom image
curl -X POST http://localhost:8000/api/render/test_template \
  -H "Content-Type: application/json" \
  -d '{"test_layer": "<your-base64-image>"}' \
  --output result.png
```

The template is now available to any application that can make HTTP requests!
