"""AI 对话演示 · Streamlit

一个可直接部署到 Streamlit Community Cloud 的聊天界面演示：
- 默认「模拟演示」模式，无需任何密钥即可体验完整交互；
- 也可在侧边栏填入任意 OpenAI 兼容接口（Base URL / Model / API Key）接入真实模型。
"""

from __future__ import annotations

import json
import random
import time
from datetime import datetime

import requests
import streamlit as st

APP_TITLE = "AI 对话演示"
PRESET_MODELS = [
    "gpt-4o-mini",
    "gpt-4o",
    "deepseek-chat",
    "qwen-plus",
    "glm-4-flash",
]

MOCK_REPLIES = [
    "这是**模拟回复**。当前运行在演示模式下，没有调用真实模型，所以回复内容是本地生成的示例，"
    "用来展示气泡样式、Markdown 渲染和对话流的交互效果。\n\n"
    "想接入真实模型的话，在左侧把「运行模式」切换到「接入真实模型」，"
    "填写 `Base URL`、`Model`、`API Key` 即可——只要接口兼容 OpenAI 的 "
    "`/chat/completions` 协议就能用。",
    "收到你的消息了。演示模式的特点是不会产生任何 API 费用，也不会把你的输入发到外部服务器。\n\n"
    "顺带说明一下排版能力：\n\n"
    "- 支持 **加粗**、*斜体*、`行内代码`\n"
    "- 支持无序列表和有序列表\n"
    "- 支持表格、引用块、代码块\n\n"
    "> 引用块示例：好的界面应该让人第一眼就知道怎么用。",
    "这个问题挺有意思。\n\n以下用一个小表格演示结构化输出：\n\n"
    "| 项目 | 说明 | 状态 |\n"
    "| --- | --- | --- |\n"
    "| 对话记录 | 保存在当前浏览器会话 | ✅ |\n"
    "| 导出 Markdown | 侧边栏可下载 | ✅ |\n"
    "| 真实模型调用 | 需自行填写密钥 | ⚙️ |\n\n"
    "代码块也支持：\n\n"
    "```python\n"
    "import streamlit as st\n"
    "st.chat_message('assistant').write('Hello, world')\n"
    "```",
]

MOCK_KEYWORD_REPLIES = {
    "你好": "你好！我是这个演示应用里的助手。现在处于模拟模式，回复是本地生成的示例文本。",
    "你是谁": "我是部署在 Streamlit Community Cloud 上的一个对话界面 Demo，用 `streamlit` 写成，"
    "代码只有一个 `app.py`。",
    "怎么用": "三步：① 在下方输入框发消息；② 左侧切换模式、调整参数；③ 需要的话点「导出对话」保存记录。",
    "部署": "这个应用用 Python + Streamlit 编写，推送到 GitHub 后，在 share.streamlit.io 选择仓库、分支和入口文件 "
    "`app.py` 就能部署，几十秒后得到一个 `*.streamlit.app` 域名。",
}


def init_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "你好，我是这个演示应用的助手 👋\n\n"
                "默认是**模拟演示模式**，可以直接发消息体验界面；"
                "需要真实回答时，在左侧切换到「接入真实模型」并填入接口信息。",
            }
        ]


def mock_reply(user_text: str) -> str:
    text = user_text.strip()
    for key, reply in MOCK_KEYWORD_REPLIES.items():
        if key in text:
            return reply
    extra = ""
    if len(text) > 60:
        extra = f"\n\n你这条消息有 {len(text)} 个字符，我完整收到了。"
    return random.choice(MOCK_REPLIES) + extra


def build_payload(model: str, system_prompt: str, temperature: float, messages: list[dict]) -> dict:
    payload_messages = []
    if system_prompt.strip():
        payload_messages.append({"role": "system", "content": system_prompt.strip()})
    for message in messages:
        payload_messages.append({"role": message["role"], "content": message["content"]})
    return {
        "model": model,
        "messages": payload_messages,
        "temperature": temperature,
        "stream": False,
    }


def call_model(base_url: str, api_key: str, model: str, system_prompt: str,
               temperature: float, messages: list[dict]) -> str:
    url = base_url.rstrip("/")
    if not url.endswith("/chat/completions"):
        url = f"{url}/chat/completions"
    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        data=json.dumps(build_payload(model, system_prompt, temperature, messages)),
        timeout=120,
    )
    if response.status_code != 200:
        detail = response.text[:500]
        raise RuntimeError(f"接口返回 {response.status_code}：{detail}")
    data = response.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(f"无法解析接口返回内容：{str(data)[:500]}") from exc


def export_markdown(messages: list[dict]) -> str:
    lines = [f"# {APP_TITLE} · 对话记录", "", f"导出时间：{datetime.now():%Y-%m-%d %H:%M}", ""]
    for message in messages:
        who = "我" if message["role"] == "user" else "助手"
        lines.append(f"**{who}：**")
        lines.append("")
        lines.append(message["content"])
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="💬", layout="centered")
    init_state()

    with st.sidebar:
        st.header("⚙️ 设置")
        mode = st.radio(
            "运行模式",
            ["模拟演示", "接入真实模型"],
            help="模拟模式不联网、不需要密钥；真实模式调用 OpenAI 兼容接口。",
        )

        base_url = "https://api.openai.com/v1"
        api_key = ""
        model = PRESET_MODELS[0]
        system_prompt = "你是一个简洁、友好的中文助手。"
        temperature = 0.7

        if mode == "接入真实模型":
            base_url = st.text_input("Base URL", value=base_url,
                                     help="兼容 OpenAI 的接口地址，例如 https://api.deepseek.com/v1")
            model = st.selectbox("Model", PRESET_MODELS, index=0)
            model = st.text_input("自定义模型名（可选）", value="").strip() or model
            api_key = st.text_input("API Key", value="", type="password")
            system_prompt = st.text_area("System Prompt", value=system_prompt, height=90)
            temperature = st.slider("Temperature", 0.0, 1.5, 0.7, 0.1)
            st.caption("密钥只保存在当前会话内存中，不会写入仓库或日志。")

        st.divider()
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("清空对话", use_container_width=True):
                st.session_state.messages = []
                st.rerun()
        with col_b:
            st.download_button(
                "导出对话",
                data=export_markdown(st.session_state.messages),
                file_name=f"chat-{datetime.now():%Y%m%d-%H%M}.md",
                mime="text/markdown",
                use_container_width=True,
                disabled=not st.session_state.messages,
            )
        st.caption("示例项目 · 使用 Streamlit 构建")

    st.title("💬 " + APP_TITLE)
    st.caption("默认模拟模式开箱即用；需要真实回答时在左侧配置接口。")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("输入消息，回车发送…")
    if not prompt:
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        reply = ""
        try:
            if mode == "模拟演示":
                placeholder.markdown("_正在思考…_")
                time.sleep(random.uniform(0.4, 1.0))
                reply = mock_reply(prompt)
            else:
                if not api_key.strip():
                    raise RuntimeError("请先在左侧填写 API Key。")
                placeholder.markdown("_正在等待模型返回…_")
                reply = call_model(
                    base_url, api_key.strip(), model, system_prompt,
                    temperature, st.session_state.messages,
                )
        except RuntimeError as err:
            reply = f"⚠️ {err}"
        except requests.RequestException as err:
            reply = f"⚠️ 网络请求失败：{err}"
        placeholder.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
