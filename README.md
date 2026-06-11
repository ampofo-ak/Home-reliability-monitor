# Home Network Reliability Monitoring System

## Project Overview

This project monitors home internet reliability by checking connectivity and sending network health metrics to AWS CloudWatch. The goal is to detect outages, visualize latency trends, and send alerts when the network becomes unavailable or unstable.

## Problem Statement

Many households and small businesses in Ghana experience unstable internet connectivity but lack objective data to show when outages occur, how long they last, and whether the issue is related to downtime or poor latency.

This project provides a lightweight monitoring and alerting system that turns internet reliability complaints into measurable data.

## Architecture

Home Device → Python Script → CloudWatch Metrics → CloudWatch Dashboard → CloudWatch Alarms → SNS Email Alerts

## AWS Services Used

- Amazon CloudWatch
- Amazon SNS
- AWS IAM

## Status

Phase 1: Project foundation and repository setup.