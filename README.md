healthcheck
=======

## Info
This is meant ping hosts and return 0 when it succeedes and other when it fails. 
it needs two 'fails' in a row  to be considered a failure.
the time-step is how long to consider a previous result 'to old' to be useful.
just run it with with the host names of the hosts to ping with the count and
success percentage that you want.  same count and success pct for all hosts.

it saves the previous success/failure with a timestamp in /tmp to read back
the next time it runs.  this is how you get two fails in a row.

this is just a personal project for some docker containers i run that i wanted
a more featureful heathcheck than i could find or figure out.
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

## Testing
If you want to test healthcheck in your current environment before building,
run `pip install -e .` in the root of the repo