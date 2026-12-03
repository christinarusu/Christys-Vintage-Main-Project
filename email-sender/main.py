from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

import os 
import smtplib
from email.message import EmailMessage
load_dotenv()

app = FastAPI(title="email-notification-sender", version="1.0.0")

# Let the test page (and other browser origins) call this API.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content=exc.detail)

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=400, content={"error": "INVALID_REQUEST", "message": "recipient, subject, and message are required strings"})

class Attachment(BaseModel):
    filename: str
    content: str 

class EmailRequest(BaseModel):
    recipient: str
    subject: str
    message: str
    attachment: Attachment | None = None   # make optional field


@app.post("/send")
def send_email(body: EmailRequest):

    user = os.environ.get("GMAIL_USER")
    password = os.environ.get("GMAIL_APP_PASSWORD")

    if not user or not password:
        raise HTTPException(500, {"error": "MISSING_CREDENTIALS", "message": "Set GMAIL_USER and GMAIL_APP_PASSWORD in .env"})


    message = EmailMessage()
    message["From"] = user
    message["To"] = body.recipient
    message["Subject"] = body.subject
    message.set_content(body.message)

    if body.attachment:
        message.add_attachment(body.attachment.content, subtype="plain", filename=body.attachment.filename)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
            server.login(user, password)
            server.send_message(message)
    except smtplib.SMTPAuthenticationError:
        raise HTTPException(502, {"error": "AUTH_FAILED", "message": "Gmail rejected the credentials"})
    except (smtplib.SMTPException, OSError) as e:
        raise HTTPException(502, {"error": "SEND_FAILED", "message": str(e)})

    return {"status": "sent", "recipient": body.recipient}



    

