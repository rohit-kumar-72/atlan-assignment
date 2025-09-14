# 🚀 Windows Setup Guide for Application SDK

This guide will help you set up the **Application SDK** on Windows.

---

## 📋 Prerequisites

Before you begin, ensure you have:

- Windows **10 or higher**  
- **PowerShell** access (run as *Administrator*)  
- Stable **internet connection**  
- for any other operating system do the basic setup from  official documentation of application-sdk https://github.com/atlanhq/application-sdk   after that you can move directly to project setup 👇 after 3rd point
---

## ⚙️ Setup Steps

### 1. Install **uv 0.7.3** and **Python 3.11.10**

Run the following commands in **PowerShell**:

```powershell
# Install UV
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.7.3/install.ps1 | iex"

# Create a virtual environment with Python 3.11.10
uv venv --python 3.11.10

# Verify installation
uv run python --version  # Should show Python 3.11.10
```

---

### 2. Install **Temporal CLI**

```powershell
# Create a directory for Temporal CLI
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.temporalio\bin"

# Download Temporal CLI
Invoke-WebRequest -Uri "https://temporal.download/cli/archive/latest?platform=windows&arch=amd64" -OutFile "$env:USERPROFILE\.temporalio\temporal.zip"

# Extract and install
Expand-Archive -Path "$env:USERPROFILE\.temporalio\temporal.zip" -DestinationPath "$env:USERPROFILE\.temporalio\bin" -Force

# Add to PATH
$env:Path += ";$env:USERPROFILE\.temporalio\bin"
[Environment]::SetEnvironmentVariable("Path", $env:Path, [System.EnvironmentVariableTarget]::User)

# Verify installation
temporal --version
```

📌 If you face architecture issues, check the docs: [Install Temporal CLI](https://temporal.io/setup/install-temporal-cli)

---

### 3. Install **Dapr CLI**

```powershell
# Set required execution policy
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install Dapr CLI
$script=iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1
$block=[ScriptBlock]::Create($script)
invoke-command -ScriptBlock $block -ArgumentList 1.14.1, "$env:USERPROFILE\.dapr\bin\"

# Add to PATH
$env:Path += ";$env:USERPROFILE\.dapr\bin\"
[Environment]::SetEnvironmentVariable("Path", $env:Path, [System.EnvironmentVariableTarget]::User)

# Initialize Dapr (slim mode)
dapr init --runtime-version 1.13.6 --slim

# Verify installation
dapr --version
```

---

## ▶️ Project Setup

Once the dependencies are installed:  

1. Navigate to your **project root** (where `pyproject.toml` is located).  
2. Ensure your **virtual environment is activated**.  
3. Run the following commands one by one:

```powershell
# Install project dependencies in dev mode
uv pip install -e .[dev]

# Download required components
uv run poe download-components

# Start required dependencies (Dapr, Temporal, etc.)
uv run poe start-deps
```

---

## 🌐 Access the Application

After setup, you can access:

- **Web Interface** → [http://localhost:8000](http://localhost:8000)  
- **Temporal UI** → [http://localhost:8233](http://localhost:8233)  

---

✨ That’s it! Your Application SDK is now up and running on Windows.  
