# 🔐 Password Safe - Secure Password Manager

A desktop password manager with AES-256 encryption, built with Python and Tkinter. Store, generate, and manage your passwords securely with an intuitive GUI.

## ✨ Features

- **🔒 AES-256 Encryption** - Military-grade encryption for all stored passwords
- **📋 Auto-clear Clipboard** - Passwords automatically clear from clipboard after 30 seconds
- **🔑 Password Generator** - Customizable passwords (8-32 chars) with:
  - Uppercase/Lowercase letters
  - Numbers
  - Special characters (!@#$%^&*)
- **📊 Password Strength Checker** - Get feedback and suggestions for stronger passwords
- **🔍 Search & Filter** - Quickly find specific entries
- **📤 CSV Export** - Backup functionality (with security warning)
- **✏️ Edit & Delete** - Full CRUD operations
- **🖥️ Professional GUI** - Clean, modern interface with menu bar


## 🚀 Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Install Dependencies

```bash
# On Windows
python -m pip install cryptography pyperclip

# On Mac/Linux
pip3 install cryptography pyperclip

# Run the application
python password_safe_restored.py


# 📁 File Structure
passwordSafe/
├── password_safe_restored.py    # Main application
├── vault.key                     # 🔑 Encryption key (KEEP SAFE!)
├── passwords.enc                 # 🔐 Your encrypted passwords
└── password_export_*.csv         # Exported backups (if created)


# 🔐 Security Architecture
This app uses a key file (vault.key) for encryption rather than a master password.

Design Choices
This approach prioritizes:
Simplicity - No password to remember or type each time
Portability - Copy both files to another computer to restore access
Transparency - Key stored locally, never transmitted over any network
Performance - No key derivation overhead on each launch   


# ⚠️ Important Limitations
Anyone with access to both vault.key and passwords.enc can decrypt all passwords.

This means:
If someone copies both files, they have full access
No additional authentication (like a master password) is required
The app does not encrypt the key file itself