from fastapi import FastAPI, UploadFile, File, HTTPException
import uvicorn
import asyncio
from crew import run_code_review
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="智能体代码审查 API", description="基于 FastAPI 和 CrewAI 的代码审查接口")

@app.post("/api/review", summary="上传代码文件并进行智能审查")
async def review_code(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="未提供文件")
    
    try:
        # 读取上传的代码文件内容
        content = await file.read()
        code_str = content.decode("utf-8")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件读取失败: {str(e)}")
    
    try:
        # 使用多线程运行耗时的 AI 任务，防止阻塞 FastAPI 主线程
        review_result = await asyncio.to_thread(run_code_review, code_str)
        
        if not review_result:
             raise HTTPException(status_code=500, detail="智能体未能生成有效的 JSON 结果")
             
        return review_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"代码审查过程中发生错误: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)