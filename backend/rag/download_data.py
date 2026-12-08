"""Download sample logs from Loghub (https://github.com/logpai/loghub) into data/logs/.

Loghub is free for research and academic use; credit the repository when you use it.
Run from backend/:  python -m rag.download_data
"""
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/logpai/loghub/master"
FILES = ["HDFS/HDFS_2k.log", "OpenSSH/OpenSSH_2k.log", "Linux/Linux_2k.log"]
LOGS = Path(__file__).resolve().parents[2] / "data" / "logs"


def main() -> None:
    LOGS.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        target = LOGS / Path(f).name
        if target.exists():
            print(f"exists     {target.name}")
            continue
        urllib.request.urlretrieve(f"{BASE}/{f}", target)
        print(f"downloaded {target.name}")


if __name__ == "__main__":
    main()
