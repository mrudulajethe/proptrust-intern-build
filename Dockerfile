FROM python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 APP_ENV=production SYNTHETIC_ONLY=true
WORKDIR /service
COPY requirements-linux.lock .
RUN python -m pip install --disable-pip-version-check --no-cache-dir --only-binary=:all: --require-hashes -r requirements-linux.lock && python -m pip check
COPY app app
COPY data/messy-properties.csv data/messy-properties.csv
USER 10001:10001
CMD ["sh","-c","exec python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]
