import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.colorchooser import askcolor
# Download the Pillow library package (pip install pillow)
from PIL import ImageGrab

class DrawingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Drawing Application")

        # Init previous x and y for drawing purposes
        self.prev_x = None
        self.prev_y = None

        self.strokes = []
        self.current_stroke = []

        # Set Canvas Dimensions & Layout
        self.canvas_width = 800
        self.canvas_height = 600
        self.canvas = tk.Canvas(self.root, width=self.canvas_width, height=self.canvas_height, bg="white")
        self.canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Features
        self.setup_navbar()
        self.setup_tools()
        self.setup_events()

    def setup_navbar(self):
        self.navbar = tk.Menu(self.root)
        self.root.config(menu=self.navbar)

        # File menu
        self.file_menu = tk.Menu(self.navbar, tearoff=False)
        self.navbar.add_cascade(label="File", menu=self.file_menu)
        self.file_menu.add_command(label="Save (Ctrl + S)", command=self.save_drawing)

        self.file_menu.add_separator()
        self.file_menu.add_command(label="Exit", command=self.root.quit)

        # Edit menu
        self.edit_menu = tk.Menu(self.navbar, tearoff=False)
        self.navbar.add_cascade(label="Edit", menu=self.edit_menu)
        self.edit_menu.add_command(label="Undo (Ctrl + Z)", command=self.undo)

    def setup_tools(self):
        # Setup/Default Options Tools
        self.selected_tool = "pen"
        self.selected_color = "black"
        self.shapes = ["rectangle", "ellipse", "triangle"]
        self.selected_shape = self.shapes[0]
        self.pen_types = ["line", "round", "square"]
        self.selected_pen_type = self.pen_types[0]

        self.tool_frame = ttk.LabelFrame(self.root, text="Tools")
        self.tool_frame.pack(side=tk.RIGHT, padx=5, pady=2.5, fill=tk.Y)

        # Pen Button
        self.pen_button = ttk.Button(self.tool_frame, text="Pen (P)", command=self.select_pen_tool)
        self.pen_button.pack(side=tk.TOP, padx=5, pady=2.5)

        # Eraser Button
        self.eraser_button = ttk.Button(self.tool_frame, text="Eraser (E)", command=self.select_eraser_tool)
        self.eraser_button.pack(side=tk.TOP, padx=5, pady=2.5)

        # Line Button
        self.line_button = ttk.Button(self.tool_frame, text="Line Tool (L)", command=self.select_line_tool)
        self.line_button.pack(anchor=tk.CENTER, pady=2.5)

        # Shape Button
        self.shape_button = ttk.Button(self.tool_frame, text="Shape Tool (S)", command=self.select_shape_tool)
        self.shape_button.pack(anchor=tk.CENTER, pady=2.5)

        # Brush Size
        self.brush_size_label = ttk.Label(self.tool_frame, text="Brush Size: 1")
        self.brush_size_label.pack(side=tk.TOP, padx=5, pady=2.5)

        self.brush_size_scale = ttk.Scale(self.tool_frame, from_=1, to=10, orient=tk.HORIZONTAL, command=self.update_size)
        self.brush_size_scale.pack(side=tk.TOP, padx=5, pady=2.5)

        #Color Selection
        self.color_label = ttk.Label(self.tool_frame, text="Color:")
        self.color_label.pack(side=tk.TOP, padx=5, pady=2.5)

        self.color_preview = tk.Frame(self.tool_frame, width=25, height=25, bg=self.selected_color)
        self.color_preview.pack(anchor=tk.CENTER, padx=5, pady=2.5)

        self.color_picker = ttk.Button(self.tool_frame, text="Select Color (C)", command=self.select_color)
        self.color_picker.pack(anchor=tk.CENTER, padx=5, pady=2.5)

        # Pen Type ComboBox
        self.pen_type_label = ttk.Label(self.tool_frame, text="Pen Type:")
        self.pen_type_combobox = ttk.Combobox(self.tool_frame, values=self.pen_types, width=12, state="readonly")

        self.pen_type_combobox.current(0)
        self.pen_type_combobox.bind("<<ComboboxSelected>>", lambda event: self.select_pen_type(self.pen_type_combobox.get()))

        # Shape ComboBox
        self.shape_label = ttk.Label(self.tool_frame, text="Shape:")
        self.shape_combobox = ttk.Combobox(self.tool_frame, values=self.shapes, width=12, state="readonly")
        self.shape_combobox.current(0)
        self.shape_combobox.bind("<<ComboboxSelected>>", lambda event: self.select_shape(self.shape_combobox.get()))

        # Clear Button
        self.clear_button = ttk.Button(self.tool_frame, text="Clear Canvas", command=self.clear_canvas)
        self.clear_button.pack(side=tk.TOP, padx=5, pady=5)

        # Load in Pen ComboBox since it's already loaded in
        self.pen_type_label.pack(side=tk.TOP, padx=5, pady=5)
        self.pen_type_combobox.pack(side=tk.TOP, padx=5, pady=5) 

    def setup_events(self):
        # Set up the mouse button events
        self.canvas.bind('<Button>', self.press)
        self.canvas.bind("<B1-Motion>", self.draw)
        self.canvas.bind("<ButtonRelease-1>", self.release)
        # Set up keybinds for easier access to features
        self.canvas.bind_all("<Control-z>", self.undo)
        self.canvas.bind_all("<Control-s>", self.save_drawing)
        self.canvas.bind_all("p", self.select_pen_tool)
        self.canvas.bind_all("e", self.select_eraser_tool)
        self.canvas.bind_all("l", self.select_line_tool)
        self.canvas.bind_all("s", self.select_shape_tool)
        self.canvas.bind_all("c", self.select_color)

    def select_pen_tool(self, event=None):
        self.selected_tool = "pen"
        self.pen_type_label.pack(side=tk.TOP, padx=5, pady=5)
        self.pen_type_combobox.pack(side=tk.TOP, padx=5, pady=5)  # Show pen type combobox
        self.shape_combobox.pack_forget()  # Hide shape combobox
        self.shape_label.pack_forget() # Hide shape label

    def select_line_tool(self, event=None):
        self.selected_tool = "line tool"
        self.pen_type_label.pack_forget()
        self.pen_type_combobox.pack_forget()  # Hide pen type combobox
        self.shape_combobox.pack_forget()  # Hide shape combobox
        self.shape_label.pack_forget() #Hide shape label

    def update_size(self, value):
        self.brush_size_label.config(text=f"Brush Size: {int(float(value))}")

    def select_eraser_tool(self, event=None):
        self.selected_tool = "eraser"
        self.pen_type_label.pack(side=tk.TOP, padx=5, pady=5)
        self.pen_type_combobox.pack(side=tk.TOP, padx=5, pady=5)  # Show pen type combobox
        self.shape_combobox.pack_forget()  # Hide shape combobox
        self.shape_label.pack_forget() # Hide shape label

    def select_shape_tool(self, event=None):
        self.selected_tool = "shape"
        self.shape_label.pack(side=tk.TOP, padx=5, pady=5)
        self.shape_combobox.pack(side=tk.TOP, padx=5, pady=5)  # Show shape combobox
        self.pen_type_label.pack_forget() #Hide pen type label
        self.pen_type_combobox.pack_forget()  # Hide pen type combobox

    def select_color(self, event=None):
        self.selected_color = askcolor(color=self.selected_color)[1]
        self.color_preview.config(bg=self.selected_color)

    def select_pen_type(self, pen_type):
        self.selected_pen_type = pen_type

    def select_shape(self, shape):
        self.selected_shape = shape

    def clear_canvas(self):
        # Added confirmation message after the Oct 28 incident
        if messagebox.askyesno("Clear Canvas", "Are you sure you want to clear the canvas? \nYOU CANNOT UNDO THIS"):
            self.canvas.delete("all")

    def press(self, event):
        # initial mouse press coords needed for line and shape tools
        global startx, starty
        startx = event.x
        starty = event.y

    def draw(self, event):
        if self.selected_tool in ["pen", "eraser"]:
            # make color local so previously selected color is remembered
            color = self.selected_color
            if self.selected_tool == "eraser":
                color = "white"
            if self.prev_x is not None and self.prev_y is not None:
                # This section allows the pen tool to appear like a continuous stroke
                x1 = event.x - self.brush_size_scale.get()
                y1 = event.y - self.brush_size_scale.get()
                x2 = event.x + self.brush_size_scale.get()
                y2 = event.y + self.brush_size_scale.get()
                if self.selected_pen_type == "line":
                    segment = self.canvas.create_line(self.prev_x, self.prev_y, event.x, event.y, fill=color,
                                            width=self.brush_size_scale.get(), smooth=True)
                elif self.selected_pen_type == "round":
                    segment = self.canvas.create_oval(x1, y1, x2, y2, fill=color, outline=color)
                elif self.selected_pen_type == "square":
                    segment = self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=color)
                self.current_stroke.append(segment) # Saves stroke to list for the undo function
            self.prev_x = event.x
            self.prev_y = event.y

    def release(self, event):
        global endx, endy
        endx = event.x
        endy = event.y
        self.prev_x = None
        self.prev_y = None

        # Checks if the line or shape tool is being used when mouse button is realeased
        if self.selected_tool == "line tool":
            line = self.canvas.create_line(startx, starty, endx, endy, fill=self.selected_color, width=self.brush_size_scale.get(), smooth=True)
            self.current_stroke.append(line)
        elif self.selected_tool == "shape":
            color = self.selected_color
            if self.selected_shape == "rectangle":
                shape = self.canvas.create_rectangle(startx, starty, endx, endy, fill=color, outline=color)
            elif self.selected_shape == "ellipse":
                shape = self.canvas.create_oval(startx, starty, endx, endy, fill=color, outline=color)
            elif self.selected_shape == "triangle":
                shape = self.canvas.create_polygon(startx, endy, (startx + endx) / 2, starty, endx, endy, fill=color, outline=color)
            self.current_stroke.append(shape)

        # Add current stroke to strokes var if current stroke exist
        if self.current_stroke:
            self.strokes.append(self.current_stroke)
            self.current_stroke = []

    def undo(self, event=None):
        # Get last stroke and delete every segment in last stroke
        if self.strokes:
            last_stroke = self.strokes.pop()
            for segment in last_stroke:
                self.canvas.delete(segment)

    def save_drawing(self, event=None):
        # Get the file path from the user
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png"), ("All files", "*.*")])
        if not file_path:
            return

        # Save the canvas as an image using ImageGrab
        x = self.root.winfo_rootx() + self.canvas.winfo_x()
        y = self.root.winfo_rooty() + self.canvas.winfo_y()
        x1 = x + self.canvas.winfo_width()
        y1 = y + self.canvas.winfo_height()

        # Grab the image from the screen
        image = ImageGrab.grab(bbox=(x, y, x1, y1))

        # Save the image
        image.save(file_path, "PNG")
        print(f"Saved drawing as {file_path}")

if __name__ == "__main__":
    root = tk.Tk()
    app = DrawingApp(root)
    root.mainloop()