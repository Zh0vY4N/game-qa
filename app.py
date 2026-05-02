import streamlit as st
from pathlib import Path

st.set_page_config(page_title="游戏攻略问答器", page_icon="🎮", layout="wide")

from src.config import load_config, save_config, get_data_dir
from src.processor.embedder import list_collections, add_documents, search
from src.processor.splitter import split_text
from src.crawler.wiki_crawler import crawl_wiki
from src.crawler.file_loader import load_and_save, load_file
from src.retriever.qa_chain import ask

# ========== 侧边栏 ==========
st.sidebar.title("🎮 游戏攻略问答器")
st.sidebar.markdown("---")
games = list_collections()
if games:
    st.sidebar.subheader("已导入游戏")
    for g in games:
        st.sidebar.markdown(f"- {g}")
else:
    st.sidebar.info("暂无游戏数据，请先导入")

# ========== 主界面 ==========
tab_qa, tab_data, tab_settings = st.tabs(["问答", "数据管理", "设置"])

# ========== Tab 1: 问答 ==========
with tab_qa:
    st.header("游戏攻略问答")

    if not games:
        st.warning("请先在「数据管理」中导入游戏数据")
    else:
        selected_game = st.selectbox("选择游戏", games, key="qa_game")

        # 历史对话
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        # 显示历史
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("sources"):
                    with st.expander("参考来源"):
                        for doc in msg["sources"]:
                            src = doc.metadata.get("source", "未知来源")
                            st.markdown(f"**来源**: {src}")
                            st.markdown(f"> {doc.page_content[:200]}...")
                            st.divider()

        # 用户输入
        if question := st.chat_input("输入你的游戏问题..."):
            st.session_state.chat_history.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                with st.spinner("正在检索资料并生成回答..."):
                    answer, source_docs = ask(selected_game, question)
                st.markdown(answer)
                if source_docs:
                    with st.expander("参考来源"):
                        for doc in source_docs:
                            src = doc.metadata.get("source", "未知来源")
                            st.markdown(f"**来源**: {src}")
                            st.markdown(f"> {doc.page_content[:200]}...")
                            st.divider()

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer,
                "sources": source_docs,
            })

        if st.button("清空对话"):
            st.session_state.chat_history = []
            st.rerun()

# ========== Tab 2: 数据管理 ==========
with tab_data:
    st.header("数据管理")

    col1, col2 = st.columns(2)

    # -- 爬取 Wiki --
    with col1:
        st.subheader("从 Wiki 爬取")
        with st.form("crawl_form"):
            game_name = st.text_input("游戏名称（英文/拼音，用作标识）")
            wiki_url = st.text_input("Wiki 起始 URL")
            max_pages = st.number_input("最大爬取页数", 1, 200, 30)
            submitted = st.form_submit_button("开始爬取")

        if submitted and game_name and wiki_url:
            with st.spinner(f"正在爬取 {wiki_url}..."):
                results = crawl_wiki(wiki_url, game_name, max_pages)
            st.success(f"爬取完成，共 {len(results)} 个页面")

            if results:
                with st.spinner("正在处理并存入向量数据库..."):
                    all_docs = []
                    for page in results:
                        docs = split_text(page["text"], {"source": page["url"], "title": page["title"]})
                        all_docs.extend(docs)
                    add_documents(game_name, all_docs)
                st.success(f"已将 {len(all_docs)} 个文档块存入向量数据库")
                st.rerun()

    # -- 上传文件 --
    with col2:
        st.subheader("上传本地文件")
        upload_game = st.text_input("游戏名称（英文/拼音）", key="upload_game")
        uploaded_files = st.file_uploader(
            "选择文件",
            type=["txt", "md", "html"],
            accept_multiple_files=True,
        )

        if uploaded_files and upload_game and st.button("导入"):
            all_docs = []
            for f in uploaded_files:
                text = f.read().decode("utf-8")
                # 保存到 data 目录
                data_dir = get_data_dir() / upload_game
                data_dir.mkdir(parents=True, exist_ok=True)
                filepath = data_dir / f.name
                filepath.write_text(text, encoding="utf-8")
                # 分块
                docs = split_text(text, {"source": f.name})
                all_docs.extend(docs)

            with st.spinner("正在存入向量数据库..."):
                add_documents(upload_game, all_docs)
            st.success(f"已导入 {len(uploaded_files)} 个文件，共 {len(all_docs)} 个文档块")
            st.rerun()

    # -- 已导入数据展示 --
    st.markdown("---")
    st.subheader("已导入的游戏数据")
    if games:
        for game in games:
            with st.expander(f"📁 {game}"):
                data_dir = get_data_dir() / game
                files = list(data_dir.glob("*")) if data_dir.exists() else []
                st.markdown(f"文件数: {len(files)}")
                for f in files[:20]:
                    st.markdown(f"- `{f.name}`")
                if len(files) > 20:
                    st.markdown(f"... 还有 {len(files) - 20} 个文件")
    else:
        st.info("暂无数据")

# ========== Tab 3: 设置 ==========
with tab_settings:
    st.header("设置")
    config = load_config()

    # LLM 切换
    st.subheader("大模型配置")
    provider = st.selectbox(
        "LLM 提供者",
        ["ollama", "openai", "deepseek"],
        index=["ollama", "openai", "deepseek"].index(config["llm"]["provider"]),
    )

    if provider == "ollama":
        ollama_model = st.text_input("Ollama 模型", config["llm"]["ollama"]["model"])
        ollama_url = st.text_input("Ollama 地址", config["llm"]["ollama"]["base_url"])
    elif provider == "openai":
        openai_key = st.text_input("OpenAI API Key", config["llm"]["openai"]["api_key"], type="password")
        openai_model = st.text_input("模型名", config["llm"]["openai"]["model"])
    elif provider == "deepseek":
        ds_key = st.text_input("DeepSeek API Key", config["llm"]["deepseek"]["api_key"], type="password")
        ds_model = st.text_input("模型名", config["llm"]["deepseek"]["model"])
        ds_url = st.text_input("API 地址", config["llm"]["deepseek"]["base_url"])

    # 检索参数
    st.subheader("检索参数")
    top_k = st.slider("Top-K（返回相关文档数）", 1, 20, config["retrieval"]["top_k"])
    chunk_size = st.slider("文档块大小", 100, 2000, config["retrieval"]["chunk_size"])
    chunk_overlap = st.slider("文档块重叠", 0, 200, config["retrieval"]["chunk_overlap"])

    if st.button("保存设置"):
        config["llm"]["provider"] = provider
        if provider == "ollama":
            config["llm"]["ollama"]["model"] = ollama_model
            config["llm"]["ollama"]["base_url"] = ollama_url
        elif provider == "openai":
            config["llm"]["openai"]["api_key"] = openai_key
            config["llm"]["openai"]["model"] = openai_model
        elif provider == "deepseek":
            config["llm"]["deepseek"]["api_key"] = ds_key
            config["llm"]["deepseek"]["model"] = ds_model
            config["llm"]["deepseek"]["base_url"] = ds_url

        config["retrieval"]["top_k"] = top_k
        config["retrieval"]["chunk_size"] = chunk_size
        config["retrieval"]["chunk_overlap"] = chunk_overlap

        save_config(config)
        st.success("设置已保存")
