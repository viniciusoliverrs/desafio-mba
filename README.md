# Desafio MBA — Embeddings com pgvector

Este repositório contém um exemplo mínimo para extrair e armazenar embeddings em um PostgreSQL com a extensão `pgvector`, permitindo buscas semânticas rápidas.

**Rápido:**

- **Ativar ambiente virtual:** `source .venv/bin/activate`
- **Executar a aplicação:** `python main.py`

**Objetivo do projeto**

Mostrar um fluxo simples: captura de texto (PDFs/chunks) → geração de embeddings → armazenamento em Postgres+pgvector → consulta semântica via `main.py`.

**Estrutura do projeto**

- `main.py`: ponto de entrada; executa consulta/serviço de busca.
- `llm_setup.py`: helpers para configuração do modelo/embeddings.
- `docker-compose.yml`: define o serviço `postgres` com `pgvector`.
- `README.md`: documentação e instruções (este arquivo).

Pré-requisitos

- Python 3.10+ (virtualenv recomendado)
- Docker & Docker Compose

Instalação e execução (passos)

1. Crie e ative um virtualenv:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Subir o Postgres com `pgvector` via Docker Compose:

```bash
docker compose up -d
```

3. Inicializar o banco e criar a extensão (exemplo):

```bash
docker exec -it pgvector_db psql -U admin -d embeddings_db
-- Dentro do psql:
CREATE EXTENSION IF NOT EXISTS vector;
```

SQL: tabela e índices sugeridos

```sql
-- Tabela principal para armazenamento de embeddings
CREATE TABLE IF NOT EXISTS documents (
  id SERIAL PRIMARY KEY,
  content TEXT NOT NULL,
  source TEXT,
  page_number INT,
  chunk_id INT,
  embedding VECTOR(1536) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Índice vetorial (HNSW para buscas rápidas)
CREATE INDEX IF NOT EXISTS documents_embedding_hnsw ON documents
USING hnsw (embedding vector_cosine_ops);

-- Índices opcionais
CREATE INDEX IF NOT EXISTS documents_source_idx ON documents (source);
CREATE INDEX IF NOT EXISTS documents_page_number_idx ON documents (page_number);
```

Diagrama de arquitetura (Mermaid)

```mermaid
flowchart LR
  A[PDFs / Documentos] --> B[Chunking]
  B --> C[Gerador de Embeddings]
  C --> D[Postgres + pgvector]
  E[Usuário / Query] --> F[main.py - Search]
  F --> D
  D --> F
  F --> G[Resposta / Output]
```

Se o visualizador do GitHub não renderizar Mermaid, aqui vai um diagrama ASCII como fallback:

```
PDFs -> Chunking -> Embeddings -> Postgres(pgvector)
                       ^                 |
                       |                 v
                      main.py <--- Query -- User
```

Como usar `main.py`

```bash
source .venv/bin/activate
python main.py
```

Notas e dicas

- Ajuste o tamanho do `VECTOR(...)` conforme o modelo de embeddings usado.
- Para produzir embeddings localmente, configure credenciais e modelo em `llm_setup.py`.
- Se preferir, exponha um endpoint REST em `main.py` para consultas via HTTP.

Referências

- pgvector: https://github.com/pgvector/pgvector

--
Atualize este README conforme o projeto crescer: adicione exemplos de ingestão (PDF -> chunks), scripts de teste e um endpoint para consultas remotas.
source .venv/bin/activate
python main.py



# Configuração do PostgreSQL com pgvector
# Referencia Link:
[https://github.com/pgvector/pgvector]
docker compose up -d

docker exec -it pgvector_db psql -U admin -d embeddings_db

CREATE EXTENSION IF NOT EXISTS vector;

-- Tabela principal para armazenamento de embeddings
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,

    -- Conteúdo textual original (página do PDF, chunk, etc.)
    content TEXT NOT NULL,

    -- Metadados úteis para filtros
    source TEXT,          -- nome do arquivo PDF
    page_number INT,      -- página original
    chunk_id INT,         -- índice do chunk

    -- Vetor de embeddings (tamanho depende do modelo)
    embedding VECTOR(1536) NOT NULL,  -- 1536 = OpenAI text-embedding-3-small

    created_at TIMESTAMP DEFAULT NOW()
);

-- Índice vetorial (HNSW para buscas rápidas)
CREATE INDEX ON documents
USING hnsw (embedding vector_cosine_ops);

-- Índices opcionais para filtros semânticos
CREATE INDEX ON documents (source);
CREATE INDEX ON documents (page_number);