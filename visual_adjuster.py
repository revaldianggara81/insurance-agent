# visual_adjuster.py
import os
import io
import base64
# import yaml
from PIL import Image
from dotenv import load_dotenv
from langchain_oci.chat_models import ChatOCIGenAI
from langchain_core.messages import HumanMessage

load_dotenv()

# with open("config.yaml", "r") as f:
#     cfg = yaml.safe_load(f)

# COMPARTMENT_ID = cfg["compartment-id"]
# VLM_MODEL = cfg["vlm-model"]

COMPARTMENT_ID = os.getenv("COMPARTMENT_ID")
VLM_MODEL = os.getenv("vlm-model")

vlm_chat = ChatOCIGenAI(
    model_id=VLM_MODEL,
    service_endpoint="https://inference.generativeai.us-ashburn-1.oci.oraclecloud.com",
    compartment_id=COMPARTMENT_ID,
    model_kwargs={
        "max_tokens": 2000,
        "temperature": 0.1
    }
)

def encode_image_for_vlm(image_path):
    with open(image_path, "rb") as f:
        img_bytes = f.read()

    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")

    max_size = 1600
    if max(img.size) > max_size:
        ratio = max_size / max(img.size)
        new_size = tuple(int(dim * ratio) for dim in img.size)
        img = img.resize(new_size, Image.Resampling.LANCZOS)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode()


VISUAL_NARRATIVE_PROMPT = (
    "You are a professional fire insurance adjuster. Analyze the property image and provide a concise, "
    "continuous narrative description. Write this as a single cohesive paragraph.\n\n"
    
    "The narrative must follow this specific order and phrasing:\n"
    "1. ROOF: Start with 'The roof construction material is made of..... \n"
    "2. WALLS: Carefully identify the wall material. Start with 'The wall construction material is made of...' "
    "If you see wood planks, timber siding, or logs, explicitly state it is 'timber/wood' and note it is 'combustible'. "
    "Only state 'brick masonry' if it is clearly stone or brick.\n"
    "3. SPRINKLER: State 'The sprinkler system is not applicable as this is a private residence.'\n"
    "4. DAMAGE: Describe the severity (e.g., 'The fire has caused severe damage...').\n\n"
    
    "FORMAT REQUIREMENTS:\n"
    "- Write as a single continuous paragraph.\n"
    "- Be extremely accurate in distinguishing between brick and wood walls.\n"
    "- Do NOT use headers or bullet points."
)

def analyze_adjuster_image(image_path):
    """
    Returns ONLY visual narrative text (no business logic)
    """
    try:
        if not os.path.exists(image_path):
            return {"success": False, "error": f"Image not found: {image_path}"}

        image_b64 = encode_image_for_vlm(image_path)

        message = HumanMessage(
            content=[
                {"type": "text", "text": VISUAL_NARRATIVE_PROMPT},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}
                }
            ]
        )

        response = vlm_chat.invoke([message])

        if isinstance(response.content, str):
            narrative = response.content.strip()
        else:
            narrative = str(response.content).strip()

        return {
            "success": True,
            "narrative_description": narrative
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"Visual analysis failed: {str(e)}"
        }
