FROM nvidia/cuda:12.8.1-cudnn-devel-ubuntu22.04

LABEL org.opencontainers.image.source="https://github.com/abhinandval/rps-wan2gp"

ARG WANGP_REF=ed94632a9ec03ee8ede1e7949de5bd62b3adfd04

COPY patches/wangp-t2v-only.patch /tmp/

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    WANGP_ROOT=/opt/wan2gp

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg git python3 python3-dev python3-pip && \
    rm -rf /var/lib/apt/lists/*

RUN python3 -m pip install --no-cache-dir --upgrade pip && \
    python3 -m pip install --no-cache-dir \
      torch==2.10.0+cu128 torchvision==0.25.0+cu128 torchaudio==2.10.0+cu128 \
      --index-url https://download.pytorch.org/whl/cu128

RUN git clone https://github.com/deepbeepmeep/Wan2GP.git "$WANGP_ROOT" && \
    git -C "$WANGP_ROOT" checkout "$WANGP_REF" && \
    git -C "$WANGP_ROOT" apply /tmp/wangp-t2v-only.patch && \
    python3 -m pip install --no-cache-dir -r "$WANGP_ROOT/requirements.txt"

WORKDIR /app
COPY requirements.txt handler.py ./
RUN python3 -m pip install --no-cache-dir -r requirements.txt

CMD ["python3", "handler.py"]
