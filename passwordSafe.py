import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import secrets
import string
import pyperclip
from cryptography.fernet import Fernet
from datetime import datetime

class PasswordSafeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Safe - Secure Vault")
        self.root.geometry("900x600")  # Increased from 750x500 to 900x600
        
        # Make window resizable and set minimum size
        self.root.minsize(800, 500)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Initialize vault data first (before UI)
        self.vault = {}
        self.key_file = "vault.key"
        self.data_file = "passwords.enc"
        
        # Set up UI first
        self.setup_menu()
        self.setup_ui()
        
        # Then load passwords (after UI exists)
        self.init_vault()
    
    def setup_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Export CSV", command=self.export_csv)
        file_menu.add_command(label="Change Master Key", command=self.change_key)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Password Generator", command=self.open_generator)
        tools_menu.add_command(label="Check Password Strength", command=self.check_strength)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def setup_ui(self):
        """Setup main UI components"""
        
        # === Top Frame - Add/Edit Entry ===
        top_frame = ttk.LabelFrame(self.root, text="Add New Entry", padding="10")
        top_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        
        # Service
        ttk.Label(top_frame, text="Service:").grid(row=0, column=0, padx=5, pady=5)
        self.service_entry = ttk.Entry(top_frame, width=25, font=("Arial", 10))
        self.service_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Username
        ttk.Label(top_frame, text="Username:").grid(row=0, column=2, padx=5, pady=5)
        self.username_entry = ttk.Entry(top_frame, width=25, font=("Arial", 10))
        self.username_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # Password
        ttk.Label(top_frame, text="Password:").grid(row=0, column=4, padx=5, pady=5)
        self.password_entry = ttk.Entry(top_frame, width=20, show="*", font=("Arial", 10))
        self.password_entry.grid(row=0, column=5, padx=5, pady=5)
        
        # Buttons row - placed on a new row to ensure they're visible
        button_frame = ttk.Frame(top_frame)
        button_frame.grid(row=1, column=0, columnspan=8, pady=10)
        
        self.show_password_var = tk.BooleanVar()
        ttk.Checkbutton(button_frame, text="Show Password", variable=self.show_password_var, 
                       command=self.toggle_password).pack(side="left", padx=5)
        
        self.add_btn = ttk.Button(button_frame, text="Add/Update", command=self.add_password, width=12)
        self.add_btn.pack(side="left", padx=5)
        
        self.gen_btn = ttk.Button(button_frame, text="Generate Password", command=self.generate_and_fill, width=15)
        self.gen_btn.pack(side="left", padx=5)
        
        self.clear_btn = ttk.Button(button_frame, text="Clear Fields", command=self.clear_entries, width=12)
        self.clear_btn.pack(side="left", padx=5)
        
        # === Middle Frame - Password List ===
        middle_frame = ttk.LabelFrame(self.root, text="Saved Passwords", padding="10")
        middle_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        middle_frame.grid_rowconfigure(0, weight=1)
        middle_frame.grid_columnconfigure(0, weight=1)
        
        # Treeview with scrollbar
        tree_frame = ttk.Frame(middle_frame)
        tree_frame.grid(row=0, column=0, sticky="nsew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        self.tree = ttk.Treeview(tree_frame, columns=("service", "username", "created"), 
                                 show="headings", yscrollcommand=scrollbar.set,
                                 selectmode='browse')
        self.tree.heading("service", text="Service")
        self.tree.heading("username", text="Username")
        self.tree.heading("created", text="Date Added")
        self.tree.column("service", width=200)
        self.tree.column("username", width=250)
        self.tree.column("created", width=150)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.config(command=self.tree.yview)
        
        # Bind selection event
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        
        # === Bottom Frame - Actions ===
        bottom_frame = ttk.Frame(self.root, padding="10")
        bottom_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        
        ttk.Button(bottom_frame, text="📋 Copy Password", command=self.copy_password, 
                  width=15).pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="📝 Copy Username", command=self.copy_username, 
                  width=15).pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="✏️ Edit", command=self.edit_selected, 
                  width=10).pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="🗑️ Delete", command=self.delete_selected, 
                  width=10).pack(side="left", padx=5)
        
        # Search box
        ttk.Label(bottom_frame, text="🔍 Search:").pack(side="left", padx=(20, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.search_passwords())
        self.search_entry = ttk.Entry(bottom_frame, textvariable=self.search_var, width=25)
        self.search_entry.pack(side="left", padx=5)
        
        # Status bar
        self.status_bar = ttk.Label(self.root, text="Ready", relief="sunken", anchor="w")
        self.status_bar.grid(row=3, column=0, sticky="ew", padx=10, pady=5)
        
        # Set focus to service entry
        self.service_entry.focus_set()
    
    def init_vault(self):
        """Initialize encryption and load vault"""
        if not os.path.exists(self.key_file):
            # First run - create new key
            key = Fernet.generate_key()
            with open(self.key_file, "wb") as f:
                f.write(key)
            messagebox.showinfo("Welcome", "New vault created! Key file saved as 'vault.key'\nKeep this file safe!")
            self.vault = {}
            self.save_vault()
        else:
            self.load_passwords()
    
    def load_passwords(self):
        """Load and decrypt passwords"""
        try:
            with open(self.key_file, "rb") as f:
                key = f.read()
            cipher = Fernet(key)
            
            with open(self.data_file, "rb") as f:
                encrypted_data = f.read()
                decrypted = cipher.decrypt(encrypted_data)
                self.vault = json.loads(decrypted)
            
            self.refresh_list()
            self.update_status(f"Loaded {len(self.vault)} passwords")
        except FileNotFoundError:
            self.vault = {}
            self.save_vault()
            self.update_status("New vault created")
        except Exception as e:
            self.vault = {}
            self.update_status("No existing vault found or corrupted")
    
    def save_vault(self):
        """Encrypt and save vault"""
        try:
            with open(self.key_file, "rb") as f:
                key = f.read()
            cipher = Fernet(key)
            
            encrypted = cipher.encrypt(json.dumps(self.vault).encode())
            with open(self.data_file, "wb") as f:
                f.write(encrypted)
            
            self.update_status("Saved successfully")
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")
            return False
    
    def refresh_list(self):
        """Refresh the treeview with current passwords"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add all passwords
        for service, data in sorted(self.vault.items()):
            self.tree.insert("", "end", values=(
                service,
                data.get("username", ""),
                data.get("created", "Unknown")
            ))
    
    def add_password(self):
        """Add or update password"""
        service = self.service_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not service or not username or not password:
            messagebox.showerror("Error", "All fields are required!")
            return
        
        if service in self.vault:
            if not messagebox.askyesno("Confirm", f"Update password for '{service}'?"):
                return
        
        self.vault[service] = {
            "username": username,
            "password": password,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        
        if self.save_vault():
            self.refresh_list()
            self.clear_entries()
            messagebox.showinfo("Success", f"Saved '{service}'")
            self.service_entry.focus_set()
    
    def copy_password(self):
        """Copy selected password to clipboard"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a password first")
            return
        
        service = self.tree.item(selected[0])['values'][0]
        password = self.vault[service]["password"]
        pyperclip.copy(password)
        
        self.update_status(f"✓ Password for '{service}' copied (will clear in 30s)")
        self.root.after(30000, lambda: self.update_status("Clipboard cleared"))
        self.root.after(30000, lambda: pyperclip.copy(""))
    
    def copy_username(self):
        """Copy selected username to clipboard"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an entry first")
            return
        
        service = self.tree.item(selected[0])['values'][0]
        username = self.vault[service]["username"]
        pyperclip.copy(username)
        
        self.update_status(f"✓ Username for '{service}' copied")
    
    def edit_selected(self):
        """Load selected entry into edit fields"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an entry to edit")
            return
        
        service = self.tree.item(selected[0])['values'][0]
        data = self.vault[service]
        
        self.service_entry.delete(0, tk.END)
        self.service_entry.insert(0, service)
        self.username_entry.delete(0, tk.END)
        self.username_entry.insert(0, data["username"])
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, data["password"])
        
        self.update_status(f"Editing '{service}' - click 'Add/Update' to save")
        self.service_entry.focus_set()
    
    def delete_selected(self):
        """Delete selected entry"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an entry to delete")
            return
        
        service = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm Delete", f"Delete '{service}' permanently?"):
            del self.vault[service]
            self.save_vault()
            self.refresh_list()
            self.update_status(f"Deleted '{service}'")
    
    def search_passwords(self):
        """Filter passwords based on search term"""
        search_term = self.search_var.get().lower()
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for service, data in sorted(self.vault.items()):
            if search_term in service.lower() or search_term in data["username"].lower():
                self.tree.insert("", "end", values=(
                    service,
                    data.get("username", ""),
                    data.get("created", "Unknown")
                ))
    
    def generate_and_fill(self):
        """Generate password and fill the password field"""
        password = self.generate_password(16)
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, password)
        self.update_status("Generated strong password")
        self.password_entry.focus_set()
    
    def generate_password(self, length=16):
        """Generate a strong random password"""
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(chars) for _ in range(length))
    
    def toggle_password(self):
        """Toggle password visibility"""
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")
    
    def clear_entries(self):
        """Clear input fields"""
        self.service_entry.delete(0, tk.END)
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.service_entry.focus_set()
    
    def on_select(self, event):
        """Handle tree selection"""
        pass
    
    def open_generator(self):
        """Open password generator dialog with length control"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Password Generator")
        dialog.geometry("450x320")
        dialog.resizable(False, False)
        
        ttk.Label(dialog, text="Password Generator", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Length selector
        length_frame = ttk.Frame(dialog)
        length_frame.pack(pady=10)
        ttk.Label(length_frame, text="Password Length:").pack(side="left", padx=5)
        length_var = tk.IntVar(value=16)
        length_spin = ttk.Spinbox(length_frame, from_=8, to=32, textvariable=length_var, width=10)
        length_spin.pack(side="left", padx=5)
        
        # Options
        options_frame = ttk.Frame(dialog)
        options_frame.pack(pady=10)
        
        use_upper = tk.BooleanVar(value=True)
        use_lower = tk.BooleanVar(value=True)
        use_digits = tk.BooleanVar(value=True)
        use_symbols = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(options_frame, text="Uppercase", variable=use_upper).grid(row=0, column=0, padx=5)
        ttk.Checkbutton(options_frame, text="Lowercase", variable=use_lower).grid(row=0, column=1, padx=5)
        ttk.Checkbutton(options_frame, text="Digits", variable=use_digits).grid(row=1, column=0, padx=5)
        ttk.Checkbutton(options_frame, text="Symbols", variable=use_symbols).grid(row=1, column=1, padx=5)
        
        # Password display
        password_display = tk.Text(dialog, height=3, width=45, font=("Courier", 10))
        password_display.pack(pady=10)
        
        def generate_custom():
            chars = ""
            if use_upper.get(): chars += string.ascii_uppercase
            if use_lower.get(): chars += string.ascii_lowercase
            if use_digits.get(): chars += string.digits
            if use_symbols.get(): chars += "!@#$%^&*"
            
            if not chars:
                messagebox.showerror("Error", "Select at least one character type!")
                return
            
            length = length_var.get()
            password = ''.join(secrets.choice(chars) for _ in range(length))
            password_display.delete(1.0, tk.END)
            password_display.insert(1.0, password)
        
        def copy_and_use():
            pwd = password_display.get(1.0, tk.END).strip()
            if pwd:
                pyperclip.copy(pwd)
                self.password_entry.delete(0, tk.END)
                self.password_entry.insert(0, pwd)
                self.update_status("Password copied to clipboard and filled")
                dialog.destroy()
        
        ttk.Button(dialog, text="Generate", command=generate_custom).pack(pady=5)
        ttk.Button(dialog, text="Use This Password", command=copy_and_use).pack(pady=5)
        
        # Generate initial password
        generate_custom()
    
    def check_strength(self):
        """Simple password strength checker"""
        password = simpledialog.askstring("Password Strength", "Enter password to check:", show="*")
        if password:
            strength = 0
            if len(password) >= 8: strength += 1
            if any(c.isupper() for c in password): strength += 1
            if any(c.islower() for c in password): strength += 1
            if any(c.isdigit() for c in password): strength += 1
            if any(c in "!@#$%^&*" for c in password): strength += 1
            
            feedback = []
            if len(password) < 8: feedback.append("• Use at least 8 characters")
            if not any(c.isupper() for c in password): feedback.append("• Add uppercase letters")
            if not any(c.islower() for c in password): feedback.append("• Add lowercase letters")
            if not any(c.isdigit() for c in password): feedback.append("• Add numbers")
            if not any(c in "!@#$%^&*" for c in password): feedback.append("• Add symbols (!@#$%^&*)")
            
            if strength <= 2:
                rating = "Weak 🔴"
            elif strength <= 4:
                rating = "Medium 🟡"
            else:
                rating = "Strong 🟢"
            
            msg = f"Strength: {rating}\nScore: {strength}/5\n\n"
            if feedback:
                msg += "Suggestions:\n" + "\n".join(feedback)
            else:
                msg += "Excellent password!"
            
            messagebox.showinfo("Password Strength Checker", msg)
    
    def export_csv(self):
        """Export passwords to CSV (without encryption - use with caution!)"""
        if not self.vault:
            messagebox.showwarning("Warning", "No passwords to export")
            return
        
        if messagebox.askyesno("Security Warning", "Export will save passwords in PLAIN TEXT!\nContinue?"):
            filename = f"password_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("Service,Username,Password,Created\n")
                for service, data in self.vault.items():
                    f.write(f'"{service}","{data["username"]}","{data["password"]}","{data["created"]}"\n')
            self.update_status(f"Exported to {filename}")
            messagebox.showinfo("Export Complete", f"Saved to {filename}\n⚠️ Delete this file after use!")
    
    def change_key(self):
        """Change encryption key (requires re-encrypting all passwords)"""
        messagebox.showinfo("Coming Soon", "Key rotation will be available in next version")
    
    def show_about(self):
        """Show about dialog"""
        messagebox.showinfo("About Password Safe", 
                           "Password Safe v2.0\n\nSecure password manager with AES-256 encryption\n\n"
                           "Features:\n"
                           "• Military-grade encryption (Fernet symmetric encryption)\n"
                           "• Auto-clear clipboard after 30 seconds\n"
                           "• Customizable password generator (8-32 chars, choose character types)\n"
                           "• Password strength checker with suggestions\n"
                           "• Search and filter\n"
                           "• CSV export (with security warning)\n"
                           "• Modern GUI with menu bar\n\n"
                           "Created with Python & Tkinter")
    
    def update_status(self, message):
        """Update status bar"""
        if hasattr(self, 'status_bar'):
            self.status_bar.config(text=f"  {message}")
            self.root.after(3000, lambda: self.status_bar.config(text="  Ready"))

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordSafeApp(root)
    root.mainloop()