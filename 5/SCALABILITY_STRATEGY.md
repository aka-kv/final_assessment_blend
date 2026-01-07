# Scalability Strategy: GenAI Urban Mobility Assistant (100GB+)

## System Architecture for High-Volume Data Processing
This document outlines the scalability strategy for deploying the Urban Mobility Assistant on large-scale datasets (100GB+), such as the full multi-year NYC Taxi Dataset.

### Architecture Diagram

```mermaid
flowchart TD
    %% Global Styles for Professional Look - High Contrast
    classDef storage fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000,rx:5,ry:5;
    classDef compute fill:#f5f5f5,stroke:#333333,stroke-width:1px,color:#000000,rx:5,ry:5;
    classDef database fill:#ffffff,stroke:#000000,stroke-width:2px,stroke-dasharray: 5 5,color:#000000,rx:0,ry:0;
    classDef ai fill:#000000,stroke:#000000,stroke-width:2px,color:#ffffff,rx:5,ry:5;
    classDef user fill:#e5e5e5,stroke:#000000,stroke-width:2px,color:#000000,circle;

    %% Subgraphs for Logical Grouping
    subgraph DataLayer [Data Layer (Storage & format)]
        direction TB
        RawData[("Raw Trip Data<br/>(CSV/JSON - 100GB+)")]:::storage
        CloudStore[("Cloud Storage<br/>S3 / ADLS")]:::storage
        Parquet[("Optimized Storage<br/>Apache Parquet")]:::storage
    end

    subgraph ProcessingLayer [Processing Layer (ETL)]
        direction TB
        Spark["Distributed Compute<br/>Apache Spark / Databricks"]:::compute
        Aggregations["Mobility Metrics<br/>(Aggregated by Zone/Time)"]:::compute
    end

    subgraph KnowledgeLayer [Semantic Knowledge Base]
        direction TB
        EmbedModel["Embedding Engine<br/>(Text-to-Vector)"]:::compute
        VectorDB[("Vector Database<br/>Pinecone / FAISS")]:::database
    end

    subgraph AppLayer [Application Layer (RAG)]
        direction TB
        Agent["GenAI Agent<br/>(Gemini 2.5 Flash)"]:::ai
        WebApp["Streamlit Interface<br/>(Urban Mobility Assistant)"]:::compute
    end

    User((User)):::user

    %% Data Flow Connections
    RawData --> CloudStore
    CloudStore --> Parquet
    Parquet --> Spark
    Spark -- "MapReduce/Transform" --> Aggregations
    Aggregations -- "Generate Context" --> EmbedModel
    EmbedModel -- "Upsert Vectors" --> VectorDB
    
    %% User Interaction Flow
    User -- "Natural Language Query" --> WebApp
    WebApp -- "Orchestrate" --> Agent
    Agent -- "Semantic Search" --> VectorDB
    VectorDB -- "Retrieved Insights" --> Agent
    Agent -- "Synthesized Response" --> WebApp
    WebApp -- "Display Report" --> User
```

### Technical Implementation Details

#### 1. Storage: Cloud Data Lake (S3 / ADLS)
*   **Technology**: AWS S3 or Azure Data Lake Gen2.
*   **Format**: **Apache Parquet**.
*   **Rationale**: CSV is inefficient for 100GB+. Parquet provides columnar storage, enabling 10-50x faster queries and 75% compression.
*   **Partitioning**: Data partitioned by `Year`, `Month`, and `Borough` to minimize scan overhead.

#### 2. Processing: Distributed Engines
*   **Technology**: **Apache Spark** (via Databricks or EMR).
*   **Strategy**:
    *   Use Spark SQL for heavy lifting (group by Zone, Hour, Day).
    *   Pre-compute commonly asked metrics (e.g., "Busiest Zones", "Average Fare by Hour").
    *   Store these lightweight aggregated views for low-latency access by the AI Agent.

#### 3. Indexing: Vector Database
*   **Technology**: **Pinecone** (Managed) or **FAISS** (Self-hosted).
*   **Methodology**:
    *   Convert aggregated insights (e.g., "JFK Airport had 50k pickups on Friday") into vector embeddings.
    *   Index metadata (Time of day, Location ID) for hybrid search filtering.

#### 4. Retrieval: RAG (Retrieval-Augmented Generation)
*   **Model**: **Gemini 2.5 Flash** (Low latency, High throughput).
*   **Workflow**:
    1.  User asks: *"Where is the highest demand on weekends?"*
    2.  System queries the **Vector DB** for records matching "high demand" and "weekend".
    3.  System retrieves pre-calculated aggregates (from Spark job).
    4.  Gemini synthesizes the retrieved stats into a natural language response.
