# Ən yüngül və stabil Python versiyası
FROM python:3.10-slim

# Süni intellekt və OpenCV-nin işləməsi üçün lazım olan sistem paketləri
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    build-essential \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Konteyner daxilində iş qovluğumuzu təyin edirik
WORKDIR /app

# Kitabxana siyahısını kopyalayıb yükləyirik
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Yazdığımız API kodlarını konteynerə kopyalayırıq
COPY ./app /app/app

# Serveri işə salmaq üçün komanda
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
