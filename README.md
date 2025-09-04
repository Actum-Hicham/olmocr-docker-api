# olmOCR Dockerized API

A Docker container running a FastAPI service to accept PDF files, process them using olmOCR, and return structured JSON outputs.

## How to Build & Run

```bash
docker build -t olmocr-api .
docker run --gpus all -p 8000:8000 olmocr-api
```