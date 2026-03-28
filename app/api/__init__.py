from fastapi import FastAPI


def configure_api(app: FastAPI) -> None:
    from . import users
    from . import auth
    from . import documents
    from . import chat_sessions
    from . import messages

    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(documents.router)
    app.include_router(chat_sessions.router)
    app.include_router(messages.router)