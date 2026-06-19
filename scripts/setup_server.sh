#!/bin/bash
# =============================================================================
# Script de configuration initiale — VPS OVH Ubuntu 24.04
# Usage : bash setup_server.sh
# =============================================================================

set -e  # Arrêt immédiat si une commande échoue

# Récupère l'utilisateur réel même si le script est lancé directement en root
if [ -n "$SUDO_USER" ]; then
  CURRENT_USER="$SUDO_USER"
else
  # Cherche le premier utilisateur non-root avec un home dans /home
  CURRENT_USER=$(ls /home | head -n 1)
  [ -z "$CURRENT_USER" ] && CURRENT_USER="ubuntu"
fi

log() { echo -e "\n\033[1;34m>>> $1\033[0m"; }
ok()  { echo -e "\033[1;32m✓ $1\033[0m"; }
err() { echo -e "\033[1;31m✗ $1\033[0m"; exit 1; }

# --- Vérification root ---
if [ "$EUID" -ne 0 ]; then
  err "Lancez le script avec sudo : sudo bash setup_server.sh"
fi

# =============================================================================
log "1/6 — Mise à jour du système"
# =============================================================================
apt-get update -qq && apt-get upgrade -y -qq
apt-get install -y -qq curl wget git unzip ca-certificates gnupg lsb-release ufw fail2ban
ok "Système à jour"

# =============================================================================
log "2/6 — Configuration UFW (firewall)"
# =============================================================================
ufw --force reset
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable
ok "UFW activé (SSH + 80 + 443 ouverts)"

# =============================================================================
log "3/6 — Configuration fail2ban (protection SSH brute-force)"
# =============================================================================
cp /etc/fail2ban/jail.conf /etc/fail2ban/jail.local

# Injecter la config sshd si absente
if ! grep -q "^\[sshd\]" /etc/fail2ban/jail.local; then
  cat >> /etc/fail2ban/jail.local <<EOF

[sshd]
enabled  = true
maxretry = 5
bantime  = 3600
findtime = 600
EOF
fi

systemctl enable fail2ban --quiet
systemctl restart fail2ban
ok "fail2ban actif"

# =============================================================================
log "4/6 — Installation Docker"
# =============================================================================
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
  gpg --dearmor -o /etc/apt/keyrings/docker.gpg
chmod a+r /etc/apt/keyrings/docker.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  tee /etc/apt/sources.list.d/docker.list > /dev/null

apt-get update -qq
apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
ok "Docker $(docker --version | cut -d' ' -f3 | tr -d ',') installé"

# =============================================================================
log "5/6 — Configuration Docker (daemon + fix UFW)"
# =============================================================================
mkdir -p /etc/docker
cat > /etc/docker/daemon.json <<EOF
{
  "iptables": true,
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

systemctl enable docker --quiet
systemctl restart docker
ok "Docker configuré"

# =============================================================================
log "6/6 — Ajout de $CURRENT_USER au groupe docker"
# =============================================================================
usermod -aG docker "$CURRENT_USER"
ok "$CURRENT_USER ajouté au groupe docker"

# =============================================================================
echo ""
echo "=============================================="
echo "  Installation terminée avec succès !"
echo "=============================================="
echo ""
echo "Prochaines étapes :"
echo "  1. Déconnectez-vous et reconnectez-vous pour activer le groupe docker"
echo "  2. Testez : docker run hello-world"
echo "  3. Vérifiez UFW    : ufw status verbose"
echo "  4. Vérifiez f2ban  : fail2ban-client status sshd"
echo ""
