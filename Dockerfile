FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc clang autoconf automake libtool pkg-config git curl ca-certificates \
    python3.11 python3.11-venv python3.11-dev python3-pip \
    libssl-dev libsodium-dev libffi-dev libgmp-dev zlib1g-dev libbz2-dev \
    linux-tools-common valgrind wget unzip \
 && rm -rf /var/lib/apt/lists/*

RUN python3.11 -m pip install --upgrade pip setuptools wheel

# Copy requirements and install Python deps
COPY requirements.txt /tmp/requirements.txt
RUN python3.11 -m pip install --no-cache-dir -r /tmp/requirements.txt

# Install hyperfine (CLI bench) if available via apt
RUN apt-get update && apt-get install -y --no-install-recommends hyperfine && rm -rf /var/lib/apt/lists/* || true

WORKDIR /workspace

CMD ["/bin/bash"]
