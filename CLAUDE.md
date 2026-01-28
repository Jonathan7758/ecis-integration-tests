# ECIS 集成测试 - Claude 开发指南

## 快速状态

| 项目 | 值 |
|------|-----|
| **当前阶段** | Task 11 - 集成测试 |
| **进度** | 100% ✅ |
| **最后更新** | 2026-01-28 |

## 项目结构

```
ecis-integration-tests/
├── docker-compose.yaml      # 测试环境
├── pyproject.toml           # 项目配置
├── requirements.txt         # 依赖
├── src/
│   ├── clients/             # API 客户端
│   │   ├── base.py          # 基类
│   │   ├── orchestrator.py  # 编排器客户端
│   │   └── federation.py    # 联邦网关客户端
│   ├── utils/
│   │   └── waiters.py       # 等待工具
│   └── fixtures/
│       └── clients.py       # pytest fixtures
├── tests/
│   ├── conftest.py          # pytest 配置
│   ├── connectivity/        # 连通性测试
│   │   └── test_health.py   # CON-001 ~ CON-005
│   ├── scenarios/           # 场景测试
│   │   ├── test_cleaning_workflow.py   # CLN-001 ~ CLN-006
│   │   ├── test_approval_workflow.py   # APR-001 ~ APR-004
│   │   ├── test_multi_robot.py         # MUL-001 ~ MUL-003
│   │   └── test_error_handling.py      # ERR-001 ~ ERR-003
│   └── performance/         # 性能测试
│       └── test_performance.py         # PRF-001 ~ PRF-004
└── venv/                    # 虚拟环境
```

## 测试用例统计

| 类别 | 测试数 | 说明 |
|------|--------|------|
| 连通性测试 (CON) | 9 | 健康检查、服务发现 |
| 清洁工作流 (CLN) | 7 | 单区域、跨楼层、低电量 |
| 审批工作流 (APR) | 6 | 审批流程、人机协作 |
| 多机器人 (MUL) | 5 | 并发任务、资源冲突 |
| 错误处理 (ERR) | 9 | 故障恢复、网络问题 |
| 性能测试 (PRF) | 6 | 延迟、并发、吞吐量 |
| **总计** | **42** | |

## 常用命令

```bash
cd /root/projects/ecis/ecis-integration-tests
source venv/bin/activate

# 收集测试
pytest tests/ --collect-only

# 运行所有测试
pytest tests/ -v

# 运行连通性测试
pytest tests/connectivity/ -v

# 运行场景测试
pytest tests/scenarios/ -v

# 运行性能测试
pytest tests/performance/ -v -m performance

# 生成 HTML 报告
pytest tests/ -v --html=reports/report.html
```

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| FEDERATION_URL | http://localhost:8100 | Federation Gateway |
| ORCHESTRATOR_URL | http://localhost:8200 | Orchestrator |
| SERVICE_ROBOT_URL | http://localhost:8300 | Service Robot |
| PROPERTY_FACILITY_URL | http://localhost:8400 | Property Facility |
| HUMAN_AGENT_URL | http://localhost:8500 | Human Agent |

## 测试环境启动

```bash
# 启动所有服务
docker-compose up -d

# 等待服务就绪
docker-compose ps

# 运行测试
source venv/bin/activate
pytest tests/ -v
```
