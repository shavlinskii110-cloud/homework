# Два сервиса на FastAPI

Учебный проект: список задач и сокращение ссылок. Каждый сервис — отдельное приложение. Данные хранятся в SQLite.

## Локальный запуск

Нужен Python 3.11 или новее. Откройте два терминала из папки проекта:

```bash
cd todo_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

```bash
cd shorturl_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Документация: http://localhost:8000/docs и http://localhost:8001/docs.

## Запуск через Docker

Из папки проекта:

```bash
docker volume create todo_data
docker volume create shorturl_data
docker build -t todo-service:latest todo_app/
docker build -t shorturl-service:latest shorturl_app/
docker run -d --name todo -p 8000:80 -v todo_data:/app/data todo-service:latest
docker run -d --name shorturl -p 8001:80 -v shorturl_data:/app/data shorturl-service:latest
```

Базы находятся в `/app/data`. Чтобы проверить сохранность данных, создайте запись, затем выполните `docker restart todo shorturl` и снова запросите запись.

## Проверка с curl

```bash
curl -X POST http://localhost:8000/items -H 'Content-Type: application/json' -d '{"title":"Купить хлеб"}'
curl http://localhost:8000/items
curl http://localhost:8000/items/1
curl -X PUT http://localhost:8000/items/1 -H 'Content-Type: application/json' -d '{"title":"Купить хлеб","completed":true}'
curl -X DELETE http://localhost:8000/items/1

curl -X POST http://localhost:8001/shorten -H 'Content-Type: application/json' -d '{"url":"https://example.com"}'
# Подставьте short_id из ответа:
curl -i http://localhost:8001/<short_id>
curl http://localhost:8001/stats/<short_id>
```

## Ссылки на опубликованный проект

- GitHub: https://github.com/shavlinskii110-cloud/homework
- ToDo Docker Hub: https://hub.docker.com/r/shavushka99/todo-service
- Short URL Docker Hub: https://hub.docker.com/r/shavushka99/shorturl-service

Образы опубликованы с тегом `latest`. Запуск с Docker Hub:

```bash
docker volume create todo_data
docker volume create shorturl_data
docker run -d --name todo -p 8000:80 -v todo_data:/app/data shavushka99/todo-service:latest
docker run -d --name shorturl -p 8001:80 -v shorturl_data:/app/data shavushka99/shorturl-service:latest
```
