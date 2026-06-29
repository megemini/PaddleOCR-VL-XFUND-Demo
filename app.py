import json
import gradio as gr
from openai import OpenAI
import base64
from io import BytesIO
from json_repair import repair_json


def image_to_base64(image):
    buffered = BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


def test_connection(api_base, api_key):
    try:
        client = OpenAI(api_key=api_key, base_url=api_base)
        models = client.models.list()
        model_id = models.data[0].id
        return f"✅ 连接成功，可用模型: {model_id}"
    except Exception as e:
        return f"❌ 连接失败: {e}"


def ocr(image, api_base, api_key, text_prompt, max_tokens):
    if image is None:
        return "请先上传图片", "请先上传图片"

    try:
        client = OpenAI(api_key=api_key, base_url=api_base)
        model = client.models.list().data[0].id

        base64_image = image_to_base64(image)
        image_url = f"data:image/png;base64,{base64_image}"

        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": image_url}},
                    {"type": "text", "text": text_prompt},
                ],
            }
        ]

        chat_completion = client.chat.completions.create(
            messages=messages,
            model=model,
            temperature=0.0,
            max_tokens=max_tokens,
        )

        result = chat_completion.choices[0].message.content

        try:
            repaired = repair_json(result)
            return result, json.loads(repaired)
        except Exception:
            return result, result
    except Exception as e:
        msg = f"❌ OCR 调用失败: {e}"
        return msg, msg


theme = gr.themes.Soft(
    primary_hue="indigo",
    neutral_hue="slate",
    font=gr.themes.GoogleFont("Inter"),
    radius_size=gr.themes.Size(xxs="4px", xs="6px", sm="8px", md="10px", lg="14px", xl="18px", xxl="22px"),
)

custom_css = """
footer { display: none !important; }
.app-header { text-align: center; margin-bottom: 24px; }
.app-header h1 { font-size: 28px; font-weight: 700; margin: 0 0 4px 0; background: linear-gradient(135deg, #6366f1, #8b5cf6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.app-header p { font-size: 14px; color: #94a3b8; margin: 0; }
.section-title { font-size: 16px; font-weight: 600; margin: 0 0 12px 0; display: flex; align-items: center; gap: 8px; }
.section-card { background: var(--background-fill-primary); border: 1px solid var(--border-color-primary); border-radius: 14px; padding: 20px; }
#test-status textarea { font-weight: 500; font-size: 14px !important; }
"""

with gr.Blocks(
    title="PaddleOCR-VL OCR",
    theme=theme,
    css=custom_css,
    fill_height=True,
) as demo:
    gr.HTML(
        '<div class="app-header">'
        "<h1>PaddleOCR-VL OCR</h1>"
        "<p>基于 PaddleOCR-VL 视觉语言模型的文字识别工具</p>"
        "</div>"
    )

    with gr.Row(equal_height=False):
        with gr.Column(scale=1, min_width=420):
            with gr.Group(elem_classes="section-card"):
                gr.HTML('<div class="section-title">⚙️ API 配置</div>')
                api_base = gr.Textbox(
                    label="API Base URL",
                    value="http://0.0.0.0:8111/v1",
                    placeholder="输入 OpenAI 兼容 API 地址...",
                )
                api_key = gr.Textbox(
                    label="API Key",
                    value="EMPTY",
                    placeholder="输入 API Key...",
                )
                text_prompt = gr.Textbox(
                    label="提示词",
                    value="OCR:",
                    placeholder="输入识别提示词...",
                )
                with gr.Row():
                    test_btn = gr.Button("测试连接", variant="secondary", scale=1, size="md")
                    test_status = gr.Textbox(
                        label="",
                        interactive=False,
                        scale=2,
                        elem_classes="status-box",
                        elem_id="test-status",
                    )

            with gr.Group(elem_classes="section-card"):
                gr.HTML('<div class="section-title">📷 输入</div>')
                image_input = gr.Image(type="pil", label="上传图片", height=320)
                max_tokens = gr.Slider(
                    minimum=64,
                    maximum=4096,
                    value=512,
                    step=64,
                    label="最大生成 Token 数",
                )
                run_btn = gr.Button("开始识别", variant="primary", size="lg", scale=0)

        with gr.Column(scale=1, min_width=420):
            with gr.Group(elem_classes="section-card"):
                gr.HTML('<div class="section-title">📝 识别结果</div>')
                with gr.Tabs():
                    with gr.TabItem("📄 原始文本"):
                        text_output = gr.Textbox(
                            label="", lines=24, show_label=False, interactive=False
                        )
                    with gr.TabItem("🔍 JSON 视图"):
                        json_output = gr.JSON(
                            label="", show_label=False, min_height=400
                        )

    test_btn.click(
        fn=test_connection,
        inputs=[api_base, api_key],
        outputs=test_status,
    )
    run_btn.click(
        fn=ocr,
        inputs=[image_input, api_base, api_key, text_prompt, max_tokens],
        outputs=[text_output, json_output],
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
