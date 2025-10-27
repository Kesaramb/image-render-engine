# Quick Start Guide

## Your Template is Ready! 🎉

### Where It's Saved
```
📁 /Users/mac/Projects/Image Render Engine/templates/test_template.json
```

**Template Details:**
- ID: `test_template`
- Canvas: 800x600 pixels
- Layers: 1 layer called `test_layer`
- Position: (100, 100)
- Size: 300x200

## Use It Right Now!

### Option 1: Simple Render (No Code)

```bash
curl -X POST http://localhost:8000/api/render/test_template \
  -H "Content-Type: application/json" \
  -d '{}' \
  --output my_image.png
```

This creates `my_image.png` using your template with default images.

### Option 2: Replace with Your Image

**Step 1: Encode your image**
```bash
IMAGE_BASE64=$(base64 -i /path/to/your/image.png)
```

**Step 2: Render**
```bash
curl -X POST http://localhost:8000/api/render/test_template \
  -H "Content-Type: application/json" \
  -d "{\"test_layer\": \"$IMAGE_BASE64\"}" \
  --output custom_image.png
```

### Option 3: Python Script

Save this as `render.py`:

```python
import requests
import base64

def render_image(image_path=None):
    url = "http://localhost:8000/api/render/test_template"

    if image_path:
        # Read and encode image
        with open(image_path, 'rb') as f:
            img_base64 = base64.b64encode(f.read()).decode()

        payload = {"test_layer": img_base64}
    else:
        payload = {}

    # Render
    response = requests.post(url, json=payload)

    # Save
    with open('output.png', 'wb') as f:
        f.write(response.content)

    print("✓ Image saved as output.png")

# Use with default
render_image()

# Or with custom image
# render_image("/path/to/your/image.png")
```

Run it:
```bash
python3 render.py
```

## All Your Templates

```bash
# List all templates
curl http://localhost:8000/api/templates

# Get details of specific template
curl http://localhost:8000/api/templates/test_template

# Render any template
curl -X POST http://localhost:8000/api/render/TEMPLATE_ID \
  -H "Content-Type: application/json" \
  -d '{}' \
  --output result.png
```

## Visual Editor

Edit templates visually at: **http://localhost:8000**

Features:
- Drag and drop layers
- Upload new images
- Live preview
- Save changes instantly

## What's Next?

1. **Create More Templates** - Use the visual editor
2. **Upload Assets** - Add your own images via the editor
3. **Integrate with Your App** - Use the API in your code
4. **Batch Processing** - Render multiple images at once

## Documentation

- Full API Guide: `API_USAGE_GUIDE.md`
- Features Overview: `FEATURES_V2.md`
- Interactive API Docs: http://localhost:8000/docs

## Server Info

**Status:** Running at http://localhost:8000
**Editor:** http://localhost:8000
**API Docs:** http://localhost:8000/docs

## Quick Examples

**Render with defaults:**
```bash
curl -X POST http://localhost:8000/api/render/test_template -d '{}' -o out.png
```

**Upload new asset:**
```bash
curl -X POST http://localhost:8000/api/assets/upload -F "file=@image.png"
```

**List assets:**
```bash
curl http://localhost:8000/api/assets
```

That's it! Your template is ready to use. 🚀
