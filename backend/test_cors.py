from fastapi.testclient import TestClient
from main import app


def main():

    print("=" * 60)
    print("MEDIVISION - CORS TESTS")
    print("=" * 60)

    client = TestClient(app)

    allowed_origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ]

    for origin in allowed_origins:

        response = client.options(
            "/analyze",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type"
            }
        )

        assert response.status_code == 200

        assert response.headers.get(
            "access-control-allow-origin"
        ) == origin

        print(f"PASS: Allowed origin - {origin}")

    # Test unauthorized origin

    response = client.options(
        "/analyze",
        headers={
            "Origin": "https://unknown-website.example",
            "Access-Control-Request-Method": "POST"
        }
    )

    assert response.status_code == 400

    assert "access-control-allow-origin" not in response.headers

    print("PASS: Unauthorized origin rejected")

    # Test actual cross-origin health request

    response = client.get(
        "/",
        headers={
            "Origin": "http://localhost:5173"
        }
    )

    assert response.status_code == 200

    assert response.headers.get(
        "access-control-allow-origin"
    ) == "http://localhost:5173"

    print("PASS: Cross-origin health request")

    print("\n" + "=" * 60)
    print("Total tests: 4")
    print("Passed: 4")
    print("Failed: 0")
    print("All CORS tests passed!")
    print("=" * 60)


if __name__ == "__main__":
    main()