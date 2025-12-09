"""
OS Synchronization Simulator - Main Entry Point
Run this file to start the application
"""
import tkinter as tk
from tkinter import messagebox
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    """Main entry point"""
    try:
        # Create root window
        root = tk.Tk()
        
        # Import main window
        from gui.main_window import MainWindow
        
        # Create application
        app = MainWindow(root)
        
        # Set window icon (if available)
        try:
            root.iconbitmap('assets/icon.ico')
        except:
            pass
        
        # Center window on screen
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Start main loop
        root.mainloop()
        
    except Exception as e:
        messagebox.showerror("Error", f"Failed to start application:\n{str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()