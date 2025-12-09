"""
Main GUI Window - FIXED with Proper Panel Widths & Complete Text Display
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class MainWindow:
    """Main application window with properly sized scrollable controls"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("OS Synchronization Simulator")
        self.root.geometry("1600x900")  # Increased width for better spacing
        self.root.configure(bg="#1e1e1e")
        
        # Configure style
        self.setup_style()
        
        # Current algorithm
        self.current_algorithm = None
        self.current_view = None
        
        # Create UI
        self.create_menu()
        self.create_main_layout()
        
    def setup_style(self):
        """Setup custom styling"""
        style = ttk.Style()
        style.theme_use('clam')
        
        bg_color = "#1e1e1e"
        fg_color = "#ffffff"
        select_color = "#a7904f"
        
        style.configure("TFrame", background=bg_color)
        style.configure("TLabel", background=bg_color, foreground=fg_color, font=("Arial", 10))
        style.configure("Title.TLabel", font=("Arial", 16, "bold"), foreground=select_color)
        style.configure("Small.TLabel", font=("Arial", 9))
        
        # Button styling with better padding
        style.configure("TButton", font=("Arial", 10), padding=(10, 8))
        style.map("TButton", background=[("active", select_color)])
        
        # LabelFrame styling
        style.configure("TLabelframe", background=bg_color, foreground=fg_color)
        style.configure("TLabelframe.Label", background=bg_color, foreground=select_color, 
                       font=("Arial", 10, "bold"))
        
    def create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Problems menu
        problems_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Classical Problems", menu=problems_menu)
        problems_menu.add_command(label="🍴 Dining Philosophers", command=self.show_dining_philosophers)
        problems_menu.add_command(label="📦 Producer-Consumer", command=self.show_producer_consumer)
        problems_menu.add_command(label="📚 Readers-Writers", command=self.show_readers_writers)
        problems_menu.add_separator()
        problems_menu.add_command(label="Exit", command=self.root.quit)
        
        # Algorithms menu
        algorithms_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Synchronization Algorithms", menu=algorithms_menu)
        algorithms_menu.add_command(label="🔒 Mutex Lock", command=self.show_mutex)
        algorithms_menu.add_command(label="🎛️ Semaphore", command=self.show_semaphore)
        algorithms_menu.add_command(label="🤝 Peterson's Algorithm", command=self.show_peterson)
        algorithms_menu.add_command(label="⚙️ Test-and-Set", command=self.show_test_and_set)
        algorithms_menu.add_command(label="🔄 Compare-and-Swap", command=self.show_compare_and_swap)
        algorithms_menu.add_separator()
        algorithms_menu.add_command(label="📊 Compare Algorithms", command=self.show_comparison)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        help_menu.add_command(label="How to Use", command=self.show_help)
    
    def create_main_layout(self):
        """Create main layout with properly sized panels"""
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - WIDER with proper width for full text
        left_panel = ttk.Frame(main_frame, width=280)  # Increased from 300
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        self.create_scrollable_control_panel(left_panel)
        
        # Center panel - Visualization
        center_panel = ttk.Frame(main_frame)
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.visualization_frame = ttk.Frame(center_panel)
        self.visualization_frame.pack(fill=tk.BOTH, expand=True)
        
        # Welcome screen
        self.show_welcome()
        
        # Right panel - Logs (also slightly wider)
        right_panel = ttk.Frame(main_frame, width=380)  # Increased from 350
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)
        
        self.create_log_panel(right_panel)
    
    def create_scrollable_control_panel(self, parent):
        """Create scrollable control panel with proper sizing"""
        # Create canvas with scrollbar
        canvas = tk.Canvas(parent, bg="#1e1e1e", highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=260)  # Fixed width
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Enable mousewheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Now create all controls inside scrollable_frame
        self.create_control_content(scrollable_frame)
    
    def create_control_content(self, parent):
        """Create all control panel content with proper button sizing"""
        # Title
        title = ttk.Label(parent, text="Controls", style="Title.TLabel")
        title.pack(pady=(10, 15))
        
        # Classical Problems
        problem_frame = ttk.LabelFrame(parent, text="Classical Problems", padding=(10, 10))
        problem_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        problems = [
            ("🍴 Dining Philosophers", self.show_dining_philosophers),
            ("📦 Producer-Consumer", self.show_producer_consumer),
            ("📚 Readers-Writers", self.show_readers_writers)
        ]
        
        for problem_name, command in problems:
            btn = ttk.Button(problem_frame, text=problem_name, command=command)
            btn.pack(fill=tk.X, pady=3)
        
        # Synchronization Algorithms
        algo_frame = ttk.LabelFrame(parent, text="Sync Algorithms", padding=(10, 10))
        algo_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        algorithms = [
            ("🔒 Mutex Lock", self.show_mutex),
            ("🎛️ Semaphore", self.show_semaphore),
            ("🤝 Peterson's Algorithm", self.show_peterson),
            ("⚙️ Test-and-Set", self.show_test_and_set),
            ("🔄 Compare-and-Swap", self.show_compare_and_swap)
        ]
        
        for algo_name, command in algorithms:
            btn = ttk.Button(algo_frame, text=algo_name, command=command)
            btn.pack(fill=tk.X, pady=3)
        
        # Separator
        ttk.Separator(algo_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)
        
        # Comparison button - HIGHLIGHTED
        compare_btn = ttk.Button(algo_frame, text="📊 Compare Algorithms", 
                                 command=self.show_comparison)
        compare_btn.pack(fill=tk.X, pady=3)
        
        # Speed Control
        speed_frame = ttk.LabelFrame(parent, text="Execution Speed", padding=(10, 10))
        speed_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Label(speed_frame, text="Speed:", style="Small.TLabel").pack(anchor=tk.W)
        
        self.speed_var = tk.DoubleVar(value=1.0)
        speed_scale = ttk.Scale(speed_frame, from_=0.1, to=3.0,
                               variable=self.speed_var, orient=tk.HORIZONTAL)
        speed_scale.pack(fill=tk.X, padx=5, pady=5)
        
        self.speed_label = ttk.Label(speed_frame, text="1.0x", style="Small.TLabel")
        self.speed_label.pack()
        
        def update_speed_label(val):
            self.speed_label.config(text=f"{float(val):.1f}x")
        
        speed_scale.config(command=update_speed_label)
        
        # Simulation Controls
        control_frame = ttk.LabelFrame(parent, text="Simulation Control", padding=(10, 10))
        control_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.start_btn = ttk.Button(control_frame, text="▶ Start",
                                     command=self.start_simulation, state=tk.DISABLED)
        self.start_btn.pack(fill=tk.X, pady=3)
        
        self.pause_btn = ttk.Button(control_frame, text="⏸ Pause",
                                     command=self.pause_simulation, state=tk.DISABLED)
        self.pause_btn.pack(fill=tk.X, pady=3)
        
        self.stop_btn = ttk.Button(control_frame, text="⏹ Stop",
                                    command=self.stop_simulation, state=tk.DISABLED)
        self.stop_btn.pack(fill=tk.X, pady=3)
        
        self.reset_btn = ttk.Button(control_frame, text="🔄 Reset",
                                     command=self.reset_simulation)
        self.reset_btn.pack(fill=tk.X, pady=3)
        
        # Statistics
        stats_frame = ttk.LabelFrame(parent, text="Statistics", padding=(10, 10))
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        self.stats_text = scrolledtext.ScrolledText(stats_frame, height=12, wrap=tk.WORD,
                                                     bg="#2d2d2d", fg="#ffffff",
                                                     font=("Courier", 9))
        self.stats_text.pack(fill=tk.BOTH, expand=True)
        self.stats_text.insert(tk.END, "Select an algorithm\nto see statistics...")
        
        # Add padding at bottom for better scrolling
        ttk.Label(parent, text="", style="Small.TLabel").pack(pady=30)
    
    def create_log_panel(self, parent):
        """Create log panel"""
        title = ttk.Label(parent, text="Event Logs", style="Title.TLabel")
        title.pack(pady=(0, 10))
        
        self.log_text = scrolledtext.ScrolledText(parent, wrap=tk.WORD,
                                                   bg="#0d0d0d", fg="#00ff00",
                                                   font=("Courier", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        clear_btn = ttk.Button(parent, text="Clear Logs", command=self.clear_logs)
        clear_btn.pack(pady=(10, 0), fill=tk.X)
    
    def show_welcome(self):
        """Show welcome screen"""
        for widget in self.visualization_frame.winfo_children():
            widget.destroy()
        
        welcome_text = """
        🎓 OS Synchronization Simulator
        
        Select a problem or algorithm to begin:
        
        📚 CLASSICAL PROBLEMS:
        🍴 Dining Philosophers - Deadlock scenarios
        📦 Producer-Consumer - Buffer management  
        📚 Readers-Writers - Concurrent access
        
        🔧 SYNCHRONIZATION ALGORITHMS:
        🔒 Mutex Lock - Basic mutual exclusion
        🎛️ Semaphore - Resource counting
        🤝 Peterson's - 2-process solution
        ⚙️ Test-and-Set - Atomic instruction
        🔄 Compare-and-Swap - Advanced atomic
        
        📊 COMPARISON:
        Compare two algorithms side-by-side!
        
        ⚙️ CONTROLS:
        • Scroll the left panel to see all options
        • Adjust speed slider for observation
        • Use Pause to examine states
        
        Select any option to begin!
        """
        
        label = tk.Label(self.visualization_frame, text=welcome_text,
                        bg="#1e1e1e", fg="#ffffff",
                        font=("Arial", 11), justify=tk.LEFT)
        label.pack(expand=True)
    
    # ========== ALGORITHM LOADERS ==========
    
    def show_dining_philosophers(self):
        """Show dining philosophers problem"""
        self.clear_view()
        self.log("Loading Dining Philosophers...")
        
        try:
            from gui.dining_philosophers_view import DiningPhilosophersView
            from problems.dining_philosophers import DiningPhilosophers
            
            self.current_algorithm = DiningPhilosophers()
            self.current_algorithm.set_log_callback(self.log)
            
            self.current_view = DiningPhilosophersView(self.visualization_frame, self.current_algorithm)
            self.current_algorithm.set_state_callback(self.current_view.update_state)
            
            self.enable_controls()
            self.log("✅ Loaded - Configure and click Start")
        except Exception as e:
            self.log(f"❌ Error: {e}")
    
    def show_producer_consumer(self):
        """Show producer-consumer problem"""
        self.clear_view()
        self.log("Loading Producer-Consumer...")
        
        try:
            from gui.producer_consumer_view import ProducerConsumerView
            from problems.producer_consumer import ProducerConsumer
            
            self.current_algorithm = ProducerConsumer()
            self.current_algorithm.set_log_callback(self.log)
            
            self.current_view = ProducerConsumerView(self.visualization_frame, self.current_algorithm)
            self.current_algorithm.set_state_callback(self.current_view.update_state)
            
            self.enable_controls()
            self.log("✅ Loaded - Configure and click Start")
        except Exception as e:
            self.log(f"❌ Error: {e}")
    
    def show_readers_writers(self):
        """Show readers-writers problem"""
        self.clear_view()
        self.log("Loading Readers-Writers...")
        
        try:
            from gui.readers_writers_view import ReadersWritersView
            from problems.readers_writers import ReadersWriters
            
            self.current_algorithm = ReadersWriters()
            self.current_algorithm.set_log_callback(self.log)
            
            self.current_view = ReadersWritersView(self.visualization_frame, self.current_algorithm)
            self.current_algorithm.set_state_callback(self.current_view.update_state)
            
            self.enable_controls()
            self.log("✅ Loaded")
        except Exception as e:
            self.log(f"❌ Error: {e}")
            self.show_generic_view("Readers-Writers", "Console mode - watch logs")
            self.enable_controls()
    
    def show_mutex(self):
        """Show mutex algorithm"""
        self.clear_view()
        self.log("Loading Mutex Lock...")
        
        try:
            from core.mutex_lock import MutexLock
            
            self.current_algorithm = MutexLock()
            self.current_algorithm.set_log_callback(self.log)
            self.current_algorithm.initialize(num_processes=3)
            
            self.show_generic_view("Mutex Lock", "Basic mutual exclusion with 3 processes")
            self.enable_controls()
            self.log("✅ Loaded with 3 processes")
        except Exception as e:
            self.log(f"❌ Error: {e}")
    
    def show_semaphore(self):
        """Show semaphore algorithm"""
        self.clear_view()
        self.log("Loading Semaphore...")
        
        try:
            from core.semaphore import SemaphoreAlgorithm
            
            self.current_algorithm = SemaphoreAlgorithm()
            self.current_algorithm.set_log_callback(self.log)
            
            self.show_semaphore_config_view()
            self.enable_controls()
            self.log("✅ Loaded - Configure below")
        except Exception as e:
            self.log(f"❌ Error: {e}")
    
    def show_peterson(self):
        """Show Peterson's algorithm"""
        self.clear_view()
        self.log("Loading Peterson's Algorithm...")
        
        try:
            from core.peterson import PetersonsAlgorithm
            
            self.current_algorithm = PetersonsAlgorithm()
            self.current_algorithm.set_log_callback(self.log)
            self.current_algorithm.initialize()
            
            self.show_generic_view("Peterson's Algorithm", "2-process mutual exclusion")
            self.enable_controls()
            self.log("✅ Loaded (2 processes)")
        except Exception as e:
            self.log(f"❌ Error: {e}")
    
    def show_test_and_set(self):
        """Show test-and-set"""
        self.clear_view()
        self.log("Loading Test-and-Set...")
        
        try:
            from core.test_and_set import TestAndSetAlgorithm
            
            self.current_algorithm = TestAndSetAlgorithm()
            self.current_algorithm.set_log_callback(self.log)
            self.current_algorithm.initialize(num_processes=3)
            
            self.show_generic_view("Test-and-Set", "Hardware atomic instruction")
            self.enable_controls()
            self.log("✅ Loaded")
        except Exception as e:
            self.log(f"❌ Error: {e}")
    
    def show_compare_and_swap(self):
        """Show compare-and-swap"""
        self.clear_view()
        self.log("Loading Compare-and-Swap...")
        
        try:
            from core.compare_and_swap import CompareAndSwapAlgorithm
            
            self.current_algorithm = CompareAndSwapAlgorithm()
            self.current_algorithm.set_log_callback(self.log)
            self.current_algorithm.initialize(num_processes=3)
            
            self.show_generic_view("Compare-and-Swap", "Advanced atomic operation")
            self.enable_controls()
            self.log("✅ Loaded")
        except Exception as e:
            self.log(f"❌ Error: {e}")
    
    def show_comparison(self):
        """Show algorithm comparison view"""
        self.clear_view()
        self.log("Loading Comparison View...")
        
        try:
            from gui.comparison_view import ComparisonView
            
            self.current_view = ComparisonView(self.visualization_frame, self)
            self.log("✅ Comparison View loaded")
            self.log("Select two algorithms to compare")
            
            # Disable simulation controls for comparison view
            self.disable_all_controls()
        except Exception as e:
            self.log(f"❌ Error loading comparison: {e}")
            messagebox.showerror("Error", f"Failed to load comparison view: {e}")
    
    # ========== HELPER VIEWS ==========
    
    def show_generic_view(self, title, description):
        """Generic view for algorithms without custom visualization"""
        frame = ttk.Frame(self.visualization_frame)
        frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        ttk.Label(frame, text=title, style="Title.TLabel").pack(pady=20)
        
        tk.Label(frame, text=description, bg="#1e1e1e", fg="#cccccc",
                font=("Arial", 10)).pack(pady=10)
        
        instructions = """
        ✅ Algorithm loaded and ready!
        
        Click START to begin simulation
        Watch Event Logs (right) for activity
        Monitor Statistics (left) for metrics
        
        Use PAUSE to examine states
        Use STOP to end simulation
        """
        
        tk.Label(frame, text=instructions, bg="#1e1e1e", fg="#ffffff",
                font=("Arial", 10), justify=tk.LEFT).pack(pady=20)
        
        canvas = tk.Canvas(frame, width=400, height=80, bg="#2d2d2d", highlightthickness=0)
        canvas.pack(pady=20)
        canvas.create_text(200, 40, text="▶ Ready to Start",
                          fill="#00ff00", font=("Arial", 14, "bold"))
    
    def show_semaphore_config_view(self):
        """Semaphore configuration view"""
        frame = ttk.Frame(self.visualization_frame)
        frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        ttk.Label(frame, text="Semaphore Algorithm", style="Title.TLabel").pack(pady=20)
        
        tk.Label(frame, text="Configure resource pool settings:",
                bg="#1e1e1e", fg="#cccccc", font=("Arial", 10)).pack(pady=10)
        
        config_frame = ttk.LabelFrame(frame, text="Configuration", padding=20)
        config_frame.pack(pady=20)
        
        ttk.Label(config_frame, text="Processes:").grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        num_proc = tk.IntVar(value=5)
        ttk.Spinbox(config_frame, from_=2, to=10, textvariable=num_proc, width=10).grid(row=0, column=1, padx=10)
        
        ttk.Label(config_frame, text="Resources:").grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
        max_res = tk.IntVar(value=3)
        ttk.Spinbox(config_frame, from_=1, to=8, textvariable=max_res, width=10).grid(row=1, column=1, padx=10)
        
        def apply():
            self.current_algorithm.initialize(num_processes=num_proc.get(), max_resources=max_res.get())
            self.log(f"✅ Configured: {num_proc.get()} processes, {max_res.get()} resources")
            messagebox.showinfo("Applied", "Configuration applied!\nClick Start to begin.")
        
        ttk.Button(config_frame, text="Apply Configuration", command=apply).grid(row=2, column=0, columnspan=2, pady=15)
    
    # ========== CONTROL FUNCTIONS ==========
    
    def enable_controls(self):
        """Enable control buttons"""
        self.start_btn.config(state=tk.NORMAL)
        self.reset_btn.config(state=tk.NORMAL)
    
    def disable_all_controls(self):
        """Disable all control buttons"""
        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.DISABLED)
    
    def clear_view(self):
        """Clear view and stop algorithm"""
        if self.current_algorithm and self.current_algorithm.running:
            self.current_algorithm.stop()
        
        self.current_algorithm = None
        if self.current_view and hasattr(self.current_view, 'destroy'):
            self.current_view.destroy()
        self.current_view = None
        
        for widget in self.visualization_frame.winfo_children():
            widget.destroy()
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, "Select an algorithm...")
        
        self.disable_all_controls()
    
    def start_simulation(self):
        """Start simulation"""
        if not self.current_algorithm:
            messagebox.showwarning("Warning", "Select an algorithm first!")
            return
        
        try:
            if self.current_view and hasattr(self.current_view, 'apply_settings'):
                self.current_view.apply_settings()
            
            self.current_algorithm.start()
            
            self.start_btn.config(state=tk.DISABLED)
            self.pause_btn.config(state=tk.NORMAL, text="⏸ Pause")
            self.stop_btn.config(state=tk.NORMAL)
            
            self.log("▶ STARTED")
            self.update_statistics()
            
        except Exception as e:
            self.log(f"❌ Start error: {e}")
    
    def pause_simulation(self):
        """Pause/Resume simulation"""
        if not self.current_algorithm:
            return
        
        if self.current_algorithm.paused:
            self.current_algorithm.resume()
            self.pause_btn.config(text="⏸ Pause")
            self.log("▶ RESUMED")
        else:
            self.current_algorithm.pause()
            self.pause_btn.config(text="▶ Resume")
            self.log("⏸ PAUSED")
    
    def stop_simulation(self):
        """Stop simulation"""
        if not self.current_algorithm:
            return
        
        self.current_algorithm.stop()
        
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED, text="⏸ Pause")
        self.stop_btn.config(state=tk.DISABLED)
        
        self.log("⏹ STOPPED")
    
    def reset_simulation(self):
        """Reset simulation"""
        if not self.current_algorithm:
            return
        
        self.current_algorithm.reset()
        
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED, text="⏸ Pause")
        self.stop_btn.config(state=tk.DISABLED)
        
        if self.current_view and hasattr(self.current_view, 'reset_view'):
            self.current_view.reset_view()
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, "=== Reset ===\n")
        
        self.log("🔄 RESET")
    
    def update_statistics(self):
        """Update statistics"""
        if self.current_algorithm:
            try:
                stats = self.current_algorithm.get_statistics()
                
                self.stats_text.delete(1.0, tk.END)
                self.stats_text.insert(tk.END, "=== Statistics ===\n\n")
                
                for key, value in stats.items():
                    if isinstance(value, float):
                        val_str = f"{value:.2f}"
                    else:
                        val_str = str(value)
                    self.stats_text.insert(tk.END, f"{key}: {val_str}\n")
            except:
                pass
        
        if self.current_algorithm and self.current_algorithm.running:
            self.root.after(500, self.update_statistics)
    
    def log(self, message: str):
        """Add log message"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
    
    def clear_logs(self):
        """Clear logs"""
        self.log_text.delete(1.0, tk.END)
        self.log("Logs cleared")
    
    def show_about(self):
        """Show about"""
        messagebox.showinfo("About", 
            "OS Synchronization Simulator v2.0\n\n" +
            "Visual tool for OS synchronization concepts\n\n" +
            "Features:\n" +
            "• 3 Classical Problems\n" +
            "• 5 Sync Algorithms\n" +
            "• Algorithm Comparison\n" +
            "• Speed Control\n" +
            "• Real-time Statistics")
    
    def show_help(self):
        """Show help"""
        messagebox.showinfo("Help",
            "HOW TO USE:\n\n" +
            "1. SELECT algorithm from left panel\n" +
            "   (scroll down to see all options)\n" +
            "2. CONFIGURE if needed\n" +
            "3. Click START button\n" +
            "4. Adjust SPEED slider\n" +
            "5. Use PAUSE to examine\n" +
            "6. Click STOP to end\n" +
            "7. Use RESET to restart\n\n" +
            "TIP: Use comparison view to\n" +
            "compare two algorithms!")