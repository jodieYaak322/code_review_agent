# README

## 简介

本项目是**软件工程硕士论文质量评价大模型**的核心子系统之一（代码审计组）。 针对传统人工论文代码评审效率低、难以发现深层逻辑缺陷等问题，本系统基于 **FastAPI** 和 **CrewAI (DeepSeek LLM)** 构建了一个自动化代码审计智能体。

目前系统已跑通核心闭环：能够从中枢组（Orchestrator）接收标准 JSON 请求，自动连接 PostgreSQL 提取对应代码切片，从**语法规范、算法逻辑、张量对齐、注释匹配**以及**性能隐患**五个维度进行深度审查，并强制返回结构化（带精确行号）的 JSON 结果。

**附加功能：**

1.可以获取DB中专家评语对自身评价体系进行纠正。

2.由于中枢组提供数据中暂时未包含代码模块，因此无法从中枢组统一调用测试，我们提供三种检验方法：

a.自己搭建本地数据库，运用我们提供的测试数据初始化，运行FastAPI服务进行审查。

b.如果使用校园网（与运行代码审计组测试数据库的pc在同一局域网内），可以直接在电脑上调用主机结构进行审查。

c.直接通过fastAPI提供的Swagger UI, POST 我们提供的测试数据json文件进行审查。

## 核心特性

✅ **异步高并发 API**：基于 FastAPI 提供 `/api/review` 标准接口，支持跨域与局域网调用。

✅ **数据库联动查询**：通过 `paper_id` 和 `chunk_id` 精准提取存储在 PostgreSQL 中的切片代码。

✅ **多维深度审计**：成功支持检测：除零崩溃风险、张量维度不匹配（Tensor Shape Mismatch）、注释与实际逻辑冲突、变量未初始化等深层错误。

✅ **精准行列定位**：预处理模块自动注入行号，引导大模型输出精确的 `location`（例如："第 4 行：..."），完美支持前端高亮跳转。

✅ **强结构化输出**：基于 Pydantic V2 强制约束模型输出格式，杜绝大模型幻觉和 JSON 解析失败。

## 环境依赖

**Python**: `3.10.x`

**数据库**: PostgreSQL (推荐使用 Docker 快速部署)

**大模型驱动**: DeepSeek-Chat (通过火山引擎 API 接入)

## 部署指南

如果你是这套系统的**部署者（Host）**，请严格按照以下步骤在你的电脑上初始化项目与测试数据。

**1.克隆代码与安装环境**

```
# 克隆仓库并进入目录
git clone <你的仓库地址>
cd <你的项目目录>

# 推荐创建虚拟环境并激活
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装所需依赖
pip install -r requirements.txt
```

**2.配置环境变量**

在项目根目录下创建一个 `.env` 文件，用于存放大模型 API Key 和数据库凭据,推荐格式如下：

```
# .env
OPENAI_API_KEY=""

OPENAI_BASE_URL=""

MODEL_NAME=""
```

最好使用自己的大模型API。如果没有，项目包中已经包含.env文件，不必自己配置。

**3.初始化本地 PostgreSQL 数据库与测试数据**（a检验方法，b检验方法跳到3.4）

为了能让系统查到代码进行审查，我们需要建立数据库并注入 4 个维度的极端情况测试用例。

3.1 启动 PostgreSQL 容器 (推荐使用 Docker)

```
docker run --name my-postgres -e POSTGRES_USER=guest -e POSTGRES_PASSWORD=12345678 -e POSTGRES_DB=postgres -p 5432:5432 -d postgres
```

3.2 创建表与插入测试数据

连接数据库后，执行以下 SQL 语句：

```
-- 创建论文切片内容表
CREATE TABLE paper_sections (
    id SERIAL PRIMARY KEY,
    paper_id VARCHAR(50) NOT NULL,
    section_name VARCHAR(50) NOT NULL,
    chunk_id VARCHAR(50) NOT NULL,
    content TEXT NOT NULL
);

-- 插入测试样例 1：张量对齐错误
INSERT INTO paper_sections (paper_id, section_name, chunk_id, content) VALUES ('p001', 'code', '001', 'def forward(x):
    weights = torch.randn(256, 128)
    out = torch.matmul(x, weights)
    return out');

-- 插入测试样例 2：除零风险
INSERT INTO paper_sections (paper_id, section_name, chunk_id, content) VALUES ('p002', 'code', '002', 'def compute_loss(score, target):
    diff = score - target
    norm_diff = diff / diff.sum()
    return norm_diff.abs().mean()');

-- 插入测试样例 3：语义冲突识别
INSERT INTO paper_sections (paper_id, section_name, chunk_id, content) VALUES ('p003', 'code', '003', '#使用 Adam 优化器进行参数更新
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
#将学习率设置为0.1
scheduler = StepLR(optimizer, step_size=10, gamma=0.5)');

-- 插入测试样例 4：语法与变量未初始化
INSERT INTO paper_sections (paper_id, section_name, chunk_id, content) VALUES ('p004', 'code', '004', 'def run_iteration(data):
    for i in range(MAX_ITER):
        total_dist += calculate_dist(data[i])
    return total_dist');
```

3.3 启动后端服务

在项目根目录下运行 FastAPI 服务。

```
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

看到 `Application startup complete.` 说明服务已成功启动。

3.4 访问交互式测试文档 (Swagger UI)

在浏览器中，访问Swagger UI 接口文档：

```
http://<主机IP地址>:8000/docs
```

！：如果数据库运行在本地，那么IP地址用127.0.0.1；如果想访问我们的数据库，IP用192.168.3.4。（但是如果我们换局域网了IP可能会变）在页面中展开 `POST /api/review` 接口，点击右上角的 **"Try it out"**。在 Request body 中粘贴以下测试 JSON，执行 **"Execute"**。

接口信息：

路径：POST/api/review

方法：POST

功能：提交代码片段给大模型审查

请求格式：

由于测试数据中没有代码，所以我们规定了代码具体怎么划分：假设paper_id下的code分区中，给每一段代码一个chunk_id，格式如 chunk_seq_001。

测试JSON格式如下：

```
{
  "request_id": "",
  "metadata": {
    "paper_id": "",
    "paper_title": "",
    "chunk_id": ""
  },
  "payload": {}, 
  "config": {}
}
```

具体实例如下：

```
{
  "request_id": "test_remote_002",
  "metadata": {
    "paper_id": "p002",
    "paper_title": "强化学习稳定性优化",
    "chunk_id": "002"
  },
  "payload": {
    "context_before": "损失函数定义"
  },
  "config": {
    "temperature": 0.0
  }
}
```

响应格式如下：

```
{
  "request_id": "string",
  "agent_info": {
    "name": "Code_Review_Agent",
    "version": "v1.0"
  },
  "result": {
    "score": 0,
    "audit_level": "string",
    "comment": "string",
    "suggestion": "string",
    "tags": [
      "string"
    ],
    "location": "string"
  },
  "usage": {
    "tokens": 0,
    "latency_ms": 0
  }
}
```
