import argparse
import logging
import time
import sys
import yaml
import numpy as np
import json
import pandas as pd


def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)
    return parser.parse_args()


def load_config(config_path):
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    for key in ["seed", "window", "version"]:
        if key not in config:
            raise ValueError(f"Missing config key: {key}")

    return config


def load_data(input_path):
    try:
        df = pd.read_csv(input_path)
    except FileNotFoundError:
        raise ValueError("Input file not found")
    except Exception:
        raise ValueError("Invalid CSV format")

    if df.empty:
        raise ValueError("Empty dataset")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    return df


def write_error(output_path, version, message):
    error_data = {
        "version": version if version else "unknown",
        "status": "error",
        "error_message": message
    }
    with open(output_path, "w") as f:
        json.dump(error_data, f, indent=2)


def main():
    args = parse_args()
    setup_logger(args.log_file)

    start_time = time.time()
    logging.info("Job started")

    version = None

    try:
        config = load_config(args.config)
        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        np.random.seed(seed)
        logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

        df = load_data(args.input)
        logging.info(f"Rows loaded: {len(df)}")

        df["rolling_mean"] = df["close"].rolling(window=window).mean()
        logging.info("Rolling mean computed")

        df_valid = df.dropna(subset=["rolling_mean"]).copy()

        df_valid["signal"] = (df_valid["close"] > df_valid["rolling_mean"]).astype(int)
        logging.info("Signal generated")
        
        rows_processed = len(df)
        signal_rate = df_valid["signal"].mean()

        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(float(signal_rate), 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }

        with open(args.output, "w") as f:
            json.dump(metrics, f, indent=2)

        logging.info(f"Metrics: {metrics}")
        print(json.dumps(metrics, indent=2))

    except Exception as e:
        logging.error(str(e))
        write_error(args.output, version, str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()