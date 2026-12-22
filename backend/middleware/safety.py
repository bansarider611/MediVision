import asyncio
import time

from collections import deque

from starlette.responses import JSONResponse


class SafetyMiddleware:

    PROTECTED_PATHS = {
        "/upload",
        "/predict",
        "/analyze",
    }

    def __init__(
        self,
        app,
        max_body_size=6 * 1024 * 1024,
        rate_limit=10,
        window_seconds=60,
        max_concurrent=2,
        max_clients=4096,
    ):

        self.app = app

        self.max_body_size = max_body_size
        self.rate_limit = rate_limit
        self.window_seconds = window_seconds
        self.max_concurrent = max_concurrent
        self.max_clients = max_clients

        self.requests = {}
        self.active_requests = 0

        self.lock = asyncio.Lock()

    # ==============================
    # Error Response
    # ==============================

    async def reject(
        self,
        scope,
        receive,
        send,
        status_code,
        detail,
        retry_after=None,
    ):

        headers = {
            "Cache-Control": "no-store"
        }

        if retry_after is not None:

            headers["Retry-After"] = str(
                retry_after
            )

        response = JSONResponse(
            status_code=status_code,
            content={"detail": detail},
            headers=headers,
        )

        await response(scope, receive, send)

    # ==============================
    # Rate Limit and Concurrency
    # ==============================

    async def acquire(self, client_ip):

        async with self.lock:

            now = time.monotonic()

            cutoff = now - self.window_seconds

            # Remove expired rate-limit records.

            for key, timestamps in list(
                self.requests.items()
            ):

                while (
                    timestamps
                    and timestamps[0] <= cutoff
                ):
                    timestamps.popleft()

                if not timestamps:
                    del self.requests[key]

            timestamps = self.requests.get(
                client_ip
            )

            # Reject excessive requests.

            if (
                timestamps is not None
                and len(timestamps) >= self.rate_limit
            ):
                return "rate_limit"

            # Prevent unlimited client records.

            if (
                timestamps is None
                and len(self.requests) >= self.max_clients
            ):
                return "capacity"

            # Reject when processing capacity is full.

            if (
                self.active_requests
                >= self.max_concurrent
            ):
                return "busy"

            if timestamps is None:

                timestamps = deque()

                self.requests[client_ip] = timestamps

            timestamps.append(now)

            self.active_requests += 1

            return None

    # ==============================
    # Release Processing Slot
    # ==============================

    async def release(self):

        async with self.lock:

            self.active_requests -= 1

    # ==============================
    # ASGI Middleware
    # ==============================

    async def __call__(
        self,
        scope,
        receive,
        send,
    ):

        # Ignore non-HTTP connections.

        if scope["type"] != "http":

            await self.app(scope, receive, send)

            return

        path = scope.get("path", "").rstrip("/")

        method = scope.get("method", "")

        # Protect image-processing endpoints only.

        if (
            method != "POST"
            or path not in self.PROTECTED_PATHS
        ):

            await self.app(scope, receive, send)

            return

        # ==============================
        # Validate Declared Request Size
        # ==============================

        headers = dict(
            scope.get("headers", [])
        )

        content_length = headers.get(
            b"content-length"
        )

        if content_length is not None:

            try:

                declared_size = int(content_length)

                if declared_size < 0:
                    raise ValueError

            except ValueError:

                await self.reject(
                    scope,
                    receive,
                    send,
                    400,
                    "Invalid Content-Length header",
                )

                return

            if declared_size > self.max_body_size:

                await self.reject(
                    scope,
                    receive,
                    send,
                    413,
                    "Request body is too large",
                )

                return

        # ==============================
        # Identify Client
        # ==============================

        client = scope.get("client")

        client_ip = client[0] if client else "unknown"

        rejection = await self.acquire(client_ip)

        if rejection is not None:

            messages = {
                "rate_limit": (
                    "Too many requests. "
                    "Please try again later."
                ),
                "busy": (
                    "Server is busy. "
                    "Please try again shortly."
                ),
                "capacity": (
                    "Server request capacity reached."
                ),
            }

            await self.reject(
                scope,
                receive,
                send,
                429,
                messages[rejection],
                retry_after=(
                    self.window_seconds
                    if rejection == "rate_limit"
                    else 5
                ),
            )

            return

        try:

            # ==============================
            # Validate Actual Request Body
            # ==============================

            body = bytearray()

            # Total upload deadline: 15 seconds.

            deadline = time.monotonic() + 15

            while True:

                try:

                    remaining = (
                        deadline - time.monotonic()
                    )

                    if remaining <= 0:
                        raise asyncio.TimeoutError

                    message = await asyncio.wait_for(
                        receive(),
                        timeout=remaining,
                    )

                except asyncio.TimeoutError:

                    await self.reject(
                        scope,
                        receive,
                        send,
                        408,
                        "Request upload timed out",
                    )

                    return

                # Handle disconnected clients.

                if message["type"] == "http.disconnect":

                    return

                chunk = message.get("body", b"")

                # Enforce actual request body size.

                if (
                    len(body) + len(chunk)
                    > self.max_body_size
                ):

                    await self.reject(
                        scope,
                        receive,
                        send,
                        413,
                        "Request body is too large",
                    )

                    return

                body.extend(chunk)

                if not message.get("more_body", False):

                    break

            # ==============================
            # Replay Validated Request Body
            # ==============================

            request_body = bytes(body)

            del body

            body_sent = False

            async def replay_receive():

                nonlocal body_sent

                if not body_sent:

                    body_sent = True

                    return {
                        "type": "http.request",
                        "body": request_body,
                        "more_body": False,
                    }

                return await receive()

            # Forward request to FastAPI.

            await self.app(
                scope,
                replay_receive,
                send,
            )

        finally:

            # Always release the processing slot.

            await self.release()