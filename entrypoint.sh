#!/bin/bash

# Start Gunicorn server with async workers
exec gunicorn app.main:app \
  --worker-class gthread \
  --threads 4 \
  --bind 0.0.0.0:8080