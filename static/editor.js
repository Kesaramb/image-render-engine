// API Configuration
const API_BASE = '';  // Same origin

// State
let templates = [];
let assets = [];
let currentTemplate = null;
let selectedLayer = null;
let draggedLayer = null;
let dragOffset = { x: 0, y: 0 };

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadTemplates();
    loadAssets();
    setupEventListeners();
});

// Event Listeners
function setupEventListeners() {
    document.getElementById('newTemplateBtn').addEventListener('click', createNewTemplate);
    document.getElementById('saveTemplateBtn').addEventListener('click', saveTemplate);
    document.getElementById('renderPreviewBtn').addEventListener('click', renderPreview);
    document.getElementById('addLayerBtn').addEventListener('click', addLayer);
    document.getElementById('uploadAssetBtn').addEventListener('click', () => {
        document.getElementById('assetUpload').click();
    });
    document.getElementById('assetUpload').addEventListener('change', uploadAsset);

    // Canvas size change
    document.getElementById('canvasWidth').addEventListener('change', updateCanvasSize);
    document.getElementById('canvasHeight').addEventListener('change', updateCanvasSize);

    // Modal close
    document.querySelector('.close').addEventListener('click', () => {
        document.getElementById('previewModal').classList.remove('show');
    });
}

// API Calls
async function loadTemplates() {
    try {
        const response = await fetch(`${API_BASE}/api/templates`);
        const data = await response.json();
        templates = data.templates;
        renderTemplatesList();
    } catch (error) {
        console.error('Error loading templates:', error);
        alert('Failed to load templates');
    }
}

async function loadAssets() {
    try {
        const response = await fetch(`${API_BASE}/api/assets`);
        const data = await response.json();
        assets = data.assets;
        renderAssetsList();
    } catch (error) {
        console.error('Error loading assets:', error);
    }
}

async function loadTemplate(templateId) {
    try {
        const response = await fetch(`${API_BASE}/api/templates/${templateId}`);
        currentTemplate = await response.json();
        document.getElementById('templateId').value = currentTemplate.template_id;
        document.getElementById('canvasWidth').value = currentTemplate.canvas_size[0];
        document.getElementById('canvasHeight').value = currentTemplate.canvas_size[1];
        renderCanvas();
        renderLayersList();
    } catch (error) {
        console.error('Error loading template:', error);
        alert('Failed to load template');
    }
}

