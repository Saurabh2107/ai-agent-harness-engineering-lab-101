# AI Agent Harness Engineering Lab

A hands-on Python project demonstrating how to build a **ReAct-based AI agent using LangGraph and a configuration-driven application harness**.

This project explores the relationship between an LLM, agent orchestration, tools, execution controls, configuration, and application-level policies.

The implementation uses **Python, LangGraph, LangChain, OpenAI, and TOML** to build an Enterprise Sales Intelligence Agent.

## 1. Project Overview

An LLM by itself does not provide a complete production-ready agent application.

An application needs additional components to manage:

- Model configuration and API credentials
- Agent execution and orchestration
- Tool registration and execution
- Tool access policies
- Conversation context
- Execution limits
- Error handling
- Testing and evaluation

This project demonstrates how these components can be organized into an application-level harness.

### Conceptual Architecture

```text
                 USER
                   |
                   v
              main.py
                   |
                   v
          HARNESS RUNTIME
                   |
          +--------+--------+
          |        |        |
          v        v        v
       Config   Context   Policies
       Loader   Builder   Engine
          |        |        |
          +--------+--------+
                   |
                   v
             LANGGRAPH
              AGENT
                   |
                   v
             OPENAI LLM
                   |
             Tool Decision
                   |
          +--------+--------+
          |                 |
          v                 v
      Tool Registry    Final Response
          |
          v
      Sales Tools
          |
          v
      Tool Results
          |
          +-------> Agent
```

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| OpenAI API | LLM inference |
| LangChain | Model and tool integration |
| LangGraph | Agent workflow orchestration |
| TOML | Harness configuration |
| python-dotenv | Environment variable management |
| Pytest | Unit testing |

## 3. Repository Structure

```text
AI-HARNESS-LAB-TOML/
│
├── agent/
│   ├── __init__.py
│   ├── graph.py
│   ├── state.py
│   └── prompts.py
│
├── evaluations/
│   ├── __init__.py
│   ├── test_cases.py
│   └── test_tools.py
│
├── harness/
│   ├── __init__.py
│   ├── loader.py
│   ├── context.py
│   ├── policy_engine.py
│   └── runtime.py
│
├── tools/
│   ├── __init__.py
│   ├── registry.py
│   └── sales_tools.py
│
├── .env
├── .env.example
├── .gitignore
├── harness.toml
├── main.py
└── requirements.txt
```

## 4. Understanding the Codebase

The codebase is divided into four major logical components:

1. Agent
2. Harness
3. Tools
4. Evaluations

### A. Agent Layer

The `agent/` directory contains the actual agent logic and LangGraph workflow.

**`agent/state.py`**

Defines the state shared across nodes in the agent workflow.

The state contains:

- `messages`: Conversation history, including user messages, AI responses, and tool results.
- `llm_calls`: Tracks the number of LLM calls made during execution.

The `add_messages` reducer allows LangGraph to append messages to the existing state.

**`agent/prompts.py`**

Contains the system prompt that defines the agent's role, responsibilities, tool usage expectations, and response behavior.

**`agent/graph.py`**

Defines the ReAct-style agent workflow using LangGraph.

Responsibilities:

- Initializes the OpenAI chat model.
- Explicitly passes the API key to the model client.
- Binds permitted tools to the LLM.
- Defines the agent node.
- Defines the tool execution node.
- Implements conditional routing.
- Controls the maximum number of LLM reasoning iterations.
- Compiles the LangGraph workflow.

The graph follows this execution pattern:

```text
START
  |
  v
AGENT
  |
  v
Tool required?
  |
  +---- No ----> END
  |
  +---- Yes ---> Check iteration limit
                   |
                   +---- Limit reached ---> END
                   |
                   +---- Within limit ----> TOOLS
                                                |
                                                v
                                              AGENT
```

The agent can repeatedly invoke tools and receive their results until it produces a final response or reaches the configured execution limit.

### B. Harness Layer

The `harness/` directory contains application-level controls surrounding the agent.

Unlike the LangGraph workflow, which orchestrates agent nodes, the harness manages configuration, context initialization, tool policies, and application execution.

**`harness/loader.py`**

Loads and validates the harness configuration.

Responsibilities:

- Identifies the project root.
- Loads environment variables from `.env`.
- Reads `harness.toml`.
- Validates required configuration sections.
- Checks essential configuration values.
- Makes the OpenAI API key available to the runtime.

**`harness/context.py`**

Creates the initial agent context.

It initializes:

- System message
- User message
- LLM call counter

The current implementation supports request-level context only. It does not implement persistent memory or cross-session conversation storage.

**`harness/policy_engine.py`**

Implements a basic tool allow-list policy.

It reads the permitted tool names from `harness.toml`, validates them against the registered tools, and returns only the permitted tools.

This ensures that the agent graph receives the tools approved by the application configuration.

**`harness/runtime.py`**

Acts as the execution bridge between the application and the agent.

Its responsibilities are:

1. Obtain permitted tools from the policy engine.
2. Build the LangGraph agent.
3. Construct the initial context.
4. Apply the graph recursion limit.
5. Execute the graph.
6. Extract and return the final response.

### C. Tools Layer

The `tools/` directory contains the business functions exposed to the LLM.

**`tools/sales_tools.py`**

Implements three business tools using LangChain's `@tool` decorator.

| Tool | Description |
|---|---|
| `get_sales` | Retrieves sales for a given region |
| `calculate_difference` | Calculates absolute sales difference between two regions |
| `calculate_percentage_difference` | Calculates percentage difference using Region B as the baseline |

