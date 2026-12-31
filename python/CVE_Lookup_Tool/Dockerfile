#Какой пайтон использовался
FROM python:3.14-slim
#Имя рабочей директории внутри контейнера
WORKDIR /app
#Иструменты (имя файла и директория)
COPY requirements.txt .
#Установка библиотек при сборке
RUN pip install --no-cache-dir -r requirements.txt
#Копируем весь проект
COPY . .
#Запуск
CMD ["python3", "main.py"]
