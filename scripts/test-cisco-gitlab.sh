#!/bin/bash
# Cisco Network as Code POC - Test Cisco GitLab Integration

set -e

echo "🧪 Testing Cisco GitLab integration for chrisb3_cisco..."
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Configuration
CISCO_GITLAB_URL="https://gitlab.cisco.com"
USERNAME="chrisb3_cisco"
PROJECT_NAME="cisco-network-as-code-poc"
PROJECT_URL="${CISCO_GITLAB_URL}/${USERNAME}/${PROJECT_NAME}"

# Test functions
test_git_installation() {
    print_info "Testing Git installation..."
    if command -v git &> /dev/null; then
        print_status "Git is installed: $(git --version)"
    else
        print_error "Git is not installed"
        return 1
    fi
}

test_gitlab_connectivity() {
    print_info "Testing Cisco GitLab connectivity..."
    if curl -s -o /dev/null -w "%{http_code}" "${CISCO_GITLAB_URL}" | grep -q "200\|302"; then
        print_status "Cisco GitLab is accessible"
    else
        print_warning "Cannot access Cisco GitLab. Check your network connection."
        print_info "Make sure you're connected to Cisco VPN if working remotely."
    fi
}

test_git_config() {
    print_info "Testing Git configuration..."
    
    if git config user.name &> /dev/null; then
        print_status "Git user name: $(git config user.name)"
    else
        print_warning "Git user name not configured"
    fi
    
    if git config user.email &> /dev/null; then
        print_status "Git user email: $(git config user.email)"
    else
        print_warning "Git user email not configured"
    fi
}

test_git_remote() {
    print_info "Testing Git remote configuration..."
    
    if git remote get-url origin &> /dev/null; then
        remote_url=$(git remote get-url origin)
        print_status "Git remote origin: ${remote_url}"
        
        if [[ "$remote_url" == *"gitlab.cisco.com"* ]]; then
            print_status "Cisco GitLab remote is configured correctly"
        else
            print_warning "Remote is not pointing to Cisco GitLab"
        fi
    else
        print_warning "Git remote origin not configured"
    fi
}

test_project_files() {
    print_info "Testing project files..."
    
    local required_files=(
        "README.md"
        ".gitignore"
        "terraform/providers/main.tf"
        "terraform/modules/catalyst-center/main.tf"
        "terraform/modules/ise/main.tf"
        "templates/ios-xe/basic-switch.j2"
        "pipelines/gitlab-ci/.gitlab-ci.yml"
        "data/devices/device-inventory.yaml"
        "data/sites/site-hierarchy.yaml"
    )
    
    local missing_files=()
    
    for file in "${required_files[@]}"; do
        if [ -f "$file" ]; then
            print_status "Found: $file"
        else
            missing_files+=("$file")
        fi
    done
    
    if [ ${#missing_files[@]} -eq 0 ]; then
        print_status "All required project files are present"
    else
        print_warning "Missing files:"
        for file in "${missing_files[@]}"; do
            print_warning "  - $file"
        done
    fi
}

test_git_status() {
    print_info "Testing Git repository status..."
    
    if [ -d ".git" ]; then
        print_status "Git repository is initialized"
        
        # Check if there are uncommitted changes
        if git diff --quiet && git diff --cached --quiet; then
            print_status "No uncommitted changes"
        else
            print_warning "There are uncommitted changes"
            print_info "Run 'git status' to see details"
        fi
        
        # Check if there are commits
        if git rev-parse --verify HEAD &> /dev/null; then
            print_status "Repository has commits"
        else
            print_warning "Repository has no commits yet"
        fi
    else
        print_warning "Git repository is not initialized"
    fi
}

test_docker_environment() {
    print_info "Testing Docker environment..."
    
    if command -v docker &> /dev/null; then
        if docker info > /dev/null 2>&1; then
            print_status "Docker is running"
        else
            print_warning "Docker is installed but not running"
        fi
    else
        print_warning "Docker is not installed"
    fi
    
    if command -v docker-compose &> /dev/null; then
        print_status "Docker Compose is available"
    else
        print_warning "Docker Compose is not installed"
    fi
}

# Main test function
main() {
    echo "Running Cisco GitLab integration tests..."
    echo ""
    
    # Run all tests
    test_git_installation
    test_gitlab_connectivity
    test_git_config
    test_git_remote
    test_project_files
    test_git_status
    test_docker_environment
    
    echo ""
    echo "🧪 Test Summary"
    echo "==============="
    echo ""
    echo "📱 Next Steps:"
    echo "  1. Go to: ${CISCO_GITLAB_URL}"
    echo "  2. Login with your CEC ID: ${USERNAME}"
    echo "  3. Create project: ${PROJECT_NAME}"
    echo "  4. Run: ./scripts/setup-cisco-gitlab.sh"
    echo "  5. Push: git push -u origin main"
    echo ""
    echo "🔗 Project URL: ${PROJECT_URL}"
    echo ""
}

# Run main function
main "$@"
