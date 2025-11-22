#!/bin/bash

# Databricks Genie Chatbot Deployment Script
# This script helps package and deploy the application to Databricks

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
APP_NAME="databricks-genie-chatbot"
ZIP_FILE="${APP_NAME}.zip"

echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  Databricks Genie Chatbot Deployment${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if Databricks CLI is installed
check_cli() {
    print_info "Checking for Databricks CLI..."
    if command -v databricks &> /dev/null; then
        print_success "Databricks CLI is installed"
        databricks --version
    else
        print_error "Databricks CLI not found"
        echo ""
        echo "Install with: pip install databricks-cli"
        echo "Or use the unified CLI: curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh"
        exit 1
    fi
}

# Package the application
package_app() {
    print_info "Packaging application..."
    
    # Remove old zip if exists
    if [ -f "$ZIP_FILE" ]; then
        rm "$ZIP_FILE"
        print_warning "Removed old package: $ZIP_FILE"
    fi
    
    # Create list of files to include
    FILES_TO_INCLUDE=(
        "backend/"
        "frontend/"
        "config.py"
        "run_app.py"
        "run_backend.py"
        "run_frontend.py"
        "requirements.txt"
        "app.yaml"
        "README.md"
    )
    
    # Create zip file
    zip -r "$ZIP_FILE" "${FILES_TO_INCLUDE[@]}" \
        -x "*.pyc" \
        -x "__pycache__/*" \
        -x "*/__pycache__/*" \
        -x "*/*/__pycache__/*" \
        -x "*.env" \
        -x ".git/*" \
        -x ".venv/*" \
        -x "venv/*"
    
    print_success "Application packaged: $ZIP_FILE"
    
    # Show package size
    SIZE=$(du -h "$ZIP_FILE" | cut -f1)
    print_info "Package size: $SIZE"
}

# Deploy using CLI
deploy_cli() {
    print_info "Deploying to Databricks using CLI..."
    
    # Check if app already exists
    if databricks apps get "$APP_NAME" &> /dev/null; then
        print_warning "App already exists. Updating..."
        databricks apps deploy "$APP_NAME" --source-code-path .
    else
        print_info "Creating new app..."
        databricks apps create "$APP_NAME" --source-code-path .
    fi
    
    print_success "Deployment complete!"
    
    # Get app URL
    print_info "Retrieving app URL..."
    APP_URL=$(databricks apps get "$APP_NAME" --output json | grep -o '"url":"[^"]*"' | cut -d'"' -f4)
    
    if [ -n "$APP_URL" ]; then
        print_success "App is available at: $APP_URL"
    fi
}

# Show app status
show_status() {
    print_info "Fetching app status..."
    databricks apps get "$APP_NAME"
}

# Show app logs
show_logs() {
    print_info "Fetching recent logs..."
    databricks apps logs "$APP_NAME" --tail 50
}

# Main menu
show_menu() {
    echo ""
    echo "What would you like to do?"
    echo "1) Package application (create zip file)"
    echo "2) Deploy to Databricks (requires CLI configured)"
    echo "3) Package and deploy"
    echo "4) Check app status"
    echo "5) View app logs"
    echo "6) Exit"
    echo ""
    read -p "Enter your choice [1-6]: " choice
    
    case $choice in
        1)
            package_app
            ;;
        2)
            check_cli
            deploy_cli
            ;;
        3)
            package_app
            check_cli
            deploy_cli
            ;;
        4)
            check_cli
            show_status
            ;;
        5)
            check_cli
            show_logs
            ;;
        6)
            print_info "Exiting..."
            exit 0
            ;;
        *)
            print_error "Invalid choice. Please try again."
            show_menu
            ;;
    esac
}

# Check for arguments
if [ $# -eq 0 ]; then
    # Interactive mode
    show_menu
else
    # Command-line mode
    case $1 in
        package)
            package_app
            ;;
        deploy)
            check_cli
            deploy_cli
            ;;
        status)
            check_cli
            show_status
            ;;
        logs)
            check_cli
            show_logs
            ;;
        all)
            package_app
            check_cli
            deploy_cli
            ;;
        *)
            print_error "Unknown command: $1"
            echo ""
            echo "Usage: $0 [package|deploy|status|logs|all]"
            echo ""
            echo "Commands:"
            echo "  package  - Package the application into a zip file"
            echo "  deploy   - Deploy to Databricks using CLI"
            echo "  status   - Show app status"
            echo "  logs     - Show app logs"
            echo "  all      - Package and deploy"
            echo ""
            echo "Run without arguments for interactive mode"
            exit 1
            ;;
    esac
fi

echo ""
print_success "Done!"

