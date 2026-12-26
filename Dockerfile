FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PSYCHNURSE_HOST=0.0.0.0 \
    PSYCHNURSE_PORT=8780 \
    PSYCHNURSE_DB=/data/fullstack.sqlite3 \
    PSYCHNURSE_LLM_URL=http://llama:8081 \
    PSYCHNURSE_LLM_MODEL=student-qwen3-1.7b-sp1-sp4-v2 \
    PSYCHNURSE_LLM_SPS=SP1,SP2,SP3,SP4 \
    PSYCHNURSE_ALLOWED_ORIGINS=psychnurse.ngaskep.web.id

WORKDIR /app

COPY app_fullstack.py ./
COPY scenarios ./scenarios
COPY web ./web
COPY data/scenarios ./data/scenarios
COPY data/evidence ./data/evidence

RUN useradd --create-home --shell /bin/sh appuser \
    && mkdir -p /data \
    && chown -R appuser:appuser /app /data

USER appuser

EXPOSE 8780

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8780/health', timeout=3).read()"

CMD ["sh", "-c", "python3 app_fullstack.py --host \"$PSYCHNURSE_HOST\" --port \"$PSYCHNURSE_PORT\" --db \"$PSYCHNURSE_DB\" --seed-demo --llm-url \"$PSYCHNURSE_LLM_URL\" --llm-model \"$PSYCHNURSE_LLM_MODEL\" --llm-sps \"$PSYCHNURSE_LLM_SPS\" --llm-rewrite-sp-core --allowed-origins \"$PSYCHNURSE_ALLOWED_ORIGINS\""]
