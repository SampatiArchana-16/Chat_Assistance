from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from config import settings

llm = ChatOpenAI(
    api_key=settings.openai_api_key,
    model="gpt-4o-mini",
    temperature=0.2
)

def get_response(messages):
    history = []

    if isinstance(messages, str):
        if messages:
            history.append(HumanMessage(content=messages))
    else:
        for msg in messages:
            if not msg:
                continue

            role = msg.get("role")
            content = msg.get("content")

            if not content:
                continue

            if role == "user":
                history.append(HumanMessage(content=str(content)))
            else:
                history.append(AIMessage(content=str(content)))

    if not history:
        return "Please enter a valid message."

    response = llm.invoke(history)
    return response.content