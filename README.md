# AI 对话演示 · Streamlit

一个可以直接部署到 **Streamlit Community Cloud** 的聊天界面 Demo，单个 `app.py` 完成全部逻辑。

## 功能

- **双模式**：默认「模拟演示」模式，无需任何密钥即可体验完整对话交互；切换「接入真实模型」后调用任意 OpenAI 兼容接口。
- **会话内对话历史**：每轮读写 `st.session_state`，刷新页面即重置，不在服务器持久化。
- **参数面板**：Base URL、模型名、API Key、System Prompt、Temperature 均可在侧边栏调整。
- **导出**：一键把当前对话导出为 Markdown 文件。
- **优雅降级**：未填密钥、接口报错、网络超时都会在气泡里给出提示，而不是整页报错。

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

默认打开 http://localhost:8501。

## 部署到 Streamlit Community Cloud

1. 把本仓库推送到 GitHub（公开仓库）。
2. 打开 <https://share.streamlit.io>，用 GitHub 账号登录并授权。
3. 点击 **Create app** → **Deploy a public app from GitHub**。
4. 填写：仓库 → 分支 `main` → 主文件路径 `app.py` → 自定义子域名。
5. 点击 **Deploy**，等待构建完成，得到形如 `https://<子域名>.streamlit.app` 的地址。

## 接入真实模型的说明

应用不保存任何密钥。密钥只存在于当前浏览器会话的 Streamlit 服务端内存里，页面关闭即失效；生产环境建议改用 `st.secrets` 或环境变量注入。

## 目录结构

```
ai-chat-demo/
├── app.py            # 应用入口
├── requirements.txt  # 依赖
└── README.md
```
