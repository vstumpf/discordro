FROM python:3.9

ADD bot.py .
ADD client.py .
ADD config.py .

ADD models models
ADD packets packets


RUN pip install discord.py

# CMD ["python", "./bot.py"]
CMD ["/bin/sleep", "infinity"]