#!/usr/bin/env python3
"""Preview server for the portfolio: no caching, no directory surprises.

`python3 -m http.server` sends no Cache-Control, so a phone happily keeps the
old stylesheet and shows a half-styled page. This one tells the browser to
revalidate every single file.

    python3 tools/serve.py 8000
"""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

    def log_message(self, fmt, *args):  # quieter logs
        sys.stderr.write('%s - %s\n' % (self.address_string(), fmt % args))


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    root = Path(__file__).resolve().parent.parent
    handler = partial(Handler, directory=str(root))
    print(f'serving {root} on http://0.0.0.0:{port}')
    ThreadingHTTPServer(('0.0.0.0', port), handler).serve_forever()


if __name__ == '__main__':
    main()
