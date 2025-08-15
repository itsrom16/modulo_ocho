# celery_app.py
import os
from dotenv import load_dotenv
from celery import Celery
from flask import Flask
from flask_mail import Mail, Message

load_dotenv()

BROKER  = os.getenv("CELERY_BROKER_URL", "redis://127.0.0.1:6379/0")
BACKEND = os.getenv("CELERY_BACKEND_URL", "redis://127.0.0.1:6379/1")

# Instancia de Celery (no depende de app.py para evitar ciclos)
celery = Celery("biblioteca_tasks", broker=BROKER, backend=BACKEND)
celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
)

# Mini app de Flask SOLO para Mail, cargada desde .env
mail_app = Flask("mail_app")
mail_app.config.update(
    MAIL_SERVER=os.getenv("MAIL_SERVER", "smtp.gmail.com"),
    MAIL_PORT=int(os.getenv("MAIL_PORT", "587")),
    MAIL_USE_TLS=os.getenv("MAIL_USE_TLS", "true").lower() in ("1", "true", "yes"),
    MAIL_USE_SSL=os.getenv("MAIL_USE_SSL", "false").lower() in ("1", "true", "yes"),
    MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
    MAIL_DEFAULT_SENDER=os.getenv("MAIL_DEFAULT_SENDER", os.getenv("MAIL_USERNAME")),
)

mail = Mail(mail_app)

@celery.task(name="tasks.send_email")
def send_email_async(subject: str, recipients: list[str], body: str) -> str:
    """Envía email en background."""
    if not recipients:
        return "sin_destinatarios"

    with mail_app.app_context():
        msg = Message(subject=subject, recipients=recipients, body=body)
        mail.send(msg)
    return "enviado"