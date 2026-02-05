# main.py
import time
import json
import os
import gradio as gr
import oracledb
from dotenv import load_dotenv

import information_extractor
from information_extractor import execute_agent, init_conversations
from visual_adjuster import analyze_adjuster_image
from oci_vision import extract_ocr


load_dotenv()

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

# INIT BOTH CONVERSATIONS (OCR & ADJUSTER)
init_conversations()

# =====================================================
# ADJUSTER AGENT EXECUTION
# =====================================================
def execute_adjuster_agent(input_prompt):
    try:
        with pool.acquire() as conn:
            with conn.cursor() as cursor:

                escaped_prompt = input_prompt.replace("'", "''")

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
                        "conversation_id": information_extractor.adjuster_conversation_id,
                        "tool_policy": "required"
                    })
                )

                answer_var = cursor.var(oracledb.DB_TYPE_CLOB)

                cursor.execute(
                    plsql,
                    team="RHB_TEAM_ADJUSTER",
                    prompt=prompt_clob,
                    params=params_clob,
                    answer=answer_var
                )

                raw_answer = answer_var.getvalue()
                return raw_answer.read() if hasattr(raw_answer, "read") else str(raw_answer)

    except Exception as e:
        return f"Error executing adjuster agent: {str(e)}"


# =====================================================
# OCR
# =====================================================
def run_information_extraction(file):
    if file is None:
        return [], "", "Please upload a document first", ""

    ocr_json, ocr_text, images = extract_ocr(file.name, preview_pages=999)
    timing = f"IE: {len(images)} pages"

    return images, ocr_text, timing, ocr_text


def run_agent_processing(ocr_text):
    if not ocr_text:
        return "Please run Information Extraction first", "AP: Not started"

    agent_response = execute_agent(ocr_text)
    return agent_response, "AP: Completed"


# =====================================================
# ADJUSTER
# =====================================================

import time
import visual_adjuster 
def run_visual_adjuster(adjuster_images):
    if not adjuster_images:
        return "Please upload at least one image", "VA: Not started", ""

    start_time = time.perf_counter()

    image_path = adjuster_images[0] if isinstance(adjuster_images, list) else adjuster_images

    # --- Visual Analysis (VLM) ---
    visual_result = visual_adjuster.analyze_adjuster_image(image_path)
    if not visual_result.get("success"):
        elapsed = time.perf_counter() - start_time
        return visual_result.get("error"), f"VA + AP: {elapsed:.2f}s", ""

    narrative = visual_result["narrative_description"]

    # --- Agent Processing (Select AI Agent) ---
    agent_response = execute_adjuster_agent(narrative)

    elapsed = time.perf_counter() - start_time

    return narrative, f"VA + AP: {elapsed:.2f}s", agent_response



with gr.Blocks(title="Insurance Agent Demo") as demo:

    gr.Markdown("# Insurance Agent Demo")

    with gr.Tabs():

        # ================= TAB 1 =================
        with gr.Tab("Document Processing"):
            gr.Markdown("Upload document → OCR → Select AI Agent")

            file_input = gr.File(
                file_types=[".pdf", ".jpg", ".jpeg", ".png"],
                type="filepath",
                label="Upload Fire Insurance Document"
            )

            extract_btn = gr.Button("Run IE", variant="primary")
            ie_timing = gr.Textbox(label="IE Metrics", interactive=False)

            gallery = gr.Gallery(label="OCR Preview", columns=2, height=350)
            ocr_text_box = gr.Textbox(label="Extracted Text", lines=10, show_copy_button=True)

            agent_btn = gr.Button("Run AP", variant="primary")
            ap_timing = gr.Textbox(label="AP Metrics", interactive=False)

            decision_box = gr.Textbox(label="Agent Decision", lines=15, show_copy_button=True)

            extract_btn.click(
                fn=run_information_extraction,
                inputs=file_input,
                outputs=[gallery, ocr_text_box, ie_timing, ocr_text_box]
            )

            agent_btn.click(
                fn=run_agent_processing,
                inputs=ocr_text_box,
                outputs=[decision_box, ap_timing]
            )

        # ================= TAB 2 =================
        with gr.Tab("Adjuster Analysis"):
            gr.Markdown("Upload Adjuster → Visual Description → Select AI Agent")

            with gr.Row():
                with gr.Column(scale=1):
                    adjuster_image_input = gr.File(
                        file_types=["image"],
                        type="filepath",
                        file_count="multiple",
                        label="Upload Property / Damage Photos"
                    )

                    visual_btn = gr.Button("Analyze Adjuster", variant="primary")
                    va_timing = gr.Textbox(label="Metrics", interactive=False)

                with gr.Column(scale=2):
                    adjuster_preview = gr.Gallery(
                        label="Uploaded Property Images",
                        columns=3,
                        height=300,
                        object_fit="contain"
                    )

            visual_narrative_box = gr.Textbox(
                label="Property Description",
                lines=12,
                show_copy_button=True
            )

            final_decision_box = gr.Textbox(
                label="Agent Decision",
                lines=15,
                show_copy_button=True
            )

            adjuster_image_input.change(
                fn=lambda files: files if isinstance(files, list) else [files],
                inputs=adjuster_image_input,
                outputs=adjuster_preview
            )

            visual_btn.click(
                fn=run_visual_adjuster,
                inputs=adjuster_image_input,
                outputs=[visual_narrative_box, va_timing, final_decision_box]
            )

    gr.Markdown(
        "---\n"
        "<div style='text-align:center; color:#6b7280;'>"
        "<strong>Insurance Agent Demo</strong> | Powered by Oracle"
        "</div>"
    )

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,
        debug=True
    )
