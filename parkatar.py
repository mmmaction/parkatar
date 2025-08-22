import os
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain.schema.runnable import Runnable
from langchain.schema.runnable.config import RunnableConfig
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain.agents import initialize_agent, AgentType, Tool
from langchain.prompts import PromptTemplate
from langchain_core.tools import tool
from langchain.chains import LLMChain
import chainlit as cl
import requests
import json


model = AzureChatOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    deployment_name="gpt-4",
    openai_api_version="2025-01-01-preview",
    openai_api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    temperature=0,
)

store = {}

template = """
You are a helpful assistant specializing in amusement parks.
If the user asks for a list of parks, fetch the available amusement parks using an external API.
If the user asks details of a single park use the external API got get e.g. all attractions.

History: {history}

Question: {question}

Please provide a natural language response based on the context provided. If additional information is required, feel free to ask.
"""

prompt = ChatPromptTemplate.from_template(template)

def get_author():
    return "parkAI"

def get_session_history(session_id: str) -> BaseChatMessageHistory:
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]

def get_amusement_parks(inputs: dict):
    """
    Fetches the list of amusement parks from the API.
    The 'inputs' argument is required by LangChain, but it's not used here.
    """
    print("get_amusement_parks()....")
    url = "https://api.themeparks.wiki/v1/destinations"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        #print(data)
        transformed = [{"id": park["id"], "name": park["name"]} for destination in data["destinations"] for park in destination["parks"]]
        return json.dumps(transformed)
    return []

def get_attractions(input: str):
    """
    Fetches the list of attractions from the API. Input argument is park_id of type string.
    Returns list of attractions with name and type of attraction
    """
    print("get_attractions()....")
    url = "https://api.themeparks.wiki/v1/entity/{park_id}/children"
    print(input)
    url = url.format(park_id=input)
    print(url)
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        print(data)
        transformed = [{"name": attraction["name"], "type": attraction["entityType"]} for attraction in data["children"]]
        return json.dumps(transformed)
    return []

amusement_parks_tool = Tool(
    name="AmusementParksAPI",
    func=get_amusement_parks,
    description="Use this tool to get a list of amusement park with id and name."
)

attractions_tool = Tool(
    name="AttractionsAPI",
    func=get_attractions,
    description="Use this tool to get a list of attractions for a specific park defined by its id."
)

prompt = PromptTemplate(input_variables=["question"], template="Question: {question}")
llm_chain = LLMChain(prompt=prompt, llm=model)

tools = [amusement_parks_tool, attractions_tool]  # You can add more tools as needed
agent = initialize_agent(
    tools,
    model,
    agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
)

@cl.on_chat_start
async def main():
    print("A new chat session has started")
    msg = cl.Message(content="Hi, welcome to parKAI. How can I help you?", author=get_author())
    await msg.send()

@cl.on_message
async def on_message(message: cl.Message):
    print("on_message()...")
    response = agent.invoke({"input": message.content})
    await cl.Message(content=response['output']).send()


@cl.on_chat_end
def on_chat_end():
    print("The user disconnected!")
    store.pop( cl.user_session.get("id"), None)
