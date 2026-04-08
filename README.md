# Dev API Contract Validator

[![Python Version](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub Stars](https://img.shields.io/github/stars/dev-api-contract-validator/dev-api-contract-validator?style=social)](https://github.com/dev-api-contract-validator/dev-api-contract-validator)

Ensures local API implementations match defined OpenAPI specifications before deployment. Empower your microservices with automated contract testing to prevent integration failures, ensure data integrity, and streamline your CI/CD pipelines.

## Features

*   **Spec Parser:** Robustly reads and validates local OpenAPI/Swagger specification files.
*   **Request Validator:** Checks outgoing HTTP requests against defined request schemas.
*   **Response Validator:** Verifies incoming API responses match expected response structures and status codes.
*   **Diff Tool:** Compares current code output against the contract to highlight deviations and inconsistencies.
*   **CI Integration:** Provides hooks to fail pipelines immediately if contract violations are detected.
*   **Report Generator:** Creates detailed, machine-readable JSON reports for failed validation tests and audit trails.
*   **Template Manager:** Manages reusable validation templates for complex API workflows and recurring test scenarios.

## Installation

Install the package via PyPI:

```bash
pip install dev-api-contract-validator
```

**System Requirements:**
*   Python 3.8+
*   pip

## Quick Start

Here is a basic workflow to validate your local API endpoint against an OpenAPI specification.

1.  **Initialize validation:**
    Run the validator against your spec and target server.

    ```bash
    dev-api validate --spec ./openapi.yaml --target http://localhost:8000
    ```

2.  **Generate a report:**
    Create a detailed JSON report of the validation session.

    ```bash
    dev-api report --output results.json
    ```

    If the validation passes, the exit code will be `0`. If violations are found, the CLI will output the errors and exit with code `1`.

## Usage

### CLI Commands

| Command | Description | Example |
| :--- | :--- | :--- |
| `validate` | Run validation against a target API. | `dev-api validate -s spec.yaml -t http://127.0.0.1:5000` |
| `diff` | Compare current behavior against stored contract baseline. | `dev-api diff --old baseline.yaml --new current.yaml` |
| `report` | Generate JSON reports from validation data. | `dev-api report --format json --out report.json` |
| `template` | Manage validation templates for reuse. | `dev-api template create my-auth-template` |

### CI/CD Integration (GitHub Actions)

Integrate the validator into your GitHub Actions workflow to fail builds on contract drift:

```yaml
name: API Contract Validation
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      - name: Install Validator
        run: pip install dev-api-contract-validator
      - name: Run Validation
        run: dev-api validate --spec openapi.yaml --target http://localhost:8000
```

## Architecture

The project is modularly designed to facilitate easy extension and integration.

*   **Spec Parser:** Handles reading, parsing, and schema verification of OpenAPI/Swagger files.
*   **Request Validator:** Intercepts and validates outbound HTTP requests against the schema definitions.
*   **Response Validator:** Captures and validates inbound responses against defined response bodies and headers.
*   **Diff Tool:** Generates visual and programmatic diffs between expected and actual payloads.
*   **CI Integration:** CLI hooks and exit codes designed for continuous