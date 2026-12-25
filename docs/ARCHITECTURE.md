\# IRIS - System Architecture



\## 1. Overview



IRIS is a local-first personal desktop AI assistant developed using Python, PySide6, and Ollama.



The application follows a modular architecture that separates desktop interaction, request orchestration, agent execution, model communication, memory management, document retrieval, and tool execution.



\## 2. High-Level Architecture



```text

User

&#x20;|

&#x20;v

PySide6 Desktop Interface

&#x20;|

&#x20;v

ChatView

&#x20;|

&#x20;v

Orchestrator

&#x20;|

&#x20;+--------------------+

&#x20;|                    |

&#x20;v                    v

Context Engine     Intent Classifier

&#x20;|                    |

&#x20;+---------+----------+

&#x20;          |

&#x20;          v

&#x20;      Agent Router

&#x20;          |

&#x20;    +-----+-------------------------+

&#x20;    |       |       |       |       |

&#x20;    v       v       v       v       v

&#x20;Conversation Memory Research Task System

&#x20;   Agent     Agent   Agent  Agent Agent

&#x20;    |

&#x20;    v

&#x20; LLM Service

&#x20;    |

&#x20;    v

&#x20;Model Manager

&#x20;    |

&#x20;    v

&#x20;Ollama Runtime



Additional subsystems:

\- Memory and Conversation Persistence

\- Tool Calling and Permission Management

\- Document Ingestion and RAG

\- Event Bus and Planning

```



\## 3. Core Components



\### 3.1 Orchestrator



The Orchestrator coordinates request processing.



Responsibilities:

\- Validate incoming requests.

\- Build request context.

\- Coordinate agent routing.

\- Integrate tool calling.

\- Manage conversation persistence.

\- Publish application events.

\- Handle processing failures.



\### 3.2 Agent Router



The AgentRouter manages agent registration and request routing.



It provides a common mechanism for selecting and executing registered agents.



\### 3.3 Intent Classifier



The IntentClassifier identifies common request categories using predefined patterns.



It supports routing requests toward conversation, memory, task, system, and research functionality.



\### 3.4 Planner



The Planner provides a basic planning foundation.



The current implementation creates a one-step plan. Advanced autonomous task decomposition remains future work.



\### 3.5 Context Engine



The ContextEngine prepares request context using recent conversation history and additional context.



It helps provide relevant information to agents during request processing.



\### 3.6 Event Bus



The EventBus supports publishing and subscribing to application events.



It provides a mechanism for communication between application components.



\## 4. Agent Layer



IRIS currently registers five default agents.



| Agent | Responsibility |

|---|---|

| ConversationAgent | General conversational interaction |

| MemoryAgent | Remembering and retrieving information |

| ResearchAgent | Research and document-based questions |

| TaskAgent | Task management |

| SystemAgent | System information and operations |



All agents follow the common BaseAgent interface.



\## 5. Model Layer



IRIS currently uses Ollama for local model execution.



Main components:



\- OllamaProvider

\- ModelManager

\- LLMService

\- PromptManager



Configured chat model:



`qwen3:4b-instruct`



Configured embedding model:



`nomic-embed-text`



The current architecture uses Ollama as its model backend.



\## 6. Memory Layer



The memory subsystem provides short-term and persistent information management.



Main components:



\- ShortTermMemory

\- LongTermMemory

\- MemoryManager

\- MemoryRetriever

\- MemoryConsolidator

\- ChatHistory

\- ConversationManager



SQLite is used for persistent conversation and long-term memory storage.



Semantic memory embeddings are not yet implemented.



\## 7. Tool Calling Layer



The tool-calling subsystem enables model-assisted tool execution.



Main components:



\- ToolRegistry

\- ToolExecutor

\- ToolManager

\- ToolCallingEngine

\- ToolPromptBuilder

\- ToolCallParser

\- PermissionManager



The default tool collection includes calculation, date and time utilities, file operations, and application launching.



Application launching requires user confirmation.



\## 8. Retrieval-Augmented Generation



The RAG subsystem allows users to ask questions about uploaded documents.



\### Supported Formats



\- PDF

\- DOCX

\- TXT

\- Markdown



\### Processing Pipeline



```text

Document Upload

&#x20;     |

&#x20;     v

Document Loader

&#x20;     |

&#x20;     v

Text Processing

&#x20;     |

&#x20;     v

Text Chunking

&#x20;     |

&#x20;     v

Embedding Generation

&#x20;     |

&#x20;     v

ChromaDB Vector Storage

&#x20;     |

&#x20;     v

Query Embedding

&#x20;     |

&#x20;     v

Similarity Retrieval

&#x20;     |

&#x20;     v

Retrieved Context

&#x20;     |

&#x20;     v

RAG Answer Generator

&#x20;     |

&#x20;     v

Grounded Response with Sources

```



The embedding service uses Ollama, while ChromaDB provides persistent vector storage.



\## 9. Desktop Layer



The desktop application is built using PySide6.



Main components include:



\- IRISWindow

\- ChatView

\- ChatWorker

\- DocumentIngestionWorker



Qt background workers handle chat processing and document ingestion to avoid blocking the main UI thread.



The interface also supports conversation management, document upload, and tool approval.



\## 10. Configuration and Persistence



Application settings are managed through Pydantic Settings.



The project uses:



\- SQLite for conversation and memory persistence.

\- ChromaDB for document vector storage.

\- Ollama for local model execution.

\- Python logging for application diagnostics.



\## 11. Current Limitations



The following areas require further implementation or validation:



\- Semantic memory embeddings.

\- Advanced autonomous planning.

\- Multi-step agent coordination.

\- Incomplete database modules.

\- Incomplete desktop settings and sidebar modules.

\- Advanced context awareness.

\- Voice input and output.



Voice development is intentionally deferred until the final development stage.



\## 12. Testing



The clean project has successfully passed 516 automated tests in the validated Python 3.12 environment.



Further performance, reliability, and end-to-end evaluation remains part of ongoing development.
