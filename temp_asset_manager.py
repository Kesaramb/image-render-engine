"""
Temporary Asset Manager for ImageLayerRender.

Handles temporary image storage, metadata tracking, and auto-cleanup.
"""
import json
import base64
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import imghdr


class TempAssetManager:
    """Manages temporary assets with auto-cleanup."""

    def __init__(self, base_dir: Path):
        self.base_dir = Path(base_dir)
        self.temp_dir = self.base_dir / "assets" / "temp"
        self.uploads_dir = self.base_dir / "assets" / "uploads"
        self.defaults_dir = self.base_dir / "assets" / "defaults"
        self.metadata_file = self.base_dir / "temp_images_metadata.json"

        # Configuration
        self.auto_delete_after_hours = 24  # 1 day
        self.cleanup_check_interval_hours = 1

        # Initialize
        self._ensure_directories()
        self._load_metadata()

    def _ensure_directories(self):
        """Create directory structure if it doesn't exist."""
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.defaults_dir.mkdir(parents=True, exist_ok=True)

    def _load_metadata(self):
        """Load metadata from JSON file."""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                self.metadata = json.load(f)
        else:
            self.metadata = {
                "last_cleanup": None,
                "temp_images": {},
                "statistics": {
                    "total_uploads": 0,
                    "total_renders": 0,
                    "total_cleanups": 0
                }
            }
            self._save_metadata()

    def _save_metadata(self):
        """Save metadata to JSON file."""
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)

    def _generate_filename(self, image_data: bytes, extension: str) -> str:
        """
        Generate unique filename with timestamp and hash.

        Format: YYYYMMDD_HHMMSS_hash.ext
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        hash_str = hashlib.md5(image_data).hexdigest()[:8]
        return f"{timestamp}_{hash_str}.{extension}"

    def _detect_image_format(self, image_data: bytes) -> Optional[str]:
        """Detect image format from binary data."""
        # Try imghdr first
        format_type = imghdr.what(None, h=image_data)
        if format_type:
            return format_type

        # Fallback: check magic bytes
        if image_data.startswith(b'\x89PNG'):
            return 'png'
        elif image_data.startswith(b'\xff\xd8\xff'):
            return 'jpeg'
        elif image_data.startswith(b'GIF'):
            return 'gif'
        elif image_data.startswith(b'RIFF') and b'WEBP' in image_data[:12]:
            return 'webp'

        return None

    def save_temp_image(self, base64_data: str, layer_name: str = None) -> Dict[str, str]:
        """
        Save a base64-encoded image as a temporary asset.

        Args:
            base64_data: Base64-encoded image data
            layer_name: Optional layer name for tracking

        Returns:
            Dict with filename, filepath, and metadata
        """
        try:
            # Decode base64
            image_data = base64.b64decode(base64_data)

            # Detect format
            image_format = self._detect_image_format(image_data)
            if not image_format:
                raise ValueError("Unable to detect image format")

            # Normalize extension
            extension = 'jpg' if image_format == 'jpeg' else image_format

            # Generate filename
            filename = self._generate_filename(image_data, extension)
            filepath = self.temp_dir / filename

            # Save file
            with open(filepath, 'wb') as f:
                f.write(image_data)

            # Update metadata
            relative_path = f"assets/temp/{filename}"
            self.metadata["temp_images"][filename] = {
                "filename": filename,
                "filepath": relative_path,
                "layer_name": layer_name,
                "created_at": datetime.now().isoformat(),
                "size_bytes": len(image_data),
                "format": image_format,
                "render_count": 0,
                "delete_after": (datetime.now() + timedelta(hours=self.auto_delete_after_hours)).isoformat()
            }

            self.metadata["statistics"]["total_uploads"] += 1
            self._save_metadata()

            return {
                "filename": filename,
                "filepath": relative_path,
                "size": len(image_data),
                "format": image_format,
                "delete_after": self.metadata["temp_images"][filename]["delete_after"]
            }

        except Exception as e:
            raise ValueError(f"Failed to save temp image: {str(e)}")

    def increment_render_count(self, filename: str):
        """Increment render count for a temp image."""
        if filename in self.metadata["temp_images"]:
            self.metadata["temp_images"][filename]["render_count"] += 1
            self.metadata["statistics"]["total_renders"] += 1
            self._save_metadata()

    def cleanup_old_temps(self, force: bool = False) -> Dict[str, any]:
        """
        Clean up temporary images older than auto_delete_after_hours.

        Args:
            force: If True, ignore cleanup interval check

        Returns:
            Dict with cleanup statistics
        """
        now = datetime.now()

        # Check if cleanup is needed
        if not force and self.metadata["last_cleanup"]:
            last_cleanup = datetime.fromisoformat(self.metadata["last_cleanup"])
            if now - last_cleanup < timedelta(hours=self.cleanup_check_interval_hours):
                return {
                    "performed": False,
                    "reason": "Too soon since last cleanup",
                    "next_cleanup_in_hours": self.cleanup_check_interval_hours - (now - last_cleanup).total_seconds() / 3600
                }

        # Perform cleanup
        deleted_files = []
        deleted_count = 0
        freed_bytes = 0

        for filename, info in list(self.metadata["temp_images"].items()):
            delete_after = datetime.fromisoformat(info["delete_after"])

            if now >= delete_after:
                filepath = self.temp_dir / filename

                # Delete file if it exists
                if filepath.exists():
                    file_size = filepath.stat().st_size
                    filepath.unlink()
                    freed_bytes += file_size
                    deleted_count += 1
                    deleted_files.append(filename)

                # Remove from metadata
                del self.metadata["temp_images"][filename]

        # Update metadata
        self.metadata["last_cleanup"] = now.isoformat()
        self.metadata["statistics"]["total_cleanups"] += 1
        self._save_metadata()

        return {
            "performed": True,
            "deleted_count": deleted_count,
            "deleted_files": deleted_files,
            "freed_bytes": freed_bytes,
            "freed_mb": round(freed_bytes / (1024 * 1024), 2),
            "timestamp": now.isoformat()
        }

    def get_temp_stats(self) -> Dict[str, any]:
        """Get statistics about temporary images."""
        total_count = len(self.metadata["temp_images"])
        total_size = sum(info["size_bytes"] for info in self.metadata["temp_images"].values())

        # Calculate expiring soon (next 6 hours)
        now = datetime.now()
        expiring_soon = sum(
            1 for info in self.metadata["temp_images"].values()
            if datetime.fromisoformat(info["delete_after"]) - now < timedelta(hours=6)
        )

        return {
            "temp_images_count": total_count,
            "temp_images_size_bytes": total_size,
            "temp_images_size_mb": round(total_size / (1024 * 1024), 2),
            "expiring_in_6h": expiring_soon,
            "last_cleanup": self.metadata["last_cleanup"],
            "statistics": self.metadata["statistics"]
        }

    def list_temp_images(self) -> List[Dict]:
        """List all temporary images with their metadata."""
        return list(self.metadata["temp_images"].values())

    def get_temp_image_info(self, filename: str) -> Optional[Dict]:
        """Get info about a specific temp image."""
        return self.metadata["temp_images"].get(filename)

    def delete_temp_image(self, filename: str) -> bool:
        """
        Manually delete a specific temp image.

        Returns:
            True if deleted, False if not found
        """
        if filename not in self.metadata["temp_images"]:
            return False

        filepath = self.temp_dir / filename
        if filepath.exists():
            filepath.unlink()

        del self.metadata["temp_images"][filename]
        self._save_metadata()
        return True

    def move_defaults_to_folder(self):
        """
        One-time migration: Move existing default assets to defaults/ folder.
        Call this during setup if needed.
        """
        assets_dir = self.base_dir / "assets"
        moved_count = 0

        for file in assets_dir.glob("*"):
            if file.is_file() and file.suffix.lower() in ['.png', '.jpg', '.jpeg', '.gif', '.webp']:
                # Skip if already in subdirectory
                if file.parent != assets_dir:
                    continue

                # Move to defaults
                dest = self.defaults_dir / file.name
                if not dest.exists():
                    file.rename(dest)
                    moved_count += 1

        return moved_count


# Global instance
_manager_instance = None


def get_manager(base_dir: Path = None) -> TempAssetManager:
    """Get or create global TempAssetManager instance."""
    global _manager_instance

    if _manager_instance is None:
        if base_dir is None:
            base_dir = Path(__file__).parent
        _manager_instance = TempAssetManager(base_dir)

    return _manager_instance
