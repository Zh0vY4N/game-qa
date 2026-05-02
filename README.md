# 🎮 游戏攻略问答器

本地部署的游戏攻略问答系统。喂入游戏 Wiki / 百科网站数据，通过 RAG（检索增强生成）实现精准问答 —— 不用再翻攻略网站。

## ✨ 功能特性

- **Wiki 爬虫** — 输入 Wiki URL，自动抓取、提取正文、分块入库
- **本地文件导入** — 支持 `.txt` / `.md` / `.html` 文件批量导入
- **RAG 问答** — 基于向量检索 + LLM 生成，答案精准且有据可查
- **多游戏支持** — 每个游戏独立数据集，互不干扰
- **LLM 可切换** — 支持 Ollama 本地模型 / OpenAI API / DeepSeek API
- **Web 界面** — Streamlit 构建，浏览器操作，开箱即用

## 🚀 快速开始

### 环境要求

- Python 3.10+
- [Ollama](https://ollama.com)（本地 LLM 方案）

### 安装

```bash
git clone https://github.com/yourname/game-qa.git
cd game-qa
pip install -r requirements.txt
```

### 拉取模型

```bash
ollama pull qwen2.5:3b
```

> 3B 模型约 1.9GB，4GB 显存可跑。有 8GB+ 显存可换 `qwen2.5:7b` 效果更好。

### 启动

```bash
streamlit run app.py
```

浏览器自动打开 `http://localhost:8501`。

## 📖 使用流程

### 1. 导入数据

在「数据管理」Tab 中：

- **爬取 Wiki** — 输入游戏名 + Wiki URL，点击「开始爬取」
- **上传文件** — 输入游戏名，上传本地攻略文件，点击「导入」

### 2. 开始问答

切换到「问答」Tab，选择游戏，输入问题即可。

### 3. 切换模型

在「设置」Tab 中配置 LLM 提供者和检索参数。

## 🔧 LLM 配置

### Ollama（推荐，本地免费）

1. 安装 [Ollama](https://ollama.com)
2. 拉取模型：`ollama pull qwen2.5:3b`
3. 在「设置」中选择 `ollama`，填入模型名

### OpenAI API

1. 在「设置」中选择 `openai`
2. 填入 API Key 和模型名（如 `gpt-4o-mini`）

### DeepSeek API

1. 在「设置」中选择 `deepseek`
2. 填入 API Key（默认使用 `https://api.deepseek.com/v1`）

配置文件：`config.yaml`，也可直接编辑。

## 📁 项目结构

```
game-qa/
├── app.py                  # Streamlit 主界面
├── config.yaml             # 配置文件（LLM、嵌入、检索参数）
├── requirements.txt
├── src/
│   ├── config.py           # 配置加载 / 保存
│   ├── crawler/
│   │   ├── wiki_crawler.py # Wiki 网站爬虫
│   │   └── file_loader.py  # 本地文件导入
│   ├── processor/
│   │   ├── splitter.py     # 文本分块
│   │   └── embedder.py     # 向量化 + ChromaDB 存储
│   ├── retriever/
│   │   └── qa_chain.py     # RAG 检索 + LLM 问答链
│   └── llm/
│       └── provider.py     # LLM 提供者切换
├── data/                   # 原始数据（按游戏名分目录）
├── db/                     # ChromaDB 向量数据库
└── demo/                   # 示范数据
    └── slay_the_spire/     # 杀戮尖塔攻略
```

## 🎯 示范数据

`demo/slay_the_spire/` 包含杀戮尖塔攻略数据，可直接上传测试。

推荐问题：

- "力量流怎么构筑？"
- "猎手毒流核心卡牌有哪些？"
- "机器人闪电流怎么玩？"
- "卡牌删除优先删什么？"
- "观者愤怒流怎么玩？"

## 🛠 技术栈

| 组件 | 技术 |
|------|------|
| RAG 框架 | LangChain |
| 向量数据库 | ChromaDB |
| 嵌入模型 | Ollama (qwen2.5) / sentence-transformers |
| LLM | Ollama / OpenAI / DeepSeek |
| Web UI | Streamlit |
| 爬虫 | requests + BeautifulSoup4 |

## 📄 License

MIT