async function saveTemplate() {
    if (!currentTemplate) {
        alert('No template to save');
        return;
    }

    const templateId = document.getElementById('templateId').value;
    if (!templateId) {
        alert('Please enter a template ID');
        return;
    }

    currentTemplate.template_id = templateId;
    currentTemplate.canvas_size = [
        parseInt(document.getElementById('canvasWidth').value),
        parseInt(document.getElementById('canvasHeight').value)
    ];

    try {
        const response = await fetch(`${API_BASE}/api/templates/${templateId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(currentTemplate)
        });

        if (!response.ok) {
            // Try creating if update fails
            const createResponse = await fetch(`${API_BASE}/api/templates`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(currentTemplate)
            });

            if (!createResponse.ok) {
                throw new Error('Failed to save template');
            }
        }

        alert('Template saved successfully!');
        loadTemplates();
    } catch (error) {
        console.error('Error saving template:', error);
        alert('Failed to save template');
    }
}

async function uploadAsset(event) {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(`${API_BASE}/api/assets/upload`, {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            alert('Asset uploaded successfully!');
            loadAssets();
        } else {
            alert('Failed to upload asset');
        }
    } catch (error) {
        console.error('Error uploading asset:', error);
        alert('Failed to upload asset');
    }
}

async function renderPreview() {
    if (!currentTemplate) {
        alert('No template to render');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/api/render/${currentTemplate.template_id}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            document.getElementById('previewImage').src = url;
            document.getElementById('previewModal').classList.add('show');
        } else {
            alert('Failed to render preview');
        }
    } catch (error) {
        console.error('Error rendering preview:', error);
        alert('Failed to render preview');
    }
}

// UI Rendering
function renderTemplatesList() {
    const container = document.getElementById('templatesList');
    container.innerHTML = '';

    templates.forEach(template => {
        const item = document.createElement('div');
        item.className = 'template-item';
        if (currentTemplate && currentTemplate.template_id === template.template_id) {
            item.classList.add('active');
        }
        item.innerHTML = `
            <div style="font-weight: 500;">${template.template_id}</div>
            <div style="font-size: 0.8rem; color: #6b7280;">${template.canvas_size[0]}x${template.canvas_size[1]}</div>
        `;
        item.addEventListener('click', () => loadTemplate(template.template_id));
        container.appendChild(item);
    });
}

function renderAssetsList() {
    const container = document.getElementById('assetsList');
    container.innerHTML = '';

    assets.forEach(asset => {
        const item = document.createElement('div');
        item.className = 'asset-item';
        item.innerHTML = `
            <img src="/assets/${asset.filename}" alt="${asset.filename}">
            <div class="asset-item-name">${asset.filename}</div>
        `;
        item.addEventListener('click', () => {
            if (selectedLayer) {
                selectedLayer.default_image = asset.path;
                renderCanvas();
                renderProperties();
            }
        });
        container.appendChild(item);
    });
}

function renderCanvas() {
    if (!currentTemplate) return;

    const canvas = document.getElementById('canvas');
    const [width, height] = currentTemplate.canvas_size;

    // Set canvas size (scale down for display if too large)
    const scale = Math.min(1, 800 / Math.max(width, height));
    canvas.style.width = `${width * scale}px`;
    canvas.style.height = `${height * scale}px`;

    // Clear and render background
    canvas.innerHTML = '';
    canvas.style.backgroundImage = `url(${currentTemplate.background})`;
    canvas.style.backgroundSize = 'cover';

    // Render layers
    currentTemplate.layers.forEach((layer, index) => {
        const layerEl = document.createElement('div');
        layerEl.className = 'layer';
        layerEl.dataset.index = index;

        if (selectedLayer === layer) {
            layerEl.classList.add('selected');
        }

        const [x, y] = layer.position;
        const [w, h] = layer.size;

        layerEl.style.left = `${x * scale}px`;
        layerEl.style.top = `${y * scale}px`;
        layerEl.style.width = `${w * scale}px`;
        layerEl.style.height = `${h * scale}px`;
        layerEl.style.backgroundImage = `url(${layer.default_image})`;

        layerEl.innerHTML = `<div class="layer-label">${layer.name}</div>`;

        // Make draggable
        layerEl.addEventListener('mousedown', (e) => startDrag(e, layer, layerEl));
        layerEl.addEventListener('click', (e) => {
            e.stopPropagation();
            selectLayer(layer);
        });

        canvas.appendChild(layerEl);
    });
}

function renderLayersList() {
    if (!currentTemplate) return;

    const container = document.getElementById('layersList');
    container.innerHTML = '';

    currentTemplate.layers.forEach((layer, index) => {
        const item = document.createElement('div');
        item.className = 'layer-item';
        if (selectedLayer === layer) {
            item.classList.add('selected');
        }

        item.innerHTML = `
            <span class="layer-item-name">${layer.name}</span>
            <button class="layer-item-delete">Delete</button>
        `;

        item.querySelector('.layer-item-name').addEventListener('click', () => selectLayer(layer));
        item.querySelector('.layer-item-delete').addEventListener('click', (e) => {
            e.stopPropagation();
            deleteLayer(index);
        });

        container.appendChild(item);
    });
}

function renderProperties() {
    const panel = document.getElementById('propertiesPanel');

    if (!selectedLayer) {
        panel.innerHTML = '<p class="hint">Select a layer to edit its properties</p>';
        return;
    }

    panel.innerHTML = `
        <div class="property-group">
            <label>Layer Name</label>
            <input type="text" id="prop-name" value="${selectedLayer.name}">
        </div>
        <div class="property-group">
            <label>Position X</label>
            <input type="number" id="prop-x" value="${selectedLayer.position[0]}">
        </div>
        <div class="property-group">
            <label>Position Y</label>
            <input type="number" id="prop-y" value="${selectedLayer.position[1]}">
        </div>
        <div class="property-group">
            <label>Width</label>
            <input type="number" id="prop-width" value="${selectedLayer.size[0]}">
        </div>
        <div class="property-group">
            <label>Height</label>
            <input type="number" id="prop-height" value="${selectedLayer.size[1]}">
        </div>
        <div class="property-group">
            <label>Default Image</label>
            <input type="text" id="prop-image" value="${selectedLayer.default_image}">
        </div>
        <button class="btn btn-primary" id="applyPropertiesBtn">Apply Changes</button>
    `;

    document.getElementById('applyPropertiesBtn').addEventListener('click', applyProperties);
}

// Layer Management
function createNewTemplate() {
    currentTemplate = {
        template_id: 'new_template',
        canvas_size: [1280, 720],
        background: 'assets/bg.png',
        layers: []
    };
    document.getElementById('templateId').value = 'new_template';
    document.getElementById('canvasWidth').value = 1280;
    document.getElementById('canvasHeight').value = 720;
    renderCanvas();
    renderLayersList();
}

function addLayer() {
    if (!currentTemplate) {
        createNewTemplate();
    }

    const layerCount = currentTemplate.layers.length;
    const newLayer = {
        name: `layer_${layerCount + 1}`,
        position: [50 + layerCount * 20, 50 + layerCount * 20],
        size: [300, 200],
        default_image: 'assets/default_hero.jpg'
    };

    currentTemplate.layers.push(newLayer);
    renderCanvas();
    renderLayersList();
}

function deleteLayer(index) {
    if (currentTemplate) {
        currentTemplate.layers.splice(index, 1);
        if (selectedLayer === currentTemplate.layers[index]) {
            selectedLayer = null;
        }
        renderCanvas();
        renderLayersList();
        renderProperties();
    }
}

function selectLayer(layer) {
    selectedLayer = layer;
    renderCanvas();
    renderLayersList();
    renderProperties();
}

function applyProperties() {
    if (!selectedLayer) return;

    selectedLayer.name = document.getElementById('prop-name').value;
    selectedLayer.position = [
        parseInt(document.getElementById('prop-x').value),
        parseInt(document.getElementById('prop-y').value)
    ];
    selectedLayer.size = [
        parseInt(document.getElementById('prop-width').value),
        parseInt(document.getElementById('prop-height').value)
    ];
    selectedLayer.default_image = document.getElementById('prop-image').value;

    renderCanvas();
    renderLayersList();
}

function updateCanvasSize() {
    if (currentTemplate) {
        currentTemplate.canvas_size = [
            parseInt(document.getElementById('canvasWidth').value),
            parseInt(document.getElementById('canvasHeight').value)
        ];
        renderCanvas();
    }
}

// Drag and Drop
function startDrag(e, layer, element) {
    e.preventDefault();
    e.stopPropagation();

    draggedLayer = layer;
    const rect = element.getBoundingClientRect();
    const canvas = document.getElementById('canvas');
    const canvasRect = canvas.getBoundingClientRect();

    dragOffset.x = e.clientX - rect.left;
    dragOffset.y = e.clientY - rect.top;

    document.addEventListener('mousemove', onDrag);
    document.addEventListener('mouseup', stopDrag);
}

function onDrag(e) {
    if (!draggedLayer) return;

    const canvas = document.getElementById('canvas');
    const canvasRect = canvas.getBoundingClientRect();
    const [width, height] = currentTemplate.canvas_size;
    const scale = parseFloat(canvas.style.width) / width;

    const x = (e.clientX - canvasRect.left - dragOffset.x) / scale;
    const y = (e.clientY - canvasRect.top - dragOffset.y) / scale;

    draggedLayer.position = [Math.max(0, Math.round(x)), Math.max(0, Math.round(y))];

    renderCanvas();
    if (selectedLayer === draggedLayer) {
        renderProperties();
    }
}

function stopDrag() {
    draggedLayer = null;
    document.removeEventListener('mousemove', onDrag);
    document.removeEventListener('mouseup', stopDrag);
}
