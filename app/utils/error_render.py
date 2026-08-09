from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates


templates = Jinja2Templates(directory="templates")


def render_error(request: Request, status_code: int, message: str):
    accept = request.headers.get("accept", "")
    
    if "text/html" in accept:
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context={"status_code": status_code, "message": message},
            status_code=status_code
        )
    
    return JSONResponse(
        status_code=status_code, 
        content={"message": message}
    )
