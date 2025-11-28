FROM python:3.10-slim

# system deps for tesseract
RUN apt-get update && apt-get install -y tesseract-ocr libtesseract-dev libleptonica-dev pkg-config poppler-utils build-essential && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app
RUN pip install --upgrade pip && pip install -r requirements.txt

ENV STORAGE_PATH=/data
RUN mkdir -p /data

EXPOSE 8000
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8000"]
