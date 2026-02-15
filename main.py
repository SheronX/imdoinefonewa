import os
import sys

# This file exists to handle Render configurations that look for main.py
# It simply imports and runs the logic from poster.py

if __name__ == "__main__":
    from poster import main
    import asyncio
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
