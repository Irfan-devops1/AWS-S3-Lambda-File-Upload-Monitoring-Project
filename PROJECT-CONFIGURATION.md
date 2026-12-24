# AWS S3 File Upload Monitoring & Alerting

A serverless AWS DevOps project that automatically detects file uploads to Amazon S3, processes upload events using AWS Lambda, collects monitoring metrics through Amazon CloudWatch, and sends email notifications using Amazon SNS.

The project demonstrates event-driven automation, serverless computing, centralized logging, custom metrics, monitoring alarms and automated email notifications.

## Project Overview

This project implements an automated file upload monitoring and alerting solution using AWS managed services.

Whenever a user uploads a file to an Amazon S3 bucket:

1. Amazon S3 generates an object-created event.
2. AWS Lambda is automatically triggered.
3. Lambda processes the event and extracts file information.
4. CloudWatch Logs stores the execution details.
5. A CloudWatch metric filter detects successful upload events.
6. CloudWatch records the upload count as a custom metric.
7. A CloudWatch alarm evaluates the metric.
8. Amazon SNS sends an email notification when the alarm enters the ALARM state.

## Architecture

The following architecture represents the complete project workflow.

```mermaid
flowchart TD
    A[User Uploads File]
    B[Amazon S3 Bucket]
    C[AWS Lambda Function]
    D[CloudWatch Logs]
    E[CloudWatch Metric Filter]
    F[Custom Metric: UploadCount]
    G[CloudWatch Alarm]
    H[Amazon SNS Topic]
    I[Gmail Notification]

    A --> B
    B -->|ObjectCreated Event| C
    C -->|Upload Details| D
    D --> E
    E --> F
    F --> G
    G -->|ALARM State| H
    H --> I
```

## AWS Services and Technology Stack

| Technology | Purpose |
|---|---|
| Amazon S3 | File storage and upload event generation |
| AWS Lambda | Serverless Python event processing |
| AWS IAM | Secure execution permissions |
| Amazon CloudWatch Logs | Lambda execution logging |
| CloudWatch Metric Filters | Detect S3 upload events from logs |
| CloudWatch Custom Metrics | Track upload count |
| CloudWatch Alarms | Detect upload activity |
| Amazon SNS | Email notification delivery |
| Python | Lambda function implementation |

## Project Configuration

| Component | Configuration |
|---|---|
| AWS Region | ap-south-1 (Mumbai) |
| S3 Bucket | irfan-s3-upload-monitoring-bucket |
| Lambda Function | S3UploadMonitoringFunction |
| Runtime | Python 3.15 |
| IAM Execution Role | S3UploadMonitoringLambdaRole |
| CloudWatch Log Group | /aws/lambda/S3UploadMonitoringFunction |
| Metric Filter | S3UploadEventFilter |
| Metric Namespace | S3UploadMonitoring |
| Custom Metric | UploadCount |
| SNS Topic | S3UploadMonitoringAlerts |
| CloudWatch Alarm | S3UploadDetectedAlarm |

## Project Implementation and Screenshots

### Step 1. Create Amazon S3 Bucket

Created an Amazon S3 bucket in the Mumbai region to store files and generate object-created events.

**Bucket:** `irfan-s3-upload-monitoring-bucket`

The bucket is configured as private, with public access blocked.

A test file named `s3-upload-test.txt` was uploaded to validate the event-driven workflow.

![S3 Bucket Test File Upload](screenshots/01-s3-bucket-test-file-upload.png)

### Step 2. AWS Lambda Function and Event Processing

Created the Lambda function `S3UploadMonitoringFunction` using Python 3.15.

The function processes S3 event records and extracts:

- S3 bucket name.
- Uploaded file name.
- File size in bytes.
- S3 event type.
- Upload timestamp.

The function writes structured upload information to CloudWatch Logs.

![CloudWatch S3 Upload Event Logs](screenshots/02-cloudwatch-s3-upload-event-logs.png)

### Step 3. CloudWatch Metric Filter

Created a CloudWatch metric filter to identify successful S3 upload messages in the Lambda execution logs.

**Filter name:** `S3UploadEventFilter`

**Filter pattern:**

```text
"S3 UPLOAD DETECTED"
```

Matching log events generate a custom metric value of `1`.

![CloudWatch S3 Upload Metric Filter](screenshots/03-cloudwatch-s3-upload-metric-filter.png)

### Step 4. CloudWatch Custom Metric

Configured a custom CloudWatch metric to count upload events.

| Setting | Value |
|---|---|
| Namespace | S3UploadMonitoring |
| Metric Name | UploadCount |
| Metric Value | 1 |
| Statistic | Sum |
| Period | 1 minute |

The metric provides visibility into detected S3 upload activity.

![CloudWatch S3 Upload Count Metric](screenshots/04-cloudwatch-s3-upload-count-metric.png)

### Step 5. Create Amazon SNS Topic

Created an Amazon SNS Standard topic to deliver CloudWatch alarm notifications through email.

**SNS Topic:** `S3UploadMonitoringAlerts`

![SNS Upload Monitoring Topic](screenshots/05-sns-upload-monitoring-topic.png)

### Step 6. Configure SNS Email Subscription

