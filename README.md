# Home Network Reliability Monitoring System

## Project Overview

The Home Network Reliability Monitoring System is a lightweight AWS monitoring project that tracks the reliability of a home internet connection.

The system uses a local Python script to check internet availability and latency, then sends custom metrics to Amazon CloudWatch. CloudWatch dashboards visualize network health, while CloudWatch alarms and Amazon SNS send email alerts when the internet connection becomes unavailable or unstable.

## Problem Statement

Many households and small businesses in Ghana experience unreliable internet connectivity. However, most users do not have objective data showing when outages occur, how long they last, or whether the problem is caused by full downtime or poor latency.

This project turns a common complaint such as “the network is bad” into measurable data using AWS monitoring and alerting tools.

## Architecture

```text
Home Laptop / Local Device
        ↓
Python Monitoring Script
        ↓
Amazon CloudWatch Custom Metrics
        ↓
CloudWatch Dashboard
        ↓
CloudWatch Alarms
        ↓
Amazon SNS Email Notification
```

## AWS Services Used

| Service           | Purpose                                                    |
| ----------------- | ---------------------------------------------------------- |
| Amazon CloudWatch | Stores custom metrics and powers dashboards/alarms         |
| Amazon SNS        | Sends email notifications when alarms trigger              |
| AWS IAM           | Provides least-privilege access for publishing metrics     |
| AWS CLI           | Configures local AWS credentials                           |
| Python/Boto3      | Runs the monitoring logic and sends metrics to AWS         |
| GitHub            | Stores code, documentation, screenshots, and project notes |

## Key Features

* Monitors internet availability
* Tracks latency to `8.8.8.8`
* Publishes custom metrics to CloudWatch
* Displays network health on a CloudWatch dashboard
* Sends email alerts using SNS
* Buffers metrics locally when CloudWatch is unreachable
* Uploads buffered records once connectivity returns
* Documents real implementation issues and troubleshooting steps

## Phase 1: Project Foundation

### Steps Completed

1. Created the GitHub repository.
2. Created the project folder structure.
3. Added `README.md`.
4. Added `.gitignore`.
5. Added `requirements.txt`.
6. Added `docs/project-notes.md`.
7. Pushed the initial project to GitHub.

### `.gitignore`

```text
.env
*.pem
*.key
*.csv
__pycache__/
.venv/
logs/
metric_buffer.jsonl
```

## Phase 2: AWS Foundation Setup

### Step 1: Select AWS Region

A single AWS region was used consistently for the project.

### Step 2: Create SNS Topic

Created an SNS topic:

```text
home-network-alerts
```

### Step 3: Create Email Subscription

Created an email subscription to the SNS topic and confirmed the subscription from the email inbox.

### Step 4: Create IAM User

Created a dedicated IAM user for the local script:

```text
home-network-monitor-user
```

Console access was not enabled.

### Step 5: Attach Least-Privilege IAM Policy

The IAM user was given only the permission needed to publish custom metrics to CloudWatch.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowPublishingCustomMetrics",
      "Effect": "Allow",
      "Action": [
        "cloudwatch:PutMetricData"
      ],
      "Resource": "*"
    }
  ]
}
```

### Step 6: Configure AWS CLI

Configured AWS CLI locally:

```bash
aws configure
```

### Step 7: Test AWS Identity

```bash
aws sts get-caller-identity
```

### Step 8: Test CloudWatch Metric Publishing

```bash
aws cloudwatch put-metric-data \
  --namespace HomeNetworkMonitoring \
  --metric-name TestMetric \
  --value 1
```

## Phase 3: Python Monitoring Script

### Goal

Create a script that checks internet availability and latency, then sends the results to CloudWatch.

### Final Script Features

The final script:

* Detects the operating system
* Uses the correct ping command for Windows or Linux/macOS
* Checks connectivity to `8.8.8.8`
* Extracts latency from ping output
* Publishes `InternetStatus` to CloudWatch
* Publishes `Latency` to CloudWatch when available
* Saves failed uploads to a local buffer file
* Uploads buffered metrics after connectivity returns

### Metrics Published

| Metric         | Meaning                               |
| -------------- | ------------------------------------- |
| InternetStatus | `1` means online, `0` means offline   |
| Latency        | Network response time in milliseconds |

### Explanation

The initial idea was to send metrics directly to CloudWatch every minute. During testing, a problem appeared: when the internet was disconnected, the script could not send outage data to CloudWatch.

To solve this, local buffering was added. When CloudWatch is unreachable, the script saves the metric record locally. Once the internet returns, the script uploads the buffered records before continuing live monitoring.

## Phase 4: Install Dependencies

### Create Virtual Environment

```bash
python -m venv .venv
```

### Activate Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### `requirements.txt`

```text
boto3
```

## Phase 5: Run the Monitoring Script

### Command

```bash
python src/network_monitor.py
```

### Expected Output

```text
Starting Home Network Monitor...
Target: 8.8.8.8
Publishing every 60 seconds
Buffer file: metric_buffer.jsonl

