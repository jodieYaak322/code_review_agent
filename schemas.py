from pydantic import BaseModel, Field
from typing import List

class CodeIssue(BaseModel):
    line_number: str = Field(description="代码行号或范围（例如：'12' 或 '15-20'）")
    issue_type: str = Field(description="问题类型（如：Bug、代码风格、性能、安全隐患）")
    description: str = Field(description="对问题的详细描述")
    suggestion: str = Field(description="具体的修复建议")

class CodeReviewResult(BaseModel):
    score: int = Field(description="代码质量整体评分（0-100分）")
    summary: str = Field(description="代码审查的总体评价与总结")
    issues: List[CodeIssue] = Field(description="发现的具体代码问题列表")

class Location(BaseModel):
    start_line: int = Field(description="问题开始的精确行号（整数）")
    end_line: int = Field(description="问题结束的精确行号（整数）。如果是单行问题，则与 start_line 相同。")