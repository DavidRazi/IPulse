"""Entry point used to bundle IPulse as a Windows executable."""

import sys

from ipulse.cli import main


if __name__ == "__main__":
    # When a user double-clicks the Windows executable, Windows closes its
    # console as soon as the process exits. Keep interactive results/errors
    # visible until the user has had a chance to read them. When an IP was
    # supplied as a command-line argument, the executable is being used as a
    # normal CLI and should return immediately.
    interactive = len(sys.argv) == 1
    exit_code = main()
    if interactive:
        try:
            input("\nPress Enter to close...")
        except (EOFError, KeyboardInterrupt):
            pass
    raise SystemExit(exit_code)
