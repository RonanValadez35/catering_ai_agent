import argparse

from .config import load_settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate catering agent settings.")
    parser.add_argument("--mode", choices=("offline", "live"), default="offline")
    args = parser.parse_args()
    try:
        settings = load_settings(args.mode)
    except ValueError as error:
        parser.exit(2, f"{error}\n")
    print(f"Configuration valid ({settings.mode}, timeout {settings.request_timeout}s).")
