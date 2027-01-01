#!/bin/sh
# Login to the 26 car as root after the FLIC root stage has opened sshd.
#
# The head unit runs OpenSSH 5.2p1, so this helper enables the legacy ssh-rsa
# and diffie-hellman-group14-sha1 algorithms that modern OpenSSH clients
# disable by default. The private key stays outside the repository.
set -eu

HOST=${CAR26_HOST:-203.0.113.10}
KEY=${FLIC_KEY:-"$HOME/.f31-carplay-installer/ssh/id_rsa"}

if [ ! -f "$KEY" ]; then
    echo "car26_ssh_login: private key not found: $KEY" >&2
    exit 2
fi

exec ssh \
    -i "$KEY" \
    -o IdentitiesOnly=yes \
    -o StrictHostKeyChecking=no \
    -o UserKnownHostsFile=/dev/null \
    -o HostKeyAlgorithms=+ssh-rsa \
    -o PubkeyAcceptedAlgorithms=+ssh-rsa \
    -o KexAlgorithms=+diffie-hellman-group14-sha1,diffie-hellman-group-exchange-sha1 \
    -o ConnectTimeout=10 \
    -p 22 \
    "root@$HOST" "$@"
