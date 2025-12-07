import click
import sys

CONTEXT_SETTINGS = dict(help_option_names=['-h', '--help'])

@click.command(context_settings=CONTEXT_SETTINGS)
@click.option('-c', '--ping-count', default=1, help='number of pings')
@click.option('-s', '--success-percentage', default=100, help='percentage (0-100) of pings that succeed to be considered a "success"')
@click.argument('url')
def cli(url, ping_count, success_percentage):
    """Prints a greeting."""
    click.echo("Hello, World!")
    click.echo("url="+str(url))
    click.echo("ping_count="+str(ping_count))
    click.echo("success_percentage="+str(success_percentage))


if __name__ == '__main__':
    cli()