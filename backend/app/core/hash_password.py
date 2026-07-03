"""CLI helper: python -m app.core.hash_password <password>"""

import sys

from app.core.security import hash_password


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python -m app.core.hash_password <password>")
        sys.exit(1)
    print(hash_password(sys.argv[1]))


if __name__ == "__main__":
    main()
