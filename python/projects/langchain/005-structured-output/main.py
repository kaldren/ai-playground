from pydantic import BaseModel
from langchain.agents import create_agent
from pydantic import Field


class Answer(BaseModel):
    company: str = Field(description="The company ticker symbol")
    marketcap: float = Field(description="The market capitalization of the company in billions")


agent = create_agent(model="openai:gpt-6.1-sol", response_format=Answer)
result = agent.invoke({"messages": [{"role": "user", "content": "Provide the market cap of Apple"}]})

# Print the structured response
print(result["structured_response"])