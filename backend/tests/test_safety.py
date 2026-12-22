from fastapi import FastAPI, Request

from fastapi.testclient import TestClient

from middleware.safety import SafetyMiddleware


def create_test_app():

    app = FastAPI()

    @app.get("/")
    async def health():

        return {"status": "active"}

    @app.post("/upload")
    @app.post("/predict")
    @app.post("/analyze")
    async def process(request: Request):

        body = await request.body()

        return {"size": len(body)}

    app.add_middleware(
        SafetyMiddleware,
        max_body_size=1024,
        rate_limit=3,
        window_seconds=60,
        max_concurrent=2,
    )

    return app


def run_tests():

    print("=" * 60)
    print("MEDIVISION API SAFETY TESTS")
    print("=" * 60)

    # Test 1: Normal requests.

    with TestClient(create_test_app()) as client:

        for path in [
            "/upload",
            "/predict",
            "/analyze",
        ]:

            response = client.post(
                path,
                content=b"valid request",
            )

            assert response.status_code == 200

            assert response.json()["size"] == 13

            print(f"PASS: Normal request - {path}")

    # Test 2: Oversized request.

    with TestClient(create_test_app()) as client:

        response = client.post(
            "/analyze",
            content=b"x" * 1025,
        )

        assert response.status_code == 413

        print("PASS: Oversized request rejected")

    # Test 3: Actual body exceeds declared size.

    with TestClient(create_test_app()) as client:

        response = client.post(
            "/analyze",
            content=b"x" * 1025,
            headers={"Content-Length": "10"},
        )

        assert response.status_code == 413

        print("PASS: Actual request size enforced")

    # Test 4: Invalid Content-Length.

    with TestClient(create_test_app()) as client:

        response = client.post(
            "/analyze",
            content=b"test",
            headers={"Content-Length": "invalid"},
        )

        assert response.status_code == 400

        print("PASS: Invalid Content-Length rejected")

    # Test 5: Shared rate limit.

    with TestClient(create_test_app()) as client:

        for path in [
            "/upload",
            "/predict",
            "/analyze",
        ]:

            response = client.post(
                path,
                content=b"test",
            )

            assert response.status_code == 200

        response = client.post(
            "/analyze",
            content=b"test",
        )

        assert response.status_code == 429

        assert "Retry-After" in response.headers

        print("PASS: Shared rate limit enforced")

        # Test 6: Health endpoint remains accessible.

        response = client.get("/")

        assert response.status_code == 200

        print("PASS: Health endpoint remains available")

    # Test 7: Exact request size boundary.

    with TestClient(create_test_app()) as client:

        response = client.post(
            "/analyze",
            content=b"x" * 1024,
        )

        assert response.status_code == 200

        print("PASS: Exact body size limit accepted")

    print("=" * 60)
    print("ALL INITIAL SAFETY TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":

    run_tests()