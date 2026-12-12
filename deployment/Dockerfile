ARG BASE_IMAGE
FROM ${BASE_IMAGE}
ARG DEPLOY_UID=1000
ARG DEPLOY_GID=1000
ARG WORKBENCH_VERSION
ARG TARGETARCH
LABEL org.opencontainers.image.title="Python Workbench Deployment" \
      org.opencontainers.image.version="${WORKBENCH_VERSION}" \
      org.opencontainers.image.source="https://github.com/Moring/python-workbench" \
      org.opencontainers.image.licenses="MIT"
RUN set -eux; \
    test "$DEPLOY_UID" -gt 0; test "$DEPLOY_GID" -gt 0; \
    apt-get update; apt-get upgrade -y; \
    apt-get install -y --no-install-recommends \
      bash ca-certificates openssh-client git curl jq rsync \
      docker-cli docker-compose skopeo python3; \
    rm -rf /var/lib/apt/lists/*; \
    if ! getent group "$DEPLOY_GID" >/dev/null; then groupadd -g "$DEPLOY_GID" deploy; fi; \
    useradd --no-log-init -m -u "$DEPLOY_UID" -g "$DEPLOY_GID" -s /bin/bash deploy; \
    install -d -m 0755 /workspace/project /run/deploy-auth /opt/deploy; \
    dpkg-query -W > /opt/deploy/packages.tsv
COPY cosign.lock.json /opt/deploy/cosign.lock.json
RUN set -eux; \
    version=$(jq -er .version /opt/deploy/cosign.lock.json); \
    checksum=$(jq -er --arg arch "$TARGETARCH" '.[$arch]' /opt/deploy/cosign.lock.json); \
    curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
      "https://github.com/sigstore/cosign/releases/download/$version/cosign-linux-$TARGETARCH" \
      -o /usr/local/bin/cosign; \
    printf '%s  %s\n' "$checksum" /usr/local/bin/cosign | sha256sum -c -; \
    chmod 0755 /usr/local/bin/cosign; \
    cosign version
COPY scripts/ssh-policy.conf /etc/ssh/ssh_config.d/00-deploy.conf
COPY scripts/verify-image /usr/local/bin/verify-image
COPY scripts/self-test /usr/local/bin/deploy-self-test
COPY scripts/deploy-release /usr/local/bin/deploy-release
RUN chmod 0644 /etc/ssh/ssh_config.d/00-deploy.conf && \
    chmod 0755 /usr/local/bin/verify-image /usr/local/bin/deploy-self-test /usr/local/bin/deploy-release
ENV HOME=/home/deploy \
    DOCKER_CONFIG=/home/deploy/.docker \
    XDG_CONFIG_HOME=/home/deploy/.config \
    XDG_CACHE_HOME=/home/deploy/.cache \
    AWS_EC2_METADATA_DISABLED=true \
    PYTHONDONTWRITEBYTECODE=1
USER ${DEPLOY_UID}:${DEPLOY_GID}
WORKDIR /workspace/project
CMD ["/bin/bash", "--noprofile", "--norc"]
