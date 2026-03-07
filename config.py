from crewai import Agent
from crewai import LLM


llm = LLM(
    base_url="https://ai-gateway.vei.volces.com/v1",
    api_key="sk-24ede46acd6c4497b12f7d349a611abfz64z911e3vmwgxdb",
    model = "deepseek-chat",
    temperature = 0,
)
