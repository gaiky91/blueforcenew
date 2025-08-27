#!/usr/bin/env python3
"""
ServiceHub Marketplace Setup Script
Comprehensive setup and configuration tool for the Flask application
"""

import os
import sys
import subprocess
import shutil
import secrets
from pathlib import Path

class ServiceHubSetup:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.venv_path = self.project_root / "venv"
        self.env_file = self.project_root / ".env"
        
    def print_banner(self):
        """Print setup banner"""
        print("=" * 50)
        print("    ServiceHub Marketplace Setup")
        print("=" * 50)
        print()
        
    def check_python_version(self):
        """Check if Python version is compatible"""
        print("Checking Python version...")
        if sys.version_info < (3, 8):
            print("ERROR: Python 3.8+ is required")
            sys.exit(1)
        print(f"✓ Python {sys.version.split()[0]} detected")
        
    def create_virtual_environment(self):
        """Create and set up virtual environment"""
        print("\nCreating virtual environment...")
        
        if self.venv_path.exists():
            print("Virtual environment already exists, skipping...")
            return
            
        try:
            subprocess.run([sys.executable, "-m", "venv", str(self.venv_path)], 
                         check=True, capture_output=True)
            print("✓ Virtual environment created")
        except subprocess.CalledProcessError as e:
            print(f"ERROR: Failed to create virtual environment: {e}")
            sys.exit(1)
            
    def get_pip_executable(self):
        """Get the pip executable path for the virtual environment"""
        if os.name == 'nt':  # Windows
            return self.venv_path / "Scripts" / "pip.exe"
        else:  # Unix/Linux/MacOS
            return self.venv_path / "bin" / "pip"
            
    def install_dependencies(self):
        """Install Python dependencies"""
        print("\nInstalling dependencies...")
        
        pip_exe = self.get_pip_executable()
        requirements_file = self.project_root / "requirements.txt"
        
        if not requirements_file.exists():
            print("ERROR: requirements.txt not found")
            sys.exit(1)
            
        try:
            # Upgrade pip first
            subprocess.run([str(pip_exe), "install", "--upgrade", "pip"], 
                         check=True, capture_output=True)
            
            # Install requirements
            subprocess.run([str(pip_exe), "install", "-r", str(requirements_file)], 
                         check=True)
            print("✓ Dependencies installed")
        except subprocess.CalledProcessError as e:
            print(f"ERROR: Failed to install dependencies: {e}")
            sys.exit(1)
            
    def setup_environment_file(self):
        """Set up environment configuration"""
        print("\nSetting up environment configuration...")
        
        env_example = self.project_root / ".env.example"
        
        if self.env_file.exists():
            print("✓ .env file already exists")
            return
            
        if not env_example.exists():
            print("ERROR: .env.example not found")
            sys.exit(1)
            
        # Copy example file
        shutil.copy(env_example, self.env_file)
        
        # Generate secret key
        secret_key = secrets.token_urlsafe(32)
        
        # Read and update .env file
        with open(self.env_file, 'r') as f:
            content = f.read()
            
        content = content.replace('your-secret-key-change-this-in-production', secret_key)
        
        with open(self.env_file, 'w') as f:
            f.write(content)
            
        print("✓ Environment file created with generated secret key")
        print("  Please edit .env file with your database credentials")
        
    def get_flask_executable(self):
        """Get the flask executable path for the virtual environment"""
        if os.name == 'nt':  # Windows
            return self.venv_path / "Scripts" / "flask.exe"
        else:  # Unix/Linux/MacOS
            return self.venv_path / "bin" / "flask"
            
    def setup_database(self):
        """Initialize database"""
        print("\nSetting up database...")
        
        flask_exe = self.get_flask_executable()
        env = os.environ.copy()
        env['FLASK_APP'] = 'run.py'
        
        try:
            # Initialize migration repository
            if not (self.project_root / "migrations").exists():
                subprocess.run([str(flask_exe), "db", "init"], 
                             check=True, env=env, capture_output=True)
                print("✓ Database migration repository initialized")
            
            # Create initial migration
            subprocess.run([str(flask_exe), "db", "migrate", "-m", "Initial migration"], 
                         check=True, env=env, capture_output=True)
            print("✓ Initial migration created")
            
            # Apply migrations
            subprocess.run([str(flask_exe), "db", "upgrade"], 
                         check=True, env=env, capture_output=True)
            print("✓ Database schema created")
            
        except subprocess.CalledProcessError as e:
            print(f"WARNING: Database setup failed (this is normal if DB is not configured yet)")
            print(f"  Please configure your database in .env file and run: flask db upgrade")
            
    def seed_database(self):
        """Seed database with initial data"""
        print("\nSeeding database...")
        
        flask_exe = self.get_flask_executable()
        env = os.environ.copy()
        env['FLASK_APP'] = 'run.py'
        
        try:
            subprocess.run([str(flask_exe), "seed-db"], 
                         check=True, env=env, capture_output=True)
            print("✓ Database seeded with initial data")
        except subprocess.CalledProcessError:
            print("WARNING: Database seeding failed (this is normal if DB is not configured yet)")
            print("  Please configure your database and run: flask seed-db")
            
    def create_additional_files(self):
        """Create additional configuration files"""
        print("\nCreating additional configuration files...")
        
        # Create .gitignore if it doesn't exist
        gitignore_path = self.project_root / ".gitignore"
        if not gitignore_path.exists():
            gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Flask
instance/
.webassets-cache

# Environment variables
.env

# Database
*.db
*.sqlite3

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
logs/
*.log

# Upload folder
app/static/uploads/*
!app/static/uploads/.gitkeep

# Testing
.coverage
htmlcov/
.pytest_cache/

# Production
*.pid
"""
            with open(gitignore_path, 'w') as f:
                f.write(gitignore_content)
            print("✓ .gitignore created")
            
        # Make shell scripts executable on Unix systems
        if os.name != 'nt':
            for script in ['setup.sh', 'start.sh']:
                script_path = self.project_root / script
                if script_path.exists():
                    os.chmod(script_path, 0o755)
            print("✓ Shell scripts made executable")
            
    def print_completion_message(self):
        """Print setup completion message"""
        print("\n" + "=" * 50)
        print("    Setup Complete!")
        print("=" * 50)
        print()
        print("Next steps:")
        print("1. Edit .env file with your database credentials")
        print("2. Start PostgreSQL database server")
        print("3. Run database setup:")
        
        if os.name == 'nt':
            print("   venv\\Scripts\\activate.bat")
            print("   flask db upgrade")
            print("   flask seed-db")
            print("4. Start the application:")
            print("   start.bat")
        else:
            print("   source venv/bin/activate")
            print("   flask db upgrade")
            print("   flask seed-db")
            print("4. Start the application:")
            print("   ./start.sh")
            
        print()
        print("Application will be available at: http://localhost:5000")
        print()
        
    def run(self):
        """Run the complete setup process"""
        self.print_banner()
        self.check_python_version()
        self.create_virtual_environment()
        self.install_dependencies()
        self.setup_environment_file()
        self.setup_database()
        self.seed_database()
        self.create_additional_files()
        self.print_completion_message()

def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        if sys.argv[1] in ['-h', '--help']:
            print("ServiceHub Marketplace Setup Script")
            print("Usage: python setup.py")
            print()
            print("This script will:")
            print("- Create a virtual environment")
            print("- Install dependencies")
            print("- Set up configuration files")
            print("- Initialize the database")
            print("- Seed initial data")
            return
            
    setup = ServiceHubSetup()
    setup.run()

if __name__ == "__main__":
    main()