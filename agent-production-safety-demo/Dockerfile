FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && groupadd -g 10001 agent && useradd -u 10001 -g 10001 -M agent \
    && mkdir /data && chown 10001:10001 /data
COPY app.py .
USER 10001:10001
ENV AGENT_DB=/data/lab.db AGENT_IDENTITIES_FILE=/run/secrets/agent_identities AGENT_PROVIDER=fixture
EXPOSE 8080
HEALTHCHECK --interval=20s --timeout=3s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz',timeout=2)"
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8080","--no-access-log"]
