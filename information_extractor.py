import os
import io
import json
import base64
import yaml
import oracledb
from PIL import Image
from pdf2image import convert_from_path
from dotenv import load_dotenv
import gradio as gr
from langchain_oci.chat_models import ChatOCIGenAI
from langchain_core.messages import HumanMessage, SystemMessage


load_dotenv()

# with open("config.yaml", "r") as f:
#     cfg = yaml.safe_load(f)

COMPARTMENT_ID = os.getenv("COMPARTMENT_ID")
VLM_MODEL = os.getenv("vlm-model")

chat = ChatOCIGenAI(
    model_id=VLM_MODEL,
    service_endpoint="https://inference.generativeai.us-ashburn-1.oci.oraclecloud.com",
    compartment_id=COMPARTMENT_ID,
)



pool = oracledb.create_pool(
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASS"),
    dsn=os.getenv("DB_DSN"),
    config_dir=os.getenv("DB_WALLET_LOCATION"),
    wallet_location=os.getenv("DB_WALLET_LOCATION"),
    wallet_password=os.getenv("DB_WALLET_PASSWORD"),
    min=1,
    max=5,
    increment=1
)

ocr_conversation_id = None
adjuster_conversation_id = None


def escape_for_sql(text: str) -> str:
    """Escape single quotes for SQL safety"""
    return text.replace("'", "''")


def encode_image_pil(img):
    img = img.convert("RGB")
    img = img.resize((1200, 1200))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return base64.b64encode(buf.getvalue()).decode()


def load_pages(path):
    ext = path.lower().split(".")[-1]
    if ext == "pdf":
        return convert_from_path(path, dpi=180)
    return [Image.open(path)]


def preview_all_pages(file):
    if file is None:
        return []
    return load_pages(file.name)

def init_conversations():
    global ocr_conversation_id, adjuster_conversation_id

    try:
        with pool.acquire() as conn:
            with conn.cursor() as cursor:

                attributes = json.dumps({
                    "retention_days": "10",
                    "conversation_length": 20
                })

                attr_clob = cursor.var(oracledb.DB_TYPE_CLOB)
                attr_clob.setvalue(0, attributes)

                # OCR conversation
                ocr_conversation_id = cursor.callfunc(
                    "DBMS_CLOUD_AI.CREATE_CONVERSATION",
                    oracledb.DB_TYPE_VARCHAR,
                    [attr_clob]
                )

                # Adjuster conversation
                adjuster_conversation_id = cursor.callfunc(
                    "DBMS_CLOUD_AI.CREATE_CONVERSATION",
                    oracledb.DB_TYPE_VARCHAR,
                    [attr_clob]
                )

                print("[INFO] OCR Conversation ID      :", ocr_conversation_id)
                print("[INFO] Adjuster Conversation ID :", adjuster_conversation_id)

    except Exception as e:
        print("[ERROR] Failed to init conversations:", e)
        ocr_conversation_id = None
        adjuster_conversation_id = None


def execute_agent(input_prompt: str) -> str:
    """
    Execute OCR Select AI Agent.
    MUST use ocr_conversation_id.
    """
    try:
        with pool.acquire() as conn:
            with conn.cursor() as cursor:

                escaped_prompt = escape_for_sql(input_prompt)

                plsql = """
                    DECLARE
                        l_resp CLOB;
                    BEGIN
                        l_resp := DBMS_CLOUD_AI_AGENT.RUN_TEAM(
                            team_name   => :team,
                            user_prompt => :prompt,
                            params      => :params
                        );
                        :answer := l_resp;
                    END;
                """

                prompt_clob = cursor.var(oracledb.DB_TYPE_CLOB)
                prompt_clob.setvalue(0, escaped_prompt)

                params_clob = cursor.var(oracledb.DB_TYPE_CLOB)
                params_clob.setvalue(
                    0,
                    json.dumps({
                        "conversation_id": ocr_conversation_id
                    })
                )

                answer_var = cursor.var(oracledb.DB_TYPE_CLOB)

                cursor.execute(
                    plsql,
                    team="RHB_TEAM_NEW",
                    prompt=prompt_clob,
                    params=params_clob,
                    answer=answer_var
                )

                raw_answer = answer_var.getvalue()
                return raw_answer.read() if hasattr(raw_answer, "read") else str(raw_answer)

    except Exception as e:
        return f"Error executing agent: {str(e)}"
