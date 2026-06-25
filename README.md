# RestaurantOps Agent

RestaurantOps Agent is an AI-powered catering operations demo. It generates multi-day menu plans from user constraints, checks budget and inventory, creates procurement lists, supports human approval, and exports a Markdown report.

This project is designed as a resume-ready full-stack AI Agent project for a computer science student. It is not a simple chatbot: the Agent executes a structured LangGraph workflow, calls typed tools, uses database-backed demo data, persists plans in SQLite, exposes FastAPI endpoints, and provides a Streamlit demo UI.

## Features

- Generate catering menu plans from people count, days, budget, dietary restrictions, and preferences.
- Use LangGraph `StateGraph` to orchestrate parsing, menu planning, budget checks, inventory checks, procurement generation, human review, and finalization.
- Store dishes, ingredients, suppliers, menu plans, and procurement orders with SQLAlchemy and SQLite.
- Pass database snapshots for dishes, inventory, and suppliers into Agent tools during API plan generation.
- Expose FastAPI endpoints with OpenAPI docs.
- Provide a Streamlit demo for project presentation.
- Include unit tests and API tests.
- Provide Docker and Docker Compose for local deployment.

## Architecture

```mermaid
flowchart LR
    U[User] --> S[Streamlit Demo]
    S --> A[FastAPI]
    A --> DB[(SQLite)]
    A --> G[LangGraph Agent]
    DB --> A
    G --> T[Typed Agent Tools]
    T --> G
    G --> A

    subgraph Agent Workflow
        P[parse_user_request] --> M[plan_menu]
        M --> B[check_budget]
        B --> I[check_inventory]
        I --> R[generate_procurement]
        R --> C{Need review?}
        C -->|yes| H[human_review]
        C -->|no| F[finalize_plan]
        H --> F
    end
```

## Tech Stack

- Backend: Python, FastAPI, Pydantic
- Agent workflow: LangGraph
- Database: SQLite, SQLAlchemy
- Frontend demo: Streamlit
- Testing: pytest, FastAPI TestClient
- Formatting and linting: Ruff
- Deployment: Docker, Docker Compose

## Project Structure

```text
.
|-- backend/
|   `-- app/
|       |-- agent/          # LangGraph state, nodes, graph, tools, CLI demo
|       |-- api/            # FastAPI routers
|       |-- core/           # config and database setup
|       |-- db/             # database init and mock seed data
|       |-- models/         # SQLAlchemy models
|       |-- schemas/        # Pydantic schemas
|       `-- main.py         # FastAPI app
|-- frontend/
|   `-- streamlit_app.py
|-- tests/
|-- docs/
|-- Dockerfile
|-- docker-compose.yml
|-- pyproject.toml
`-- requirements.txt
```

## Local Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Initialize the database with mock data:

```bash
python -m backend.app.db.init_db
```

Run the FastAPI backend:

```bash
uvicorn backend.app.main:app --reload
```

Run the Streamlit frontend:

```bash
streamlit run frontend/streamlit_app.py
```

Open:

- FastAPI docs: `http://localhost:8000/docs`
- Streamlit demo: `http://localhost:8501`

## Docker Run

```bash
docker compose up --build
```

Open:

- Backend: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Frontend: `http://localhost:8501`

## API Examples

Generate a plan:

```bash
curl -X POST http://localhost:8000/api/plans/generate \
  -H "Content-Type: application/json" \
  -d "{\"people_count\":4,\"days\":1,\"budget\":160,\"dietary_restrictions\":[],\"tags\":[\"high_protein\"]}"
```

View a plan:

```bash
curl http://localhost:8000/api/plans/1
```

Approve a plan:

```bash
curl -X POST http://localhost:8000/api/plans/1/approve
```

View dishes:

```bash
curl http://localhost:8000/api/dishes
```

## Demo Scenario

Use the Streamlit form:

- People count: `4`
- Days: `1`
- Per-person daily budget: `40`
- Dietary restrictions: empty
- Preferences: `high_protein`

Expected result:

- The Agent generates a high-protein menu.
- The budget tab shows total cost and per-person cost.
- The inventory tab shows whether ingredients are sufficient.
- The procurement tab shows purchase items if inventory is short.
- If budget or inventory risk exists, the review tab shows an approval button.
- The export tab provides a Markdown report download.

## Tests and Formatting

Run tests:

```bash
pytest
```

Run Ruff lint:

```bash
ruff check .
```

Format code:

```bash
ruff format .
```

## Engineering Highlights

- LangGraph state machine with conditional branching and human-in-the-loop review.
- Tool-based Agent design: dish search, budget calculation, inventory check, procurement generation, nutrition check, and Markdown export.
- FastAPI passes database-backed dish, inventory, and supplier snapshots into the Agent so tools operate on persisted demo data instead of isolated constants.
- SQLAlchemy models for dish library, ingredients, suppliers, menu plans, and procurement orders.
- FastAPI interfaces with Pydantic validation and generated OpenAPI docs.
- Streamlit demo suitable for interviews and project presentation.
- Dockerized backend and frontend with persistent SQLite storage.

---

# RestaurantOps Agent 中文说明

RestaurantOps Agent 是一个餐饮智能运营 Agent Demo。项目可以根据用户输入的人数、天数、预算、忌口和偏好生成多天菜单计划，并自动完成预算检查、库存检查、采购清单生成、人工确认和 Markdown 报告导出。

