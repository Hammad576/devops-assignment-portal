
FROM jenkins/inbound-agent:alpine-jdk21

USER root

RUN apk add --no-cache \
    python3 \
    py3-pip \
    py3-virtualenv \
    git

USER jenkins
