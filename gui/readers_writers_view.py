import tkinter as tk
from tkinter import ttk

class ReadersWritersView:
    """Visual representation of Readers-Writers problem"""
    
    def __init__(self, parent, algorithm):
        self.parent = parent
        self.algorithm = algorithm
        self.canvas = None
        self.reader_items = {}
        self.writer_items = {}
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Configuration frame
        config_frame = ttk.LabelFrame(self.parent, text="Configuration", padding=10)
        config_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Number of readers
        ttk.Label(config_frame, text="Readers:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.num_readers_var = tk.IntVar(value=3)
        ttk.Spinbox(config_frame, from_=1, to=5, textvariable=self.num_readers_var, width=10).grid(row=0, column=1, padx=5, pady=5)
        
        # Number of writers
        ttk.Label(config_frame, text="Writers:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.num_writers_var = tk.IntVar(value=2)
        ttk.Spinbox(config_frame, from_=1, to=5, textvariable=self.num_writers_var, width=10).grid(row=1, column=1, padx=5, pady=5)
        
        # Apply button
        apply_btn = ttk.Button(config_frame, text="Apply Settings", command=self.apply_settings)
        apply_btn.grid(row=2, column=0, columnspan=2, pady=10)
        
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
            ("Reading", "#7ed321"),
            ("Writing", "#f5a623"),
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
        num_readers = self.num_readers_var.get()
        num_writers = self.num_writers_var.get()
        
        self.algorithm.initialize(num_readers=num_readers, num_writers=num_writers)
        self.redraw()
    
    def redraw(self, event=None):
        """Redraw the entire visualization"""
        if not self.canvas:
            return
        
        self.canvas.delete("all")
        self.reader_items = {}
        self.writer_items = {}
        
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width <= 1 or height <= 1:
            return
        
        # Draw shared resource (center)
        resource_x = width // 2
        resource_y = height // 2
        resource_width = 200
        resource_height = 150
        
        self.canvas.create_rectangle(
            resource_x - resource_width // 2, resource_y - resource_height // 2,
            resource_x + resource_width // 2, resource_y + resource_height // 2,
            fill="#444444", outline="#ffffff", width=3
        )
        
        self.canvas.create_text(resource_x, resource_y - 80, text="Shared Resource",
                               fill="white", font=("Arial", 14, "bold"))
        
        # Draw readers (left side)
        num_readers = self.num_readers_var.get()
        reader_x = 100
        reader_spacing = height // (num_readers + 1)
        
        self.canvas.create_text(reader_x, 30, text="Readers",
                               fill="white", font=("Arial", 12, "bold"))
        
        for i in range(num_readers):
            y = reader_spacing * (i + 1)
            
            item_id = self.canvas.create_oval(
                reader_x - 25, y - 25,
                reader_x + 25, y + 25,
                fill="#4a90e2", outline="#ffffff", width=2
            )
            self.reader_items[i] = item_id
            
            self.canvas.create_text(reader_x, y, text=f"R{i}",
                                   fill="white", font=("Arial", 10, "bold"))
            
            count_id = self.canvas.create_text(reader_x, y + 35, text="0 reads",
                                              fill="white", font=("Arial", 8))
            self.reader_items[f"{i}_count"] = count_id
        
        # Draw writers (right side)
        num_writers = self.num_writers_var.get()
        writer_x = width - 100
        writer_spacing = height // (num_writers + 1)
        
        self.canvas.create_text(writer_x, 30, text="Writers",
                               fill="white", font=("Arial", 12, "bold"))
        
        for i in range(num_writers):
            y = writer_spacing * (i + 1)
            
            item_id = self.canvas.create_oval(
                writer_x - 25, y - 25,
                writer_x + 25, y + 25,
                fill="#f5a623", outline="#ffffff", width=2
            )
            self.writer_items[i + 1000] = item_id
            
            self.canvas.create_text(writer_x, y, text=f"W{i}",
                                   fill="white", font=("Arial", 10, "bold"))
            
            count_id = self.canvas.create_text(writer_x, y + 35, text="0 writes",
                                              fill="white", font=("Arial", 8))
            self.writer_items[f"{i + 1000}_count"] = count_id
    
    def update_state(self, entity_id: int, state: str, extra_info: dict):
        """Update entity state in visualization"""
        entity_type = extra_info.get('type', '')
        
        colors = {
            'THINKING': '#4a90e2',
            'READING': '#7ed321',
            'WRITING': '#f5a623',
            'WAITING': '#d0021b'
        }
        
        if entity_type == 'reader' and entity_id in self.reader_items:
            color = colors.get(state, '#4a90e2')
            self.canvas.itemconfig(self.reader_items[entity_id], fill=color)
            
            count = extra_info.get('count', 0)
            if f"{entity_id}_count" in self.reader_items:
                self.canvas.itemconfig(self.reader_items[f"{entity_id}_count"],
                                     text=f"{count} reads")
        
        elif entity_type == 'writer' and entity_id in self.writer_items:
            color = colors.get(state, '#f5a623')
            self.canvas.itemconfig(self.writer_items[entity_id], fill=color)
            
            count = extra_info.get('count', 0)
            if f"{entity_id}_count" in self.writer_items:
                self.canvas.itemconfig(self.writer_items[f"{entity_id}_count"],
                                     text=f"{count} writes")
    
    def reset_view(self):
        """Reset the view"""
        self.redraw()
    
    def destroy(self):
        """Cleanup"""
        if self.canvas:
            self.canvas.destroy()
