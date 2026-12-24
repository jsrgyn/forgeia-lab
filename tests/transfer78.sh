#!/bin/sh
set -eu
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python -B - <tests/transfer78.py |
  docker exec -i forgeia33-staging-api-1 python -B -c "$(cat tests/transfer78.py)"
