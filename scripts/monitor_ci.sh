#!/bin/bash
# CI Monitoring Script
# Monitors CI runner status and recent workflow runs

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo "📊 ЖАР CI Monitoring"
echo "===================="
echo ""

# Check if runner service exists
if systemctl list-units --type=service | grep -q "actions.runner"; then
    echo -e "${BLUE}🔄 Runner Service Status:${NC}"
    sudo systemctl status actions.runner.* --no-pager -l | head -10
    echo ""
else
    echo -e "${YELLOW}⚠️  Runner service not found${NC}"
    echo ""
fi

# Check runner process
if pgrep -f "Runner.Listener" > /dev/null; then
    echo -e "${GREEN}✅ Runner process is running${NC}"
    echo "  PID: $(pgrep -f 'Runner.Listener')"
else
    echo -e "${RED}❌ Runner process not running${NC}"
fi
echo ""

# Check recent logs
echo -e "${BLUE}📋 Recent Runner Logs (last 20 lines):${NC}"
if systemctl list-units --type=service | grep -q "actions.runner"; then
    sudo journalctl -u actions.runner.* -n 20 --no-pager || echo "No logs available"
else
    echo "Runner service not installed"
fi
echo ""

# Check disk space
echo -e "${BLUE}💾 Disk Space:${NC}"
df -h ~ | tail -1 | awk '{print "  Available: " $4 " / " $2 " (" $5 " used)"}'
echo ""

# Check Rust installation
echo -e "${BLUE}🦀 Rust Installation:${NC}"
if command -v rustc &> /dev/null; then
    echo "  Rust: $(rustc --version)"
    echo "  Cargo: $(cargo --version)"
    
    # Check components
    echo "  Components:"
    for component in rustfmt clippy rust-src rust-analysis; do
        if rustup component list --installed | grep -q "$component"; then
            echo -e "    ${GREEN}✅${NC} $component"
        else
            echo -e "    ${RED}❌${NC} $component"
        fi
    done
else
    echo -e "  ${RED}❌ Rust not installed${NC}"
fi
echo ""

# Check cargo-criterion
echo -e "${BLUE}⚡ Benchmark Tools:${NC}"
if command -v cargo-criterion &> /dev/null; then
    echo -e "  ${GREEN}✅${NC} cargo-criterion installed"
else
    echo -e "  ${YELLOW}⚠️${NC} cargo-criterion not installed (optional)"
fi
echo ""

# Check workflow files
echo -e "${BLUE}📄 Workflow Files:${NC}"
if [ -f ".github/workflows/rust-ci-complete.yml" ]; then
    echo -e "  ${GREEN}✅${NC} rust-ci-complete.yml"
    # Count jobs
    JOBS=$(grep -c "^  [a-z-]*:" .github/workflows/rust-ci-complete.yml || echo "0")
    echo "    Jobs: $JOBS"
else
    echo -e "  ${RED}❌${NC} rust-ci-complete.yml not found"
fi
echo ""

# Check projects
echo -e "${BLUE}📦 Rust Projects:${NC}"
if [ -f "rust_core/Cargo.toml" ]; then
    echo -e "  ${GREEN}✅${NC} rust_core"
else
    echo -e "  ${RED}❌${NC} rust_core not found"
fi

if [ -f "std/core/Cargo.toml" ]; then
    echo -e "  ${GREEN}✅${NC} std/core"
else
    echo -e "  ${YELLOW}⚠️${NC} std/core not found (optional)"
fi
echo ""

# Summary
echo "===================="
echo -e "${GREEN}✅ Monitoring complete${NC}"
echo ""
echo "For detailed logs: sudo journalctl -u actions.runner.* -f"
echo "For runner status: sudo systemctl status actions.runner.*"

