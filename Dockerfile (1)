FROM mcr.microsoft.com/playwright/python:v1.49.0-noble
WORKDIR /app
RUN pip install playwright==1.49.0
COPY shyam_jewellers.py .
CMD ["python", "-u", "shyam_jewellers.py"]
