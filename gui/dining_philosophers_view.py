import tkinter as tk
from tkinter import ttk
import math

class DiningPhilosophersView:
    """Visual representation of Dining Philosophers problem"""
    
    def __init__(self, parent, algorithm):
        self.parent = parent
        self.algorithm = algorithm
        self.canvas = None
        self.philosopher_items = {}
        self.fork_items = {}
        self.philosopher_labels = {}
        self.fork_labels = {}
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Configuration frame
        config_frame = ttk.LabelFrame(self.parent, text="Configuration", padding=10)
        config_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Number of philosophers
        ttk.Label(config_frame, text="Number of Philosophers:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.num_phil_var = tk.IntVar(value=5)
        num_phil_spin = ttk.Spinbox(config_frame, from_=3, to=10, textvariable=self.num_phil_var, width=10)
        num_phil_spin.grid(row=0, column=1, padx=5, pady=5)
        
        # Synchronization method
        ttk.Label(config_frame, text="Sync Method:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.sync_method_var = tk.StringVar(value="resource_hierarchy")
        methods = [
            ("Mutex (Can Deadlock)", "mutex"),
            ("Resource Hierarchy", "resource_hierarchy"),
            ("Chandy-Misra", "chandy_misra")
        ]
        
        for i, (label, value) in enumerate(methods):
            rb = ttk.Radiobutton(config_frame, text=label, variable=self.sync_method_var, value=value)
            rb.grid(row=1+i, column=1, sticky=tk.W, padx=5)
        
        # Apply button
        apply_btn = ttk.Button(config_frame, text="Apply Settings", command=self.apply_settings)
        apply_btn.grid(row=5, column=0, columnspan=2, pady=10)
        
        # Canvas for visualization
        canvas_frame = ttk.Frame(self.parent)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(canvas_frame, bg="#2d2d2d", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Legend
        legend_frame = ttk.Frame(self.parent)
        legend_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.create_legend(legend_frame)
        
        # Initial draw
        self.canvas.bind('<Configure>', self.redraw)
        
    def create_legend(self, parent):
        """Create color legend"""
        colors = [
            ("Thinking", "#4a90e2"),
            ("Hungry", "#f5a623"),
            ("Eating", "#7ed321"),
            ("Waiting", "#d0021b")
        ]
        
        for i, (state, color) in enumerate(colors):
            frame = ttk.Frame(parent)
            frame.pack(side=tk.LEFT, padx=10)
            
            canvas = tk.Canvas(frame, width=20, height=20, bg=color, highlightthickness=1)
            canvas.pack(side=tk.LEFT, padx=(0, 5))
            
            label = ttk.Label(frame, text=state)
            label.pack(side=tk.LEFT)
    
    def apply_settings(self):
        """Apply configuration settings"""
        num_philosophers = self.num_phil_var.get()
        sync_method = self.sync_method_var.get()
        
        self.algorithm.initialize(num_philosophers=num_philosophers, sync_method=sync_method)
        self.redraw()
    
    def redraw(self, event=None):
        """Redraw the entire visualization"""
        if not self.canvas:
            return
        
        self.canvas.delete("all")
        self.philosopher_items = {}
        self.fork_items = {}
        self.philosopher_labels = {}
        self.fork_labels = {}
        
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width <= 1 or height <= 1:
            return
        
        center_x = width // 2
        center_y = height // 2
        radius = min(width, height) // 3
        
        num_philosophers = self.num_phil_var.get()
        
        # Draw table (circle)
        table_radius = radius // 2
        self.canvas.create_oval(
            center_x - table_radius, center_y - table_radius,
            center_x + table_radius, center_y + table_radius,
            fill="#8b4513", outline="#654321", width=3
        )
        
        # Draw philosophers and forks
        for i in range(num_philosophers):
            angle = (2 * math.pi * i / num_philosophers) - math.pi / 2
            
            # Philosopher position
            phil_x = center_x + radius * math.cos(angle)
            phil_y = center_y + radius * math.sin(angle)
            
            # Draw philosopher
            phil_size = 30
            phil_id = self.canvas.create_oval(
                phil_x - phil_size, phil_y - phil_size,
                phil_x + phil_size, phil_y + phil_size,
                fill="#4a90e2", outline="#ffffff", width=2
            )
            self.philosopher_items[i] = phil_id
            
            # Philosopher label
            label_id = self.canvas.create_text(
                phil_x, phil_y, text=f"P{i}", fill="white", font=("Arial", 12, "bold")
            )
            self.philosopher_labels[i] = label_id
            
            # Eat count label
            count_id = self.canvas.create_text(
                phil_x, phil_y + phil_size + 15, text="0 meals", 
                fill="white", font=("Arial", 9)
            )
            self.philosopher_items[f"{i}_count"] = count_id
            
            # Fork position (between philosophers)
            fork_angle = angle + (math.pi / num_philosophers)
            fork_x = center_x + (radius - 40) * math.cos(fork_angle)
            fork_y = center_y + (radius - 40) * math.sin(fork_angle)
            
            # Draw fork
            fork_size = 15
            fork_id = self.canvas.create_oval(
                fork_x - fork_size, fork_y - fork_size,
                fork_x + fork_size, fork_y + fork_size,
                fill="#c0c0c0", outline="#808080", width=2
            )
            self.fork_items[i] = fork_id
            
            # Fork label
            fork_label_id = self.canvas.create_text(
                fork_x, fork_y, text=f"F{i}", fill="black", font=("Arial", 9, "bold")
            )
            self.fork_labels[i] = fork_label_id
    
    def update_state(self, entity_id: int, state: str, extra_info: dict):
        """Update entity state in visualization"""
        if state == "FORK_UPDATE":
            # Update fork color based on ownership
            fork_id = extra_info.get('fork_id')
            owner = extra_info.get('owner')
            
            if fork_id in self.fork_items:
                if owner is not None:
                    self.canvas.itemconfig(self.fork_items[fork_id], fill="#ff6b6b")
                else:
                    self.canvas.itemconfig(self.fork_items[fork_id], fill="#c0c0c0")
        
        elif entity_id >= 0 and entity_id in self.philosopher_items:
            # Update philosopher color based on state
            colors = {
                'THINKING': '#4a90e2',
                'HUNGRY': '#f5a623',
                'EATING': '#7ed321',
                'WAITING': '#d0021b'
            }
            
            color = colors.get(state, '#4a90e2')
            self.canvas.itemconfig(self.philosopher_items[entity_id], fill=color)
            
            # Update eat count
            eat_count = extra_info.get('eat_count', 0)
            if f"{entity_id}_count" in self.philosopher_items:
                self.canvas.itemconfig(
                    self.philosopher_items[f"{entity_id}_count"], 
                    text=f"{eat_count} meals"
                )
    
    def reset_view(self):
        """Reset the view"""
        self.redraw()
    
    def destroy(self):
        """Cleanup"""
        if self.canvas:
            self.canvas.destroy()
