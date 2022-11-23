FROM python:3.9

ENV PYTHONUNBUFFERED 1

RUN pip install discord.py
RUN mkdir /code

WORKDIR /code
COPY . /code/

CMD ["python", "./bot.py"]
