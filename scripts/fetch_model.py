import argparse
import os

from src.terra_genesis.gcs import download_from_gcs


def main():
    parser = argparse.ArgumentParser(description="Fetch model file from GCS to local path")
    parser.add_argument(
        "--bucket",
        default=os.getenv("MODEL_GCS_BUCKET"),
        help="GCS bucket name",
    )
    parser.add_argument(
        "--blob",
        default=os.getenv("MODEL_GCS_BLOB"),
        help="GCS blob path (e.g., models/model.keras)",
    )
    parser.add_argument(
        "--dest",
        default=os.getenv("MODEL_PATH", os.path.join("models", "model.keras")),
        help="Local destination file path",
    )
    args = parser.parse_args()

    if not args.bucket or not args.blob:
        raise SystemExit(
            (
                "Missing bucket/blob. Provide --bucket and --blob or set "
                "MODEL_GCS_BUCKET/MODEL_GCS_BLOB."
            )
        )

    download_from_gcs(args.bucket, args.blob, args.dest)
    print(f"Model downloaded to {args.dest}")


if __name__ == "__main__":
    main()
