#!/bin/bash
set -e

echo "[INIT] Bootstrapping Spacedeck Kinetic Protocol..."

echo "[CONFIG] Writing Physical Manifest Constraints..."
cat <<EOF > apps/web/.env.local
NEXT_PUBLIC_API_URL=http://localhost:8005
NEXT_PUBLIC_MODE=PHYSICAL_MAINNET
EOF

cat <<EOF > services/api/.env
KINETIC_ENGINE_URL=http://kinetic-heart:8080
EOF

echo "[BUILD] Compiling the Fabric..."
docker-compose build

echo "[SUCCESS] Kinetic Pillar Stabilized. Ready for Ignition via: docker-compose up -d"
