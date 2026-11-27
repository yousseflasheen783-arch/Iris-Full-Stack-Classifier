# Changes to your existing api/main.py

1. Imports:
       from contextlib import asynccontextmanager
       from db import init_db, log_inference

2. Create the app with a lifespan that creates the table:
       @asynccontextmanager
       async def lifespan(app):
           init_db()
           yield

       app = FastAPI(lifespan=lifespan)

3. In the POST /predict handler, after computing the species, add:
       log_inference(features.sepal_length, features.sepal_width,
                     features.petal_length, features.petal_width, species)

4. Add `psycopg2-binary` to api/requirements.txt.

5. If api/Dockerfile doesn't exist, use:
       FROM python:3.11-slim
       WORKDIR /app
       COPY requirements.txt .
       RUN pip install --no-cache-dir -r requirements.txt
       COPY . .
       EXPOSE 8000
       CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
