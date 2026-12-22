FROM python:3.12-slim
WORKDIR /srv
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN grep -Ei '^(fastapi|uvicorn|streamlit|plotly|argon2-cffi|pyjwt|python-dotenv|requests|psutil|lingua-language-detector|ctranslate2|sentencepiece|tokenizers|onnxruntime|pandas|numpy|pydantic)==' requirements.txt > runtime.txt && pip install --no-cache-dir -r runtime.txt
RUN useradd -m -u 10001 bridge && mkdir /state && chown bridge /state
USER bridge
COPY app app
COPY frontend frontend
COPY data data
COPY .streamlit .streamlit
ENV LB_DATA=/state
CMD ["uvicorn","app.main:app","--host","0.0.0.0","--no-proxy-headers","--no-access-log","--port","8160"]
