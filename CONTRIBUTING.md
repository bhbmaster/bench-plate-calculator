# Contributing to Platewise

Thanks for helping. Platewise has two implementations that must always agree:

- `index.html` is the single-file browser app. Keep it self-contained so it works offline from a saved copy.
- `bench_plates.py` is the terminal calculator. Calculations, JSON and CSV use only the Python standard library. Matplotlib stays optional for charts.

`test_parity.mjs` runs the JavaScript embedded in the app and compares it with the CLI's JSON and CSV output.

## Run the tests

The parity suite needs Node.js 18+ and Python 3.10+. It requires no npm or pip packages.

```bash
node --test test_parity.mjs
```

The browser suite uses Playwright to check text and icon bounds, navigation overlap and unwanted page scrolling in Chromium and WebKit. It exercises all eight tabs at phone, tablet and desktop sizes. It also tests wider labels near the header breakpoints. Tables can still scroll inside their own containers.

```bash
python3 -m pip install playwright==1.62.0
python3 -m playwright install chromium webkit
python3 test_layout.py --browser chromium
python3 test_layout.py --browser webkit
```

Run the suites before opening a pull request. GitHub Actions runs both on every push and pull request (`.github/workflows/parity.yml`).

## Adding a dumbbell preset

Every new preset goes into **both implementations** and gets a **parity test**. A pull request that changes only one side will not be merged.

1. **Python.** Add the entry to `DUMBBELLS` (selector models: name, native unit, step) or `SPINLOCKS` (spinlock kits: name, handles supplied, handle with both collars, plates for one dumbbell) in `bench_plates.py`. Add a `--help` example if it shows something new.
2. **Browser.** Add the matching entry with the same CLI key to `dbModels` or `spinModels` in `index.html`. Fill in the display label, product and source links, any notes, and a photo where the other presets have one. Selector models also need an embedded photo.
3. **Parity test.** In `test_parity.mjs`, add the preset to the existing spinlock or selector preset test, with the expected per-hand loads in its native unit. The test checks both the lb and kg output against the CLI.
4. **Docs.** Add a row to the preset table in [docs/dumbbells.md](docs/dumbbells.md) and a source under *Component sources and variants*.

Cite the manufacturer's weight chart or parts list for every number. If a value is inferred, such as a handle weight worked out from the kit total, say so in `docs/dumbbells.md`.

## Other changes

- Any change to a calculation, JSON field or CSV column must land in both files, with a test that compares them.
- Browser-only features (training plan, log, nutrition, exports) are tested through the small DOM adapter in `test_parity.mjs`. Add a test there for new behaviour.
- Keep the README and `docs/` examples accurate. If you change a number they quote, update it.

## Requesting a preset

If you don't want to write code, [open an issue](https://github.com/bhbmaster/bench-plate-calculator/issues) with the model, its units and a link to the weight chart or parts list.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
