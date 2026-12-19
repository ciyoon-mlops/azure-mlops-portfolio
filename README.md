# Azure MLOps Portfolio

[![Azure](https://img.shields.io/badge/Azure-0078D4?style=flat&logo=microsoft-azure&logoColor=white)](https://azure.microsoft.com/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

> End-to-end MLOps demonstrations using Azure Machine Learning, Azure AI Search, and Retrieval-Augmented Generation (RAG) patterns.  
> Built as part of my transition from embedded/software engineering to AI Engineering.

## About Me 
I hold the following certifications:
- Microsoft Azure AI Fundamentals (AI-900)
- Microsoft Azure AI Engineer Associate (AI-102)
- Microsoft Azure Fundamentals (AZ-900)
- KT AICE Professional

This portfolio showcases my hands-on learning journey in Azure MLOps and generative AI solutions.

## Projects Overview

| Project | Description | Key Azure Services | Status |
|---------|-------------|--------------------|--------|
| **RAG Demo** ([`rag-demo/azure-rag-cli`](rag-demo/azure-rag-cli)) | End-to-end RAG CLI: PDF → chunk/embed → Azure AI Search → vector Q&A with Azure OpenAI | Azure AI Search, Azure OpenAI | Completed |
| **AI Search Pipeline** | Custom vector search index with semantic ranking | Azure AI Search, Cognitive Services | Planned |
| **MLOps End-to-End** ([`mlops-pipeline`](mlops-pipeline)) | Full ML lifecycle: data prep → training → registry → deployment → monitoring | Azure Machine Learning, GitHub Actions CI/CD | In Progress |
| **Model Monitoring** | Drift detection and automated retraining demo | Azure ML Monitoring, Pipelines | Planned |

### Recent updates — `rag-demo/azure-rag-cli`

Python CLI for a full Azure RAG pipeline:

1. **create** — Extract text from a PDF, chunk it, and generate embeddings with Azure OpenAI
2. **upload** — Create an Azure AI Search index and upload embedded documents
3. **query** — Run vector search and answer questions with Azure OpenAI chat

See [`rag-demo/azure-rag-cli/README.md`](rag-demo/azure-rag-cli/README.md) for setup, configuration, and usage.

### Recent updates — `mlops-pipeline`

Current hands-on progress:

- Connected to an Azure ML Workspace using Python SDK v2
- Created an `MLClient`
- Created and used an Azure ML Compute Cluster
- Configured a custom Environment
- Defined a Custom Training Job using `command()`
- Submitted the job programmatically using `ml_client.jobs.create_or_update()`
- Successfully completed the Training Job
- Verified the `accuracy` metric and `model` artifact in Azure ML Studio
- Built and submitted an Azure ML Pipeline that connects a train step to an evaluate step
- Successfully completed the Pipeline and its `train` and `evaluate` steps
- Verified the `accuracy` metric and `model` artifact from the train step
- Verified the `eval_accuracy` metric from the evaluate step
- Registered the trained model from the train step output as `iris-random-forest`
- Added `azureml-ai-monitoring` and `azureml-inference-server-http` to the registered model so online scoring can import `azureml.ai.monitoring`
- Deployed the latest `iris-random-forest` model to a managed online endpoint (`blue` deployment, `Standard_D4as_v4`)
- Invoked the endpoint with one Iris sample
- Deleted the online endpoint after testing
- Implemented Python CI using GitHub Actions
- Configured secretless Azure authentication using OIDC
- Pinned the registered model to version 4 for reproducible deployments
- Implemented a manually triggered Azure ML deployment workflow
- Successfully automated endpoint deployment, inference smoke testing, and resource cleanup
- Verified the expected inference response `[0]`
- Verified that no online endpoints remained after cleanup

See [`mlops-pipeline/README.md`](mlops-pipeline/README.md) for setup, configuration, and usage.

## Architecture Overview
(Planned)

```mermaid
graph TD
    A[Data Sources] --> B[Azure Data Factory / Storage]
    B --> C[Azure ML Data Ingestion]
    C --> D[Training Pipeline]
    D --> E[Model Registry]
    E --> F[Azure ML Endpoint]
    F --> G[FastAPI / Streamlit App]
    G --> H[Azure AI Search + OpenAI for RAG]
```
