from __future__ import annotations
import argparse
import logging
from pathlib import Path
from .config import DEBUG_ROWS, INTERIM, LOGS, PROCESSED
from .io_utils import discover_inputs, make_debug_slice, read_sources
from .cleaning import clean_all


def configure_logging():
    LOGS.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=LOGS / "pipeline.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )


def run(mode="full", output=None):
    configure_logging()
    paths = discover_inputs()
    INTERIM.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    if mode == "debug":
        make_debug_slice(paths, INTERIM / "debug_200k.csv", DEBUG_ROWS)
        source = read_sources(paths, DEBUG_ROWS // len(paths))
    else:
        source = read_sources(paths)
    source.to_parquet(
        INTERIM / f"source_{mode}.parquet", index=False, compression="snappy"
    )
    cleaned, log = clean_all(source)
    target = (
        Path(output)
        if output
        else PROCESSED / ("clean_debug.parquet" if mode == "debug" else "clean.parquet")
    )
    cleaned.to_parquet(target, index=False, compression="snappy")
    log.to_csv(
        PROCESSED / f"cleaning_log_{mode}.csv", index=False, encoding="utf-8-sig"
    )
    logging.info(
        "Завершено: %d -> %d строк, %d столбцов",
        len(source),
        len(cleaned),
        len(cleaned.columns),
    )
    print(log.to_string(index=False))
    print(f"Сохранено: {target}")
    return cleaned


def main():
    ap = argparse.ArgumentParser(description="Конвейер очистки WDI")
    ap.add_argument("--mode", choices=["debug", "full"], default="full")
    ap.add_argument("--output")
    args = ap.parse_args()
    run(args.mode, args.output)


if __name__ == "__main__":
    main()
