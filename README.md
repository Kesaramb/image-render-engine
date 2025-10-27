# ImageLayerRender

A Python-based dynamic image rendering engine that allows you to create Canva-style image templates with named layers. Templates can be dynamically rendered via API by injecting replacement image data.

## Features

- Layer-based template system with JSON configuration
- Dynamic image replacement via base64 input
- RESTful API for rendering as a service
- Fallback to default images when layers aren't overridden
- Automatic image resizing to match template specifications
- Multiple template support

## Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### 2. Generate Sample Assets

```bash
python create_sample_assets.py
```

### 3. Test the Rendering Engine

```bash
python test_render.py
```

### 4. Start the API Server

```bash
python main.py
```

The API will be available at `http://localhost:8000`

## Project Structure

```
image_layer_render/
├── main.py                   # FastAPI application
├── render_engine.py          # Core rendering logic
├── test_render.py            # Test suite
├── create_sample_assets.py   # Generate placeholder images
├── requirements.txt          # Python dependencies
├── templates/                # Template JSON files
│   ├── promo_template_01.json
│   └── social_media_post.json
├── assets/                   # Default images
│   ├── bg.png
│   ├── default_hero.jpg
│   ├── default_logo.png
│   └── default_product.png
└── rendered_output/          # Generated images
```

## Template Structure

Templates are JSON files that define the canvas size, background, and layers:

```json
{
  "template_id": "promo_template_01",
  "canvas_size": [1280, 720],
  "background": "assets/bg.png",
  "layers": [
    {
      "name": "hero_image",
      "position": [60, 100],
      "size": [600, 400],
      "default_image": "assets/default_hero.jpg"
    },
    {
      "name": "logo",
      "position": [30, 30],
      "size": [160, 80],
      "default_image": "assets/default_logo.png"
    }
  ]
}
```

## API Endpoints

### GET /

Health check and API information.

**Response:**
```json
{
  "service": "ImageLayerRender API",
  "status": "running",
  "version": "1.0.0"
}
```

### GET /api/templates

List all available templates.

**Response:**
```json
{
  "templates": [
    {
      "template_id": "promo_template_01",
      "canvas_size": [1280, 720],
      "layers": ["hero_image", "logo", "product"]
    }
  ],
  "count": 1
}
```

### GET /api/templates/{template_id}

Get template details.

**Example:**
```bash
curl http://localhost:8000/api/templates/promo_template_01
```

### POST /api/render/{template_id}

Render an image using the specified template.

**Request Body:**
```json
{
  "hero_image": "<base64-encoded-image>",
  "logo": "<base64-encoded-image>"
}
```

**Example with curl:**
```bash
# Render with default images (empty body)
curl -X POST http://localhost:8000/api/render/promo_template_01 \
  -H "Content-Type: application/json" \
  -d '{}' \
  --output rendered.png

# Render with custom images
curl -X POST http://localhost:8000/api/render/promo_template_01 \
  -H "Content-Type: application/json" \
  -d '{
    "logo": "'$(base64 -i my_logo.png)'",
    "hero_image": "'$(base64 -i my_hero.png)'"
  }' \
  --output rendered.png
```

**Example with Python:**
```python
import requests
import base64

# Read and encode image
with open('my_logo.png', 'rb') as f:
    logo_base64 = base64.b64encode(f.read()).decode('utf-8')

# Send request
response = requests.post(
    'http://localhost:8000/api/render/promo_template_01',
    json={'logo': logo_base64}
)

# Save result
with open('output.png', 'wb') as f:
    f.write(response.content)
```

**Example with JavaScript:**
```javascript
// Convert file to base64
async function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => resolve(reader.result.split(',')[1]);
    reader.onerror = error => reject(error);
  });
}

// Render image
async function renderImage(templateId, layers) {
  const response = await fetch(
    `http://localhost:8000/api/render/${templateId}`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(layers)
    }
  );

  const blob = await response.blob();
  return URL.createObjectURL(blob);
}

// Usage
const logoFile = document.getElementById('logoInput').files[0];
const logoBase64 = await fileToBase64(logoFile);

const imageUrl = await renderImage('promo_template_01', {
  logo: logoBase64
});

document.getElementById('preview').src = imageUrl;
```

## Creating Custom Templates

You can create new templates programmatically:

```python
from render_engine import create_template

layers = [
    {
        "name": "background_image",
        "position": [0, 0],
        "size": [1920, 1080],
        "default_image": "assets/my_bg.png"
    },
    {
        "name": "overlay",
        "position": [100, 100],
        "size": [500, 500],
        "default_image": "assets/overlay.png"
    }
]

create_template(
    template_id="custom_template",
    canvas_size=(1920, 1080),
    background_path="assets/my_bg.png",
    layers=layers,
    output_path="templates/custom_template.json"
)
```

## Design Principles

1. **Templates define structure, not content** - Reusable blueprints with placeholders
2. **Layer = Named Target** - Each layer can be individually replaced
3. **Rendering = Stateless function** - Pure function of template + inputs
4. **Base64 input = universal format** - Easy API transmission
5. **Fallback to defaults** - Graceful handling of missing overrides
6. **Automatic transformation** - Images resized to match template specs

## Future Enhancements

- Text layer support with font/color customization
- Web-based template editor
- User authentication and template management
- Template validation and schema enforcement
- Batch rendering support
- Template import/export via ZIP
- Caching and optimization
- Webhook notifications for async rendering

## Development

### Running Tests

```bash
python test_render.py
```

### Starting Development Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## License

MIT License - feel free to use this in your projects!

## Contributing

Contributions welcome! This project follows SCRUM principles with a focus on working software over documentation.
