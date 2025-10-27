"""
FastAPI application for ImageLayerRender.
Provides REST API endpoints for dynamic image rendering.
"""
from fastapi import FastAPI, Request, HTTPException, Path as PathParam, UploadFile, File, Form
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from render_engine import render_template
from temp_asset_manager import get_manager
from io import BytesIO
from pathlib import Path
import json
import base64
from typing import Optional, List, Dict
from pydantic import BaseModel

# Constants
TEMPLATES_DIR = Path(__file__).parent / "templates"
ASSETS_DIR = Path(__file__).parent / "assets"
STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="ImageLayerRender API",
    description="Dynamic image rendering engine with layer-based templates",
    version="2.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static directories
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")

# Pydantic models for request validation
class LayerModel(BaseModel):
    name: str
    position: List[int]
    size: List[int]
    default_image: str

class TemplateCreateModel(BaseModel):
    template_id: str
    canvas_size: List[int]
    background: str
    layers: List[LayerModel]


@app.get("/")
async def root():
    """Redirect to editor."""
    return FileResponse(STATIC_DIR / "editor.html")


@app.get("/editor")
async def editor():
    """Serve the template editor."""
    return FileResponse(STATIC_DIR / "editor.html")


@app.get("/api")
async def api_info():
    """API info endpoint."""
    return {
        "service": "ImageLayerRender API",
        "status": "running",
        "version": "2.0.0",
        "endpoints": {
            "editor": "GET /editor",
            "render": "POST /api/render/{template_id}",
            "list_templates": "GET /api/templates",
            "get_template": "GET /api/templates/{template_id}",
            "create_template": "POST /api/templates",
            "update_template": "PUT /api/templates/{template_id}",
            "delete_template": "DELETE /api/templates/{template_id}",
            "upload_asset": "POST /api/assets/upload",
            "list_assets": "GET /api/assets",
            "get_asset": "GET /api/assets/{filename}"
        }
    }


