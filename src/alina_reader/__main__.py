from __future__ import annotations

import argparse
from pathlib import Path
import webbrowser
from .server import ReaderHTTPServer
from .service import ReaderService


def main():
    parser = argparse.ArgumentParser(description="ALINA local TXT reader — pilot 0.1")
    parser.add_argument("--port", type=int, default=18782)
    parser.add_argument("--data-dir", type=Path, default=Path("data") / "reader")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    from .preflight import inventory, save, show, ROOT
    report = inventory()
    save(report, ROOT / "data" / "reader-preflight" / "LATEST.json")
    show(report)
    if report["capabilities"]["TXT"]["status"] != "AVAILABLE":
        return 2
    server = ReaderHTTPServer(args.port, ReaderService(args.data_dir))
    url = server.origin + "/#token=" + server.token
    print("ALINA Document Reader (TXT pilot; no LLM, local only).")
    print("Open this private session URL in your browser:")
    print(url, flush=True)
    print("Documents stay under:", str(args.data_dir.resolve()), flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
