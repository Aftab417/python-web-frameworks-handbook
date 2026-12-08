# Demonstrates: Form fields, single and multiple file uploads with UploadFile,
# and custom response classes (HTMLResponse, RedirectResponse).
# Requires python-multipart (included in `pip install "fastapi[standard]"`).
# Run: uvicorn forms_and_files:app --reload  ->  http://127.0.0.1:8000/docs

from typing import Annotated

from fastapi import FastAPI, Form, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI(title="Forms & Files")


@app.post("/login")
def login(
    username: Annotated[str, Form()],
    password: Annotated[str, Form(min_length=8)],
):
    # Form data, not JSON — this matches what an HTML <form> sends.
    return {"username": username, "password_length": len(password)}


@app.post("/upload")
async def upload(file: UploadFile):
    contents = await file.read()  # UploadFile methods are async
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents),
    }


@app.post("/upload-many")
async def upload_many(files: list[UploadFile]):
    return [{"filename": f.filename, "size": len(await f.read())} for f in files]


@app.get("/form-page", response_class=HTMLResponse)
def form_page():
    return """
    <h1>Upload a file</h1>
    <form action="/upload" method="post" enctype="multipart/form-data">
      <input name="file" type="file">
      <button type="submit">Send</button>
    </form>
    """


@app.get("/")
def root():
    return RedirectResponse("/form-page")
