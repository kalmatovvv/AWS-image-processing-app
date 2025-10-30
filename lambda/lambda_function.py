import os
import boto3
import urllib.parse

s3 = boto3.client("s3")

def lambda_handler(event, context):
    """
    Simple processor that copies the uploaded S3 object to DEST_BUCKET
    under processed/<original-key> and adds metadata. No Pillow or native libs.
    """
    dest_bucket = os.environ.get("DEST_BUCKET")
    if not dest_bucket:
        raise Exception("DEST_BUCKET environment variable not set")

    for record in event.get("Records", []):
        try:
            src_bucket = record["s3"]["bucket"]["name"]
            src_key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        except KeyError:
            print("Skipping record, missing S3 info:", record)
            continue

        try:
            resp = s3.get_object(Bucket=src_bucket, Key=src_key)
            body = resp["Body"].read()
            content_type = resp.get("ContentType", "application/octet-stream")
        except Exception as e:
            print(f"Error downloading s3://{src_bucket}/{src_key}: {e}")
            raise

        processed_key = f"processed/{src_key}"

        try:
            s3.put_object(
                Bucket=dest_bucket,
                Key=processed_key,
                Body=body,
                ContentType=content_type,
                Metadata={"processed": "true"}
            )
            print(f"Copied s3://{src_bucket}/{src_key} -> s3://{dest_bucket}/{processed_key}")
        except Exception as e:
            print(f"Error uploading to s3://{dest_bucket}/{processed_key}: {e}")
            raise

    return {"status": "ok"}
