# SophosLabs Intelix Static File Analysis Client

## Overview

This project is a command-line application written in **Python** that integrates with the **SophosLabs Intelix Security as a Service (SaaS) platform** to perform **static file analysis**.

The program submits:
- one Windows executable
- one Microsoft Word document
- one PDF document

to the Intelix API, retrieves the analysis reports via **HTTP responses**, and saves each report as a **`.txt` file** (containing JSON data, as required).

All program activity and error messages are written to **standard output**.

---

## Assignment Requirements Fulfilled

This implementation satisfies the assignment requirements as follows:

- Implemented in Python
- Uses SophosLabs Intelix Security as a Service API
- Submits one EXE, one Word document, and one PDF for static analysis
- Handles asynchronous analysis using HTTP polling
- Receives analysis reports via HTTP responses
- Saves reports as `.txt` files
- Logs activity and errors to standard output
- Uses only non-confidential sample files
- Compatible with the Intelix free tier

---

## Prerequisites

- Python 3.10 or newer
- SophosLabs Intelix Client ID and Client Secret
- Three non-confidential sample files: (Available in `sample_files` directory)
  - one `.exe`
  - one `.doc` or `.docx`
  - one `.pdf`
---
## Run the Program Step by Step

NOTE: I wrote and ran the project on MacOS. I am sure that it would work on Windows by using compatible commands but I am avoiding writing them here because I can't test it on Windows.

### Step 1 - Open a terminal in the project folder
Clone the repo in your local machine and navigate to the repository root (the folder that contains `requirements.txt`):

```
cd /path/to/intelix_assignment
```

### Step 2 - Create and activate the virtual environment
```
python -m venv .venv
source .venv/bin/activate
```

### Step 3 - Install dependencies
```
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4 - Set Intelix credentials (environment variable)
You need to subscribe to [SophosLabs Intelix](https://aws.amazon.com/marketplace/pp/prodview-k4jb2agd65ses?sr=0-1&ref_=beagle&applicationId=AWSMPContessa) to get the credentials to access the API.

Set ```INTELIX_CREDENTIALS``` to Base64 of ```CLIENT_ID:CLIENT_SECRET``` which you get after subscribing.

```
export INTELIX_CREDENTIALS="$(printf '%s' 'CLIENT_ID:CLIENT_SECRET' | base64)"
```
### Step 5 - Run the program
Run the following command to run the program
```
make run ARGS="--region de --exe sample_files/sample.exe --word sample_files/sample.docx --pdf sample_files/sample.pdf --outdir reports"
```
### Step 6 - Verify the generated reports
After a successful run, you should have:
```
reports/windows_exe_report.txt
reports/word_report.txt
reports/pdf_report.txt
```
Each .txt file contains the JSON analysis report returned by Intelix.
