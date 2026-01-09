# ---- build liboqs ----
FROM ubuntu:22.04 AS liboqs-builder

ARG DEBIAN_FRONTEND=noninteractive
ARG LIBOQS_VERSION=0.15.0

RUN apt-get update && apt-get install -y --no-install-recommends \
    git ca-certificates build-essential cmake ninja-build \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /tmp
RUN git clone --depth 1 --branch ${LIBOQS_VERSION} https://github.com/open-quantum-safe/liboqs.git

WORKDIR /tmp/liboqs
RUN cmake -S . -B build -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=ON \
    -DOQS_USE_OPENSSL=OFF \
    -DBUILD_TESTING=OFF \
    -DCMAKE_INSTALL_PREFIX=/opt/liboqs \
 && cmake --build build --config Release \
 && cmake --install build

# ---- app runtime ----
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    OQS_INSTALL_PATH=/opt/liboqs \
    LD_LIBRARY_PATH=/opt/liboqs/lib

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    libstdc++6 \
 && rm -rf /var/lib/apt/lists/*

COPY --from=liboqs-builder /opt/liboqs /opt/liboqs

WORKDIR /app

# Copy project files BEFORE installing editable package
COPY pyproject.toml /app/pyproject.toml
COPY README.md /app/README.md
COPY src /app/src

RUN pip install --upgrade pip \
 && pip install -e .

ENV PORT=8000
EXPOSE 8000

CMD ["sh", "-c", "uvicorn pqcsim.webapp:app --host 0.0.0.0 --port ${PORT}"]
