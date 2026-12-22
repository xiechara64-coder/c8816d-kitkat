# C8816D (CM-11.0 / Android 4.4.4) build environment
#
# 用 Ubuntu 14.04 是因为 CM-11.0 需要 JDK 7 / GCC 4.8 / Python 2.7；
# 现代 Ubuntu runner 的 JDK 25 / GCC 13 编不了这个年代的内核/框架。
# Trusty 已 EOL，apt 源需要切到 old-releases.ubuntu.com。

FROM ubuntu:14.04

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C
ENV LC_ALL=C

RUN sed -i -e 's|http://archive.ubuntu.com/ubuntu/|http://old-releases.ubuntu.com/ubuntu/|g' \
           -e 's|http://security.ubuntu.com/ubuntu/|http://old-releases.ubuntu.com/ubuntu/|g' \
           -e 's|http://ports.ubuntu.com/ubuntu-ports/|http://old-releases.ubuntu.com/ubuntu/|g' \
           /etc/apt/sources.list && \
    cat /etc/apt/sources.list | head -5 && \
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
