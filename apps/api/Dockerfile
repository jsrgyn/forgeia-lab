FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY apps/api/requirements.lock .
RUN pip install --no-cache-dir --require-hashes -r requirements.lock
COPY .local/deps40/graphql_core-3.2.6-py3-none-any.whl /wheels/
COPY apps/api/service.lock .
RUN pip install --no-index --find-links=/wheels --no-cache-dir --require-hashes -r service.lock
COPY .local/deps43/*.whl /wheels/
COPY apps/api/mcp.lock .
RUN pip install --no-index --find-links=/wheels --no-cache-dir --require-hashes -r mcp.lock && pip check
COPY .local/deps63/*.whl /wheels/
COPY apps/api/image63.lock .
RUN pip install --no-index --find-links=/wheels --no-cache-dir --require-hashes -r image63.lock
COPY .local/deps64/*.whl /wheels/
COPY apps/api/video64.lock .
RUN pip install --no-index --find-links=/wheels --no-cache-dir --require-hashes -r video64.lock
COPY .local/deps69/ /usr/share/fonts/dejavu69/
COPY apps/api/fonts69.lock /usr/share/fonts/dejavu69.lock
RUN cd /usr/share/fonts/dejavu69 && sha256sum -c ../dejavu69.lock
COPY apps/api/ .
COPY apps/worker/ ./worker/
RUN mkdir /channel /saida /montagem /navegador /passagem && chown 10001:10001 /channel /saida /montagem /navegador /passagem
USER 10001:10001
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000"]
