import hashlib
import tempfile

from pathlib import Path
from unittest.mock import patch

from services import model_downloader as downloader


def expect_error(error_type, function):

    try:

        function()

    except error_type:

        return

    raise AssertionError(
        f"Expected {error_type.__name__}"
    )


def run_tests():

    print("=" * 60)
    print("MEDIVISION MODEL DOWNLOADER TESTS")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as directory:

        root = Path(directory)

        checkpoint = root / "best_model.pth"

        source = root / "downloaded.pth"

        contents = b"test checkpoint contents"

        expected_hash = hashlib.sha256(
            contents
        ).hexdigest()

        with patch.object(
            downloader,
            "MODEL_PATH",
            checkpoint
        ), patch.object(
            downloader,
            "MODEL_SHA256",
            expected_hash
        ):

            # Test 1: SHA256 calculation.

            source.write_bytes(contents)

            assert (
                downloader.calculate_sha256(source)
                == expected_hash
            )

            print("PASS: SHA256 calculation")

            # Test 2: Valid checkpoint.

            assert downloader.verify_checkpoint(source)

            print("PASS: Valid checkpoint accepted")

            # Test 3: Invalid checkpoint.

            checkpoint.write_bytes(b"invalid")

            assert not downloader.verify_checkpoint(
                checkpoint
            )

            expect_error(
                downloader.ModelDownloadError,
                downloader.ensure_model_checkpoint
            )

            print("PASS: Invalid checkpoint rejected")

            # Test 4: Existing checkpoint reused.

            checkpoint.write_bytes(contents)

            with patch.object(
                downloader,
                "hf_hub_download"
            ) as mock_download:

                result = (
                    downloader.ensure_model_checkpoint()
                )

                assert result == checkpoint

                mock_download.assert_not_called()

            print("PASS: Existing checkpoint reused")

            # Test 5: Missing development checkpoint.

            checkpoint.unlink()

            with patch.object(
                downloader,
                "MODEL_DOWNLOAD_ENABLED",
                False
            ):

                expect_error(
                    FileNotFoundError,
                    downloader.ensure_model_checkpoint
                )

            print("PASS: Development missing-file error")

            # Test 6: Missing deployment token.

            with patch.object(
                downloader,
                "MODEL_DOWNLOAD_ENABLED",
                True
            ), patch.dict(
                "os.environ",
                {"HF_TOKEN": ""}
            ):

                expect_error(
                    downloader.ModelDownloadError,
                    downloader.ensure_model_checkpoint
                )

            print("PASS: Missing token rejected")

            # Test 7: Successful simulated download.

            with patch.object(
                downloader,
                "MODEL_DOWNLOAD_ENABLED",
                True
            ), patch.dict(
                "os.environ",
                {"HF_TOKEN": "mock-test-token"}
            ), patch.object(
                downloader,
                "hf_hub_download",
                return_value=str(source)
            ) as mock_download:

                result = (
                    downloader.ensure_model_checkpoint()
                )

                assert result == checkpoint

                assert checkpoint.read_bytes() == contents

                assert downloader.verify_checkpoint(
                    checkpoint
                )

                mock_download.assert_called_once()

            print("PASS: Automatic download and verification")

            # Test 8: Corrupted remote checkpoint.

            checkpoint.unlink()

            source.write_bytes(b"corrupted checkpoint")

            with patch.object(
                downloader,
                "MODEL_DOWNLOAD_ENABLED",
                True
            ), patch.dict(
                "os.environ",
                {"HF_TOKEN": "mock-test-token"}
            ), patch.object(
                downloader,
                "hf_hub_download",
                return_value=str(source)
            ):

                expect_error(
                    downloader.ModelDownloadError,
                    downloader.ensure_model_checkpoint
                )

                assert not checkpoint.exists()

            print("PASS: Corrupted download rejected")

            # Test 9: Download failure.

            with patch.object(
                downloader,
                "MODEL_DOWNLOAD_ENABLED",
                True
            ), patch.dict(
                "os.environ",
                {"HF_TOKEN": "mock-test-token"}
            ), patch.object(
                downloader,
                "hf_hub_download",
                side_effect=RuntimeError(
                    "Simulated network failure"
                )
            ):

                expect_error(
                    downloader.ModelDownloadError,
                    downloader.ensure_model_checkpoint
                )

                assert not checkpoint.exists()

            print("PASS: Download failure handled")

    print("=" * 60)
    print("ALL 9 MODEL DOWNLOADER TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":

    run_tests()