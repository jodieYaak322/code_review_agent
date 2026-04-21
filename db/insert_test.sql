-- 1. 插入测试样例：张量对齐审计 (对应 paper_id: p001, chunk_id: 001)
INSERT INTO paper_sections (paper_id, section_name, chunk_id, content)
VALUES (
    'p001', 
    'code', 
    '001', 
    '1 def forward(x):
2 |     weights = torch.randn(256, 128)
3 |     out = torch.matmul(x, weights)
4 |     return out'
);

-- 2. 插入测试样例：除零风险检测 (对应 paper_id: p002, chunk_id: 002)
INSERT INTO paper_sections (paper_id, section_name, chunk_id, content)
VALUES (
    'p002', 
    'code', 
    '002', 
    '1 def compute_loss(score, target):
2 |     #计算权重归一化
3 |     diff = score - target
4 |     norm_diff = diff / diff.sum()
5 |     return norm_diff.abs().mean()'
);

-- 3. 插入测试样例：语义冲突识别 (对应 paper_id: p003, chunk_id: 003)
INSERT INTO paper_sections (paper_id, section_name, chunk_id, content)
VALUES (
    'p003', 
    'code', 
    '003', 
    '1 #使用 Adam 优化器进行参数更新
2 | optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
3 | #将学习率设置为0.1
4 | scheduler = StepLR(optimizer, step_size=10, gamma=0.5)'
);

-- 4. 插入测试样例：语法与变量初始化审计 (对应 paper_id: p004, chunk_id: 004)
INSERT INTO paper_sections (paper_id, section_name, chunk_id, content)
VALUES (
    'p004', 
    'code', 
    '004', 
    '1 def run_iteration(data):
2 |     for i in range(MAX_ITER):
3 |         total_dist += calculate_dist(data[i])
4 |     return total_dist'
);