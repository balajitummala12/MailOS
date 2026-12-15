FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m mailos && mkdir /srv/data && chown mailos /srv/data
COPY search_engine.py priority_engine.py conversation.py reader.py studio.py workspace.py app.py app.js index.html ./
USER mailos
VOLUME /srv/data
EXPOSE 8000
HEALTHCHECK CMD python -c "import os,urllib.request as u; host=os.getenv('MAILOS_ORIGIN','http://127.0.0.1:8000').split('//')[1].rstrip('/'); u.urlopen(u.Request('http://127.0.0.1:8000/health',headers={'Host':host}),timeout=5)"
CMD ["python","-m","uvicorn","app:app","--host","0.0.0.0","--port","8000","--no-access-log"]
