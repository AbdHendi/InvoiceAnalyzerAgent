# System Architecture


## 1. RAG Pipeline (Q&A System)

### Ingestion Phase

**Goal**: Load and index invoices for fast retrieval.

**Process**:
1. **Document Loading** - Read PDFs and images.
2. **Chunking** - Split documents to pages and use LLM to extract structured invoice.
3. **Metadata Extraction** - page number, document name, etc ...
4. **Vectorization** - Generate embeddings using SentenceTransformer `all-mini-LM`
5. **Storage** - Index in Weaviate with separate collections:
   - `Invoices` 

**Why these choices?**
- All-mini-LM embeddings: High quality, multilingual support 
- Weaviate: Fast hybrid search, handles scale well, good for production
- LLM-chunking to get a structured response to support filtering based on invoices properties. 

### Retrieval Phase

**Process**:
1. **Semantic Search** - Vector similarity search across all collections
2. **Hybrid Filtering** - Apply filters when specified


### Answer Generation Phase

**Process**:
1. **Context Assembly** - Combine retrieved chunks with metadata
2. **Prompt Construction** - Build structured prompt with:
   - Retrieved context
   - User question
   - Citation requirements
3. **LLM Generation** - Use GPT-4.1 to generate answer
4. **Citation Extraction** - Parse and return source references

**Why GPT-4.1?**
- Strong multilingual capabilities
- Good at following citation instructions
- Reliable JSON output formatting


## Technology Stack

| Component | Technology     | Why? |
|-----------|----------------|------|
| **API Framework** | FastAPI        | Fast, async, auto-docs, type hints |
| **Vector Database** | Weaviate       | Production-ready, hybrid search, scales well |
| **Embeddings** | all-mini-LM    | Quality + multilingual |
| **LLM** | GPT-4.1        | Best reasoning and multilingual capabilities |
| **Deployment** | Docker Compose | Easy setup, reproducible, includes all services |




**Infrastructure**:
1. No caching layer (could add Redis)
2. No rate limiting
3. Monitoring and logging could be enhanced

## Production Readiness

**What's Ready**:
- ✅ Containerized deployment
- ✅ Persistent data storage (volumes)
- ✅ Health checks
- ✅ Error handling
- ✅ Async API endpoints

**What's Needed**:
- ⚠️ Authentication & authorization
- ⚠️ Rate limiting
- ⚠️ Monitoring & alerting
- ⚠️ Backup strategy
- ⚠️ Load testing & scaling plan

