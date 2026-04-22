# MLOps Batch Job

## Run locally
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Build Docker
docker build -t mlops-task .

## Run Docker
docker run --rm mlops-task

## Sample Output
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4991,
  "latency_ms": 28,
  "seed": 42,
  "status": "success"
}