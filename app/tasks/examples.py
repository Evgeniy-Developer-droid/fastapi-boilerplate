from loguru import logger

from app.tasks.broker import broker


@broker.task
async def send_welcome_email(email: str) -> None:
    """Send a welcome email to a newly registered user."""
    logger.info(f"Sending welcome email to {email}")
    # TODO: integrate with an email provider (e.g. SendGrid, SES)


@broker.task
async def cleanup_inactive_users() -> None:
    """Periodic task: remove users that have been inactive for a long time."""
    logger.info("Running cleanup_inactive_users task")
    # TODO: implement cleanup logic
