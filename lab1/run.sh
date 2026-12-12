#!/bin/sh

cleanup() {
  trap - EXIT INT TERM
  kill 0
}
trap cleanup EXIT INT TERM

python3 registry.py &
sleep 1

python3 ingestion.py &
sleep 1

python3 db.py &
sleep 1

python3 temp.py &
sleep 1

python3 analytics.py &
sleep 1

wait

