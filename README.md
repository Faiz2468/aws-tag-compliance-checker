![CI](https://github.com/Faiz2468/aws-tag-compliance-checker/actions/workflows/ci.yml/badge.svg)
# aws-tag-compliance-checker

A small Python CLI that scans EC2 instances and S3 buckets for required tags and prints a compliance report. It exits with code 1 when any resource is non-compliant, so it can gate a CI pipeline.

Tested locally against [MiniStack](https://hub.docker.com/r/ministackorg/ministack), an AWS emulator, so no real AWS account is needed.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
docker start ministack
```

## Usage

Seed sample resources (two EC2 instances, two S3 buckets):

```powershell
python seed.py
```

Run the checker with the default required tags (`Name`, `Environment`, `Owner`):

```powershell
python tag_checker.py
```

Or choose your own:

```powershell
python tag_checker.py --required Name CostCenter
```

Example output:

```
Required tags: Name, Environment, Owner

[ec2] i-5792b4e4af43b78d5            OK
[ec2] i-27663f1b8c1ea67d3            MISSING Environment, Owner
[s3 ] tagged-bucket                  OK
[s3 ] untagged-bucket                MISSING Name, Environment, Owner

Compliant: 2/4
```

## Configuration

The endpoint defaults to `http://localhost:4566`. Override it with environment variables:

- `AWS_ENDPOINT_URL`
- `AWS_DEFAULT_REGION`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

## Tests

```powershell
python -m pytest -v
```

The tests cover the compliance logic and report formatting, and run without Docker.