from tepkit.cli import logger
from tepkit.cli.typer.app import app


def main():
    logger.debug("Starting Tepkit ...")
    app(windows_expand_args=False)


if __name__ == "__main__":
    main()
