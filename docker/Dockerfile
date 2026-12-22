# C8816D (CM-11.0 / Android 4.4.4) build environment
#
# 用 Ubuntu 14.04 是因为 CM-11.0 需要 JDK 7 / GCC 4.8 / Python 2.7；
# 现代 Ubuntu runner 的 JDK 25 / GCC 13 编不了这个年代的内核/框架。
# 实测（2026-12-22）：old-releases.ubuntu.com 上已经没有 trusty 套件（全 404），
# 但 archive.ubuntu.com 仍完整提供 trusty / trusty-updates。
# 所以显式写入 archive.ubuntu.com 的源，不依赖基础镜像里被改成 old-releases 的默认配置。

FROM ubuntu:14.04

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C
ENV LC_ALL=C

RUN printf '%s\n' \
      'deb http://archive.ubuntu.com/ubuntu/ trusty main restricted universe multiverse' \
      'deb http://archive.ubuntu.com/ubuntu/ trusty-updates main restricted universe multiverse' \
      > /etc/apt/sources.list && \
    rm -f /etc/apt/sources.list.d/*.list 2>/dev/null || true && \
    cat /etc/apt/sources.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        openjdk-7-jdk \
        python2.7 python2.7-minimal python-minimal \
        gcc-4.8 g++-4.8 gcc-multilib g++-multilib \
        gcc-4.8-multilib g++-4.8-multilib \
        build-essential bison flex gperf \
        zip unzip curl wget git ca-certificates \
        libncurses5-dev libxml2-utils xsltproc zlib1g-dev \
        lib32z1 lib32ncurses5 lib32stdc++6 lib32bz2-1.0 \
        lib32z1-dev lib32ncurses5-dev \
        libgl1-mesa-dev x11proto-core-dev libx11-dev libc6-dev-i386 \
        libssl-dev python-markdown tofrodos bc \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-7-openjdk-amd64
ENV ANDROID_JAVA_HOME=/usr/lib/jvm/java-7-openjdk-amd64
ENV PATH=/usr/lib/jvm/java-7-openjdk-amd64/bin:$PATH

WORKDIR /src
