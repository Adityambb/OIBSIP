FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 threadline && mkdir /data && chown threadline:threadline /data
COPY --chown=threadline:threadline . .
USER threadline
ENV CHAT_ENV=production CHAT_DB=/data/chat.sqlite3
EXPOSE 8000
VOLUME ["/data"]
CMD ["gunicorn","-w","1","--threads","12","--bind","0.0.0.0:8000","wsgi:app"]
