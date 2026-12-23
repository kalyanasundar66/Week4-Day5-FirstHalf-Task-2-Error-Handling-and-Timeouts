
import logging
import uuid
from contextvars import ContextVar

from starlette.requests import Request
from starlette.responses import Response

request_id_var = ContextVar("request_id", default="unknown")

logger = logging.getLogger(__name__)


def get_request_id():
    return request_id_var.get()


async def request_logging_middleware(
    request: Request,
    call_next
) -> Response:

    request_id = str(uuid.uuid4())
    token = request_id_var.set(request_id)

    try:
        logger.info(
            "Request started | ID=%s | Method=%s | Path=%s",
            request_id,
            request.method,
            request.url.path
        )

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
            "Request failed | ID=%s",
            request_id
        )
        raise

    finally:
        request_id_var.reset(token)
