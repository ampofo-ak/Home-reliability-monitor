import json
import os
import platform
import re
import subprocess
import time
from datetime import datetime, timezone

import boto3
from botocore.exceptions import BotoCoreError, ClientError, EndpointConnectionError

NAMESPACE = "HomeNetworkMonitoring"
TARGET = "8.8.8.8"
INTERVAL_SECONDS = 60
BUFFER_FILE = "metric_buffer.jsonl"

cloudwatch = boto3.client("cloudwatch")


def ping_target():
    system = platform.system().lower()

    if system == "windows":
        command = ["ping", "-n", "1", TARGET]
    else:
        command = ["ping", "-c", "1", TARGET]

    result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode != 0:
        return 0, None

    match = re.search(r"time[=<]\s*(\d+\.?\d*)\s*ms", result.stdout)
    latency = float(match.group(1)) if match else None

    return 1, latency


def build_metrics(internet_status, latency, timestamp):
    metrics = [
        {
            "MetricName": "InternetStatus",
            "Timestamp": timestamp,
            "Value": internet_status,
            "Unit": "Count",
        }
    ]

    if latency is not None:
        metrics.append(
            {
                "MetricName": "Latency",
                "Timestamp": timestamp,
                "Value": latency,
                "Unit": "Milliseconds",
            }
        )

    return metrics


def publish_metrics(internet_status, latency, timestamp):
    metrics = build_metrics(internet_status, latency, timestamp)

    cloudwatch.put_metric_data(
        Namespace=NAMESPACE,
        MetricData=metrics,
    )


def save_to_buffer(internet_status, latency, timestamp):
    record = {
        "timestamp": timestamp.isoformat(),
        "internet_status": internet_status,
        "latency": latency,
    }

    with open(BUFFER_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


def load_buffer():
    if not os.path.exists(BUFFER_FILE):
        return []

    records = []

    with open(BUFFER_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def clear_buffer():
    if os.path.exists(BUFFER_FILE):
        os.remove(BUFFER_FILE)


def flush_buffer():
    records = load_buffer()

    if not records:
        return

    print(f"Attempting to upload {len(records)} buffered records...")

    for record in records:
        timestamp = datetime.fromisoformat(record["timestamp"])

        publish_metrics(
            record["internet_status"],
            record["latency"],
            timestamp,
        )

    clear_buffer()
    print("Buffered records uploaded successfully.")


def main():
    print("Starting Home Network Monitor...")
    print(f"Target: {TARGET}")
    print(f"Publishing every {INTERVAL_SECONDS} seconds")
    print(f"Buffer file: {BUFFER_FILE}\n")

    while True:
        timestamp = datetime.now(timezone.utc)
        internet_status, latency = ping_target()

        try:
            flush_buffer()

            publish_metrics(internet_status, latency, timestamp)

            print(
                f"[OK] InternetStatus={internet_status}, "
                f"Latency={latency} ms"
            )

        except (EndpointConnectionError, ClientError, BotoCoreError) as e:
            save_to_buffer(internet_status, latency, timestamp)

            print(
                f"[BUFFERED] InternetStatus={internet_status}, "
                f"Latency={latency} ms"
            )
            print(f"CloudWatch unavailable: {e}")

        except Exception as e:
            save_to_buffer(internet_status, latency, timestamp)

            print(
                f"[BUFFERED] Unexpected error. "
                f"InternetStatus={internet_status}, Latency={latency} ms"
            )
            print(e)

        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    main()