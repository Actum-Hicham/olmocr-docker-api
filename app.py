from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse
import tempfile
from pathlib import Path
import subprocess
import json
import uvicorn

app = FastAPI(title="olmOCR PDF Extraction API")

@app.post("/extract")
async def extract_pdf(
    pdf: UploadFile = File(...)
):
    if not pdf.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_pdf = Path(tmpdir) / pdf.filename
        with open(tmp_pdf, "wb") as f:
            f.write(await pdf.read())

        workspace = Path(tmpdir) / "workspace"
        workspace.mkdir()

        cmd = [
            "python3", "-m", "olmocr.pipeline",
            str(workspace),
            "--pdfs", str(tmp_pdf)
        ]
        
        print(cmd)

        try:
            subprocess.run(cmd, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            raise HTTPException(
                status_code=500,
                detail=f"olmocr.pipeline failed: {e.stderr.decode()}"
            )

        results_dir = workspace / "results"
        if not results_dir.exists():
            raise HTTPException(status_code=500, detail="Results not found.")

        outputs = []
        for file in results_dir.glob("output_*.jsonl"):
            with open(file, "r") as f:
                for line in f:
                    outputs.append(json.loads(line))

    return JSONResponse(content={"results": outputs})

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
