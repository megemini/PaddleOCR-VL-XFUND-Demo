# PaddleOCR-VL-APP

<p align="center">
  <img src="demo.gif" alt="demo" width="800">
</p>

基于 PaddleOCR-VL 模型的 Gradio OCR 工具，通过 OpenAI 兼容接口调用 OCR 服务。

## 使用流程

```mermaid
flowchart LR
    A[llama.cpp server 启动 OCR 服务] --> B[启动 Gradio App]
    B --> C[上传图片]
    C --> D[设置 prompt]
    D --> E[开始识别]
```

### 1. 启动 OCR 服务

> 注意：此处演示使用 PaddleOCR-VL-XFUND 模型，进行信息抽取的能力

使用 [llama.cpp](https://github.com/ggerganov/llama.cpp) server 加载微调后的 PaddleOCR-VL-XFUND 模型：

```bash
./build/bin/llama-server \
  -m PaddleOCR-VL-XFUND-GGUF.gguf \
  --mmproj PaddleOCR-VL-XFUND-GGUF-mmproj.gguf \
  --port 8111 --host 0.0.0.0 --ctx-size 131072 -n 4096 --temp 0 --jinja
```

### 2. 启动 Gradio App

```bash
pip install -r requirements.txt
python app.py
```

服务默认绑定到 `0.0.0.0:7860`。

### 3. 上传图片 & 设置 Prompt

在界面上传待识别的图片，根据需要选择 prompt 方案。

## 识别方案

### 全量信息抽取

使用 prompt `OCR:{}`，提取图片中所有文本信息。

### 特定信息抽取

使用 prompt `OCR:{KEY:"", ...}`，通过定义 JSON 字段名让模型只抽取指定字段的内容。

## 依赖

- `gradio` — Web UI 框架
- `openai` — OpenAI 兼容 API 客户端
- `Pillow` — 图片处理
- `json_repair` — JSON 修复

## 配置

在界面中填写以下信息后，点击「测试连接」验证服务是否可达：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| API Base URL | OpenAI 兼容 API 地址 | `http://0.0.0.0:8111/v1` |
| API Key | API 密钥 | `EMPTY` |
| 提示词 | 识别指令（如 `OCR:{}`） | `OCR:` |
