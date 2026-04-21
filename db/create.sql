-- 创建论文切片内容表
CREATE TABLE paper_sections (
    id SERIAL PRIMARY KEY,            -- 自增主键
    paper_id VARCHAR(50) NOT NULL,    -- 论文ID
    section_name VARCHAR(50) NOT NULL,-- 章节名 (我们代码里写死了 "code")
    chunk_id VARCHAR(50) NOT NULL,    -- 切片ID
    content TEXT NOT NULL,            -- 代码片段原文
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 为了加快查询速度，建议给这三个经常用于 WHERE 查询的字段加上联合索引
CREATE INDEX idx_paper_chunk ON paper_sections(paper_id, section_name, chunk_id);