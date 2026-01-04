from langchain_community.callbacks import get_openai_callback
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain.agents import create_agent

from src.agents.prompts import system_prompt
from src.agents.tools import *
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from src.agents.models import *
from src.config import get_config
from typing import Annotated
import time

logger = logging.getLogger(__name__)


class AgentState(BaseModel):
    messages: Annotated[List, add_messages]
    user_query: str
    final_answer: LLMAnswerResponse = None
    start_time: float = Field(default_factory=time.time)

config = get_config()

async def generate_answer_node(state: AgentState) -> Dict[str, Any]:
    """Agent reasoning and tool calling."""
    agent = create_agent(
        model=config.OPENAI_MODEL_NAME,
        tools=[search_invoices_tool],
        system_prompt=system_prompt,
        response_format=LLMAnswerResponse
    )
    message = HumanMessage(content=state.user_query)
    response = await agent.ainvoke(
        input={"messages": [message]}
    )
    return {
        "messages": [AIMessage(content=response["messages"][-1].content)],
        "final_answer": response['structured_response'],
    }

def create_qa_agent():
    # Create graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("generate_answer", generate_answer_node)
    
    # Add edges
    graph.add_edge(START, "generate_answer")
    graph.add_edge("generate_answer", END)
    
    return graph.compile()

async def answer_question(
    query: str,
) -> APIAnswerResponse:
    # Create agent
    agent = create_qa_agent()
    # Initialize state
    initial_state = AgentState(
        messages=[HumanMessage(content=query)],
        user_query=query,
        start_time=time.time()
    )
    
    try:
        with get_openai_callback() as cb:
            final_state = await agent.ainvoke(initial_state)
            agent_response:LLMAnswerResponse = final_state['final_answer']
            return APIAnswerResponse(
                latency_ms=(time.time() - initial_state.start_time) * 1000,
                estimated_tokens=cb.total_tokens,
                **agent_response.model_dump(),

            )
        
    except Exception as e:
        logger.error(f"Agent execution failed: {e}")
        # Return error response
        return APIAnswerResponse(
            answer="An error occurred while processing your question.",
            confidence=0.0,
            latency_ms=(time.time() - initial_state.start_time) * 1000
        )




