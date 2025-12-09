"""
Producer-Consumer Visualization View
"""
import tkinter as tk
from tkinter import ttk

class ProducerConsumerView:
    """Visual representation of Producer-Consumer problem"""
    
    def __init__(self, parent, algorithm):
        self.parent = parent
        self.algorithm = algorithm
        self.canvas = None
        self.producer_items = {}
        self.consumer_items = {}
        self.buffer_items = []
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Configuration frame
        config_frame = ttk.LabelFrame(self.parent, text="Configuration", padding=10)
        config_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Number of producers
        ttk.Label(config_frame, text="Producers:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.num_producers_var = tk.IntVar(value=2)
        ttk.Spinbox(config_frame, from_=1, to=5, textvariable=self.num_producers_var, width=10).grid(row=0, column=1, padx=5, pady=5)
        
        # Number of consumers
        ttk.Label(config_frame, text="Consumers:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.num_consumers_var = tk.IntVar(value=2)
        ttk.Spinbox(config_frame, from_=1, to=5, textvariable=self.num_consumers_var, width=10).grid(row=1, column=1, padx=5, pady=5)
        
        # Buffer size
        ttk.Label(config_frame, text="Buffer Size:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.buffer_size_var = tk.IntVar(value=5)
        ttk.Spinbox(config_frame, from_=3, to=10, textvariable=self.buffer_size_var, width=10).grid(row=2, column=1, padx=5, pady=5)
        
        # Apply button
        apply_btn = ttk.Button(config_frame, text="Apply Settings", command=self.apply_settings)
        apply_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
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
            ("Producer", "#4a90e2"),
            ("Consumer", "#e24a90"),
            ("Buffer Item", "#7ed321"),
            ("Empty Slot", "#636363")
        ]
        
        for i, (label, color) in enumerate(colors):
            frame = ttk.Frame(parent)
            frame.pack(side=tk.LEFT, padx=10)
            
            canvas = tk.Canvas(frame, width=20, height=20, bg=color, highlightthickness=1)
            canvas.pack(side=tk.LEFT, padx=(0, 5))
            
            label = ttk.Label(frame, text=label)
            label.pack(side=tk.LEFT)
    
    def apply_settings(self):
        """Apply configuration settings"""
        num_producers = self.num_producers_var.get()
        num_consumers = self.num_consumers_var.get()
        buffer_size = self.buffer_size_var.get()
        
        self.algorithm.initialize(
            num_producers=num_producers,
            num_consumers=num_consumers,
            buffer_size=buffer_size
        )
        self.redraw()
    
    def redraw(self, event=None):
        """Redraw the entire visualization"""
        if not self.canvas:
            return
        
        self.canvas.delete("all")
        self.producer_items = {}
        self.consumer_items = {}
        self.buffer_items = []
        
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width <= 1 or height <= 1:
            return
        
        # Draw producers (left side)
        num_producers = self.num_producers_var.get()
        producer_x = 100
        producer_spacing = height // (num_producers + 1)
        
        self.canvas.create_text(producer_x, 30, text="Producers", 
                               fill="white", font=("Arial", 14, "bold"))
        
        for i in range(num_producers):
            y = producer_spacing * (i + 1)
            
            # Producer circle
            prod_id = self.canvas.create_oval(
                producer_x - 30, y - 30,
                producer_x + 30, y + 30,
                fill="#4a90e2", outline="#ffffff", width=2
            )
            self.producer_items[i] = prod_id
            
            # Label
            self.canvas.create_text(producer_x, y, text=f"P{i}", 
                                   fill="white", font=("Arial", 12, "bold"))
            
            # Count
            count_id = self.canvas.create_text(producer_x, y + 45, text="0 items", 
                                              fill="white", font=("Arial", 9))
            self.producer_items[f"{i}_count"] = count_id
            
            # Arrow to buffer
            self.canvas.create_line(producer_x + 30, y, width // 2 - 150, y,
                                   arrow=tk.LAST, fill="#ffffff", width=2)
        
        # Draw buffer (center)
        buffer_size = self.buffer_size_var.get()
        buffer_x = width // 2
        buffer_y = height // 2
        buffer_width = 300
        buffer_height = 80
        
        self.canvas.create_text(buffer_x, buffer_y - 60, text="Shared Buffer", 
                               fill="white", font=("Arial", 14, "bold"))
        
        # Buffer container
        self.canvas.create_rectangle(
            buffer_x - buffer_width // 2, buffer_y - buffer_height // 2,
            buffer_x + buffer_width // 2, buffer_y + buffer_height // 2,
            fill="#1a1a1a", outline="#ffffff", width=3
        )
        
        # Buffer slots
        slot_width = buffer_width // buffer_size
        for i in range(buffer_size):
            slot_x = (buffer_x - buffer_width // 2) + (i * slot_width) + slot_width // 2
            slot_y = buffer_y
            
            slot_id = self.canvas.create_rectangle(
                slot_x - 20, slot_y - 25,
                slot_x + 20, slot_y + 25,
                fill="#636363", outline="#ffffff", width=2
            )
            self.buffer_items.append(slot_id)
        
        # Draw consumers (right side)
        num_consumers = self.num_consumers_var.get()
        consumer_x = width - 100
        consumer_spacing = height // (num_consumers + 1)
        
        self.canvas.create_text(consumer_x, 30, text="Consumers", 
                               fill="white", font=("Arial", 14, "bold"))
        
        for i in range(num_consumers):
            y = consumer_spacing * (i + 1)
            
            # Consumer circle
            cons_id = self.canvas.create_oval(
                consumer_x - 30, y - 30,
                consumer_x + 30, y + 30,
                fill="#e24a90", outline="#ffffff", width=2
            )
            self.consumer_items[i + 1000] = cons_id
            
            # Label
            self.canvas.create_text(consumer_x, y, text=f"C{i}", 
                                   fill="white", font=("Arial", 12, "bold"))
            
            # Count
            count_id = self.canvas.create_text(consumer_x, y + 45, text="0 items", 
                                              fill="white", font=("Arial", 9))
            self.consumer_items[f"{i + 1000}_count"] = count_id
            
            # Arrow from buffer
            self.canvas.create_line(width // 2 + 150, y, consumer_x - 30, y,
                                   arrow=tk.LAST, fill="#ffffff", width=2)
    
    def update_state(self, entity_id: int, state: str, extra_info: dict):
        """Update entity state in visualization"""
        if state == "BUFFER_UPDATE":
            # Update buffer visualization
            buffer = extra_info.get('buffer', [])
            
            for i, slot_id in enumerate(self.buffer_items):
                if i < len(buffer):
                    self.canvas.itemconfig(slot_id, fill="#7ed321")
                else:
                    self.canvas.itemconfig(slot_id, fill="#636363")
        
        elif state == "PRODUCING":
            # Highlight producer
            if entity_id in self.producer_items:
                self.canvas.itemconfig(self.producer_items[entity_id], fill="#7ed321")
                
                # Update count
                count = extra_info.get('items_produced', 0)
                if f"{entity_id}_count" in self.producer_items:
                    self.canvas.itemconfig(self.producer_items[f"{entity_id}_count"], 
                                         text=f"{count} items")
                
                # Reset color after a delay
                self.canvas.after(200, lambda: self.canvas.itemconfig(
                    self.producer_items[entity_id], fill="#4a90e2"))
        
        elif state == "CONSUMING":
            # Highlight consumer
            if entity_id in self.consumer_items:
                self.canvas.itemconfig(self.consumer_items[entity_id], fill="#7ed321")
                
                # Update count
                count = extra_info.get('items_consumed', 0)
                if f"{entity_id}_count" in self.consumer_items:
                    self.canvas.itemconfig(self.consumer_items[f"{entity_id}_count"], 
                                         text=f"{count} items")
                
                # Reset color after a delay
                self.canvas.after(200, lambda: self.canvas.itemconfig(
                    self.consumer_items[entity_id], fill="#e24a90"))
    
    def reset_view(self):
        """Reset the view"""
        self.redraw()
    
    def destroy(self):
        """Cleanup"""
        if self.canvas:
            self.canvas.destroy()