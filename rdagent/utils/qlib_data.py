"""Select the Qlib dataset available on the host."""

from pathlib import Path


def provider_uri(qlib_home: Path) -> str:
    datasets = qlib_home / "qlib_data"
    name = "cn_data_full" if (datasets / "cn_data_full").is_dir() else "cn_data"
    return f"~/.qlib/qlib_data/{name}"
