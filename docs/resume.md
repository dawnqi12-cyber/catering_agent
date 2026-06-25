# Resume Notes

## One-line Project Description

Built a full-stack AI catering operations Agent using FastAPI, LangGraph, SQLAlchemy, SQLite, and Streamlit to generate menu plans, check budgets and inventory, create procurement lists, support human approval, and export Markdown reports.

## Resume Bullet Points

- Designed and implemented a LangGraph-based Agent workflow with structured state management, conditional branching, tool calls, and human-in-the-loop approval.
- Built deterministic Agent tools for dish retrieval, budget calculation, inventory validation, procurement generation, nutrition checking, and report export with Pydantic input/output schemas.
- Connected FastAPI plan generation to database-backed dish, inventory, and supplier snapshots, allowing Agent tools to operate on persisted demo data.
- Developed FastAPI endpoints for plan generation, plan detail, approval, dish library lookup, health checks, and OpenAPI documentation.
- Modeled dishes, ingredients, suppliers, menu plans, and procurement orders with SQLAlchemy and SQLite, including mock seed data for local demos.
- Created a Streamlit demo UI for entering catering requirements, visualizing menu plans, budget details, inventory checks, procurement lists, approval state, and Markdown exports.
- Added pytest coverage for Agent graph flows, tools, database persistence, API behavior, and OpenAPI route generation.
- Containerized the project with Docker and Docker Compose for reproducible local deployment of backend and frontend services.

## Interview Talking Points

- This is not a chatbot wrapper: the Agent follows a business workflow and produces auditable structured outputs.
- LangGraph is used because the process has explicit stages, state transitions, and conditional human review.
- The workflow is deterministic in the MVP so tests are reliable; an LLM can later replace or enhance parsing and menu planning nodes.
- Pydantic schemas make tool input and output contracts explicit, which helps debugging and testing.
- The approval step demonstrates risk control for budget overruns and inventory shortages.

## Suggested GitHub README Highlight

RestaurantOps Agent demonstrates an end-to-end AI Agent engineering workflow: stateful LangGraph orchestration, local tool calling, database persistence, FastAPI APIs, Streamlit frontend, automated tests, and Docker deployment.
