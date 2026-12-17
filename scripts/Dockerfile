FROM ubuntu:noble
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates build-essential automake autoconf libtool bison flex libfl-dev \
    git cmake ninja-build pkg-config ccache libconfig-dev libsctp-dev libssl-dev \
    libreadline-dev zlib1g-dev libyaml-dev libyaml-cpp-dev liblapacke-dev \
    python3 python3-yaml lsb-release psmisc flatbuffers-compiler libflatbuffers-dev xxd patch file iproute2 iputils-ping iptables net-tools \
    procps iperf3 mgen libpcre2-dev wget curl && apt-get clean
RUN git clone https://github.com/mouse07410/asn1c /tmp/asn && cd /tmp/asn && \
    git checkout 940dd5fa9f3917913fd487b13dfddfacd0ded06e && autoreconf -iv && \
    CFLAGS="-O2 -fno-strict-aliasing" ./configure --prefix=/opt/asn1c && make -j8 && make install
RUN git clone https://github.com/simd-everywhere/simde-no-tests.git /tmp/simde && \
    cd /tmp/simde && git checkout c7f26b73ba8e874b95c2cec2b497826ad2188f68 && cp -r /tmp/simde /usr/include/
COPY examples_macemu/mgen_bind.c /tmp/mgen_bind.c
RUN gcc -shared -fPIC -O2 -o /opt/libmgen_bind.so /tmp/mgen_bind.c -ldl
WORKDIR /oai-ran
