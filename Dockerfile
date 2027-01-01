FROM python:3.11-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN python -m piper_tts.download_voices en_US-lessac-medium --data-dir voices
COPY . .
RUN useradd -m appuser
USER appuser
ENV PYTHONPATH=/srv FASTEMBED_CACHE_PATH=/home/appuser/.cache/fastembed
CMD ["streamlit", "run", "app/ui.py", "--server.address=0.0.0.0"]
