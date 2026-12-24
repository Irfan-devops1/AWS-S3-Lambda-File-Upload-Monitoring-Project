
import json
import logging
from urllib.parse import unquote_plus

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):

    logger.info("S3 Upload Monitoring Function Started")

    records = event.get("Records", [])

    if not records:
        logger.warning("No S3 event records found: %s", json.dumps(event))
        return {
            "statusCode": 400,
            "body": "No S3 event records found"
        }

    processed_objects = []

    for record in records:

        s3_info = record.get("s3", {})

        bucket_name = s3_info.get("bucket", {}).get("name", "unknown")

        object_info = s3_info.get("object", {})

        file_name = unquote_plus(
            object_info.get("key", ""),
            encoding="utf-8"
        )

        file_size = object_info.get("size", 0)

        event_name = record.get("eventName", "unknown")

        event_time = record.get("eventTime", "unknown")

        logger.info(
            "S3 UPLOAD DETECTED | Bucket: %s | File: %s | "
            "Size: %s bytes | Event: %s | Time: %s",
            bucket_name,
            file_name,
            file_size,
            event_name,
            event_time
        )

        processed_objects.append({
            "bucket": bucket_name,
            "file_name": file_name,
            "file_size_bytes": file_size,
            "event": event_name,
            "event_time": event_time
        })

    logger.info("Successfully processed %s uploaded object(s)", len(processed_objects))

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "S3 upload event processed successfully",
            "uploaded_objects": processed_objects
        })
    }

