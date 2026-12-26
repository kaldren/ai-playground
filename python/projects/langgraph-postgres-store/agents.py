from dataclasses import dataclass

from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.runtime import Runtime
from langgraph.store.base import BaseStore
from pydantic import BaseModel, Field


@dataclass
class Context:
    user_id: str


class Memory(BaseModel):
    key: str = Field(description="Short snake_case topic, such as home_city.")
    text: str = Field(description="The fact, as one short sentence.")


class NewMemories(BaseModel):
    memories: list[Memory] = Field(description="Empty if there is nothing worth saving.")


# 1. Memories live under a namespace, like a folder. One per user keeps them apart.
def namespace(runtime: Runtime[Context]) -> tuple[str, str]:
    return ("memories", runtime.context.user_id)


def saved_memories(runtime: Runtime[Context]) -> str:
    items = runtime.store.search(namespace(runtime), limit=100)
    return "\n".join(f"- {item.key}: {item.value['text']}" for item in items) or "None yet."


def build_graph(llm: ChatAnthropic, store: BaseStore):
    extractor = llm.with_structured_output(NewMemories, method="json_schema")

    # 2. The first agent reads the store, then answers.
    def assistant(state: MessagesState, runtime: Runtime[Context]) -> dict:
        prompt = (
            "You are a friendly assistant. Answer in one to three sentences. Another "
            "agent saves new facts about the user after you reply, so never say that "
            "you can't remember things.\n\n"
            f"What is saved about this user:\n{saved_memories(runtime)}"
        )
        return {"messages": llm.invoke([("system", prompt), *state["messages"]])}

    # 3. The second agent picks out lasting facts and writes them to the store.
    #    Reusing a key replaces the old row, so a changed fact isn't saved twice.
    def memory_keeper(state: MessagesState, runtime: Runtime[Context]) -> dict:
        recent = "\n".join(f"{m.type}: {m.text}" for m in state["messages"][-3:])
        found = extractor.invoke(
            "Pick out lasting facts that the human stated about themselves, such as "
            "their name, home, job or preferences. Skip small talk, questions and "
            "anything only the ai said. Skip facts that are already saved. If a saved "
            "fact has changed, reuse its key.\n\n"
            f"Already saved:\n{saved_memories(runtime)}\n\nConversation:\n{recent}"
        )
        for memory in found.memories:
            runtime.store.put(namespace(runtime), memory.key, {"text": memory.text})
        return {}

    graph = StateGraph(MessagesState, context_schema=Context)
    graph.add_node("assistant", assistant)
    graph.add_node("memory_keeper", memory_keeper)
    graph.add_edge(START, "assistant")
    graph.add_edge("assistant", "memory_keeper")
    graph.add_edge("memory_keeper", END)

    # 4. Compiling with a store is what makes runtime.store available in the nodes.
    return graph.compile(store=store)
