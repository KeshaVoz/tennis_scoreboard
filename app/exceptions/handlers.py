import logging
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.exceptions.base import AppServiceException
from app.utils import render_error


logger = logging.getLogger("app.exceptions")


async def fastapi_validation_exception_handler(request: Request, exc: RequestValidationError | ValidationError):
    raw_errors = exc.errors()
    if not raw_errors:
        return render_error(
            request, 
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, 
            message="Validation error"
        )
    
    first_error = raw_errors[0]
    
    error_msg = first_error.get("msg", "Validation error")
    loc_data = first_error.get("loc", [])
    
    clean_error_msg = str(error_msg).replace("Value error, ", "")
    
    filtered_loc = [str(x) for x in loc_data if str(x) != "body"]
    field = "->".join(filtered_loc) if filtered_loc else "unknown"
    
    user_id = getattr(request.state, "user_id", "Anonymous")
    logger.warning(
        "Validation failed | User: %s | Route: %s %s | Field: [%s] | Error: %s",
        user_id, request.method, request.url.path, field, clean_error_msg
    )

    if field == "unknown":
        final_message = clean_error_msg
    else:
        final_message = f"Invalid data provided in field '{field}': {clean_error_msg}."

    return render_error(
        request, 
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, 
        message=final_message
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if isinstance(exc.detail, dict) and "message" in exc.detail:
        message = exc.detail["message"]
    else:
        message = str(exc.detail)
        
    user_id = getattr(request.state, "user_id", "Anonymous")
    
    if exc.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN):
        logger.warning(
            "Security/Auth exception | User: %s | Route: %s %s | Status: %s | Msg: %s",
            user_id, request.method, request.url.path, exc.status_code, message
        )
    else:
        logger.info(
            "HTTP exception | User: %s | Route: %s %s | Status: %s | Msg: %s",
            user_id, request.method, request.url.path, exc.status_code, message
        )
    
    return render_error(request, status_code=exc.status_code, message=message)


async def app_service_exception_handler(request: Request, exc: AppServiceException):
    user_id = getattr(request.state, "user_id", "Anonymous")
    
    logger.warning(
        "Business logic exception | User: %s | Route: %s %s | Status: %s | Msg: %s",
        user_id, request.method, request.url.path, exc.status_code, exc.message
    )
    
    return render_error(request, status_code=exc.status_code, message=exc.message)



async def global_unhandled_exception_handler(request: Request, exc: Exception):
    user_id = getattr(request.state, "user_id", "Anonymous")
    
    logger.error(
        "CRITICAL UNHANDLED EXCEPTION | User: %s | Route: %s %s",
        user_id, request.method, request.url.path,
        exc_info=True
    )
    
    return render_error(
        request, 
        status_code=500, 
        message="Internal server error."
    )


def register_auth_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, fastapi_validation_exception_handler)
    app.add_exception_handler(ValidationError, fastapi_validation_exception_handler) 
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(AppServiceException, app_service_exception_handler)
    app.add_exception_handler(Exception, global_unhandled_exception_handler)
