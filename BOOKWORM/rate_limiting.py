import os
from dotenv import load_dotenv
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

load_dotenv()

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per hour"],
    key_prefix="bookworm:limit",
    storage_uri=os.getenv(
        "RATELIMIT_STORAGE_URI",
        "memory://"
    ),
    strategy="fixed-window",
    headers_enabled=True
)