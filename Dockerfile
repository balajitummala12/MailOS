FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m mailos && mkdir /srv/data && chown mailos /srv/data
COPY search_engine.py priority_engine.py conversation.py reader.py studio.py workspace.py app.py app.js index.html ./
USER mailos
VOLUME /srv/data
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/health')"
CMD ["python","-m","uvicorn","app:app","--host","0.0.0.0","--port","8000","--no-access-log"]
