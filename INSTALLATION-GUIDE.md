# Installation Guide – AWS S3 File Upload Monitoring & Alerting

This guide explains how to build and deploy a serverless AWS file upload monitoring and alerting solution using Amazon S3, AWS Lambda, IAM, CloudWatch and Amazon SNS.

The project automatically detects S3 object uploads, processes event information using Python, creates custom CloudWatch metrics and sends email notifications when an alarm is triggered.


## GitHub Repository

**Repository Name:** `AWS-S3-Lambda-File-Upload-Monitoring-Project`

**Repository URL:** [AWS-S3-Lambda-File-Upload-Monitoring-Project](https://github.com/Irfan-devops1/AWS-S3-Lambda-File-Upload-Monitoring-Project)

### Clone the Repository

Clone the project to your local machine:

```bash
git clone https://github.com/Irfan-devops1/AWS-S3-Lambda-File-Upload-Monitoring-Project.git
```

Navigate to the project directory:

```bash
cd AWS-S3-Lambda-File-Upload-Monitoring-Project
```

Verify the project files:

```bash
ls -lah
```

The repository contains the Lambda Python source code, project screenshots, README documentation, and installation instructions.



## 1. Prerequisites

Required:

- AWS account.
- Access to AWS Management Console.
- Permission to create S3 buckets, IAM roles, Lambda functions, CloudWatch resources and SNS topics.
- A valid email address for notifications.
- Local computer with a text editor.
- Internet access.

**AWS Region:** Asia Pacific (Mumbai) – `ap-south-1`.

Use the same region for the S3 bucket, Lambda, CloudWatch resources and SNS topic.

## 2. Create Amazon S3 Bucket

Open the Amazon S3 Console:

https://console.aws.amazon.com/s3/

Click **Create bucket**.

Configure the bucket:

| Setting | Value |
|---|---|
| Bucket type | General purpose |
| Bucket name | Your globally unique bucket name |
| Region | ap-south-1 |
| Object Ownership | Bucket owner enforced |
| Block Public Access | Keep all four options enabled |
| Versioning | Disabled for this demonstration |
| Encryption | Keep default encryption enabled |

For this project, the bucket name used was:

`irfan-s3-upload-monitoring-bucket`

Click **Create bucket**.

The bucket should remain private because this project does not require public access to uploaded objects.

![S3 Bucket Test File Upload](screenshots/07-s3-test-file-upload.png)

## 3. Create IAM Execution Role

Open IAM:

https://console.aws.amazon.com/iam/

Navigate to:

**Access management → Roles → Create role**

Select:

| Setting | Value |
|---|---|
| Trusted entity type | AWS service |
| Service | Lambda |
| Use case | Lambda |

Click Next.

Search for and select:

`AWSLambdaBasicExecutionRole`

This managed policy permits the Lambda function to create and write CloudWatch Logs.

Click Next.

Set the role name:

`S3UploadMonitoringLambdaRole`

Click Create role.

Do not attach broad S3 permissions. The Lambda function only processes event information and does not download, modify or delete the uploaded object.

## 4. Create AWS Lambda Function

Open the Lambda Console:

https://console.aws.amazon.com/lambda/home?region=ap-south-1

Click **Create function**.

Choose **Author from scratch**.

Configure:

| Setting | Value |
|---|---|
| Function name | S3UploadMonitoringFunction |
| Runtime source | AWS-managed runtimes |
| Runtime | Python 3.15 |
| Architecture | x86_64, if available |
| Execution role | Use an existing role |
| Existing role | S3UploadMonitoringLambdaRole |

Use the additional settings to select the existing execution role.

Click **Create function**.

## 5. Configure Python Lambda Function

Open the Lambda function.

Navigate to:

**Code → lambda_function.py**

Replace the default code with:

```python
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
        logger.warning(
            "No S3 event records found: %s",
            json.dumps(event)
        )
        return {
            "statusCode": 400,
            "body": "No S3 event records found"
        }

    processed_objects = []

    for record in records:

        s3_info = record.get("s3", {})

        bucket_name = s3_info.get(
            "bucket", {}
        ).get("name", "unknown")

        object_info = s3_info.get("object", {})

        file_name = unquote_plus(
            object_info.get("key", ""),
            encoding="utf-8"
        )

        file_size = object_info.get("size", 0)

        event_name = record.get(
            "eventName", "unknown"
        )

        event_time = record.get(
            "eventTime", "unknown"
        )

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

    logger.info(
        "Successfully processed %s uploaded object(s)",
        len(processed_objects)
    )

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "S3 upload event processed successfully",
            "uploaded_objects": processed_objects
        })
    }
```

Click **Deploy**.

The function processes the S3 event records and writes upload details to CloudWatch Logs.

## 6. Configure S3 Event Trigger

Open the Lambda function overview.

Click **Add trigger**.

Select S3 as the event source.

Configure:

| Setting | Value |
|---|---|
| Source | S3 |
| Bucket | irfan-s3-upload-monitoring-bucket |
| Event type | All object create events |
| Prefix | Leave blank |
| Suffix | Leave blank |

Add the trigger.

AWS configures the S3 notification and the permission required for S3 to invoke Lambda.

The Lambda function does not write objects back to the bucket, so there is no recursive upload loop.

![Lambda S3 Trigger Overview](screenshots/06-s3-lambda-event-trigger.png)

## 7. Upload a Test File

Open your S3 bucket.

Click:

**Upload → Add files**

Create a text file named:

`s3-upload-test.txt`

Example content:

```text
AWS S3 Lambda File Upload Monitoring Project

Project: S3 File Upload Monitoring & Alerting

Developer: Irfan Ahmad
Role: DevOps Engineer

AWS Region: ap-south-1
S3 Bucket: irfan-s3-upload-monitoring-bucket
Lambda Function: S3UploadMonitoringFunction

Purpose:
This file is uploaded to Amazon S3 to test automatic
event detection using AWS Lambda.

Expected Result:
1. Amazon S3 detects the file upload.
2. AWS Lambda is triggered automatically.
3. Lambda captures the file name, bucket name,
   file size and upload timestamp.
4. CloudWatch records the execution logs.
```

Upload the file.

## 8. Verify Lambda Execution in CloudWatch Logs

Open the CloudWatch Console:

https://console.aws.amazon.com/cloudwatch/home?region=ap-south-1

Navigate to:

**Log Management → Log groups**

Find:

`/aws/lambda/S3UploadMonitoringFunction`

Open the log group and select the latest log stream.

The logs should contain entries similar to:

```text
S3 Upload Monitoring Function Started

S3 UPLOAD DETECTED |
Bucket: irfan-s3-upload-monitoring-bucket |
File: s3-upload-test.txt |
Size: 584 bytes |
Event: ObjectCreated:Put

Successfully processed 1 uploaded object(s)
```

CloudWatch automatically creates the Lambda log group when the function first writes logs, provided its execution role has the required logging permissions.

![CloudWatch S3 Upload Event Logs](screenshots/10-cloudwatch-s3-upload-event-logs.png)

## 9. Create CloudWatch Metric Filter

Open the Lambda log group:

`/aws/lambda/S3UploadMonitoringFunction`

Select:

**Actions → Create metric filter**

Under Filter pattern, enter:

```text
"S3 UPLOAD DETECTED"
```

This pattern matches the upload detection message written by the Lambda function.

For the test data, use:

```text
S3 UPLOAD DETECTED | Bucket: irfan-s3-upload-monitoring-bucket | File: s3-upload-test.txt | Size: 584 bytes | Event: ObjectCreated:Put
```

Select Custom log data and click **Test pattern**.

After confirming a matching event, click Next.

Configure:

| Setting | Value |
|---|---|
| Filter name | S3UploadEventFilter |
| Metric namespace | S3UploadMonitoring |
| Metric name | UploadCount |
| Metric value | 1 |
| Unit | Leave default |

If configuring a default value, use the value selected for the project and understand that default-value datapoints can affect alarm state evaluation.

Click **Create metric filter**.

Metric filters process newly ingested log events. They do not retroactively process older log entries.

![CloudWatch S3 Upload Metric Filter](screenshots/11-cloudwatch-s3-upload-metric-filter.png)

## 10. Verify CloudWatch Custom Metric

Open:

**CloudWatch → Metrics → All metrics**

Navigate to:

**Custom namespaces → S3UploadMonitoring → Metrics with no dimensions**

Select:

`UploadCount`

Under Graphed metrics, configure:

| Setting | Value |
|---|---|
| Statistic | Sum |
| Period | 1 minute |
| Graph type | Line |

Upload the test file again if a new datapoint is required.

Wait for metric data to arrive.

Because this is an event-based metric, the graph may display individual data points rather than a continuous line.

A value of `1` represents one matching upload event during the corresponding period.

![CloudWatch S3 Upload Count Metric](screenshots/12-cloudwatch-s3-upload-count-metric.png)

## 11. Create Amazon SNS Topic

Open:

https://ap-south-1.console.aws.amazon.com/sns/v3/home?region=ap-south-1

Navigate to:

**Topics → Create topic**

Configure:

| Setting | Value |
|---|---|
| Type | Standard |
| Name | S3UploadMonitoringAlerts |
| Display name | S3 Upload Alerts |

Leave other settings at their defaults.

Click **Create topic**.

![SNS Upload Monitoring Topic](screenshots/13-sns-upload-monitoring-topic.png)

## 12. Subscribe Email Address to SNS

Open the topic:

`S3UploadMonitoringAlerts`

Under Subscriptions, click **Create subscription**.

Configure:

| Setting | Value |
|---|---|
| Protocol | Email |
| Endpoint | Your email address |

Click Create subscription.

Open your email inbox.

Find the AWS SNS subscription confirmation email and click **Confirm subscription**.

Return to SNS → Subscriptions and refresh.

The subscription must show:

`Confirmed`

A pending subscription cannot receive SNS email notifications.

![SNS Email Subscription Confirmed](screenshots/16-sns-subscription-confirmed.png)

## 13. Create CloudWatch Alarm

Open:

**CloudWatch → Metrics → S3UploadMonitoring → UploadCount**

Select UploadCount and choose Create alarm.

Alternatively, open the CloudWatch Alarms section and start a new metric alarm.

Configure the metric:

| Setting | Value |
|---|---|
| Namespace | S3UploadMonitoring |
| Metric | UploadCount |
| Statistic | Sum |
| Period | 1 minute |

Configure the threshold:

| Setting | Value |
|---|---|
| Threshold type | Static |
| Condition | Greater than or equal |
| Threshold | 1 |
| Evaluation periods | 1 |
| Datapoints to alarm | 1 out of 1 |
| Missing data treatment | Treat missing data as not breaching |

Configure the notification:

- Alarm state trigger: In alarm.
- Select an existing SNS topic.
- Choose `S3UploadMonitoringAlerts`.

Set the alarm details:

**Alarm name:**

`S3UploadDetectedAlarm`

**Description:**

`Detects successful S3 file upload events processed by the S3UploadMonitoringFunction Lambda function. Triggers an SNS email notification when the UploadCount metric reaches or exceeds 1 within a one-minute period.`

Review the configuration and click Create alarm.

![CloudWatch S3 Upload Detection Alarm](screenshots/17-cloudwatch-s3-upload-detection-alarm.png)

## 14. Test CloudWatch Alarm

Upload `s3-upload-test.txt` to your S3 bucket again.

Verify that:

1. S3 generates an ObjectCreated event.
2. Lambda executes automatically.
3. CloudWatch Logs records the upload details.
4. The metric filter detects the log message.
5. UploadCount receives a metric datapoint.
6. CloudWatch evaluates the alarm.

The expected state after the metric crosses the threshold is:

`ALARM`

![CloudWatch S3 Upload Alarm In Alarm](screenshots/18-cloudwatch-s3-upload-alarm-in-alarm.png)

## 15. Verify Gmail Notification

Open the email address subscribed to SNS.

When `S3UploadDetectedAlarm` transitions into ALARM, Amazon SNS should deliver the notification.

Verify the email contains the alarm information.

If you do not receive an email:

- Check that the SNS subscription is Confirmed.
- Check that the CloudWatch alarm has an enabled SNS action.
- Open the alarm History tab.
- Verify whether the SNS action was executed.
- Check Spam and other email folders.

![Gmail S3 Upload Alarm Notification](screenshots/19-gmail-s3-upload-alarm-notification.png)

## 16. Verify CloudWatch Alarm Recovery

The upload metric is event-driven rather than continuous.

When the alarm's evaluation window no longer contains breaching datapoints, and missing data is treated as not breaching, the alarm can return to:

`OK`

Verify the recovery in CloudWatch Alarms.

![CloudWatch S3 Upload Alarm OK State](screenshots/20-cloudwatch-s3-upload-alarm-ok-state.png)

**Notification behaviour:** CloudWatch sends alarm actions when the alarm changes state. It does not guarantee one email for every upload if the alarm remains in ALARM continuously.

## 17. Troubleshooting

### Lambda function is not triggered

Verify:

- S3 bucket and Lambda function use the same region.
- S3 event trigger is enabled.
- The event type includes ObjectCreated.
- The Lambda resource policy permits S3 invocation.

### CloudWatch log group is missing

Verify:

- Lambda has been invoked.
- The execution role includes AWSLambdaBasicExecutionRole.
- The Lambda execution logs show no permission errors.

### Custom metric graph is empty

Verify:

- The metric filter is attached to the correct Lambda log group.
- The filter pattern matches the Lambda log message.
- A new upload was performed after creating the metric filter.
- Statistic is Sum and period is 1 minute.
- The selected graph time range includes the upload event.

Metric filters do not process historical logs.

### SNS email is not received

Verify:

- SNS subscription status is Confirmed.
- CloudWatch alarm has the correct SNS topic selected.
- Alarm actions are enabled.
- Alarm History shows whether the action executed.
- Check Spam and Promotions folders.

### Alarm shows Insufficient data

For intermittent upload metrics, set missing data treatment to not breaching.

Allow time for new metric datapoints to be collected and evaluated.

## 18. AWS Resource Cleanup

After testing, delete resources that are no longer needed to avoid ongoing AWS charges.

Before cleanup, preserve your Lambda source code and project screenshots locally.

Recommended deletion sequence:

1. Delete the CloudWatch alarm `S3UploadDetectedAlarm`.
2. Delete the metric filter `S3UploadEventFilter`.
3. Delete the SNS email subscription.
4. Delete the SNS topic `S3UploadMonitoringAlerts`.
5. Remove the S3 trigger from the Lambda function.
6. Delete `S3UploadMonitoringFunction`.
7. Delete the Lambda execution role `S3UploadMonitoringLambdaRole`.
8. Delete the CloudWatch log group `/aws/lambda/S3UploadMonitoringFunction`.
9. Delete test objects from the S3 bucket.
10. Empty and delete the S3 bucket.

Confirm that each resource is no longer required before deleting it.

## 19. Security Best Practices

- Keep S3 Block Public Access enabled.
- Do not store AWS access keys in Lambda source code.
- Use IAM permissions with least privilege.
- Keep test files small.
- Avoid exposing AWS resources publicly.
- Review CloudWatch logs before sharing screenshots.
- Remove unused AWS resources after testing.

---

## Author

**Irfan Ahmad**

**DevOps Engineer**

- GitHub: [Irfan-devops1](https://github.com/Irfan-devops1)
- LinkedIn: [Irfan Ahmad](https://linkedin.com/in/irfan-ahmad-1b52098b)

**Project URL:** [AWS-S3-Lambda-File-Upload-Monitoring-Project](https://github.com/Irfan-devops1/AWS-S3-Lambda-File-Upload-Monitoring-Project)

**Project:** AWS S3 File Upload Monitoring & Alerting

**Cloud Platform:** Amazon Web Services (AWS)

**Services:** Amazon S3, AWS Lambda, IAM, CloudWatch and Amazon SNS