这个项目适合作为应届生简历项目展示。它不是简单聊天机器人，而是一个具备明确业务流程的 AI Agent 系统：使用 LangGraph 编排工作流，调用结构化工具函数，使用 SQLite 持久化菜单计划和采购单，通过 FastAPI 提供接口，并使用 Streamlit 做前端演示。

## 功能特性

- 根据人数、天数、预算、忌口和偏好生成餐饮菜单计划。
- 使用 LangGraph `StateGraph` 编排需求解析、菜单生成、预算检查、库存检查、采购清单生成、人工确认和最终导出流程。
- 使用 SQLAlchemy + SQLite 管理菜品、食材、供应商、菜单计划和采购单。
- FastAPI 在生成计划时，会把数据库中的菜品、库存和供应商报价快照传入 Agent 工具。
- 提供 FastAPI 接口和自动生成的 OpenAPI 文档。
- 提供 Streamlit 前端页面，适合项目演示和面试展示。
- 使用 pytest 覆盖工具函数、Agent 工作流、数据库和 API。
- 提供 Dockerfile 和 Docker Compose，方便本地部署。

## 架构图

```mermaid
flowchart LR
    U[用户] --> S[Streamlit 前端]
    S --> A[FastAPI 后端]
    A --> DB[(SQLite 数据库)]
    A --> G[LangGraph Agent]
    DB --> A
    G --> T[结构化工具函数]
    T --> G
    G --> A

    subgraph Agent 工作流
        P[parse_user_request] --> M[plan_menu]
        M --> B[check_budget]
        B --> I[check_inventory]
        I --> R[generate_procurement]
        R --> C{是否需要人工确认}
        C -->|是| H[human_review]
        C -->|否| F[finalize_plan]
        H --> F
    end
```

## 技术栈

- 后端：Python、FastAPI、Pydantic
- Agent 编排：LangGraph
- 数据库：SQLite、SQLAlchemy
- 前端 Demo：Streamlit
- 测试：pytest、FastAPI TestClient
- 格式化和静态检查：Ruff
- 部署：Docker、Docker Compose

## 项目结构

```text
.
|-- backend/
|   `-- app/
|       |-- agent/          # LangGraph 状态、节点、工作流、工具函数、CLI demo
|       |-- api/            # FastAPI 路由
|       |-- core/           # 配置和数据库初始化
|       |-- db/             # 数据库初始化脚本和 mock 数据
|       |-- models/         # SQLAlchemy 数据模型
|       |-- schemas/        # Pydantic 请求和响应模型
|       `-- main.py         # FastAPI 应用入口
|-- frontend/
|   `-- streamlit_app.py
|-- tests/
|-- docs/
|-- Dockerfile
|-- docker-compose.yml
|-- pyproject.toml
`-- requirements.txt
```

## 本地运行方式

创建虚拟环境：

```bash
python -m venv .venv
```

Windows PowerShell 激活虚拟环境：

```powershell
.\.venv\Scripts\Activate.ps1
```

安装依赖：

```bash
pip install -r requirements.txt
```

初始化数据库和 mock 数据：

```bash
python -m backend.app.db.init_db
```

启动 FastAPI 后端：

```bash
uvicorn backend.app.main:app --reload
```

启动 Streamlit 前端：

```bash
streamlit run frontend/streamlit_app.py
```

访问地址：

- FastAPI 文档：`http://localhost:8000/docs`
- Streamlit 前端：`http://localhost:8501`

## Docker 运行方式

```bash
docker compose up --build
```

访问地址：

- 后端服务：`http://localhost:8000`
- API 文档：`http://localhost:8000/docs`
- 前端页面：`http://localhost:8501`

## API 示例

生成菜单计划：

```bash
curl -X POST http://localhost:8000/api/plans/generate \
  -H "Content-Type: application/json" \
  -d "{\"people_count\":4,\"days\":1,\"budget\":160,\"dietary_restrictions\":[],\"tags\":[\"high_protein\"]}"
```

查看菜单计划：

```bash
curl http://localhost:8000/api/plans/1
```

人工确认菜单计划：

```bash
curl -X POST http://localhost:8000/api/plans/1/approve
```

查看菜品库：

```bash
curl http://localhost:8000/api/dishes
```

## 演示案例

在 Streamlit 页面输入：

- 人数：`4`
- 天数：`1`
- 人均每日预算：`40`
- 忌口：空
- 偏好：`high_protein`

预期效果：

- Agent 生成一份高蛋白菜单计划。
- 预算页展示总价和人均价格。
- 库存页展示当前库存是否满足菜单需求。
- 采购页在库存不足时展示采购清单。
- 如果预算超标或库存不足，人工确认页会展示确认按钮。
- 导出页支持下载 Markdown 报告。

## 测试和格式化

运行测试：

```bash
pytest
```

运行 Ruff 检查：

```bash
ruff check .
```

格式化代码：

```bash
ruff format .
```

## 工程亮点

- 使用 LangGraph 构建带条件分支的 Agent 状态机，并支持 human-in-the-loop 人工确认。
- 将 Agent 拆分为多个工具函数，包括菜品筛选、预算计算、库存检查、采购清单生成、营养检查和 Markdown 导出。
- FastAPI 会将数据库中的菜品、库存和供应商报价快照传入 Agent，使工具调用基于持久化数据，而不是完全写死。
- 使用 SQLAlchemy 建模菜品库、食材库存、供应商、菜单计划和采购单。
- 使用 Pydantic 定义 API 和工具函数的输入输出结构。
- 使用 pytest 覆盖 Agent 工作流、工具函数、数据库和 API。
- 提供 Streamlit 前端和 Docker Compose 部署配置，方便面试演示。
