#!/usr/bin/env python3
"""
🧙‍♂️ LaTeX API Setup Wizard
Interactive setup wizard for complete LaTeX API deployment
"""

import os
import sys
import subprocess
import json
import platform
import socket
import time
from pathlib import Path
from typing import Optional, Dict, Any

try:
    import questionary
    from rich.console import Console
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.table import Table
    from rich.text import Text
except ImportError:
    print("📦 Installing required packages...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "questionary", "rich", "requests"])
    import questionary
    from rich.console import Console
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.table import Table
    from rich.text import Text

console = Console()

class LaTeXAPIWizard:
    def __init__(self):
        self.config = {}
        self.is_windows = platform.system() == "Windows"
        self.project_dir = Path.cwd()
        
    def show_welcome(self):
        """Display welcome screen"""
        welcome_text = Text()
        welcome_text.append("🚀 LaTeX API Setup Wizard\n", style="bold cyan")
        welcome_text.append("Complete automated deployment with HTTPS, SSL, and monitoring\n", style="white")
        welcome_text.append("This wizard will guide you through the entire setup process.", style="dim")
        
        console.print(Panel(welcome_text, title="Welcome", border_style="cyan"))
        console.print()
        
    def check_system_requirements(self):
        """Check and install system requirements"""
        console.print("🔍 Checking system requirements...", style="blue")
        
        requirements = {
            "docker": self.check_docker,
            "docker-compose": self.check_docker_compose,
            "git": self.check_git,
        }
        
        if not self.is_windows:
            requirements["curl"] = self.check_curl
            requirements["openssl"] = self.check_openssl
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            for name, checker in requirements.items():
                task = progress.add_task(f"Checking {name}...", total=1)
                if checker():
                    progress.update(task, completed=1, description=f"✅ {name}")
                else:
                    progress.update(task, completed=1, description=f"❌ {name} (will install)")
                    self.install_requirement(name)
    
    def check_docker(self) -> bool:
        """Check if Docker is installed"""
        try:
            subprocess.run(["docker", "--version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def check_docker_compose(self) -> bool:
        """Check if Docker Compose is installed"""
        try:
            subprocess.run(["docker-compose", "--version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def check_git(self) -> bool:
        """Check if Git is installed"""
        try:
            subprocess.run(["git", "--version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def check_curl(self) -> bool:
        """Check if curl is installed"""
        try:
            subprocess.run(["curl", "--version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def check_openssl(self) -> bool:
        """Check if OpenSSL is installed"""
        try:
            subprocess.run(["openssl", "version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def install_requirement(self, requirement: str):
        """Install missing requirement"""
        if self.is_windows:
            console.print(f"❌ Please install {requirement} manually on Windows", style="red")
            if requirement == "docker":
                console.print("Download from: https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe")
            return
        
        # Linux installation
        if requirement == "docker":
            self.install_docker_linux()
        elif requirement == "docker-compose":
            self.install_docker_compose_linux()
        else:
            self.install_package_linux(requirement)
    
    def install_docker_linux(self):
        """Install Docker on Linux"""
        console.print("📦 Installing Docker...", style="yellow")
        try:
            subprocess.run(["curl", "-fsSL", "https://get.docker.com", "-o", "get-docker.sh"], check=True)
            subprocess.run(["sudo", "sh", "get-docker.sh"], check=True)
            subprocess.run(["sudo", "systemctl", "start", "docker"], check=True)
            subprocess.run(["sudo", "systemctl", "enable", "docker"], check=True)
            subprocess.run(["sudo", "usermod", "-a", "-G", "docker", os.getenv("USER")], check=True)
            os.remove("get-docker.sh")
            console.print("✅ Docker installed successfully", style="green")
        except subprocess.CalledProcessError:
            console.print("❌ Failed to install Docker", style="red")
    
    def install_docker_compose_linux(self):
        """Install Docker Compose on Linux"""
        console.print("📦 Installing Docker Compose...", style="yellow")
        try:
            url = "https://github.com/docker/compose/releases/download/v2.21.0/docker-compose-Linux-x86_64"
            subprocess.run(["sudo", "curl", "-L", url, "-o", "/usr/local/bin/docker-compose"], check=True)
            subprocess.run(["sudo", "chmod", "+x", "/usr/local/bin/docker-compose"], check=True)
            console.print("✅ Docker Compose installed successfully", style="green")
        except subprocess.CalledProcessError:
            console.print("❌ Failed to install Docker Compose", style="red")
    
    def install_package_linux(self, package: str):
        """Install package using system package manager"""
        console.print(f"📦 Installing {package}...", style="yellow")
        try:
            # Try apt first (Ubuntu/Debian)
            subprocess.run(["sudo", "apt", "update"], check=True, capture_output=True)
            subprocess.run(["sudo", "apt", "install", "-y", package], check=True)
            console.print(f"✅ {package} installed successfully", style="green")
        except subprocess.CalledProcessError:
            try:
                # Try yum (CentOS/RHEL)
                subprocess.run(["sudo", "yum", "install", "-y", package], check=True)
                console.print(f"✅ {package} installed successfully", style="green")
            except subprocess.CalledProcessError:
                console.print(f"❌ Failed to install {package}", style="red")
    
    def gather_configuration(self):
        """Gather configuration from user"""
        console.print("\n🔧 Configuration Setup", style="bold blue")
        
        # Domain configuration
        self.config["domain"] = questionary.text(
            "🌐 Enter your domain name:",
            default="api.example.com",
            validate=lambda x: len(x) > 3 and "." in x
        ).ask()
        
        # Email for SSL
        self.config["email"] = questionary.text(
            "📧 Enter your email (for SSL certificates):",
            validate=lambda x: "@" in x and "." in x
        ).ask()
        
        # API Key
        api_key_choice = questionary.select(
            "🔑 API Key configuration:",
            choices=[
                "Auto-generate secure API key",
                "Enter custom API key",
                "No authentication (not recommended for production)"
            ]
        ).ask()
        
        if api_key_choice.startswith("Auto-generate"):
            import secrets
            self.config["api_key"] = secrets.token_urlsafe(32)[:25]
            console.print(f"🔑 Generated API key: {self.config['api_key']}", style="yellow")
        elif api_key_choice.startswith("Enter custom"):
            self.config["api_key"] = questionary.password("Enter API key:").ask()
        else:
            self.config["api_key"] = ""
        
        # SSL Setup
        self.config["setup_ssl"] = questionary.confirm(
            "🔒 Set up SSL certificates automatically?",
            default=True
        ).ask()
        
        # Performance settings
        self.config["workers"] = questionary.select(
            "⚡ Number of API workers:",
            choices=["2", "4", "6", "8"],
            default="4"
        ).ask()
        
        self.config["max_file_size"] = questionary.select(
            "📦 Maximum file size:",
            choices=["5MB", "10MB", "20MB", "50MB"],
            default="10MB"
        ).ask()
        
        # Monitoring
        self.config["setup_monitoring"] = questionary.confirm(
            "📊 Set up health monitoring and auto-restart?",
            default=True
        ).ask()
        
        # Firewall
        if not self.is_windows:
            self.config["setup_firewall"] = questionary.confirm(
                "🔥 Configure firewall automatically?",
                default=True
            ).ask()
        else:
            self.config["setup_firewall"] = False
    
    def check_dns(self) -> bool:
        """Check if DNS is properly configured"""
        console.print(f"\n🌐 Checking DNS for {self.config['domain']}...", style="blue")
        
        try:
            import requests
            # Get server IP
            server_ip = requests.get("https://ifconfig.me", timeout=10).text.strip()
            
            # Resolve domain IP
            domain_ip = socket.gethostbyname(self.config["domain"])
            
            if server_ip == domain_ip:
                console.print("✅ DNS correctly configured", style="green")
                return True
            else:
                console.print(f"⚠️  DNS mismatch:", style="yellow")
                console.print(f"   Server IP: {server_ip}")
                console.print(f"   Domain IP: {domain_ip}")
                
                proceed = questionary.confirm(
                    "DNS is not properly configured. Continue anyway?",
                    default=False
                ).ask()
                return proceed
                
        except Exception as e:
            console.print(f"❌ DNS check failed: {e}", style="red")
            proceed = questionary.confirm(
                "Could not verify DNS. Continue anyway?",
                default=True
            ).ask()
            return proceed
    
    def generate_environment_file(self):
        """Generate .env file with configuration"""
        console.print("📝 Generating environment configuration...", style="blue")
        
        env_content = f"""# LaTeX API Configuration - Generated {time.strftime('%Y-%m-%d %H:%M:%S')}

# Security
API_KEY={self.config['api_key']}

# Domain Configuration
DOMAIN={self.config['domain']}
EMAIL={self.config['email']}

# Performance Settings
WORKERS={self.config['workers']}
MAX_FILE_SIZE_MB={int(self.config['max_file_size'].replace('MB', ''))}
MAX_COMPILE_TIME_SECONDS=30

# CORS Settings
ALLOWED_ORIGINS=https://{self.config['domain']}

# Rate Limiting
MAX_REQUESTS_PER_MINUTE=60

# Logging
LOG_LEVEL=INFO

# SSL Configuration
SSL_CERT_PATH=/etc/letsencrypt/live/{self.config['domain']}/fullchain.pem
SSL_KEY_PATH=/etc/letsencrypt/live/{self.config['domain']}/privkey.pem
"""
        
        with open(".env", "w") as f:
            f.write(env_content)
        
        console.print("✅ Environment file created", style="green")
    
    def run_deployment(self):
        """Run the deployment process"""
        console.print("\n🚀 Starting deployment...", style="bold green")
        
        if self.is_windows:
            self.run_windows_deployment()
        else:
            self.run_linux_deployment()
    
    def run_windows_deployment(self):
        """Run deployment on Windows using WSL"""
        console.print("💻 Running Windows deployment via WSL...", style="blue")
        
        try:
            # Create PowerShell command
            ps_command = f"""
                $env:DOMAIN='{self.config['domain']}'
                $env:EMAIL='{self.config['email']}'
                $env:API_KEY='{self.config['api_key']}'
                $env:SETUP_SSL='{str(self.config['setup_ssl']).lower()}'
                $env:WORKERS='{self.config['workers']}'
                .\\auto-setup.ps1
            """
            
            with open("run_setup.ps1", "w") as f:
                f.write(ps_command)
            
            console.print("✅ Windows setup script created", style="green")
            console.print("📝 Run: .\\run_setup.ps1", style="yellow")
            
        except Exception as e:
            console.print(f"❌ Windows deployment failed: {e}", style="red")
    
    def run_linux_deployment(self):
        """Run deployment on Linux"""
        console.print("🐧 Running Linux deployment...", style="blue")
        
        try:
            # Prepare auto-setup command
            cmd = [
                "./auto-setup.sh",
                "--domain", self.config["domain"],
                "--email", self.config["email"],
                "--api-key", self.config["api_key"],
                "--workers", str(self.config["workers"]),
                "--max-file-size", str(int(self.config["max_file_size"].replace("MB", "")))
            ]
            
            if not self.config["setup_ssl"]:
                cmd.append("--no-ssl")
            
            if not self.config["setup_firewall"]:
                cmd.append("--no-firewall")
            
            # Run deployment
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                console.print("✅ Deployment completed successfully!", style="green")
            else:
                console.print(f"❌ Deployment failed: {result.stderr}", style="red")
                
        except Exception as e:
            console.print(f"❌ Linux deployment failed: {e}", style="red")
    
    def show_summary(self):
        """Display deployment summary"""
        console.print("\n🎉 Setup Complete!", style="bold green")
        
        # Create summary table
        table = Table(title="LaTeX API Deployment Summary", show_header=True, header_style="bold cyan")
        table.add_column("Setting", style="white")
        table.add_column("Value", style="yellow")
        
        table.add_row("Domain", self.config["domain"])
        table.add_row("SSL Enabled", "✅ Yes" if self.config["setup_ssl"] else "❌ No")
        table.add_row("API Key", self.config["api_key"] if self.config["api_key"] else "None (no auth)")
        table.add_row("Workers", self.config["workers"])
        table.add_row("Max File Size", self.config["max_file_size"])
        
        console.print(table)
        
        # API URLs
        protocol = "https" if self.config["setup_ssl"] else "http"
        api_url = f"{protocol}://{self.config['domain']}"
        
        console.print(f"\n🌐 Your API is available at:", style="cyan")
        console.print(f"   • API: {api_url}")
        console.print(f"   • Docs: {api_url}/docs")
        console.print(f"   • Health: {api_url}/health")
        
        # Example usage
        console.print(f"\n📋 Example usage:", style="cyan")
        auth_header = f'-H "Authorization: Bearer {self.config["api_key"]}"' if self.config["api_key"] else ""
        console.print(f'curl -X POST "{api_url}/compile/" {auth_header} -F "file=@sample.tex" -o result.pdf')
        
        # Next steps
        console.print(f"\n🔧 Management commands:", style="cyan")
        console.print("   • View logs: docker-compose logs -f")
        console.print("   • Restart: docker-compose restart")
        console.print("   • Stop: docker-compose down")
        console.print("   • Generate clients: python api-generator.py")
    
    def run_wizard(self):
        """Run the complete setup wizard"""
        try:
            self.show_welcome()
            self.check_system_requirements()
            self.gather_configuration()
            
            if not self.check_dns():
                console.print("❌ Setup cancelled due to DNS issues", style="red")
                return
            
            self.generate_environment_file()
            self.run_deployment()
            self.show_summary()
            
        except KeyboardInterrupt:
            console.print("\n❌ Setup cancelled by user", style="red")
        except Exception as e:
            console.print(f"\n❌ Setup failed: {e}", style="red")

def main():
    """Main entry point"""
    wizard = LaTeXAPIWizard()
    wizard.run_wizard()

if __name__ == "__main__":
    main()
