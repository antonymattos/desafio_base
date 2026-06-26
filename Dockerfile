FROM mcr.microsoft.com/playwright/python:v1.44.0-jammy
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Agora, basta rodar "pytest" e ele lerá o pytest.ini automaticamente
CMD ["pytest", "-s"]