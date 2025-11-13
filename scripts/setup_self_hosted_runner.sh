#!/bin/bash
# Setup script for GitHub Actions self-hosted runner
# Usage: ./setup_self_hosted_runner.sh

set -e

echo "🚀 Setting up GitHub Actions self-hosted runner for ЖАР"
echo "=================================================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo -e "${RED}❌ Please do not run as root${NC}"
   exit 1
fi

# Configuration
RUNNER_NAME="${HOSTNAME:-zhar-runner}"
RUNNER_WORK_DIRECTORY="${HOME}/actions-runner"
GITEA_REPO="${GITEA_REPO:-orion/zhar}"
GITEA_URL="${GITEA_URL:-https://git.vi-lab.eu}"

echo -e "${YELLOW}📋 Configuration:${NC}"
echo "  Runner name: ${RUNNER_NAME}"
echo "  Work directory: ${RUNNER_WORK_DIRECTORY}"
echo "  Repository: ${GITEA_REPO}"
echo "  Gitea URL: ${GITEA_URL}"
echo ""

# Step 1: Install dependencies
echo -e "${GREEN}📦 Step 1: Installing dependencies...${NC}"
sudo apt-get update
sudo apt-get install -y curl git build-essential

# Step 2: Install Rust
echo -e "${GREEN}🦀 Step 2: Installing Rust...${NC}"
if ! command -v rustc &> /dev/null; then
    echo "Installing Rust..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source "${HOME}/.cargo/env"
else
    echo "Rust already installed: $(rustc --version)"
fi

# Install Rust components
echo "Installing Rust components..."
rustup component add rustfmt clippy rust-src rust-analysis || true

# Step 3: Install cargo-criterion
echo -e "${GREEN}⚡ Step 3: Installing cargo-criterion...${NC}"
cargo install cargo-criterion --locked || echo "⚠️  cargo-criterion installation failed (non-critical)"

# Step 4: Download and configure runner
echo -e "${GREEN}📥 Step 4: Downloading GitHub Actions runner...${NC}"
cd "${HOME}"

# Get latest runner version
RUNNER_VERSION=$(curl -s https://api.github.com/repos/actions/runner/releases/latest | grep tag_name | cut -d '"' -f 4 | sed 's/v//')
echo "Latest runner version: ${RUNNER_VERSION}"

# Create runner directory
mkdir -p "${RUNNER_WORK_DIRECTORY}"
cd "${RUNNER_WORK_DIRECTORY}"

# Download runner
RUNNER_URL="https://github.com/actions/runner/releases/download/v${RUNNER_VERSION}/actions-runner-linux-x64-${RUNNER_VERSION}.tar.gz"
echo "Downloading from: ${RUNNER_URL}"
curl -o actions-runner.tar.gz -L "${RUNNER_URL}"

# Extract
tar xzf actions-runner.tar.gz

# Step 5: Configure runner
echo -e "${GREEN}⚙️  Step 5: Configuring runner...${NC}"
echo ""
echo -e "${YELLOW}⚠️  You need to get a registration token from Gitea/Forgejo:${NC}"
echo "  1. Go to: ${GITEA_URL}/${GITEA_REPO}/settings/actions/runners"
echo "  2. Click 'New Runner'"
echo "  3. Select 'Linux' as runner type"
echo "  4. Copy the registration token"
echo ""
read -p "Enter registration token (or press Enter to skip): " REGISTRATION_TOKEN

if [ -n "${REGISTRATION_TOKEN}" ]; then
    ./config.sh \
        --url "${GITEA_URL}/${GITEA_REPO}" \
        --token "${REGISTRATION_TOKEN}" \
        --name "${RUNNER_NAME}" \
        --work "_work" \
        --replace
    
    echo -e "${GREEN}✅ Runner configured successfully!${NC}"
else
    echo -e "${YELLOW}⚠️  Skipping runner configuration. Run manually:${NC}"
    echo "  ./config.sh --url ${GITEA_URL}/${GITEA_REPO} --token YOUR_TOKEN"
fi

# Step 6: Install as service
echo -e "${GREEN}🔧 Step 6: Installing runner as service...${NC}"
read -p "Install runner as systemd service? (y/n): " INSTALL_SERVICE

if [ "${INSTALL_SERVICE}" = "y" ] || [ "${INSTALL_SERVICE}" = "Y" ]; then
    sudo ./svc.sh install
    sudo ./svc.sh start
    echo -e "${GREEN}✅ Runner service installed and started!${NC}"
    echo "Check status with: sudo systemctl status actions.runner.*"
else
    echo -e "${YELLOW}⚠️  Service installation skipped.${NC}"
    echo "To run manually: ./run.sh"
fi

# Step 7: Verify installation
echo -e "${GREEN}✅ Step 7: Verifying installation...${NC}"
echo ""
echo "Rust version: $(rustc --version)"
echo "Cargo version: $(cargo --version)"
echo "Rustfmt: $(rustfmt --version || echo 'not installed')"
echo "Clippy: $(cargo clippy --version || echo 'not installed')"

if command -v cargo-criterion &> /dev/null; then
    echo "cargo-criterion: installed"
else
    echo "cargo-criterion: not installed"
fi

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "  1. Verify runner appears in Gitea: ${GITEA_URL}/${GITEA_REPO}/settings/actions/runners"
echo "  2. Test CI by pushing a commit"
echo "  3. Monitor logs: sudo journalctl -u actions.runner.* -f"

