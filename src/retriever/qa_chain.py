from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from src.llm.provider import get_llm
from src.processor.embedder import get_vectorstore


SYSTEM_PROMPT = """你是一个游戏攻略助手。根据以下检索到的游戏资料回答问题。
要求：
1. 只根据提供的资料回答，不要编造
2. 如果资料中没有相关信息，如实说"根据已有资料无法回答"
3. 回答要精准、有条理，适合玩家快速理解
4. 引用关键数据（如卡牌名、材料名、数值等）

相关游戏资料：
{context}"""


def create_qa_chain(game_name: str):
    """创建 RAG 问答链"""
    llm = get_llm()
    vectorstore = get_vectorstore(game_name)
    retriever = vectorstore.as_retriever()

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{question}"),
    ])

    def format_docs(docs):
        return "\n\n---\n\n".join(doc.page_content for doc in docs)

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain, retriever


def ask(game_name: str, question: str) -> tuple[str, list]:
    """提问并返回 (答案, 引用文档列表)"""
    chain, retriever = create_qa_chain(game_name)
    answer = chain.invoke(question)
    source_docs = retriever.invoke(question)
    return answer, source_docs