@app.get("/api/templates")
async def list_templates():
    """
    List all available templates.

    Returns:
        JSON array of available template IDs
    """
    try:
        templates = []
        if TEMPLATES_DIR.exists():
            for template_file in TEMPLATES_DIR.glob("*.json"):
                with open(template_file, 'r') as f:
                    template_data = json.load(f)
                    templates.append({
                        "template_id": template_data.get("template_id", template_file.stem),
                        "canvas_size": template_data.get("canvas_size"),
                        "layers": [layer["name"] for layer in template_data.get("layers", [])]
                    })

        return {"templates": templates, "count": len(templates)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing templates: {str(e)}")


@app.get("/api/templates/{template_id}")
async def get_template(template_id: str = PathParam(..., description="Template ID")):
    """
    Get template details.

    Args:
        template_id: The template identifier

    Returns:
        Template JSON structure
    """
    try:
        template_path = TEMPLATES_DIR / f"{template_id}.json"

        if not template_path.exists():
            raise HTTPException(status_code=404, detail=f"Template '{template_id}' not found")

        with open(template_path, 'r') as f:
            template = json.load(f)

        return template
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading template: {str(e)}")


@app.post("/api/render/{template_id}")
async def render_image(
    template_id: str = PathParam(..., description="Template ID"),
    request: Request = None
):
    """
    Render an image using the specified template.

    Args:
        template_id: The template identifier
        request: JSON body with layer overrides (layer_name: base64_image)

    Request Body Example:
    {
        "hero_image": "<base64-encoded-image>",
        "logo": "<base64-encoded-image>"
    }

    Returns:
        PNG image as streaming response
    """
    try:
        # Parse input data - handle empty/missing body gracefully
        try:
            body = await request.body()
            if body:
                data = json.loads(body)
            else:
                data = {}
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON in request body")

        # Validate template exists
        template_path = TEMPLATES_DIR / f"{template_id}.json"

        if not template_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Template '{template_id}' not found. Use GET /api/templates to list available templates."
            )

        # Render the image
        try:
            output = render_template(template_path, data, return_as_bytes=True)
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Rendering error: {str(e)}")

        # Return as streaming PNG
        return StreamingResponse(
            BytesIO(output),
            media_type="image/png",
            headers={
                "Content-Disposition": f"inline; filename={template_id}_rendered.png"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


@app.post("/api/templates")
async def create_template(template: TemplateCreateModel):
    """
    Create a new template.

    Request Body:
    {
        "template_id": "my_template",
        "canvas_size": [1920, 1080],
        "background": "assets/bg.png",
        "layers": [
            {
                "name": "layer1",
                "position": [100, 100],
                "size": [400, 300],
                "default_image": "assets/default.png"
            }
        ]
    }
    """
    try:
        template_path = TEMPLATES_DIR / f"{template.template_id}.json"

        if template_path.exists():
            raise HTTPException(
                status_code=409,
                detail=f"Template '{template.template_id}' already exists. Use PUT to update."
            )

        # Convert to dict and save
        template_data = template.model_dump()

        with open(template_path, 'w') as f:
            json.dump(template_data, f, indent=2)

        return {
            "message": f"Template '{template.template_id}' created successfully",
            "template": template_data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating template: {str(e)}")


@app.put("/api/templates/{template_id}")
async def update_template(template_id: str, template: TemplateCreateModel):
    """
    Update an existing template.
    """
    try:
        template_path = TEMPLATES_DIR / f"{template_id}.json"

        if not template_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Template '{template_id}' not found. Use POST to create."
            )

        # Ensure template_id matches
        if template.template_id != template_id:
            raise HTTPException(
                status_code=400,
                detail="Template ID in body must match URL parameter"
            )

        # Convert to dict and save
        template_data = template.model_dump()

        with open(template_path, 'w') as f:
            json.dump(template_data, f, indent=2)

        return {
            "message": f"Template '{template_id}' updated successfully",
            "template": template_data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating template: {str(e)}")


@app.delete("/api/templates/{template_id}")
async def delete_template(template_id: str):
    """
    Delete a template.
    """
    try:
        template_path = TEMPLATES_DIR / f"{template_id}.json"

        if not template_path.exists():
            raise HTTPException(status_code=404, detail=f"Template '{template_id}' not found")

        template_path.unlink()

        return {"message": f"Template '{template_id}' deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting template: {str(e)}")


@app.post("/api/assets/upload")
async def upload_asset(file: UploadFile = File(...), filename: Optional[str] = Form(None)):
    """
    Upload an image asset.

    Returns the path to use in templates (e.g., "assets/uploaded_image.png")
    """
    try:
        # Use provided filename or original filename
        save_filename = filename if filename else file.filename

        if not save_filename:
            raise HTTPException(status_code=400, detail="Filename is required")

        # Ensure assets directory exists
        ASSETS_DIR.mkdir(exist_ok=True)

        # Save file
        file_path = ASSETS_DIR / save_filename
        content = await file.read()

        with open(file_path, 'wb') as f:
            f.write(content)

        return {
            "message": "File uploaded successfully",
            "filename": save_filename,
            "path": f"assets/{save_filename}",
            "size": len(content)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@app.get("/api/assets")
async def list_assets():
    """
    List all available asset files.
    """
    try:
        assets = []
        if ASSETS_DIR.exists():
            for asset_file in ASSETS_DIR.glob("*"):
                if asset_file.is_file() and asset_file.suffix.lower() in ['.png', '.jpg', '.jpeg', '.gif', '.webp']:
                    assets.append({
                        "filename": asset_file.name,
                        "path": f"assets/{asset_file.name}",
                        "size": asset_file.stat().st_size
                    })

        return {"assets": assets, "count": len(assets)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing assets: {str(e)}")


@app.get("/api/assets/{filename}")
async def get_asset(filename: str):
    """
    Get an asset file as base64.
    """
    try:
        file_path = ASSETS_DIR / filename

        if not file_path.exists():
            raise HTTPException(status_code=404, detail=f"Asset '{filename}' not found")

        with open(file_path, 'rb') as f:
            content = f.read()
            base64_content = base64.b64encode(content).decode('utf-8')

        return {
            "filename": filename,
            "base64": base64_content,
            "size": len(content)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading asset: {str(e)}")


@app.post("/api/render/temp/{template_id}")
async def render_with_temp_images(
    template_id: str = PathParam(..., description="Template ID"),
    request: Request = None
):
    """
    Render template with base64 images that are saved as temporary assets.

    The images are automatically saved to assets/temp/ and will be deleted after 24 hours.

    Request Body Example:
    {
        "layers": {
            "hero_image": "<base64-encoded-image>",
            "logo": "<base64-encoded-image>"
        }
    }

    Returns:
        JSON with rendered image info and temp asset locations
    """
    try:
        # Get temp asset manager
        manager = get_manager()

        # Trigger cleanup check (lightweight, won't run if recently cleaned)
        manager.cleanup_old_temps()

        # Parse input data
        try:
            body = await request.body()
            if body:
                data = json.loads(body)
            else:
                data = {}
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON in request body")

        layers = data.get("layers", {})

        if not layers:
            raise HTTPException(
                status_code=400,
                detail="No layers provided. Use format: {\"layers\": {\"layer_name\": \"base64_data\"}}"
            )

        # Save base64 images as temp assets
        temp_assets = {}
        saved_paths = {}

        for layer_name, base64_data in layers.items():
            try:
                result = manager.save_temp_image(base64_data, layer_name=layer_name)
                temp_assets[layer_name] = result
                saved_paths[layer_name] = result["filepath"]
            except Exception as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Error saving temp image for layer '{layer_name}': {str(e)}"
                )

        # Validate template exists
        template_path = TEMPLATES_DIR / f"{template_id}.json"
        if not template_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Template '{template_id}' not found"
            )

        # Render with temp asset paths (not base64)
        try:
            output = render_template(template_path, saved_paths, return_as_bytes=True)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Rendering error: {str(e)}")

        # Increment render counts
        for filename in [info["filename"] for info in temp_assets.values()]:
            manager.increment_render_count(filename)

        # Return both the rendered image and temp asset info
        return JSONResponse({
            "message": "Rendered successfully with temporary images",
            "template_id": template_id,
            "temp_assets": temp_assets,
            "rendered_image_size": len(output),
            "note": "Temporary images will be auto-deleted after 24 hours"
        })

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


@app.post("/api/temp/save-images")
async def save_temp_images(request: Request):
    """
    Save base64 images to temporary storage and return their paths.

    Request Body:
    {
        "images": {
            "layer1": "<base64-image>",
            "layer2": "<base64-image>"
        }
    }

    Returns:
        Paths to saved temporary images
    """
    try:
        manager = get_manager()

        data = await request.json()
        images = data.get("images", {})

        if not images:
            raise HTTPException(status_code=400, detail="No images provided")

        results = {}
        for layer_name, base64_data in images.items():
            try:
                result = manager.save_temp_image(base64_data, layer_name=layer_name)
                results[layer_name] = result
            except Exception as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Error saving image for '{layer_name}': {str(e)}"
                )

        return {
            "message": "Images saved successfully",
            "saved_images": results,
            "note": "These temporary images will be auto-deleted after 24 hours"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/api/temp/stats")
async def get_temp_stats():
    """Get statistics about temporary images."""
    try:
        manager = get_manager()
        stats = manager.get_temp_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/api/temp/list")
async def list_temp_images():
    """List all temporary images."""
    try:
        manager = get_manager()
        images = manager.list_temp_images()
        return {"temp_images": images, "count": len(images)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.post("/api/temp/cleanup")
async def trigger_cleanup(force: bool = False):
    """
    Manually trigger cleanup of old temporary images.

    Query param force=true to force cleanup regardless of last cleanup time.
    """
    try:
        manager = get_manager()
        result = manager.cleanup_old_temps(force=force)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.delete("/api/temp/{filename}")
async def delete_temp_image(filename: str):
    """Manually delete a specific temporary image."""
    try:
        manager = get_manager()
        success = manager.delete_temp_image(filename)

        if success:
            return {"message": f"Temporary image '{filename}' deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail=f"Temporary image '{filename}' not found")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/health")
async def health_check():
    """Simple health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
