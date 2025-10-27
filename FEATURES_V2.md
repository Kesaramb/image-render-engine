# ImageLayerRender v2.0 - New Features

## Visual Template Editor

The biggest addition in v2.0 is the **Visual Template Editor** - a web-based interface for creating and editing templates without writing JSON!

### Access the Editor

Open your browser and go to: **http://localhost:8000**

The editor will load automatically and shows:
- **Left Sidebar**: List of all templates
- **Center Canvas**: Visual editing area with drag-and-drop layers
- **Right Sidebar**: Layer properties and asset management

### Editor Features

1. **Create New Templates**
   - Click "+ New Template" button
   - Set canvas size and template ID
   - Add layers visually

2. **Drag-and-Drop Layers**
   - Click and drag layers to reposition them
   - Real-time position updates
   - Visual feedback with selection highlighting

3. **Layer Management**
   - Add new layers with "+ Add Layer" button
   - Select layers to edit properties
   - Delete layers individually
   - Edit layer properties: name, position, size, image

4. **Asset Management**
   - Upload new images via "Upload Image" button
   - View all available assets as thumbnails
   - Click assets to apply them to selected layer

5. **Live Preview**
   - Click "Render Preview" to see final output
   - Preview shown in modal overlay
   - Uses actual rendering engine

6. **Save Templates**
   - Click "Save Template" to persist changes
   - Templates saved as JSON files
   - Immediately available via API

## New API Endpoints

### Template CRUD Operations

**Create Template**
```bash
POST /api/templates
Content-Type: application/json

{
  "template_id": "my_template",
  "canvas_size": [1920, 1080],
  "background": "assets/bg.png",
  "layers": [...]
}
```

**Update Template**
```bash
PUT /api/templates/{template_id}
Content-Type: application/json

{
  "template_id": "my_template",
  "canvas_size": [1920, 1080],
  "background": "assets/bg.png",
  "layers": [...]
}
```

**Delete Template**
```bash
DELETE /api/templates/{template_id}
```

### Asset Management

**Upload Asset**
```bash
POST /api/assets/upload
Content-Type: multipart/form-data

file: <image file>
filename: custom_name.png (optional)
```

**List Assets**
```bash
GET /api/assets
```

Response:
```json
{
  "assets": [
    {
      "filename": "image.png",
      "path": "assets/image.png",
      "size": 12345
    }
  ],
  "count": 1
}
```

**Get Asset as Base64**
```bash
GET /api/assets/{filename}
```

Response:
```json
{
  "filename": "image.png",
  "base64": "iVBORw0KGgoAAAANSUhEUgAA...",
  "size": 12345
}
```

## API Examples

### Example 1: Create Template via API

```bash
curl -X POST http://localhost:8000/api/templates \
  -H "Content-Type: application/json" \
  -d '{
    "template_id": "product_card",
    "canvas_size": [600, 800],
    "background": "assets/bg.png",
    "layers": [
      {
        "name": "product_image",
        "position": [50, 100],
        "size": [500, 400],
        "default_image": "assets/default_product.png"
      },
      {
        "name": "logo",
        "position": [250, 50],
        "size": [100, 50],
        "default_image": "assets/default_logo.png"
      }
    ]
  }'
```

### Example 2: Upload New Asset

```bash
curl -X POST http://localhost:8000/api/assets/upload \
  -F "file=@/path/to/image.png" \
  -F "filename=my_custom_image.png"
```

### Example 3: Update Existing Template

```bash
curl -X PUT http://localhost:8000/api/templates/product_card \
  -H "Content-Type: application/json" \
  -d '{
    "template_id": "product_card",
    "canvas_size": [600, 900],
    "background": "assets/bg.png",
    "layers": [
      {
        "name": "product_image",
        "position": [50, 150],
        "size": [500, 450],
        "default_image": "assets/my_custom_image.png"
      }
    ]
  }'
```

### Example 4: Render with Custom Images

```bash
# Prepare base64 image
IMAGE_BASE64=$(base64 -i custom_product.png)

# Render template
curl -X POST http://localhost:8000/api/render/product_card \
  -H "Content-Type: application/json" \
  -d "{\"product_image\": \"$IMAGE_BASE64\"}" \
  --output result.png
```

## Workflow: Visual Editor

1. **Create a Template**
   - Open http://localhost:8000
   - Click "+ New Template"
   - Set template ID and canvas size

2. **Add Layers**
   - Click "+ Add Layer"
   - Drag layer to desired position
   - Click layer to select it

3. **Configure Layer**
   - Edit properties in right sidebar
   - Change position, size, name
   - Upload or select asset image

4. **Preview**
   - Click "Render Preview"
   - View final output
   - Make adjustments as needed

5. **Save**
   - Click "Save Template"
   - Template now available via API

6. **Use via API**
   ```bash
   curl -X POST http://localhost:8000/api/render/your_template_id \
     -H "Content-Type: application/json" \
     -d '{"layer_name": "base64_image"}' \
     --output final.png
   ```

## What's New in v2.0

✅ Visual template editor with drag-and-drop
✅ Template CRUD API (Create, Read, Update, Delete)
✅ Asset upload and management
✅ Live preview rendering
✅ Base64 asset retrieval
✅ Static file serving for assets
✅ Improved error handling
✅ Interactive API documentation at /docs

## Breaking Changes

- Root endpoint (/) now redirects to editor instead of API info
- API info moved to /api endpoint
- Version bumped to 2.0.0

## Backwards Compatibility

All v1.0 endpoints still work:
- GET /api/templates
- GET /api/templates/{id}
- POST /api/render/{id}
- GET /health

## Quick Tips

1. **Asset Paths**: When creating templates, use relative paths like `assets/image.png`
2. **Layer Names**: Must be unique within a template
3. **Canvas Size**: Can be any size, editor will scale for display
4. **Drag Precision**: Hold mouse steady when starting drag for best results
5. **Preview**: Always preview before saving to catch issues

## Architecture

```
Frontend (Browser)
    ↓
Visual Editor (HTML/CSS/JS)
    ↓
FastAPI Server
    ↓
┌─────────────┬──────────────┬─────────────┐
│  Templates  │    Assets    │   Render    │
│   (JSON)    │   (Images)   │   Engine    │
└─────────────┴──────────────┴─────────────┘
```

## Support

- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

## Next Steps

Consider adding:
- Text layer support
- Layer blending modes
- Batch rendering
- Template versioning
- User authentication
- Cloud storage integration
