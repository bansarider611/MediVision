import asyncio
import httpx

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from middleware.safety import SafetyMiddleware


ORIGIN = "http://localhost:5173"


def create_test_app():

    app = FastAPI()

    @app.post("/analyze")
    async def analyze(request: Request):

        body = await request.body()

        await asyncio.sleep(0.3)

        return {"size": len(body)}

    @app.get("/")
    async def health():

        return {"status": "active"}

    app.add_middleware(
        SafetyMiddleware,
        max_body_size=1024,
        rate_limit=100,
        window_seconds=60,
        max_concurrent=2,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[ORIGIN],
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    return app


async def test_concurrency():

    app = create_test_app()

    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:

        responses = await asyncio.gather(
            *[
                client.post(
                    "/analyze",
                    content=b"test image",
                    headers={"Origin": ORIGIN},
                )
                for _ in range(5)
            ]
        )

        statuses = [
            response.status_code
            for response in responses
        ]

        print("Concurrent statuses:", statuses)

        assert statuses.count(200) == 2

        assert statuses.count(429) == 3

        print("PASS: Maximum concurrency enforced")

        for response in responses:

            if response.status_code == 429:

                assert "Retry-After" in response.headers

                assert (
                    response.headers.get(
                        "access-control-allow-origin"
                    ) == ORIGIN
                )

        print("PASS: CORS on HTTP 429 responses")

        response = await client.post(
            "/analyze",
            content=b"recovery request",
        )

        assert response.status_code == 200

        print("PASS: Recovery after concurrent requests")


async def test_oversized_request():

    app = create_test_app()

    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:

        response = await client.post(
            "/analyze",
            content=b"x" * 1025,
            headers={"Origin": ORIGIN},
        )

        assert response.status_code == 413

        assert (
            response.headers.get(
                "access-control-allow-origin"
            ) == ORIGIN
        )

        print("PASS: CORS on HTTP 413 responses")

        response = await client.post(
            "/analyze",
            content=b"valid request",
        )

        assert response.status_code == 200

        print("PASS: Recovery after oversized request")


async def test_upload_timeout():

    app = create_test_app()

    transport = httpx.ASGITransport(app=app)

    async def slow_upload():

        yield b"first chunk"

        await asyncio.sleep(8)

        yield b"second chunk"

        await asyncio.sleep(8)

        yield b"third chunk"

    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
        timeout=30,
    ) as client:

        print("Testing total upload deadline...")

        response = await client.post(
            "/analyze",
            content=slow_upload(),
            headers={"Origin": ORIGIN},
        )

        assert response.status_code == 408

        print("PASS: Total upload timeout enforced")

        assert (
            response.headers.get(
                "access-control-allow-origin"
            ) == ORIGIN
        )

        print("PASS: CORS on HTTP 408 responses")

        response = await client.post(
            "/analyze",
            content=b"recovery request",
        )

        assert response.status_code == 200

        print("PASS: Recovery after upload timeout")


async def main():

    print("=" * 60)
    print("MEDIVISION ADVANCED API SAFETY TESTS")
    print("=" * 60)

    await test_concurrency()

    await test_oversized_request()

    await test_upload_timeout()

    print("=" * 60)
    print("ALL 8 ADVANCED SAFETY CHECKS PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())