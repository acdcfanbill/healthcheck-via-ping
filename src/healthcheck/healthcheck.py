import click
import datetime
import importlib.metadata
import os
import pathlib
import platform
import subprocess
import sys
import time

CONTEXT_SETTINGS = dict(help_option_names=['-h', '--help'])
TEMP_DIRECTORY = '/tmp'
TEMP_FILE_NAME = 'healthcheck_data'
"""
File format reference for healthcheck_data
==========================================
timestamp
url1=boolean
url2=boolean
...
"""

def get_line_pass(line: str, verbose: bool=True) -> bool:
    """
    If a line contains TRUE then the host passed the previous healthcheck
    :param line:
    :param verbose:
    :return:
    """
    x = line.split("=")
    if verbose:
        print(x)
    if x[1].upper().strip() == "TRUE":
        return True
    else:
        return False

def write_line_success_or_fail(url: str, success_or_fail: bool) -> str:
    if success_or_fail:
        success_string = "TRUE"
    else:
        success_string = "FALSE"
    return f'{url}={success_string}'

def any_previous_failure(current_timestamp: float, time_step: float, verbose: bool) -> bool:
    # Make a filepath
    file_path = pathlib.Path(f'{TEMP_DIRECTORY}/{TEMP_FILE_NAME}')
    # Check if file exists, if so, check contents
    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            timestamp = f.readline().strip()
            previous_timestamp = datetime.datetime.fromtimestamp(float(timestamp))
            current_timestamp = datetime.datetime.fromtimestamp(float(current_timestamp))
            timestep_delta = datetime.timedelta(minutes=time_step)
            if verbose:
                print(f'Current timestamp: {current_timestamp}')
                print(f'Previous timestamp: {previous_timestamp}')
                print(f'Time step: {timestep_delta}')
            # If it's within the last 6 minutes, check it for failures and report back appropriately
            if previous_timestamp + timestep_delta >= current_timestamp:
                if verbose:
                    print('Previous timestamp plus delta exceeds current timestamp. Checking lines')
                # Check for failures
                url_lines = f.readlines()
                for line in url_lines:
                    if verbose:
                        print(f'line: {line} reports {get_line_pass(line, verbose)}')
                    if not get_line_pass(line, verbose):
                        return True
    return False

def my_ping(host) -> bool:
    """
    Returns True if host (str) responds to a ping request.
    Remember that a host may not respond to a ping (ICMP) request even if the host name is valid.
    """

    # Option for the number of packets as a function of
    param = '-n' if platform.system().lower()=='windows' else '-c'

    # Building the command. Ex: "ping -c 1 google.com"
    command = ['ping', param, '1', host]
    return subprocess.call(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0

def check_url(url: str, ping_count: int, success_percentage, verbose) -> bool:
    # do pings to host
    list_of_pings = []
    for i in range(ping_count):
        list_of_pings.append(my_ping(url))
    # calculate this success percentage
    success_count = 0
    for ping in list_of_pings:
        if ping:
            success_count += 1
    curr_success_pct =  success_count * 100 / len(list_of_pings)
    if verbose:
        print(f'{url} success: {curr_success_pct}%')
        print(f'success_percentage: {success_percentage}%')
    if curr_success_pct >= success_percentage:
        return True

    return False

def write_new_history_file(current_timestamp: float, url_strings_to_write: list[str], verbose: bool) -> None:
    # Make a filepath
    file_path = pathlib.Path(f'{TEMP_DIRECTORY}/{TEMP_FILE_NAME}')
    # Open file and write
    with open(file_path, 'w') as f:
        if verbose:
            print(f'writing to {file_path}')
        # first write timestamp
        if verbose:
            print(f'writing timestamp: {current_timestamp}')
        f.write(str(current_timestamp))
        f.write(os.linesep)
        # write urls and success/failures
        if verbose:
            print(f'writing lines: {url_strings_to_write}')
        for line in url_strings_to_write:
            f.write(line)
            f.write(os.linesep)
    return

"""
CLI healthcheck program
"""
@click.command(context_settings=CONTEXT_SETTINGS)
@click.option('-c', '--ping-count', default=1, type=click.IntRange(0, 100),
              help='Number of pings (less than 100)')
@click.option('-t', '--time-step', default=5, type=click.FloatRange(0, min_open=True),
              help='Number minutes after which we consider historic data "old" (default 5)')
@click.option('-s', '--success-percentage', default=100, type=click.IntRange(0,100),
              help='Percentage (0-100) of pings that succeed to be considered a "success"')
@click.option('-v', '--verbose', is_flag=True, default=False, help='Print more information during run')
@click.option('--version', is_flag=True, default=False, help='Print version information and exit')
@click.argument('urls', nargs=-1)
def cli(urls: tuple[str, ...], time_step: float, ping_count: int, success_percentage: int, verbose: bool,
        version: bool)-> None:
    # Assume we didn't have any previous failures or current failures
    previous_failures = False
    current_failures = False
    # we want a list of urls/ips to ping
    urls = list(urls)

    if version:
        print(f'Healthcheck version {importlib.metadata.version("healthcheck")}')
        sys.exit(0)

    if len(urls) == 0:
        print('Error: Missing argument \'URLS...\'')
        sys.exit(2)

    if verbose:
        print("This is the state of things")
        click.echo("url=" + str(urls))
        click.echo("ping_count="+str(ping_count))
        click.echo("time_step="+str(time_step))
        click.echo("success_percentage="+str(success_percentage))

    # Make a current timestamp
    current_timestamp= time.time()
    if verbose:
        print("current_timestamp="+str(current_timestamp))

    # Check if there were any failures in the previous run
    if any_previous_failure(current_timestamp, time_step, verbose):
        previous_failures = True

    # Check all the urls we are supposed to with the parameters we have, then write success or failure to tmpfile
    url_strings_to_write = []
    for url in urls:
        url_success = check_url(url, ping_count, success_percentage, verbose)
        if verbose:
            print(f"url={url} reports success={url_success}")
        if not url_success:
            current_failures = True
        url_strings_to_write.append(write_line_success_or_fail(url, url_success))

    # write our current info to file
    write_new_history_file(current_timestamp, url_strings_to_write, verbose)

    # If we have previous failures and current failures, then we exit with error
    if verbose:
        print(f'previous failures: {previous_failures}')
        print(f'current failures: {current_failures}')
    if previous_failures and current_failures:
        sys.exit(-1)

    # Otherwise exit cleanly
    pass

if __name__ == '__main__':
    cli()