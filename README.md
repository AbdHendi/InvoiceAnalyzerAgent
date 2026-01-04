## Quick Start (One Command)

```bash
# 1. Clone and setup environment
cp docker/env.example docker/.env
# Edit .env with your OpenAI API key

# 2. Start everything
docker-compose -f docker/docker-compose.yml up -d

# 3. Wait for services to be healthy (~60 seconds)
docker-compose -f docker/docker-compose.yml ps

# 4. Test the API
curl http://localhost:5000/
```

## API Endpoints

### 1. Question Answering

```bash
curl -X POST "http://localhost:5000/api/v1/answer" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the grace period for premium payment?",
  }'
```



### 2. Data Ingestion 

```bash
curl -X POST "http://localhost:5000/api/v1/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "data_dir": "data"
  }'
```



## Project Structure

```
.
├── data/                     
│   ├── invoice1.pdf                
│   ├── invoice2.pdf     
│   ├── invoice3.pdf 
│   └── invoice_n.pdf    
├── src/
│   ├── agents.py             # RAG logic (answer generation)
│   ├── routes.py             # API endpoints
│   ├── ingestion_pipeline.py # Invoices processing
│   ├── vectorstore.py        # Weaviate client
│  
├── docker/
│   ├── docker-compose.yml    # Service orchestration
│   └── Dockerfile            # API container
├── main.py                   # FastAPI application
├── requirements.txt          # Python dependencies
├── README.md                 # Readme fille
├── ARCHITECTURE.md           # System design details
└── EVALUATION.md             # Performance metrics
```





