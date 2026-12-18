FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --uid 10001 --create-home desk && mkdir /data && chown desk /data
COPY --chown=desk:desk *.py ./
COPY --chown=desk:desk templates ./templates
USER desk
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATA_DIR=/data CONTAINER=yes
ENTRYPOINT ["python","app.py"]
CMD ["serve"]
