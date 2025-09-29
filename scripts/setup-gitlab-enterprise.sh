#!/bin/bash
# Cisco Network as Code POC - GitLab Enterprise Setup Script

set -e

echo "🚀 Setting up GitLab Enterprise with Cisco work account..."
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

# Check if Docker is running
check_docker() {
    print_info "Checking Docker status..."
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
    print_status "Docker is running"
}

# Check if GitLab Enterprise license exists
check_license() {
    print_info "Checking for GitLab Enterprise license..."
    if [ ! -f "lab/docker/license/.gitlab-license" ]; then
        print_warning "GitLab Enterprise license not found."
        print_info "Please contact Cisco IT to get a GitLab Enterprise license."
        print_info "Place the license file at: lab/docker/license/.gitlab-license"
        print_info "Continuing with Community Edition features..."
        return 1
    fi
    print_status "GitLab Enterprise license found"
    return 0
}

# Create necessary directories
create_directories() {
    print_info "Creating necessary directories..."
    mkdir -p lab/docker/license
    mkdir -p lab/docker/nginx/ssl
    print_status "Directories created"
}

# Stop existing GitLab Community Edition
stop_community_edition() {
    print_info "Stopping GitLab Community Edition..."
    if [ -f "lab/docker/docker-compose.yml" ]; then
        cd lab/docker
        docker-compose down 2>/dev/null || true
        cd ../..
        print_status "GitLab Community Edition stopped"
    fi
}

# Start GitLab Enterprise
start_enterprise() {
    print_info "Starting GitLab Enterprise..."
    cd lab/docker
    
    if [ -f "gitlab-enterprise.yml" ]; then
        docker-compose -f gitlab-enterprise.yml up -d
        print_status "GitLab Enterprise started"
    else
        print_error "GitLab Enterprise configuration not found"
        exit 1
    fi
    
    cd ../..
}

# Wait for GitLab to be ready
wait_for_gitlab() {
    print_info "Waiting for GitLab to be ready..."
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -s http://localhost:8080 > /dev/null 2>&1; then
            print_status "GitLab is ready!"
            return 0
        fi
        
        print_info "Attempt $attempt/$max_attempts - GitLab not ready yet, waiting..."
        sleep 10
        ((attempt++))
    done
    
    print_error "GitLab failed to start within expected time"
    return 1
}

# Display access information
show_access_info() {
    echo ""
    echo "🎉 GitLab Enterprise Setup Complete!"
    echo "=================================="
    echo ""
    echo "📱 Access Information:"
    echo "  • GitLab URL: http://localhost:8080"
    echo "  • Admin Username: root"
    echo "  • Admin Password: C1sco12345"
    echo ""
    echo "🔐 Cisco SSO Setup:"
    echo "  • Contact Cisco IT for SAML configuration"
    echo "  • Update gitlab-enterprise.yml with SSO details"
    echo "  • Restart GitLab after SSO configuration"
    echo ""
    echo "🚀 Next Steps:"
    echo "  1. Login to GitLab with admin credentials"
    echo "  2. Create your Network as Code project"
    echo "  3. Configure CI/CD pipelines"
    echo "  4. Set up Cisco SSO integration"
    echo ""
    echo "📚 Documentation:"
    echo "  • Setup Guide: docs/gitlab-enterprise-setup.md"
    echo "  • GitLab Docs: https://docs.gitlab.com/ee/"
    echo "  • Cisco GitLab: https://gitlab.cisco.com"
    echo ""
}

# Main setup function
main() {
    echo "Starting GitLab Enterprise setup..."
    
    # Check prerequisites
    check_docker
    create_directories
    
    # Check for license
    if check_license; then
        print_info "Using GitLab Enterprise features"
    else
        print_warning "Using GitLab Community Edition with Enterprise configuration"
    fi
    
    # Stop community edition and start enterprise
    stop_community_edition
    start_enterprise
    
    # Wait for GitLab to be ready
    if wait_for_gitlab; then
        show_access_info
    else
        print_error "Setup failed. Check Docker logs for details."
        exit 1
    fi
}

# Run main function
main "$@"
