# Reference solution for task m00-t1
# Run from the project root:  python solutions/m00/t1_check_env.py

import importlib
import sys

LIBRARIES = ["pandas", "matplotlib", "openpyxl", "requests", "bs4", "flask"]


def main() -> None:
    print(f"Python {sys.version.split()[0]}")
    in_venv = sys.prefix != sys.base_prefix
    print(f"Virtual environment: {'active' if in_venv else 'NOT active'}")
    for name in LIBRARIES:
        try:
            module = importlib.import_module(name)
        except ImportError:
            print(f"{name:<12} MISSING")
        else:
            version = getattr(module, "__version__", "?")
            print(f"{name:<12} OK {version}")


if __name__ == "__main__":
    main()
