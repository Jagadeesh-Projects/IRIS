\# IRIS - Development Roadmap



\## 1. Project Vision



IRIS aims to become a local-first personal desktop AI assistant capable of understanding user requests, managing information, executing controlled actions, and supporting intelligent workflows.



Development is incremental, with an emphasis on modularity, reliability, privacy, and measurable functionality.



\---



\## Phase 1 - Core Foundation



\*\*Status: Completed\*\*



\- Modular Python package structure.

\- Application entry point.

\- Core Orchestrator.

\- AgentRouter.

\- ContextEngine.

\- IntentClassifier.

\- EventBus.

\- Basic Planner.



\## Phase 2 - Local LLM Integration



\*\*Status: Implemented\*\*



\- Ollama integration.

\- OllamaProvider.

\- ModelManager.

\- LLMService.

\- PromptManager.

\- Local chat model configuration.

\- Local embedding model integration.



\## Phase 3 - Memory and Conversation Management



\*\*Status: Core functionality implemented\*\*



\- Short-term memory.

\- SQLite long-term memory.

\- MemoryManager.

\- MemoryRetriever.

\- MemoryConsolidator.

\- Persistent chat history.

\- ConversationManager.



\*\*Future improvements:\*\* Semantic memory retrieval, structured memory extraction, and memory evaluation.



\## Phase 4 - Multi-Agent Architecture



\*\*Status: Core functionality implemented\*\*



\- ConversationAgent.

\- MemoryAgent.

\- ResearchAgent.

\- TaskAgent.

\- SystemAgent.

\- Agent registration and routing.



\*\*Future improvements:\*\* Advanced agent coordination, autonomous task decomposition, and multi-step execution.



\## Phase 5 - Tool Calling and Desktop Interaction



\*\*Status: Initial implementation completed\*\*



\- Tool registry.

\- Tool execution.

\- Tool manager.

\- Tool calling engine.

\- Permission management.

\- User approval workflow.

\- Calculator and date/time tools.

\- File operations.

\- Application launching.



\*\*Future improvements:\*\* Additional tools, stronger security controls, and desktop automation.



\## Phase 6 - Desktop Application



\*\*Status: Core interface implemented\*\*



\- PySide6 application.

\- Main window.

\- Chat interface.

\- Conversation management.

\- Document upload.

\- Background chat processing.

\- Background document ingestion.

\- Tool approval interface.



\*\*Future improvements:\*\* Settings interface, sidebar, accessibility, and additional productivity features.



\## Phase 7 - Retrieval-Augmented Generation



\*\*Status: Initial implementation completed\*\*



\- PDF, DOCX, TXT, and Markdown support.

\- Document loading and validation.

\- Text processing and chunking.

\- Ollama embedding generation.

\- ChromaDB vector storage.

\- Similarity-based retrieval.

\- Grounded answer generation.

\- Source references.



\*\*Future improvements:\*\* Retrieval evaluation, ranking improvements, and ingestion optimization.



\## Phase 8 - Reliability and Evaluation



\*\*Status: Initial integration validation completed\*\*



\- Automated testing.

\- Memory and conversation testing.

\- Tool-related testing.

\- Desktop integration validation.

\- Full test-suite validation.



\*\*Recorded milestone:\*\* 516 automated tests passed in the clean project.



\*\*Future improvements:\*\* Performance benchmarks, failure recovery evaluation, RAG quality evaluation, and resource monitoring.



\## Phase 9 - Advanced Intelligence and Context Awareness



\*\*Status: Planned\*\*



\- Improved user-goal understanding.

\- Context prioritization.

\- Semantic memory.

\- Advanced planning.

\- Multi-step task execution.

\- Agent coordination.

\- Workflow tracking.

\- Context optimization.



\## Final Stage - Voice Interaction and Release



\*\*Status: Deferred\*\*



Voice development will begin only after the remaining non-voice capabilities are sufficiently developed.



Planned capabilities:



\- Speech-to-text.

\- Text-to-speech.

\- Voice commands.

\- Conversational voice interaction.

\- Interruption handling.



Final release activities:



\- Complete integration testing.

\- Performance evaluation.

\- Security review.

\- Documentation.

\- Demonstration scenarios.

\- Final project report.

\- Release preparation.



\---



\## Development Principles



1\. Local-first model execution.

2\. Modular and maintainable architecture.

3\. Test-driven validation.

4\. Controlled tool execution.

5\. Persistent conversation management.

6\. Grounded document retrieval.

7\. Incremental feature development.

8\. Honest reporting of implementation status.



\---



\## Immediate Development Priority



Complete the remaining non-voice capabilities, improve reliability, strengthen memory and planning, and evaluate the complete system before beginning voice integration.
