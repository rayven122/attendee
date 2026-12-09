from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch

from bots.bot_controller.azure_file_uploader import AzureFileUploader
from bots.bot_controller.s3_file_uploader import S3FileUploader


class RecordingUploadErrorTests(TestCase):
    def test_s3_failure_is_visible_before_caller_deletes_recording(self):
        with TemporaryDirectory() as directory, patch("bots.bot_controller.s3_file_uploader.boto3.client") as factory:
            recording = Path(directory) / "recording.mp4"
            recording.write_bytes(b"test")
            factory.return_value.upload_file.side_effect = OSError("storage unavailable")
            uploader = S3FileUploader("test-bucket", "recording.mp4")
            callback = MagicMock()
            uploader.upload_file(str(recording), callback)
            with self.assertRaisesRegex(RuntimeError, "Recording upload failed"):
                uploader.wait_for_upload()
            callback.assert_called_once_with(False)
            self.assertTrue(recording.exists())

    def test_s3_success_allows_cleanup(self):
        with TemporaryDirectory() as directory, patch("bots.bot_controller.s3_file_uploader.boto3.client"):
            recording = Path(directory) / "recording.mp4"
            recording.write_bytes(b"test")
            uploader = S3FileUploader("test-bucket", "recording.mp4")
            uploader.upload_file(str(recording))
            uploader.wait_for_upload()
            uploader.delete_file(str(recording))
            self.assertFalse(recording.exists())

    def test_azure_failure_is_visible_before_caller_deletes_recording(self):
        with TemporaryDirectory() as directory, patch(
            "bots.bot_controller.azure_file_uploader.BlobServiceClient.from_connection_string"
        ) as factory:
            recording = Path(directory) / "recording.mp4"
            recording.write_bytes(b"test")
            factory.return_value.get_blob_client.return_value.upload_blob.side_effect = OSError("storage unavailable")
            uploader = AzureFileUploader("container", "recording.mp4", "test", None, None)
            callback = MagicMock()
            uploader.upload_file(str(recording), callback)
            with self.assertRaisesRegex(RuntimeError, "Recording upload failed"):
                uploader.wait_for_upload()
            callback.assert_called_once_with(False)
            self.assertTrue(recording.exists())
