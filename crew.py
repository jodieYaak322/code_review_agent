from crewai import Agent, Task, Crew, Process
from schemas import CodeReviewResult

def add_line_numbers(code_content:str) -> str:
    # 给代码文本的每一行添加行号前缀，例如 '1 | def foo():'
    lines = code_content.splitlines()
    # 动态计算行号对齐的宽度，让代码更整齐
    max_digits = len(str(len(lines)))
    numbered_lines = [
        f"{i + 1:>{max_digits}} | {line}" for i, line in enumerate(lines)
    ]
    return "\n".join(numbered_lines)

def run_code_review(code_content: str) -> dict:
    # 预处理：生成带行号的代码
    numbered_code = add_line_numbers(code_content)

    # 1. 定义审查智能体
    reviewer_agent = Agent(
        role='资深代码审查员 (Senior Code Reviewer)',
        goal='全面审查提供的代码，找出潜在的 Bug、不符合最佳实践的地方、安全漏洞以及性能瓶颈。',
        backstory='你是一位拥有多年经验的顶级软件工程师，专注于代码质量审查。你一丝不苟，追求编写整洁、可维护和安全的代码。',
        verbose=True,
        allow_delegation=False
    )

    # 2. 定义审查任务
    review_task = Task(
        description=(
            f"请审查以下代码文件内容：\n\n"
            f"```\n{code_content}\n```\n\n"
            f"深入分析代码，找出所有的 Bug、风格问题、性能瓶颈或安全缺陷。"
            f"提供综合评分、总结以及具体的问题列表。"
        ),
        expected_output="一份结构化的 JSON 格式的代码审查报告，包含评分、总结和问题列表。",
        output_json=CodeReviewResult, # 核心：强制输出为符合 Pydantic 模型的 JSON 字典
        agent=reviewer_agent
    )

    # 3. 组建 Crew 并执行
    crew = Crew(
        agents=[reviewer_agent],
        tasks=[review_task],
        process=Process.sequential,
        verbose=True
    )

    result = crew.kickoff()
    
    # 返回结构化的 JSON 字典
    return result.json_dict

