from fastapi import FastAPI, UploadFile, File, HTTPException
import uvicorn
import asyncio
from crew import run_code_review
from dotenv import load_dotenv
from schemas import ReviewRequest, ReviewResponse,AgentInfo, AuditResult, Usage
from db import get_paper_code_chunk
load_dotenv()
app = FastAPI(title="智能体代码审查 API", description="基于 FastAPI 和 CrewAI 的代码审查接口")

@app.post("/api/review", response_model=ReviewResponse,summary="接收Orchestrator的代码审查请求")
async def process_paper_chunk(request:ReviewRequest):
   """
   接受来自中枢组传来的JSON数据，提取代码片段，智能体处理
   """
   try:
       # 1.提取payload核心代码
       code_content = request.payload.content
       # 2.调用crewai
       agent_output = run_code_review(code_content)
       # 3.返回JSON格式数据
       response = ReviewResponse(
           request_id=request.request_id,
           agent_info=AgentInfo(name="Code_Review_Agent", version="v1.0"),
           result = agent_output["result"],
           usage = agent_output["usage"]
       )
       return response
   except Exception as e:
       raise HTTPException(status_code=500, detail=f"Agent内部执行错误：{str(e)}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)