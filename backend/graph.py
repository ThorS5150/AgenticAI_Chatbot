from dotenv import load_dotenv
from typing import Annotated, Literal
from langgraph.graph import StateGraph, START, END 
from langgraph.graph.message import add_messages
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field
from typing_extensions import TypedDict
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

load_dotenv() # loading the API-Keys for the llm

llm=init_chat_model(
        "anthropic:claude-haiku-5-5"  
)

#Structured Output Parser: Pydantic tpye (Literal) with the field message_type used in the state. This is used by the llm to create the response/output in the form descripted.
class MessageClassifier(BaseModel):
    message_type: Literal["emotional", "logical"] = Field(
        ...,
        description="Classifiy if the message requires an emotional (therapist) or logical response" 
    )


#  Create the state as a dictionary of messages (tpye) to control the flow of the application / run throw the graph
class AgentState(TypedDict):
    messages: Annotated[list, add_messages] # use the add_messages function to add new messsages to the list (type)
    message_type: str | None
    next: str | None # is optional for the state and it is used for the router

# classifer node to classiy the type of message (in line with the structured output pasrser and state)
def classify_message(state:AgentState):
    last_message = state["messages"][-1] # get the last message of the dictionary
    classifier_llm = llm.with_structured_output(MessageClassifier) # create a version of the llm that only creates output in line with the MessageClassifier
    # get the result with by following the instructions mentioned here
    result = classifier_llm.invoke([
        {
        "role": "system",
        "content": """Classify the user message as either:
        - 'emotional': if it asks for emotional support, therapy, deals with feelings, or personal
        - 'logical' : if it asks for facts, information, logical analysis, or practical solutions  
        """
        },
        {"role": "user", "content": last_message.content }
    ])
    return {"message_type": result.message_type}

# node which handles what to do based on the classifier (message_type)   
def router(state:AgentState):
    message_type = state.get("message_type", "logical") # get the message_type with logical as default
    if message_type == 'emotional':
        return {"next" : "therapist"}
    return {"next": "logical"}

# node to handle the emotional communication
def therapist_agent(state:AgentState):
    last_message = state["messages"][-1]
    messages = [
        {
            "role": "system",
            "content": """You are a compassionate therapist. Focus on the emotional aspects. Avoid giving logical instructions unless asked"""
        },
        {"role": "user", "content": last_message.content}
    ]
    reply = llm.invoke(messages)
    return { "messages": [{"role": "assistant", "content": reply.content}]}

# node to handle the logical communication
def logical_agent(state:AgentState):
    last_message = state["messages"][-1]
    messages = [
        {
            "role": "system",
            "content": """You are a purely logical assistant.Focus only on facts. Be direct and straightforward in your responses """
        },
        {"role": "user", "content": last_message.content}
    ]
    reply = llm.invoke(messages)
    return { "messages": [{"role": "assistant", "content": reply.content}]}


# build the graph (StateGraph) using the AgentState above
graph_builder = StateGraph(AgentState)
graph_builder.add_node("classifier", classify_message) # add a funtion to the graph
graph_builder.add_node("router", router) # add a funtion to the graph
graph_builder.add_node("therapist", therapist_agent) # add a funtion to the graph
graph_builder.add_node("logical", logical_agent) # add a funtion to the graph
graph_builder.add_edge(START, "classifier") # connects START with the chatbot node
graph_builder.add_edge("classifier", "router") # connects START with the chatbot node
graph_builder.add_conditional_edges(
    "router",
    lambda state: state.get("next"), # get the value of next from the router
    {"therapist": "therapist", "logical": "logical"} 
    )
graph_builder.add_edge("therapist", END)
graph_builder.add_edge("logical", END)
graph = graph_builder.compile()
