# oci_vision.py
import os
import io
import base64
from typing import List, Dict, Any, Tuple

import oci
from PIL import Image, ImageDraw
from pdf2image import convert_from_bytes

# =====================================================
# COI CONFIG
# =====================================================
OCI_CONFIG_PATH = os.path.expanduser("~/.oci/config")
OCI_PROFILE = os.getenv("OCI_PROFILE", "DEFAULT")

# Tetap ambil dari env supaya konsisten dengan runtime OCI
COMPARTMENT_ID = os.getenv("OCI_COMPARTMENT_ID")
REGION = os.getenv("OCI_REGION", "ap-singapore-1")

VISION_ENDPOINT = f"https://vision.aiservice.{REGION}.oci.oraclecloud.com"

_vision_client = None

# =====================================================
# CLIENT (SINGLETON)
# =====================================================
def get_vision_client():
    global _vision_client
    if _vision_client:
        return _vision_client

    config = oci.config.from_file(OCI_CONFIG_PATH, OCI_PROFILE)
    _vision_client = oci.ai_vision.AIServiceVisionClient(
        config=config,
        service_endpoint=VISION_ENDPOINT
    )
    return _vision_client

# =====================================================
# IMAGE UTILITIES
# =====================================================
def resize_for_ocr(img: Image.Image, max_side: int = 1600) -> Image.Image:
    """
    Resize image so the longest side is max_side pixels.
    OCR accuracy remains high, latency drops significantly.
    """
    w, h = img.size
    scale = min(max_side / max(w, h), 1.0)
    if scale < 1.0:
        img = img.resize((int(w * scale), int(h * scale)))
    return img

def image_to_base64(img: Image.Image) -> str:
    """
    Encode image to base64 with controlled JPEG quality.
    """
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=85, optimize=True)
    return base64.b64encode(buf.getvalue()).decode("utf-8")

def normalized_to_pixel(vertices, w: int, h: int):
    """
    Convert normalized bounding box vertices to pixel coordinates.
    """
    return [(int(v.x * w), int(v.y * h)) for v in vertices]


# =====================================================
# EXTRACT DOCS with OCR PER PAGE
# =====================================================
def ocr_image(
    image: Image.Image,
    page: int
) -> Tuple[Image.Image, List[Dict[str, Any]]]:
    """
    Run OCR on a single page image.
    Returns:
      - preview image with bounding boxes (resized)
      - structured OCR lines
    """

    client = get_vision_client()
    ocr_img = resize_for_ocr(image, max_side=1600)
    preview_img = ocr_img.copy()
    encoded = image_to_base64(ocr_img)

    response = client.analyze_image(
        oci.ai_vision.models.AnalyzeImageDetails(
            compartment_id=COMPARTMENT_ID,
            image=oci.ai_vision.models.InlineImageDetails(
                source="INLINE",
                data=encoded
            ),
            features=[
                oci.ai_vision.models.ImageTextDetectionFeature(
                    feature_type="TEXT_DETECTION"
                )
            ]
        )
    )

    draw = ImageDraw.Draw(preview_img)
    w, h = preview_img.size
    results: List[Dict[str, Any]] = []

    lines = response.data.image_text.lines or []

    for idx, line in enumerate(lines):
        if not line.text or not line.bounding_polygon:
            continue

        vertices = line.bounding_polygon.normalized_vertices
        if not vertices:
            continue

        pixels = normalized_to_pixel(vertices, w, h)
        draw.polygon(pixels, outline="lime", width=2)

        results.append({
            "page": page,
            "line_id": idx + 1,
            "text": line.text.strip(),
            "confidence": round(float(line.confidence), 4),
            "bbox_normalized": [{"x": v.x, "y": v.y} for v in vertices]
        })

    return preview_img, results

# =====================================================
# MAIN ENTRY — OCR DOCUMENT
# =====================================================
def extract_ocr(
    file_path: str,
    preview_pages: int = 2
):
    """
    Extract OCR from PDF or image file.

    Args:
      file_path: path to PDF / JPG / PNG
      preview_pages: how many pages to render with bounding boxes (for UI)
    Returns:
      ocr_json: structured OCR output
      text_by_line: plain text (line by line)
      preview_images: list of PIL Images for UI preview
    """

    with open(file_path, "rb") as f:
        raw = f.read()

    # Load document pages
    if file_path.lower().endswith(".pdf"):
        images = convert_from_bytes(raw, dpi=150)
        doc_type = "PDF"
    else:
        images = [Image.open(io.BytesIO(raw))]
        doc_type = "IMAGE"

    all_lines: List[Dict[str, Any]] = []
    preview_images: List[Image.Image] = []

    for i, img in enumerate(images, start=1):
        preview_img, lines = ocr_image(img, i)

        # Only keep preview images for first N pages
        if i <= preview_pages:
            preview_images.append(preview_img)

        all_lines.extend(lines)

    all_lines_sorted = sorted(
        all_lines,
        key=lambda x: (x["page"], x["line_id"])
    )

    text_by_line = "\n".join(l["text"] for l in all_lines_sorted)

    ocr_json = {
        "document_type": doc_type,
        "total_pages": len(images),
        "lines": all_lines_sorted
    }

    return ocr_json, text_by_line, preview_images
