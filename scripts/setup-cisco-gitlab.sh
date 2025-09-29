#!/bin/bash
# Cisco Network as Code POC - Cisco GitLab Integration Script

set -e

echo "🚀 Setting up Cisco GitLab integration for chrisb3_cisco..."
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

# Check if git is installed
check_git() {
    print_info "Checking Git installation..."
    if ! command -v git &> /dev/null; then
        print_error "Git is not installed. Please install Git and try again."
        exit 1
    fi
    print_status "Git is installed"
}

# Check if user is logged into Cisco GitLab
check_gitlab_auth() {
    print_info "Checking Cisco GitLab authentication..."
    
    # Check if user can access Cisco GitLab
    if curl -s -o /dev/null -w "%{http_code}" "${CISCO_GITLAB_URL}" | grep -q "200\|302"; then
        print_status "Cisco GitLab is accessible"
    else
        print_warning "Cannot access Cisco GitLab. Please check your network connection."
        print_info "Make sure you're connected to Cisco VPN if working remotely."
    fi
}

# Initialize git repository
init_git_repo() {
    print_info "Initializing Git repository..."
    
    if [ ! -d ".git" ]; then
        git init
        print_status "Git repository initialized"
    else
        print_info "Git repository already exists"
    fi
}

# Configure git user
configure_git_user() {
    print_info "Configuring Git user..."
    
    # Set user name and email
    git config user.name "chrisb3_cisco"
    git config user.email "chrisb3@cisco.com"
    
    print_status "Git user configured"
}

# Add Cisco GitLab remote
add_gitlab_remote() {
    print_info "Adding Cisco GitLab remote..."
    
    # Remove existing origin if it exists
    git remote remove origin 2>/dev/null || true
    
    # Add Cisco GitLab as origin
    git remote add origin "${PROJECT_URL}.git"
    
    print_status "Cisco GitLab remote added: ${PROJECT_URL}"
}

# Create .gitignore file
create_gitignore() {
    print_info "Creating .gitignore file..."
    
    cat > .gitignore << EOF
# Terraform
*.tfstate
*.tfstate.*
*.tfplan
*.tfplan.*
.terraform/
.terraform.lock.hcl

# Environment variables
.env
*.env

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Temporary files
*.tmp
*.temp

# Docker
docker-compose.override.yml

# GitLab CI
.gitlab-ci-local/

# SSH keys
*.pem
*.key
id_rsa*

# Certificates
*.crt
*.cert
*.p12

# Backup files
*.bak
*.backup
EOF

    print_status ".gitignore file created"
}

# Create README for Cisco GitLab
create_readme() {
    print_info "Creating README for Cisco GitLab..."
    
    cat > README.md << EOF
# Cisco Network as Code POC

A proof of concept implementation of Network as Code methodology for Cisco lab environments, based on the data model driven approach using Terraform and CI/CD pipelines.

## 🎯 Project Overview

This project implements a complete Network as Code solution that includes:

- **Data Model Driven Approach** - Separation of data (variables) from logic (infrastructure)
- **Multi-Platform Support** - IOS-XE, ACI, SD-WAN, Catalyst Center
- **CI/CD Integration** - Automated deployment pipelines
- **Lab Environment** - Virtualized testing environment
- **Terraform Integration** - Infrastructure as Code with HashiCorp Terraform

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Terraform >= 1.0
- Python 3.8+
- Git

### Lab Environment Setup

1. **Start the lab environment:**
   \`\`\`bash
   cd lab/docker
   docker-compose up -d
   \`\`\`

2. **Initialize Terraform:**
   \`\`\`bash
   cd terraform/environments/lab
   terraform init
   \`\`\`

3. **Deploy network infrastructure:**
   \`\`\`bash
   terraform plan
   terraform apply
   \`\`\`

## 📋 Lab Components

Based on the Network as Code methodology, this POC includes:

- **Lab 1** - Build Data Model
- **Lab 2** - Design Configuration  
- **Lab 3** - Fabric Deployment
- **Lab 4** - CI/CD Integration
- **Lab 5** - Multisite SDA Fabric
- **Lab 6** - PnP and non-Fabric deployment
- **Lab 7** - Multiproject CI/CD Pipeline

## 🔧 Configuration

### Environment Variables

\`\`\`bash
# Catalyst Center
DNAC_HOST=198.18.129.100
DNAC_USERNAME=admin
DNAC_PASSWORD=C1sco12345

# ISE
ISE_HOST=198.18.133.27
ISE_USERNAME=admin
ISE_PASSWORD=C1sco12345

# Lab Management
LAB_MGMT_SUBNET=198.18.128.0/18
\`\`\`

## 📚 Documentation

- [Getting Started Guide](docs/getting-started.md)
- [Lab Setup Instructions](docs/lab-setup.md)
- [CI/CD Pipeline Guide](docs/cicd-pipeline.md)
- [Data Model Reference](docs/data-models.md)

## 🤝 Contributing

This is a proof of concept project for demonstrating Network as Code capabilities in Cisco lab environments.

## 📄 License

Internal Cisco project - Confidential
EOF

    print_status "README.md created"
}

# Stage and commit files
commit_files() {
    print_info "Staging and committing files..."
    
    # Add all files
    git add .
    
    # Commit with message
    git commit -m "Initial commit: Cisco Network as Code POC

- Terraform modules for Catalyst Center and ISE
- Configuration templates for IOS-XE devices
- CI/CD pipelines for automated deployment
- Lab environment with Docker and CML
- Data models for device inventory and site hierarchy
- Validation scripts for deployment verification

Ready for Cisco GitLab integration and team collaboration."
    
    print_status "Files committed to local repository"
}

# Display next steps
show_next_steps() {
    echo ""
    echo "🎉 Cisco GitLab Integration Setup Complete!"
    echo "=========================================="
    echo ""
    echo "📱 Next Steps:"
    echo "  1. Go to: ${CISCO_GITLAB_URL}"
    echo "  2. Login with your CEC ID (chrisb3_cisco)"
    echo "  3. Create a new project named: ${PROJECT_NAME}"
    echo "  4. Set visibility to 'Private'"
    echo "  5. Run: git push -u origin main"
    echo ""
    echo "🔐 Authentication:"
    echo "  • Use your CEC ID and password"
    echo "  • Or set up SSH keys for easier access"
    echo ""
    echo "🚀 After pushing to GitLab:"
    echo "  • CI/CD pipelines will automatically run"
    echo "  • You can collaborate with team members"
    echo "  • Use GitLab's advanced features"
    echo ""
    echo "📚 Resources:"
    echo "  • Cisco GitLab: ${CISCO_GITLAB_URL}"
    echo "  • Project URL: ${PROJECT_URL}"
    echo "  • GitLab Docs: https://docs.gitlab.com/ee/"
    echo ""
}

# Main setup function
main() {
    echo "Starting Cisco GitLab integration setup..."
    
    # Check prerequisites
    check_git
    check_gitlab_auth
    
    # Setup git repository
    init_git_repo
    configure_git_user
    add_gitlab_remote
    create_gitignore
    create_readme
    commit_files
    
    # Show next steps
    show_next_steps
}

# Run main function
main "$@"