Configured an email subscription to receive CloudWatch alarm notifications.

**Protocol:** Email

The subscription was confirmed using the confirmation link delivered by AWS SNS.

![SNS Email Subscription Confirmed](screenshots/06-sns-email-subscription-confirmed.png)

### Step 7. Configure CloudWatch Alarm

Created a CloudWatch metric alarm to detect S3 upload activity.

**Alarm Name:** `S3UploadDetectedAlarm`

| Parameter | Configuration |
|---|---|
| Metric | UploadCount |
| Statistic | Sum |
| Threshold | Greater than or equal to 1 |
| Period | 1 minute |
| Evaluation Periods | 1 |
| Datapoints to Alarm | 1 out of 1 |
| Missing Data Treatment | Not breaching |
| Notification Action | S3UploadMonitoringAlerts |

![CloudWatch S3 Upload Detection Alarm](screenshots/07-cloudwatch-s3-upload-detection-alarm.png)

### Step 8. Verify CloudWatch Alarm State

Uploaded a test file to Amazon S3 and verified that the custom metric triggered the configured CloudWatch alarm.

**Expected alarm state:** ALARM

![CloudWatch S3 Upload Alarm In Alarm](screenshots/08-cloudwatch-s3-upload-alarm-in-alarm.png)

### Step 9. Gmail Email Notification

Verified that Amazon SNS successfully delivered an email notification when the CloudWatch alarm entered the ALARM state.

![Gmail S3 Upload Alarm Notification](screenshots/09-gmail-s3-upload-alarm-notification.png)

### Step 10. Verify Alarm Recovery

After the upload event was no longer breaching the configured evaluation threshold, the CloudWatch alarm returned to the OK state.

This verified the alarm recovery lifecycle.

![CloudWatch S3 Upload Alarm OK State](screenshots/10-cloudwatch-s3-upload-alarm-ok-state.png)

### Step 11. Verify S3 and Lambda Integration

Verified the event source connection between the Amazon S3 bucket and AWS Lambda.

When a file is uploaded, S3 automatically invokes the configured Lambda function.

![Lambda S3 Trigger Overview](screenshots/11-lambda-s3-trigger-overview.png)

## End-to-End Testing and Validation

The following scenarios were successfully tested:

- Created an Amazon S3 bucket.
- Configured an IAM execution role for Lambda.
- Deployed the Python Lambda function.
- Connected S3 ObjectCreated events to Lambda.
- Uploaded a test text file.
- Verified automatic Lambda execution.
- Confirmed upload details in CloudWatch Logs.
- Created a CloudWatch metric filter.
- Verified the custom UploadCount metric.
- Created an SNS topic and confirmed the email subscription.
- Configured the CloudWatch alarm.
- Verified the ALARM state following an S3 upload.
- Received the SNS email notification in Gmail.
- Verified the alarm returned to the OK state.

## Security Considerations

- Amazon S3 bucket configured as private.
- All S3 Block Public Access settings enabled.
- Lambda execution role uses AWSLambdaBasicExecutionRole for CloudWatch logging.
- S3 invokes Lambda through its configured resource-based permission.
- No AWS access keys or passwords stored in the Lambda source code.
- No credentials or private keys committed to GitHub.
- AWS resources should be removed after testing when no longer required.

## Project Structure

```text
AWS-S3-Lambda-File-Upload-Monitoring/
│
├── lambda/
│   └── lambda_function.py
│
├── screenshots/
│   ├── 01-s3-bucket-test-file-upload.png
│   ├── 02-cloudwatch-s3-upload-event-logs.png
│   ├── 03-cloudwatch-s3-upload-metric-filter.png
│   ├── 04-cloudwatch-s3-upload-count-metric.png
│   ├── 05-sns-upload-monitoring-topic.png
│   ├── 06-sns-email-subscription-confirmed.png
│   ├── 07-cloudwatch-s3-upload-detection-alarm.png
│   ├── 08-cloudwatch-s3-upload-alarm-in-alarm.png
│   ├── 09-gmail-s3-upload-alarm-notification.png
│   ├── 10-cloudwatch-s3-upload-alarm-ok-state.png
│   └── 11-lambda-s3-trigger-overview.png
│
├── README.md
└── INSTALLATION-GUIDE.md
```

## Installation Guide

For complete AWS configuration, deployment instructions, Python Lambda code, CloudWatch metric filter configuration, SNS email setup, alarm creation and testing procedures, refer to:

**[INSTALLATION-GUIDE.md](INSTALLATION-GUIDE.md)**



## Author

**Irfan Ahmad**

**DevOps Engineer**

- GitHub: [Irfan-devops1](https://github.com/Irfan-devops1)
- LinkedIn: [Irfan Ahmad](https://linkedin.com/in/irfan-ahmad-1b52098b)

**Project URL:** [AWS-S3-Lambda-File-Upload-Monitoring-Project](https://github.com/Irfan-devops1/AWS-S3-Lambda-File-Upload-Monitoring-Project)

**Project:** AWS S3 File Upload Monitoring & Alerting

**Cloud Platform:** Amazon Web Services (AWS)

**Primary Services:** S3, Lambda, IAM, CloudWatch and SNS
