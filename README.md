healthcheck
=======

## Steps to build
### 1) Create venv
`python3 -m venv .`
### 2) Activate environment
`. .venv/bin/activate`
### 3) Install requirements
`pip install -r requirements.txt`
### 4) Build executable
`pyinstaller src/healthcheck/healthcheck.py`
### 5) Use Binaries
Check in ./dist/healthcheck for binary
