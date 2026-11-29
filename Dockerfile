FROM python:3.12-slim

ARG REQ_FILE=requirements.txt

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install Intel Level Zero user-space GPU driver only for XPU builds
RUN if [ "$REQ_FILE" = "requirementsXPU.txt" ]; then \
      export DEBIAN_FRONTEND=noninteractive && \
      apt-get update && \
      apt-get install -y --no-install-recommends curl ca-certificates && \
      mkdir -p /tmp/neo && \
      curl -fsSL -o /tmp/neo/libze1.deb https://github.com/oneapi-src/level-zero/releases/download/v1.34.0/libze1_1.34.0%2Bu24.04_amd64.deb && \
      curl -fsSL -o /tmp/neo/intel-igc-core-2.deb https://github.com/intel/intel-graphics-compiler/releases/download/v2.42.6/intel-igc-core-2_2.42.6+23070_amd64.deb && \
      curl -fsSL -o /tmp/neo/libigdgmm12.deb https://github.com/intel/compute-runtime/releases/download/26.40.40196.8/libigdgmm12_22.10.2_amd64.deb && \
      curl -fsSL -o /tmp/neo/libze-intel-gpu1.deb https://github.com/intel/compute-runtime/releases/download/26.40.40196.8/libze-intel-gpu1_26.40.40196.8-0_amd64.deb && \
      apt-get install -y --no-install-recommends /tmp/neo/*.deb && \
      rm -rf /tmp/neo /var/lib/apt/lists/*; \
    fi

COPY ${REQ_FILE} requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

# OpenCL ICD for oneDNN SYCL SDPA kernels in XPU builds (placed after pip install to preserve wheel cache)
RUN if [ "$REQ_FILE" = "requirementsXPU.txt" ]; then \
      export DEBIAN_FRONTEND=noninteractive && \
      apt-get update && \
      apt-get install -y --no-install-recommends ocl-icd-libopencl1 && \
      mkdir -p /tmp/neo && \
      curl -fsSL -o /tmp/neo/igc-opencl.deb https://github.com/intel/intel-graphics-compiler/releases/download/v2.42.6/intel-igc-opencl-2_2.42.6+23070_amd64.deb && \
      curl -fsSL -o /tmp/neo/opencl-icd.deb https://github.com/intel/compute-runtime/releases/download/26.40.40196.8/intel-opencl-icd_26.40.40196.8-0_amd64.deb && \
      apt-get install -y --no-install-recommends /tmp/neo/*.deb && \
      rm -rf /tmp/neo /var/lib/apt/lists/*; \
    fi

ENV LD_LIBRARY_PATH=/usr/local/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}

COPY . .
# Usualy, unless you change it in in .env
EXPOSE 8010 

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PREFLIGHT_PORT:-8010}"]