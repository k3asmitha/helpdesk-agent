FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN python -m piper_tts.download_voices en_US-lessac-medium --data-dir voices
COPY . .
ENV PYTHONPATH=/srv
CMD ["streamlit", "run", "app/ui.py", "--server.address=0.0.0.0"]
