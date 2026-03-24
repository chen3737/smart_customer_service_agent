# 智扫通机器人智能客服系统 (AI Agent & RAG)

本项目是一个基于大语言模型（LLM）的智能客服与分析系统，专为“扫地/扫拖机器人”场景设计。它不仅能回答用户的产品咨询和故障排查问题，还能通过调用各种外部工具（Tool Calling）感知用户环境并生成个性化的使用报告。

## 🌟 核心特性

- **ReAct 智能体架构**：基于 LangChain 框架构建，Agent 能够自主思考并决定调用合适的工具来解决复杂问题。
- **RAG 检索增强生成**：
  - 支持 `.txt` 和 `.pdf` 格式的本地知识库加载。
  - 使用 ChromaDB 作为本地向量数据库。
  - 基于 MD5 校验实现文档去重，避免重复向量化。
- **丰富的工具链 (Tools)**：
  - `rag_summarize`：智能检索本地产品手册和故障排查指南。
  - `get_weather` & `get_user_location`：对接高德地图 API，获取用户地理位置和实时天气。
  - `fetch_external_data`：从外部系统（CSV）读取用户的设备运行历史数据。
- **动态中间件 (Middleware)**：拦截 Agent 执行流，支持在特定场景（如生成报告时）动态切换 Prompt 上下文。
- **流式响应前端**：基于 Streamlit 构建，提供类似打字机效果的平滑聊天体验。

## 📂 项目结构

```text
agent_project/
├── agent/                  # Agent 核心逻辑
│   ├── tools/              # 自定义工具和中间件
│   │   ├── agent_tools.py  # 工具定义 (天气、定位、RAG调用等)
│   │   └── middleware.py   # 运行中间件拦截器
│   └── react_agent.py      # ReAct Agent 实例化入口
├── config/                 # YAML 配置文件目录
├── data/                   # 本地知识库及外部数据
│   ├── external/           # 外部数据源 (如 CSV 使用记录)
│   └── *.txt / *.pdf       # 产品手册、选购指南等
├── model/                  # 模型工厂 (LLM 与 Embeddings 初始化)
│   └── factory.py          
├── prompts/                # 系统提示词模板
├── rag/                    # RAG 模块
│   ├── rag_service.py      # RAG 检索服务封装
│   └── vector_store.py     # ChromaDB 向量库操作与文档加载
├── utils/                  # 工具类 (日志、配置解析、文件加载等)
└── app.py                  # Streamlit 前端交互入口
```

## 🚀 快速开始

### 1. 环境准备

确保您的 Python 版本 >= 3.10。

安装所需依赖（请根据实际使用的包管理器进行安装）：
```bash
pip install streamlit langchain langchain-openai langchain-chroma requests
# 视具体情况安装其他相关依赖
```

### 2. 配置环境变量或密钥

本项目依赖于**通义千问大模型**和**高德地图 API**。
请在相关的环境变量或 `config/` 下的配置文件中填入您的 API Key。
例如在 `config/http.yaml` 中配置高德地图 Key。

### 3. 初始化向量数据库

在第一次运行前，需要将 `data/` 目录下的文档进行向量化并存入本地数据库：
```bash
python rag/vector_store.py
```
这会在项目下生成 `chroma_db` 文件夹，并记录已处理文件的 `md5.txt`。

### 4. 启动前端页面

运行 Streamlit 应用：
```bash
streamlit run app.py
```
浏览器将自动打开 `http://localhost:8501`，即可开始与智能客服对话。

## 🛠️ 核心组件说明

- **前端交互**: [`app.py`](app.py) 维护了 Streamlit 的 Session State，处理多轮对话的 UI 渲染和流式输出。
- **Agent 引擎**: [`agent/react_agent.py`](agent/react_agent.py) 使用 `create_agent` 初始化带有 Tools 和 Middleware 的智能体。
- **RAG 向量化**: [`rag/vector_store.py`](rag/vector_store.py) 负责文档的分块（`RecursiveCharacterTextSplitter`）与 ChromaDB 存储。

## 📝 TODO / 未来优化

- 接入完整的基于数据库（如 SQLite）的用户多轮对话历史持久化。
- 引入 Rerank（重排）模型优化 RAG 的召回准确率。
- 增加用户登录和鉴权模块。
