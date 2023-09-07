FROM python:3.11

ENV PYTHONUNBUFFERED 1

RUN mkdir /code
WORKDIR /code
COPY requirements.txt /code/requirements.txt

RUN pip install -r requirements.txt

COPY . /code/

CMD ["python", "./bot.py"]