Sample dataset:

| Region | Sales |
|---|---:|
| A | 15,000 |
| B | 10,000 |
| C | 18,000 |

Percentage difference formula:

```text
((Sales A - Sales B) / Sales B) * 100
```

**`tools/registry.py`**

Centralizes tool registration.

It maintains:

- `SALES_TOOLS`: List of available business tools.
- `TOOL_REGISTRY`: Dictionary mapping tool names to their implementations.

The registry also checks for duplicate tool names.

### D. Evaluation Layer

The `evaluations/` directory contains test cases and unit tests.

**`evaluations/test_cases.py`**

Contains example agent questions and expected outcomes.

These are reference test cases for future agent-level evaluation.

**`evaluations/test_tools.py`**

Contains Pytest unit tests for the business tools.

It validates:

- Sales retrieval
- Case-insensitive region lookup
- Absolute difference calculation
- Percentage difference calculation
- Invalid region handling

The current tests validate the tools independently; they do not evaluate the complete LLM agent.

## 5. Understanding harness.toml

One of the central concepts explored in this project is configuration-driven harness engineering.

Instead of hardcoding all agent settings in Python, we define them in a TOML configuration file.

Example:

```toml
[agent]
name = "enterprise_sales_analyst"
description = "Enterprise Sales Intelligence Agent"
model = "gpt-4.1-mini"
temperature = 0.0
max_iterations = 5

[runtime]
recursion_limit = 25

[tools]
allowed_tools = [
    "get_sales",
    "calculate_difference",
    "calculate_percentage_difference"
]

[security]
tool_allowlist_enabled = true
```

The configuration controls:

| Configuration | Purpose |
|---|---|
| `agent.name` | Agent identifier |
| `agent.model` | LLM model selection |
| `agent.temperature` | Model generation temperature |
| `agent.max_iterations` | Maximum LLM reasoning calls |
| `runtime.recursion_limit` | LangGraph execution limit |
| `tools.allowed_tools` | Permitted tool names |
| `security.tool_allowlist_enabled` | Enables or disables the allow-list check |

**Important:** TOML is a configuration format, not an execution engine. The Python modules interpret and enforce the configuration.

## 6. Application Execution Flow

When a user submits a question, the following sequence takes place.

**Step 1: Application initialization**

`main.py` calls `load_harness_config()`.

**Step 2: Configuration loading**

`harness/loader.py` loads the `.env` file and `harness.toml`.

**Step 3: Policy enforcement**

`harness/policy_engine.py` checks which tools are permitted.

**Step 4: Graph construction**

`harness/runtime.py` passes the configuration and permitted tools to `agent/graph.py`.

**Step 5: Context initialization**

`harness/context.py` creates the initial message state.

**Step 6: Agent execution**

LangGraph invokes the LLM.

The LLM decides whether to answer directly or request one of the available tools.

**Step 7: Tool execution**

LangGraph's `ToolNode` executes the requested Python function.

**Step 8: Reasoning and response**

The tool result is returned to the agent, which can use it to formulate the final response.

**Step 9: Application response**

The runtime extracts the final message and returns it to `main.py`.

## 7. Setup and Installation

### Prerequisites

- Python 3.11 or later
- OpenAI API key
- Git
- VS Code or another Python IDE

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-agent-harness-engineering-lab.git

cd ai-agent-harness-engineering-lab
```

Replace `YOUR_USERNAME` with your GitHub username.

### Step 2: Create a virtual environment

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Step 4: Configure the API key

Create a `.env` file in the project root.

```env
OPENAI_API_KEY=your_actual_openai_api_key
```

Never commit your actual API key to GitHub.

### Step 5: Run the unit tests

```bash
python -m pytest evaluations/ -v
```

### Step 6: Start the application

```bash
python main.py
```

## 8. Example Queries

Once the application starts, try the following questions:

```text
What are the sales in Region A?
```

```text
Compare sales between Region A and Region B.
```

```text
How much higher are sales in Region C than Region B in percentage terms?
```

```text
Which region has the highest sales?
```

The agent should use the available tools to retrieve or calculate the relevant figures before responding.

## 9. Key Learning Outcomes

This project provides practical exposure to:

- Understanding the difference between an LLM and a complete agent application.
- Building a ReAct-style agent using LangGraph.
- Understanding state management in LangGraph.
- Creating and registering custom tools.
- Implementing conditional routing.
- Separating agent orchestration from application-level harness responsibilities.
- Using TOML for declarative configuration.
- Implementing basic tool allow-list policies.
- Managing API credentials through environment variables.
- Controlling agent execution using iteration and recursion limits.
- Writing unit tests for agent tools.

## 10. Current Limitations and Future Enhancements

This repository is a learning prototype, not a production-ready agent platform.

Potential enhancements include:

- Persistent conversation memory.
- User-level authentication and authorization.
- Tool-level permission checks.
- Structured logging and distributed tracing.
- LLM observability.
- Retry and timeout mechanisms.
- Input and output validation.
- Human-in-the-loop approval for sensitive tool execution.
- Automated agent evaluation.
- Cost and token usage tracking.
- Multi-agent orchestration.
- Guardrails and prompt injection protection.
- External business data integration.

## 11. Project Philosophy

The central idea behind this repository is that building an AI agent involves more than connecting an LLM to a collection of tools.

A reliable agent application needs an execution environment that controls how the model interacts with tools, manages context, enforces application policies, and handles execution.

This repository is an attempt to understand and implement those concepts through hands-on engineering.

---

**Built as part of a practical exploration of AI Agent and Harness Engineering.**
