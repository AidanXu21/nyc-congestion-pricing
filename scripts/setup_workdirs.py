"""Create local analysis folders and stage the anonymized MTA benchmark once."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "mta_cbd_historical_entry_baseline.csv"


def main():
    source = ROOT / "inputs" / BASELINE
    if not source.is_file() or not source.stat().st_size:
        raise SystemExit(f"Restore the release input at inputs/{BASELINE} first.")
    for folder in ("data/raw", "data/external", "data/processed", "data/quarantine",
                   "outputs/figures"):
        (ROOT / folder).mkdir(parents=True, exist_ok=True)

    target = ROOT / "data" / "external" / BASELINE
    content = source.read_bytes()
    try:
        with target.open("xb") as handle:
            handle.write(content)
        print("Staged the anonymized MTA benchmark in data/external/.")
    except FileExistsError:
        if target.read_bytes() != content:
            raise SystemExit(
                "A different local benchmark already exists in data/external/. "
                "It has been left untouched. Review it before running Notebook 05. "
                "For the supplied benchmark, start in a fresh release copy."
            )
        print("The release benchmark is already in place.")


if __name__ == "__main__":
    main()
