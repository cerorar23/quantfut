FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential git cron ca-certificates openssh-client \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
ARG ENABLE_FOTMOB_BROWSER=0
COPY requirements-fotmob-browser.txt .
RUN if [ "$ENABLE_FOTMOB_BROWSER" = "1" ]; then \
    apt-get update && apt-get install -y --no-install-recommends \
      libgtk-3-0 libdbus-glib-1-2 libxt6 libx11-xcb1 libxcomposite1 libxdamage1 \
      libxfixes3 libxrandr2 libasound2 libatk1.0-0 libatk-bridge2.0-0 libgbm1 \
      libnss3 libxss1 libglib2.0-0 libfontconfig1 libfreetype6 libstdc++6 \
    && pip install --no-cache-dir -r requirements-fotmob-browser.txt \
    && python -m camoufox fetch \
    && rm -rf /var/lib/apt/lists/*; \
  fi

COPY src/ /app/src/
COPY frontend/ /app/frontend/
# Motor de tenis (la API importa `tenis.*`): solo src y config, como la imagen que corre en producción.
COPY apps/tenis/src/ /app/apps/tenis/src/
COPY apps/tenis/config/ /app/apps/tenis/config/
ENV PYTHONPATH=/app/src:/app/apps/tenis/src
RUN mkdir -p /srv/quantfut/chain /srv/quantfut/artifacts

CMD ["uvicorn", "qf.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
