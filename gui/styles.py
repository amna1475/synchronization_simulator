"""
GUI Styles and Theme Configuration
"""
from tkinter import ttk

class Styles:
    # Color scheme
    COLORS = {
        'bg_dark': '#1e1e1e',
        'bg_medium': '#2d2d2d',
        'bg_light': '#3d3d3d',
        'fg_primary': '#ffffff',
        'fg_secondary': '#cccccc',
        'accent_blue': '#007acc',
        'accent_green': '#7ed321',
        'accent_red': '#d0021b',
        'accent_orange': '#f5a623',
        'accent_purple': '#9013fe',

        # State colors
        'thinking': '#4a90e2',
        'hungry': '#f5a623',
        'eating': '#7ed321',
        'waiting': '#d0021b',
        'critical': '#7ed321',
        'non_critical': '#4a90e2',
        'requesting': '#f5a623',
        'blocked': '#d0021b'
    }

    # Font configurations
    FONTS = {
        'title': ('Arial', 16, 'bold'),
        'subtitle': ('Arial', 14, 'bold'),
        'heading': ('Arial', 12, 'bold'),
        'normal': ('Arial', 10),
        'small': ('Arial', 9),
        'code': ('Courier', 9),
        'log': ('Courier', 9)
    }

    @classmethod
    def configure(cls):
        """Configure ttk styles for the application"""
        style = ttk.Style()
        style.theme_use('clam')

        # Frame
        style.configure("TFrame", background=cls.COLORS['bg_dark'])

        # Label
        style.configure(
            "TLabel",
            background=cls.COLORS['bg_dark'],
            foreground=cls.COLORS['fg_primary'],
            font=cls.FONTS['normal']
        )

        style.configure("Title.TLabel",
                        font=cls.FONTS['title'],
                        foreground=cls.COLORS['accent_blue'])

        style.configure("Subtitle.TLabel",
                        font=cls.FONTS['subtitle'],
                        foreground=cls.COLORS['fg_primary'])

        style.configure("Heading.TLabel",
                        font=cls.FONTS['heading'],
                        foreground=cls.COLORS['fg_primary'])

        # Buttons
        style.configure(
            "TButton",
            font=cls.FONTS['normal'],
            padding=10,
            relief='flat'
        )
        style.map(
            "TButton",
            background=[
                ('active', cls.COLORS['accent_blue']),
                ('pressed', cls.COLORS['bg_medium'])
            ]
        )

        style.configure(
            "Primary.TButton",
            background=cls.COLORS['accent_blue'],
            foreground=cls.COLORS['fg_primary']
        )

        style.configure(
            "Success.TButton",
            background=cls.COLORS['accent_green'],
            foreground=cls.COLORS['bg_dark']
        )

        style.configure(
            "Danger.TButton",
            background=cls.COLORS['accent_red'],
            foreground=cls.COLORS['fg_primary']
        )

        # LabelFrame
        style.configure("TLabelframe",
                        background=cls.COLORS['bg_dark'],
                        foreground=cls.COLORS['fg_primary'],
                        borderwidth=2)

        style.configure("TLabelframe.Label",
                        background=cls.COLORS['bg_dark'],
                        foreground=cls.COLORS['accent_blue'],
                        font=cls.FONTS['heading'])

        # Entry
        style.configure("TEntry",
                        fieldbackground=cls.COLORS['bg_medium'],
                        foreground=cls.COLORS['fg_primary'],
                        insertcolor=cls.COLORS['fg_primary'])

        # Combobox
        style.configure("TCombobox",
                        fieldbackground=cls.COLORS['bg_medium'],
                        foreground=cls.COLORS['fg_primary'],
                        arrowcolor=cls.COLORS['fg_primary'])

        # Spinbox
        style.configure("TSpinbox",
                        fieldbackground=cls.COLORS['bg_medium'],
                        foreground=cls.COLORS['fg_primary'],
                        arrowcolor=cls.COLORS['fg_primary'])

        # Radio & Check
        style.configure("TRadiobutton",
                        background=cls.COLORS['bg_dark'],
                        foreground=cls.COLORS['fg_primary'])

        style.configure("TCheckbutton",
                        background=cls.COLORS['bg_dark'],
                        foreground=cls.COLORS['fg_primary'])

        # Progressbar
        style.configure("TProgressbar",
                        troughcolor=cls.COLORS['bg_medium'],
                        background=cls.COLORS['accent_blue'])

        # Scrollbar
        style.configure("TScrollbar",
                        background=cls.COLORS['bg_medium'],
                        troughcolor=cls.COLORS['bg_dark'],
                        arrowcolor=cls.COLORS['fg_primary'])

    @classmethod
    def color(cls, state_name):
        """Get color for a given state"""
        return cls.COLORS.get(state_name.lower(), cls.COLORS['fg_primary'])

    @classmethod
    def font(cls, font_name):
        """Get font configuration"""
        return cls.FONTS.get(font_name, cls.FONTS['normal'])
