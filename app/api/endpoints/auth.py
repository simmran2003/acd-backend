from urllib.parse import urlencode

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse


def register_auth_endpoints(app: FastAPI) -> None:
    @app.get("/auth/github/login", tags=["Authentication"])
    async def github_login(request: Request):
        oauth_service = request.app.state.github_oauth_service

        authorization_url, state = (
            oauth_service.create_authorization_request()
        )

        response = RedirectResponse(
            url=authorization_url,
            status_code=302,
        )

        response.set_cookie(
            key="github_oauth_state",
            value=state,
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=600,
            path="/auth/github/callback",
        )

        return response

    @app.get("/auth/github/callback", tags=["Authentication"])
    async def github_callback(
        request: Request,
        code: str | None = None,
        state: str | None = None,
        error: str | None = None,
    ):
        frontend_url = (
            request.app.state.settings.frontend_url.rstrip("/")
        )

        def redirect_with_error(error_code: str):
            response = RedirectResponse(
                url=(
                    f"{frontend_url}/?"
                    f"{urlencode({'auth_error': error_code})}"
                ),
                status_code=303,
            )

            response.delete_cookie(
                key="github_oauth_state",
                path="/auth/github/callback",
            )

            return response

        if error:
            return redirect_with_error(
                "github_authorization_denied"
            )

        expected_state = request.cookies.get("github_oauth_state")
        oauth_service = request.app.state.github_oauth_service

        if not code or not state or not expected_state:
            return redirect_with_error("invalid_oauth_request")

        if not oauth_service.validate_state(expected_state, state):
            return redirect_with_error("invalid_oauth_state")

        github_user = oauth_service.authenticate_user(code)

        user_service = request.app.state.user_service
        user_service.get_or_create_from_github(github_user)

        response = RedirectResponse(
            url=frontend_url,
            status_code=303,
        )

        response.delete_cookie(
            key="github_oauth_state",
            path="/auth/github/callback",
        )

        return response