[OK] InternetStatus=1, Latency=23.0 ms
```

If CloudWatch is unreachable, output may look like:

```text
[BUFFERED] InternetStatus=0, Latency=None ms
CloudWatch unavailable: ...
```

## Phase 6: Verify CloudWatch Metrics

### Steps

1. Go to CloudWatch.
2. Open Metrics.
3. Select custom namespaces.
4. Find:

```text
HomeNetworkMonitoring
```

5. Confirm the following metrics exist:

```text
InternetStatus
Latency
```
## Phase 7: Create CloudWatch Dashboard

### Dashboard Name

```text
HomeNetworkReliabilityDashboard
```

### Widgets

| Widget                    | Purpose                               |
| ------------------------- | ------------------------------------- |
| InternetStatus line graph | Shows online/offline status over time |
| Latency line graph        | Shows network response time           |
| Latest latency value      | Shows current network delay           |
| Minimum InternetStatus    | Helps detect outage periods           |

## Phase 8: Create CloudWatch Alarms

## Alarm 1: Internet Down

| Setting    | Value                       |
| ---------- | --------------------------- |
| Metric     | InternetStatus              |
| Statistic  | Minimum                     |
| Period     | 1 minute                    |
| Condition  | Less than 1                 |
| Evaluation | 3 out of 3 datapoints       |
| Action     | Send SNS email notification |

Alarm name:

```text
HomeInternetDownAlarm
```
## Alarm 2: High Latency

| Setting    | Value                       |
| ---------- | --------------------------- |
| Metric     | Latency                     |
| Statistic  | Average                     |
| Period     | 1 minute                    |
| Condition  | Greater than 300 ms         |
| Evaluation | 5 out of 5 datapoints       |
| Action     | Send SNS email notification |

Alarm name:

```text
HighNetworkLatencyAlarm
```
## Phase 9: Test the System

### Test 1: Normal Connectivity

Run the script while connected to the internet.

Expected result:

```text
InternetStatus = 1
Latency value is published
CloudWatch receives metrics
```

### Test 2: Internet Outage

Disconnect Wi-Fi or unplug the network connection.

Expected result:

```text
InternetStatus = 0
Metric is buffered locally
CloudWatch alarm may enter ALARM state after receiving outage data
```

### Test 3: Internet Recovery

Reconnect the internet.

Expected result:

```text
Buffered metrics are uploaded
InternetStatus returns to 1
Alarm returns to OK
```

### Test 4: SNS Email Alert

Confirm that an email alert is received when the alarm enters ALARM state.

### Explanation

Testing confirmed that the monitoring flow works end to end:

```text
Local Script → CloudWatch Metrics → CloudWatch Alarm → SNS Email
```

## Issues Encountered and Solutions

### 1. CloudWatch Alarm Stayed in Insufficient Data

CloudWatch had not yet received enough custom metric data.

Solution:

* Confirmed the script was publishing metrics
* Waited for enough datapoints
* The alarm eventually transitioned to OK

### 2. CloudWatch Was Unavailable During Internet Outages

When the internet disconnected, the script could not send metrics to CloudWatch.

Solution:

* Added local buffering using `metric_buffer.jsonl`
* Uploaded buffered records when the connection returned

### 3. Buffered Metrics Needed Synchronization

Metrics accumulated while offline.

Solution:

* The script now flushes buffered records before sending new live metrics

### 4. Alarm Did Not Appear to Trigger

No notification was received after disconnecting the internet.

Solution:

* Reviewed alarm thresholds
* Checked evaluation periods
* Checked CloudWatch Alarm History

### 6. SNS Email Was Not Received

CloudWatch showed that the alarm action had successfully executed, but no email arrived.

Solution:

* Investigated SNS instead of CloudWatch
* Found that the email endpoint had been unsubscribed
* Resubscribed the email
* Confirmed the subscription
* Re-tested successfully

### 7. Verifying Alarm State Transitions

It was initially unclear whether the alarm had fired.

Solution:

* Used CloudWatch Alarm History to confirm transitions from OK to ALARM and back to OK

## Lessons Learned

* CloudWatch Alarm History is essential for confirming whether an alarm actually triggered.
* If CloudWatch says the alarm action was successfully executed but no email arrives, SNS should be checked.
* SNS email subscriptions must be confirmed and remain subscribed.
* Internet outages can prevent real-time metric publishing, so buffering is useful.
* Metrics and alerts should be tested independently before testing the full workflow.
* A simple monitoring system still requires proper validation.

## AWS Principles Applied

### Least Privilege

The IAM user was granted only `cloudwatch:PutMetricData`.

### No Root Credentials

The AWS root account was not used for local script execution.

### Secure Credential Handling

AWS credentials were configured locally using AWS CLI and excluded from GitHub.

### Cost Awareness

The solution uses lightweight AWS services and avoids unnecessary infrastructure.

### Observability

The project collects metrics, visualizes trends, and sends alerts.

### Operational Validation

The project was tested using simulated outages, alarm history, and SNS email confirmation.

## Future Improvements

Possible improvements include:

* Add CloudWatch Logs for detailed event records
* Store outage history in DynamoDB
* Generate monthly uptime reports
* Add GitHub Actions for basic Python checks
* Compare multiple ISPs or network locations

## Final Outcome

This project demonstrates how AWS monitoring tools can be used to solve a real-world connectivity problem.

It shows practical experience with:

* CloudWatch custom metrics
* CloudWatch dashboards
* CloudWatch alarms
* SNS notifications
* IAM least privilege
* AWS CLI
* Python automation
* Operational troubleshooting
* GitHub documentation

