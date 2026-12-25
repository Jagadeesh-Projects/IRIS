\# IRIS — Personal Desktop AI Assistant



\*\*IRIS\*\* is a local-first personal desktop AI assistant built with Python, PySide6, and Ollama. It combines conversational AI, modular agents, persistent memory, tool execution, and document-based Retrieval-Augmented Generation (RAG) in a desktop application.



\## Features



\- \*\*Local LLM Integration:\*\* Run AI conversations locally through Ollama.

\- \*\*Multi-Agent Architecture:\*\* Specialized agents for conversation, memory, research, tasks, and system operations.

\- \*\*Persistent Conversations:\*\* Store and manage chat history using SQLite.

\- \*\*Memory Management:\*\* Short-term and long-term memory capabilities.

\- \*\*Tool Calling:\*\* Execute supported tools through a permission-aware workflow.

\- \*\*Document RAG:\*\* Upload PDF, DOCX, TXT, and Markdown documents and ask questions grounded in their content.

\- \*\*Vector Search:\*\* Generate embeddings locally and store document vectors using ChromaDB.

\- \*\*Desktop Interface:\*\* Interactive PySide6 application with background processing for chat and document ingestion.



\## Technology Stack



| Component | Technology |

|---|---|

| Language | Python 3.12 |

| Desktop UI | PySide6 |

| LLM Runtime | Ollama |

| Chat Model | qwen3:4b-instruct |

| Embedding Model | nomic-embed-text |

| Conversation Storage | SQLite |

| Vector Database | ChromaDB |

| Data Validation | Pydantic |

| Testing | Pytest |



\## Architecture



```text

IRIS

├── Desktop Application

│   ├── Main Window

│   └── Chat Interface

│

├── Core

│   ├── Orchestrator

│   ├── Agent Router

│   ├── Planner

│   ├── Intent Classifier

│   ├── Context Engine

│   └── Event Bus

│

├── Agents

│   ├── Conversation Agent

│   ├── Memory Agent

│   ├── Research Agent

│   ├── Task Agent

│   └── System Agent

│

├── Models

│   ├── Ollama Provider

│   ├── Model Manager

│   └── LLM Service

│

├── Memory

│   ├── Short-Term Memory

│   ├── Long-Term Memory

│   ├── Chat History

│   └── Conversation Manager

│

├── RAG

│   ├── Document Loader

│   ├── Text Processor

│   ├── Text Chunker

│   ├── Embedding Service

│   ├── Vector Store

│   └── Retrieval Service

│

└── Tools

&#x20;   ├── Tool Manager

&#x20;   ├── Tool Executor

&#x20;   └── Tool Calling Engine

```



\## Prerequisites



\- Windows 10 or later

\- Python 3.11 or 3.12

\- Ollama installed and running

\- Git



\## Installation



\### 1. Clone the repository



```powershell

git clone https://github.com/Jagadeesh-Projects/IRIS.git

cd IRIS

```



\### 2. Create a virtual environment



```powershell

py -3.12 -m venv .venv

.venv\\Scripts\\Activate.ps1

```



\### 3. Install dependencies



```powershell

python -m pip install --upgrade pip

pip install -e ".\[dev]"

```



\### 4. Set up Ollama



Install Ollama and download the required models:



```powershell

ollama pull qwen3:4b-instruct

ollama pull nomic-embed-text

```



Make sure the Ollama service is running before launching IRIS.



\### 5. Run IRIS



```powershell

python -m iris

```



\## Running Tests



Execute the automated test suite:



```powershell

python -m pytest -v

```



The clean project migration has successfully passed \*\*516 automated tests\*\* in the validated development environment.



\## Project Status



IRIS is under active development.



The current implementation provides the core desktop application, local LLM integration, agent routing, conversation persistence, tool calling, and document RAG.



Advanced autonomous planning, semantic memory improvements, additional desktop capabilities, and performance evaluation remain areas of development.



Voice input and output are intentionally deferred until the final development stage.



\## Privacy and Local Execution



IRIS is designed around local-first execution. Model interactions use the configured local Ollama service. Local databases, runtime files, downloaded models, logs, and environment secrets should not be committed to the repository.



\## License



License information will be added separately.
