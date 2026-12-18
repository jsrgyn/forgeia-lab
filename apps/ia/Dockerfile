FROM forgeia-lab-python:local
# Imagem opcional. Instalação offline pelo próprio UID sem privilégios.
COPY --chown=10001:10001 . /opt/ia/
WORKDIR /opt/ia
RUN python -m pip install --disable-pip-version-check --no-cache-dir --no-index --find-links=/opt/ia/wheels --target=/opt/ia/lib transformers==4.57.1 torch==2.8.0
ENV PYTHONPATH=/opt/ia/lib:/srv
CMD ["python","server.py"]
