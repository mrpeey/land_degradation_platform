import os

from google.cloud import storage


def upload_to_gcs(bucket_name: str, source_file_name: str, destination_blob_name: str) -> None:
    """Upload a local file to a GCS bucket path.

    Requires GOOGLE_APPLICATION_CREDENTIALS and (optionally) GCP_PROJECT env vars.
    """
    client = storage.Client(project=os.getenv("GCP_PROJECT"))
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(destination_blob_name)
    blob.upload_from_filename(source_file_name)
    print(f"File {source_file_name} uploaded to gs://{bucket_name}/{destination_blob_name}.")


def download_from_gcs(bucket_name: str, source_blob_name: str, destination_file_name: str) -> None:
    """Download a blob from GCS to a local file path.

    Creates parent directories if needed.
    """
    os.makedirs(os.path.dirname(destination_file_name) or ".", exist_ok=True)
    client = storage.Client(project=os.getenv("GCP_PROJECT"))
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(source_blob_name)
    blob.download_to_filename(destination_file_name)
    print(f"Downloaded gs://{bucket_name}/{source_blob_name} to {destination_file_name}.")
