# Library Kiosk Routing

A library coordinator can route requests among three synthetic reading kiosks. The serving order skips Ash when it is unavailable and returns Ash to rotation once it recovers.

[Run and verify the demo](#run-and-verify-the-demo)

## Run and verify the demo

Verified on Linux with CPython 3.12.3, pip 24.0, and setuptools 80.9.0. The build interpreter needs setuptools 68 or newer.

Start in the checkout root in Bash. Install a wheel into a temporary environment and run the demo from outside the checkout.

```bash
PROJECT="$(pwd)"
RUN_DIR="$(mktemp -d)"
python3.12 -m pip wheel --no-build-isolation --no-deps --wheel-dir "$RUN_DIR" .
python3.12 -m venv "$RUN_DIR/venv"
. "$RUN_DIR/venv/bin/activate"
python -m pip install --no-index --no-deps "$RUN_DIR"/*.whl
cd "$RUN_DIR"
```

```bash
library-kiosk-routing "$PROJECT/examples/input.json" > actual.json
diff -u "$PROJECT/examples/expected.json" actual.json
```

## Engineering decision

Keeping one rotation cursor over the configured membership preserves ordering through health changes. Scan from that position for the next healthy kiosk and report the exclusion set on each change.

See the [implementation](src/library_kiosk_routing.py) and the [regression tests](tests/test_cli.py).

## Run the tests

Run the full suite from the same temporary directory with its environment active.

```bash
python -m unittest discover -s "$PROJECT/tests" -v
```
