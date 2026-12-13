"""Local settings shared by the Bing command-line tools."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
KEY_ENV = "BING_WEBMASTER_API_KEY"


def private_report_dir(path, root=ROOT):
    directory = path.expanduser().resolve()
    if directory == root or root in directory.parents:
        raise ValueError("The report directory must resolve outside the repository checkout.")
    return directory
