from dotenv import load_dotenv
import os

load_dotenv()


def _require(name: str) -> str:
    """Return a required env var or fail fast at startup if it is missing."""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Required environment variable '{name}' is not set. "
            f"Refer to .env.example."
        )
    return value


# Secrets — no insecure fallbacks. Missing values stop the app immediately.
DATABASE_URL = _require("DATABASE_URL")
SECRET_KEY = _require("SECRET_KEY")

ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# Comma-separated list of allowed browser origins for CORS.
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:4200").split(",")
    if origin.strip()
]
