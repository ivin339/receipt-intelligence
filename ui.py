import gradio as gr
import requests, json
from PIL import Image

API = "http://localhost:8000"

def extract_receipt(image):
    if image is None:
        return "No image uploaded.", ""
    import tempfile, os
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        image.save(tmp.name)
        tmp_path = tmp.name
    with open(tmp_path, "rb") as f:
        resp = requests.post(f"{API}/extract",
                             files={"file": ("receipt.jpg", f, "image/jpeg")})
    os.unlink(tmp_path)
    if resp.status_code != 200:
        return f"Error: {resp.text}", ""
    data = resp.json()
    rid  = data["receipt_id"]
    extracted = json.dumps(data["extracted"], indent=2)
    return extracted, rid


def ask_question(question, receipt_id):
    payload = {"question": question}
    if receipt_id.strip():
        payload["receipt_id"] = receipt_id.strip()
    resp = requests.post(f"{API}/query", json=payload)
    if resp.status_code != 200:
        return f"Error: {resp.text}"
    return resp.json()["answer"]


with gr.Blocks(title="Receipt Intelligence") as demo:
    gr.Markdown("# 🧾 Receipt Intelligence\nUpload receipts and ask questions.")

    with gr.Tab("Extract"):
        with gr.Row():
            img_input  = gr.Image(type="pil", label="Receipt Image")
            json_output = gr.Textbox(label="Extracted Fields (JSON)", lines=12)
        receipt_id_box = gr.Textbox(label="Receipt ID (use for querying)")
        extract_btn    = gr.Button("Extract", variant="primary")
        extract_btn.click(extract_receipt,
                          inputs=[img_input],
                          outputs=[json_output, receipt_id_box])

    with gr.Tab("Ask"):
        question_box = gr.Textbox(label="Your Question",
                                  placeholder="What is the total amount?")
        rid_box      = gr.Textbox(label="Receipt ID (optional — blank = all receipts)")
        answer_box   = gr.Textbox(label="Answer", lines=4)
        ask_btn      = gr.Button("Ask", variant="primary")
        ask_btn.click(ask_question,
                      inputs=[question_box, rid_box],
                      outputs=[answer_box])

demo.launch()

# To:
demo.launch(share=False)