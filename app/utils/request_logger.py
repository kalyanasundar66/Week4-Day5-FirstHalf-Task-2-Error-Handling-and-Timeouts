
import logging
import uuid

from contextvars import ContextVar
from fastapi import Request


request_id_context = ContextVar(
    "request_id",
    default="unknown"
)


logger = logging.getLogger("resume_analyzer")


def get_request_id():
    return request_id_context.get()


async def request_logging_middleware(
    request: Request,
    call_next
):

    request_id = str(uuid.uuid4())

    token = request_id_context.set(request_id)

    logger.info(
        "Request started | ID=%s | Method=%s | Path=%s",
        request_id,
        request.method,
        request.url.path
    )

    try:

        response = await call_next(request)

        response.headers["X-Request-ID"] = request_id

        logger.info(
            "Request completed | ID=%s | Status=%s",
            request_id,
            response.status_code
        )

        return response

    except Exception:

        logger.exception(
            "Unexpected request error | ID=%s",
            request_id
        )

        raise

    finally:

        request_id_context.reset(token)
