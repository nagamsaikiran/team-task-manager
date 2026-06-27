from slowapi import Limiter
from slowapi.util import get_remote_address

# Shared rate limiter keyed by client IP. Imported by main.py (registration)
# and by routes that need per-endpoint limits.
limiter = Limiter(key_func=get_remote_address)
