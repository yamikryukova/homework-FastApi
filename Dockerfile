FROM python:3.12

WORKDIR /app

COPY ./rest_api.py /app/rest_api.py
RUN pip install fastapi uvicorn

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]