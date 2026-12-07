# 🤖 SQL Analyst Agent

An AI-powered data analyst that allows users to interact with databases and datasets using natural language. Built using LangGraph, Groq, PostgreSQL, and Streamlit.

Instead of manually writing SQL queries, users can ask questions in plain English and let the agent handle the analysis.

## 🚀 Overview

SQL Analyst Agent is an agentic AI application designed to simplify data analysis.

The application uses a LangGraph-based workflow to route user requests to the appropriate agent:

- **SQL Analyst Agent:** Converts natural language questions into SQL queries and retrieves information from a PostgreSQL database.
- **ETL Analyst Agent:** Extracts data from APIs and performs controlled transformations on supported datasets.
- **Data Agent Router:** Determines whether a user request should be handled by the SQL or ETL agent.

The SQL agent connects to a cloud-hosted Neon PostgreSQL database using a dedicated read-only database role.

## ✨ Features

- Natural Language to SQL
- AI-powered database analysis
- LangGraph-based agent routing
- Groq LLM integration
- Cloud PostgreSQL connectivity using Neon
- Read-only database access for SQL analysis
- Database schema understanding
- API data extraction
- Dataset transformation
- CSV, JSON, and Parquet file support for transformations
- Interactive Streamlit interface
- Environment-based configuration

## 🏗️ Architecture

```text
              User
               |
               v
        Streamlit Interface
               |
               v
        LangGraph Data Agent
               |
               v
         Agent Router
          /        \
         /          \
        v            v
 SQL Analyst      ETL Analyst
     Agent            Agent
       |                |
       v                v
 Neon PostgreSQL    API / Dataset
 Read-Only Access   Extraction
       |                |
       v                v
 SQL Results       Transformations
       \                /
        \              /
         v            v
       Analysis Results
               |
               v
         Streamlit UI
```

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| LLM Provider | Groq |
| LLM Models | GPT-OSS-20B, GPT-OSS-120B |
| Agent Framework | LangGraph |
| LLM Integration | LangChain |
| Database | PostgreSQL |
| Cloud Database | Neon |
| Database Connectivity | Psycopg2 |
| Data Processing | Pandas |
| Frontend | Streamlit |
| API Extraction | Requests |
| Configuration | Python dotenv |

## 🗄️ Database

The project uses a cloud-hosted Neon PostgreSQL database.

The database contains the following tables:

- `users`
- `vehicles`
- `rides`
- `payments`
- `ratings`

A dedicated read-only database role is used by the SQL Analyst Agent to restrict database modification privileges.

## 💡 Example Questions

Users can ask questions such as:

```text
How many rides are there in the database?
```

```text
What is the total revenue generated?
```

```text
Show me the number of rides by vehicle type.
```

```text
Which payment status occurs most frequently?
```

```text
Load the dataset and filter rows where the payment status is completed.
```

The appropriate agent processes the request and returns the result through the Streamlit interface.

## 📂 Project Structure

```text
SQL_ANALYST_AGENT/
│
├── agents/
│   ├── data_agent.py
│   ├── sql_analyst.py
│   └── etl_analyst.py
│
├── utils/
│   ├── database.py
│   └── etl_tools.py
│
├── models/
│   └── schema.py
│
├── app.py
├── feed_db.py
├── pyproject.toml
├── uv.lock
├── .env
└── README.md
```

*Note: The structure above is illustrative and may need adjustment to match the current repository.*

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/shivams-code/sql_analyst_agent.git
```

```bash
cd sql_analyst_agent
```

### 2. Install Dependencies

Install [uv](https://docs.astral.sh/uv/) if it is not already installed.

```bash
uv sync
```

### 3. Configure Environment Variables

Create a `.env` file in the project root.

Configure the required environment variables for:

- Groq API access
- Neon PostgreSQL connection
- Database credentials

Never commit your `.env` file or expose API keys and database credentials publicly.

### 4. Run the Application

```bash
uv run streamlit run app.py
```

The application will be available locally at:

```text
http://localhost:8501
```

## 🔐 Security Considerations

The project incorporates security measures intended to reduce the risk of unauthorized database access:

- Dedicated read-only PostgreSQL role for the SQL Analyst Agent
- Environment-based configuration for credentials
- Restricted ETL transformation operations instead of unrestricted Python execution
- Separation of database access credentials from application logic

Security controls should be reviewed and tested before using the application with sensitive or production data.

## 🎯 Project Objective

The goal of this project is to explore how agentic AI systems can simplify data analysis by combining:

- Large Language Models
- Natural Language Processing
- SQL query generation
- Database connectivity
- Agent orchestration
- ETL workflows

This project demonstrates the development of an AI-powered data analyst capable of handling both database-oriented queries and dataset processing tasks.

## 🔮 Future Improvements

- Deploy the application using Streamlit Community Cloud
- Improve SQL validation and query safety
- Add more data visualization capabilities
- Enhance ETL workflow capabilities
- Improve error handling
- Add support for more databases
- Improve conversational context handling

## 👨‍💻 Author

**Shivam Sharma**

M.Tech Artificial Intelligence | AI/ML Enthusiast | Software Developer

GitHub: [shivams-code](https://github.com/shivams-code)
