import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime
from typing import List, Dict

class AnimatedButton(tk.Canvas):
    def __init__(self, master, text, command=None, bg_color="#3498db", hover_color="#2980b9", 
                 text_color="white", width=150, height=40, corner_radius=10, font_size=11):
        super().__init__(master, width=width, height=height, highlightthickness=0, bg=master.cget('bg'))
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.corner_radius = corner_radius
        self.font = ('Helvetica', font_size, 'bold')
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        
        self.draw_button(bg_color)
        self.create_text(width//2, height//2, text=text, fill=text_color, font=self.font, tags="text")
    
    def draw_button(self, color):
        self.delete("button")
        w, h = self.winfo_width(), self.winfo_height()
        r = self.corner_radius
        points = [r, 0, w-r, 0, w, 0, w, r, w, h-r, w, h, w-r, h, r, h, 0, h, 0, h-r, 0, r, 0, 0]
        self.create_polygon(points, smooth=True, fill=color, outline=color, tags="button")
        self.tag_lower("button")
    
    def on_enter(self, e):
        self.draw_button(self.hover_color)
        self.scale("text", 0, 0, 1.05, 1.05)
    
    def on_leave(self, e):
        self.draw_button(self.bg_color)
        self.scale("text", 0, 0, 1/1.05, 1/1.05)
    
    def on_click(self, e):
        if self.command:
            self.command()

class AnimatedEntry(ttk.Frame):
    def __init__(self, master, placeholder="", width=30, font_size=11):
        super().__init__(master)
        
        self.placeholder = placeholder
        self.var = tk.StringVar()
        
        self.entry = ttk.Entry(self, textvariable=self.var, font=('Helvetica', font_size), width=width)
        self.entry.pack(fill=tk.BOTH, expand=True)
        
        self.entry.bind("<FocusIn>", self.on_focus_in)
        self.entry.bind("<FocusOut>", self.on_focus_out)
        
        if not self.var.get():
            self.entry.insert(0, placeholder)
            self.entry.config(foreground='gray')
    
    def on_focus_in(self, e):
        if self.entry.get() == self.placeholder:
            self.entry.delete(0, tk.END)
            self.entry.config(foreground='black')
    
    def on_focus_out(self, e):
        if not self.entry.get():
            self.entry.insert(0, self.placeholder)
            self.entry.config(foreground='gray')
    
    def get(self):
        text = self.var.get()
        if text == self.placeholder:
            return ""
        return text
    
    def set(self, value):
        self.var.set(value)
        if value:
            self.entry.config(foreground='black')
    
    def delete(self, first, last=None):
        self.entry.delete(first, last)
    
    def focus_set(self):
        self.entry.focus_set()

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ To-Do List Application")
        self.root.geometry("1100x750")
        self.root.resizable(True, True)
        self.root.configure(bg='#f0f4f8')
        
        self.filename = "tasks.json"
        self.tasks: List[Dict] = []
        self.load_tasks()
        
        self.setup_ui()
        self.refresh_task_list()
        self.fade_in_window()
    
    def fade_in_window(self):
        alpha = 0
        while alpha < 1.0:
            alpha += 0.05
            self.root.attributes('-alpha', alpha)
            self.root.update()
            self.root.after(10)
    
    def load_tasks(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as file:
                    self.tasks = json.load(file)
            except:
                self.tasks = []
        else:
            self.tasks = []
    
    def save_tasks(self):
        with open(self.filename, 'w') as file:
            json.dump(self.tasks, file, indent=2)
    
    def setup_ui(self):
        main_container = tk.Frame(self.root, bg='#f0f4f8')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        header_frame = tk.Frame(main_container, bg='#f0f4f8')
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        left_header = tk.Frame(header_frame, bg='#f0f4f8')
        left_header.pack(side=tk.LEFT)
        
        tk.Label(left_header, text="✨ My To-Do List", font=('Helvetica', 28, 'bold'), 
                fg='#2c3e50', bg='#f0f4f8').pack(anchor='w')
        tk.Label(left_header, text="Stay organized and boost your productivity!", 
                font=('Helvetica', 12), fg='#7f8c8d', bg='#f0f4f8').pack(anchor='w')
        
        right_header = tk.Frame(header_frame, bg='#f0f4f8')
        right_header.pack(side=tk.RIGHT)
        
        self.date_label = tk.Label(right_header, text="", font=('Helvetica', 12), 
                                   fg='#7f8c8d', bg='#f0f4f8')
        self.date_label.pack()
        self.update_date()
        
        notebook_frame = tk.Frame(main_container, bg='#f0f4f8')
        notebook_frame.pack(fill=tk.BOTH, expand=True)
        
        self.notebook = ttk.Notebook(notebook_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        add_tab = tk.Frame(self.notebook, bg='#f0f4f8')
        list_tab = tk.Frame(self.notebook, bg='#f0f4f8')
        
        self.notebook.add(add_tab, text="➕ Add Task")
        self.notebook.add(list_tab, text="📝 Task List")
        
        self.setup_add_tab(add_tab)
        self.setup_list_tab(list_tab)
        
        status_frame = tk.Frame(main_container, bg='#f0f4f8', height=40)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        status_frame.pack_propagate(False)
        
        self.status_bar = tk.Label(status_frame, text="✅ Ready", anchor=tk.W, 
                                   font=('Helvetica', 10), bg='white', fg='#2c3e50',
                                   relief=tk.FLAT, padx=15)
        self.status_bar.pack(fill=tk.BOTH, expand=True)
    
    def update_date(self):
        now = datetime.now()
        self.date_label.config(text=f"📅 {now.strftime('%A, %B %d, %Y')}")
        self.root.after(60000, self.update_date)
    
    def setup_add_tab(self, parent):
        main_frame = tk.Frame(parent, bg='#f0f4f8')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=30)
        
        card_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=1)
        card_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        tk.Label(card_frame, text="➕ Create New Task", font=('Helvetica', 20, 'bold'),
                fg='#2c3e50', bg='white').pack(anchor='w', pady=(20, 30), padx=30)
        
        title_frame = tk.Frame(card_frame, bg='white')
        title_frame.pack(fill=tk.X, padx=30, pady=10)
        tk.Label(title_frame, text="Task Title:", font=('Helvetica', 12, 'bold'),
                fg='#2c3e50', bg='white').pack(anchor='w')
        
        self.title_entry = AnimatedEntry(title_frame, placeholder="Enter task title...", width=50)
        self.title_entry.pack(fill=tk.X, pady=(5, 0))
        self.title_entry.entry.bind('<Return>', lambda e: self.add_task())
        
        priority_frame = tk.Frame(card_frame, bg='white')
        priority_frame.pack(fill=tk.X, padx=30, pady=15)
        tk.Label(priority_frame, text="Priority Level:", font=('Helvetica', 12, 'bold'),
                fg='#2c3e50', bg='white').pack(anchor='w')
        
        priority_inner = tk.Frame(priority_frame, bg='white')
        priority_inner.pack(anchor='w', pady=(5, 0))
        
        self.priority_var = tk.StringVar(value="medium")
        
        high_radio = tk.Radiobutton(priority_inner, text="🔴 High", variable=self.priority_var,
                                   value="high", font=('Helvetica', 11), bg='white',
                                   selectcolor='#f0f4f8', activebackground='white')
        high_radio.pack(side=tk.LEFT, padx=(0, 25))
        
        medium_radio = tk.Radiobutton(priority_inner, text="🟡 Medium", variable=self.priority_var,
                                     value="medium", font=('Helvetica', 11), bg='white',
                                     selectcolor='#f0f4f8', activebackground='white')
        medium_radio.pack(side=tk.LEFT, padx=(0, 25))
        
        low_radio = tk.Radiobutton(priority_inner, text="🟢 Low", variable=self.priority_var,
                                  value="low", font=('Helvetica', 11), bg='white',
                                  selectcolor='#f0f4f8', activebackground='white')
        low_radio.pack(side=tk.LEFT)
        
        date_frame = tk.Frame(card_frame, bg='white')
        date_frame.pack(fill=tk.X, padx=30, pady=10)
        tk.Label(date_frame, text="Due Date:", font=('Helvetica', 12, 'bold'),
                fg='#2c3e50', bg='white').pack(anchor='w')
        
        date_inner = tk.Frame(date_frame, bg='white')
        date_inner.pack(anchor='w', pady=(5, 0))
        
        self.due_entry = AnimatedEntry(date_inner, placeholder="YYYY-MM-DD", width=20)
        self.due_entry.pack(side=tk.LEFT)
        
        tk.Label(date_inner, text=" (Leave empty if no due date)", font=('Helvetica', 10),
                fg='#95a5a6', bg='white').pack(side=tk.LEFT, padx=(10, 0))
        
        button_frame = tk.Frame(card_frame, bg='white')
        button_frame.pack(fill=tk.X, padx=30, pady=(20, 30))
        
        add_btn = AnimatedButton(button_frame, text="➕ Add Task", command=self.add_task,
                                 bg_color="#27ae60", hover_color="#229954", width=160, height=42)
        add_btn.pack(side=tk.LEFT, padx=(0, 15))
        
        clear_btn = AnimatedButton(button_frame, text="🗑️ Clear Fields", command=self.clear_fields,
                                   bg_color="#e74c3c", hover_color="#c0392b", width=160, height=42)
        clear_btn.pack(side=tk.LEFT)
    
    def clear_fields(self):
        self.title_entry.set("")
        self.due_entry.set("")
        self.priority_var.set("medium")
        self.title_entry.focus_set()
        self.set_status("🔄 Fields cleared")
    
    def setup_list_tab(self, parent):
        main_frame = tk.Frame(parent, bg='#f0f4f8')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        control_frame = tk.Frame(main_frame, bg='#f0f4f8')
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        filter_frame = tk.Frame(control_frame, bg='white', relief=tk.RAISED, bd=1)
        filter_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        tk.Label(filter_frame, text="🔍 Filter Tasks:", font=('Helvetica', 11, 'bold'),
                fg='#2c3e50', bg='white').pack(side=tk.LEFT, padx=15, pady=10)
        
        self.filter_var = tk.StringVar(value="all")
        filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var,
                                    values=["📋 All Tasks", "⏳ Pending", "✅ Completed"],
                                    width=20, state='readonly', font=('Helvetica', 10))
        filter_combo.pack(side=tk.LEFT, padx=10, pady=10)
        filter_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_task_list())
        
        stats_frame = tk.Frame(control_frame, bg='white', relief=tk.RAISED, bd=1)
        stats_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        self.stats_label = tk.Label(stats_frame, text="", font=('Helvetica', 11),
                                    fg='#2c3e50', bg='white')
        self.stats_label.pack(padx=15, pady=10)
        
        tree_container = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=1)
        tree_container.pack(fill=tk.BOTH, expand=True)
        
        columns = ('ID', 'Title', 'Status', 'Priority', 'Due Date', 'Created')
        self.tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=18)
        
        self.tree.heading('ID', text='ID', anchor='center')
        self.tree.heading('Title', text='Task Title', anchor='w')
        self.tree.heading('Status', text='Status', anchor='center')
        self.tree.heading('Priority', text='Priority', anchor='center')
        self.tree.heading('Due Date', text='Due Date', anchor='center')
        self.tree.heading('Created', text='Created At', anchor='center')
        
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Title', width=400, anchor='w')
        self.tree.column('Status', width=140, anchor='center')
        self.tree.column('Priority', width=120, anchor='center')
        self.tree.column('Due Date', width=130, anchor='center')
        self.tree.column('Created', width=160, anchor='center')
        
        v_scroll = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.tree.yview)
        h_scroll = ttk.Scrollbar(tree_container, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
        self.tree.tag_configure('completed', background='#e8f5e9')
        self.tree.tag_configure('high', background='#ffebee')
        self.tree.tag_configure('medium', background='#fff3e0')
        self.tree.tag_configure('low', background='#e8f5e9')
        
        action_frame = tk.Frame(main_frame, bg='#f0f4f8')
        action_frame.pack(fill=tk.X, pady=(15, 0))
        
        left_actions = tk.Frame(action_frame, bg='#f0f4f8')
        left_actions.pack(side=tk.LEFT)
        
        complete_btn = AnimatedButton(left_actions, text="✅ Complete Task", command=self.complete_task,
                                      bg_color="#27ae60", hover_color="#229954", width=160, height=38)
        complete_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        update_btn = AnimatedButton(left_actions, text="✏️ Update Task", command=self.update_task,
                                    bg_color="#3498db", hover_color="#2980b9", width=150, height=38)
        update_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        delete_btn = AnimatedButton(left_actions, text="🗑️ Delete Task", command=self.delete_task,
                                    bg_color="#e74c3c", hover_color="#c0392b", width=150, height=38)
        delete_btn.pack(side=tk.LEFT)
        
        right_actions = tk.Frame(action_frame, bg='#f0f4f8')
        right_actions.pack(side=tk.RIGHT)
        
        refresh_btn = AnimatedButton(right_actions, text="🔄 Refresh", command=self.refresh_task_list,
                                     bg_color="#95a5a6", hover_color="#7f8c8d", width=130, height=38)
        refresh_btn.pack(side=tk.RIGHT, padx=(0, 10))
        
        clear_all_btn = AnimatedButton(right_actions, text="🗑️ Clear All", command=self.clear_all_tasks,
                                       bg_color="#e74c3c", hover_color="#c0392b", width=130, height=38)
        clear_all_btn.pack(side=tk.RIGHT)
        
        self.tree.bind('<Double-Button-1>', lambda e: self.update_task())
        self.tree.bind('<Button-3>', self.show_context_menu)
    
    def show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            menu = tk.Menu(self.root, tearoff=0, bg='white', fg='#2c3e50', font=('Helvetica', 10))
            menu.add_command(label="✅ Complete", command=self.complete_task)
            menu.add_command(label="✏️ Update", command=self.update_task)
            menu.add_separator()
            menu.add_command(label="🗑️ Delete", command=self.delete_task)
            menu.post(event.x_root, event.y_root)
    
    def set_status(self, message):
        self.status_bar.config(text=message)
        self.root.update()
    
    def add_task(self):
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showwarning("Warning", "Please enter a task title!", parent=self.root)
            self.set_status("❌ Error: Task title cannot be empty")
            self.title_entry.focus_set()
            return
        
        priority = self.priority_var.get().lower()
        due_date = self.due_entry.get().strip() or None
        
        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Warning", "Invalid date format! Use YYYY-MM-DD", parent=self.root)
                self.set_status("❌ Error: Invalid date format")
                return
        
        task = {
            "id": len(self.tasks) + 1,
            "title": title,
            "priority": priority,
            "status": "pending",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "due_date": due_date,
            "completed_at": None
        }
        
        self.tasks.append(task)
        self.save_tasks()
        self.title_entry.set("")
        self.due_entry.set("")
        self.priority_var.set("medium")
        self.refresh_task_list()
        self.set_status(f"✅ Task '{title}' added successfully!")
        messagebox.showinfo("Success", f"✅ Task '{title}' added successfully!", parent=self.root)
        self.title_entry.focus_set()
        self.notebook.select(1)
    
    def refresh_task_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        filter_type = self.filter_var.get()
        if filter_type == "⏳ Pending":
            filter_type = "pending"
        elif filter_type == "✅ Completed":
            filter_type = "completed"
        else:
            filter_type = "all"
        
        filtered_tasks = self.tasks
        if filter_type != "all":
            filtered_tasks = [t for t in self.tasks if t['status'] == filter_type]
        
        for task in filtered_tasks:
            status_icon = "✅" if task['status'] == 'completed' else "⏳"
            status_text = "Completed" if task['status'] == 'completed' else "Pending"
            
            priority_icons = {"high": "🔴 High", "medium": "🟡 Medium", "low": "🟢 Low"}
            priority_text = priority_icons.get(task['priority'], "🟡 Medium")
            
            tags = ()
            if task['status'] == 'completed':
                tags = ('completed',)
            else:
                tags = (task['priority'],)
            
            self.tree.insert('', tk.END, values=(
                task['id'],
                task['title'],
                f"{status_icon} {status_text}",
                priority_text,
                task['due_date'] or "Not Set",
                task['created_at']
            ), tags=tags)
        
        self.update_statistics()
        self.set_status(f"✅ Showing {len(filtered_tasks)} tasks")
    
    def update_statistics(self):
        total = len(self.tasks)
        completed = len([t for t in self.tasks if t['status'] == 'completed'])
        pending = total - completed
        rate = (completed/total*100 if total > 0 else 0)
        
        progress_bar = "▓" * int(rate/5) + "░" * (20 - int(rate/5))
        
        self.stats_label.config(
            text=f"📊 Total: {total}  |  ✅ Completed: {completed}  |  ⏳ Pending: {pending}  |  📈 Rate: {rate:.1f}%  {progress_bar}"
        )
    
    def complete_task(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a task to complete!", parent=self.root)
            return
        
        item = self.tree.item(selection[0])
        task_id = item['values'][0]
        task_title = item['values'][1]
        
        for task in self.tasks:
            if task['id'] == task_id:
                if task['status'] == 'completed':
                    messagebox.showinfo("Info", "Task is already completed!", parent=self.root)
                    self.set_status("ℹ️ Task already completed")
                    return
                
                task['status'] = 'completed'
                task['completed_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.save_tasks()
                self.refresh_task_list()
                
                self.show_completion_animation()
                self.set_status(f"✅ Task '{task_title}' marked as completed! 🎉")
                
                messagebox.showinfo("Success", f"🎉 Task '{task_title}' marked as completed!\n\nGreat job! Keep up the good work! 🏆", parent=self.root)
                return
        
        messagebox.showerror("Error", "Task not found!", parent=self.root)
    
    def show_completion_animation(self):
        original_text = self.status_bar.cget("text")
        for i in range(5):
            self.status_bar.config(text="🎉 " + "✨" * (i + 1) + " Completed! " + "✨" * (i + 1), fg="#27ae60")
            self.root.update()
            self.root.after(150)
        self.status_bar.config(text=original_text, fg='#2c3e50')
    
    def update_task(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a task to update!", parent=self.root)
            return
        
        item = self.tree.item(selection[0])
        task_id = item['values'][0]
        
        task = next((t for t in self.tasks if t['id'] == task_id), None)
        if not task:
            messagebox.showerror("Error", "Task not found!", parent=self.root)
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("✏️ Update Task")
        dialog.geometry("650x450")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        dialog.configure(bg='#f0f4f8')
        
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        main_frame = tk.Frame(dialog, bg='white', relief=tk.RAISED, bd=1)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        tk.Label(main_frame, text="✏️ Update Task", font=('Helvetica', 20, 'bold'),
                fg='#2c3e50', bg='white').pack(anchor='w', pady=(10, 25))
        
        tk.Label(main_frame, text="Task Title:", font=('Helvetica', 12, 'bold'),
                fg='#2c3e50', bg='white').pack(anchor='w')
        title_var = tk.StringVar(value=task['title'])
        title_entry = ttk.Entry(main_frame, textvariable=title_var, font=('Helvetica', 11), width=50)
        title_entry.pack(fill=tk.X, pady=(5, 20))
        
        tk.Label(main_frame, text="Priority:", font=('Helvetica', 12, 'bold'),
                fg='#2c3e50', bg='white').pack(anchor='w')
        priority_var = tk.StringVar(value=task['priority'])
        priority_frame = tk.Frame(main_frame, bg='white')
        priority_frame.pack(anchor='w', pady=(5, 20))
        
        tk.Radiobutton(priority_frame, text="🔴 High", variable=priority_var, 
                      value="high", font=('Helvetica', 11), bg='white',
                      selectcolor='#f0f4f8', activebackground='white').pack(side=tk.LEFT, padx=(0, 20))
        tk.Radiobutton(priority_frame, text="🟡 Medium", variable=priority_var, 
                      value="medium", font=('Helvetica', 11), bg='white',
                      selectcolor='#f0f4f8', activebackground='white').pack(side=tk.LEFT, padx=(0, 20))
        tk.Radiobutton(priority_frame, text="🟢 Low", variable=priority_var, 
                      value="low", font=('Helvetica', 11), bg='white',
                      selectcolor='#f0f4f8', activebackground='white').pack(side=tk.LEFT)
        
        tk.Label(main_frame, text="Due Date (YYYY-MM-DD):", font=('Helvetica', 12, 'bold'),
                fg='#2c3e50', bg='white').pack(anchor='w')
        due_var = tk.StringVar(value=task['due_date'] or "")
        due_entry = ttk.Entry(main_frame, textvariable=due_var, font=('Helvetica', 11), width=20)
        due_entry.pack(anchor='w', pady=(5, 25))
        
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(fill=tk.X)
        
        def save_updates():
            new_title = title_var.get().strip()
            if not new_title:
                messagebox.showwarning("Warning", "Title cannot be empty!", parent=dialog)
                return
            
            task['title'] = new_title
            task['priority'] = priority_var.get().lower()
            task['due_date'] = due_var.get().strip() or None
            
            if task['due_date']:
                try:
                    datetime.strptime(task['due_date'], "%Y-%m-%d")
                except ValueError:
                    messagebox.showwarning("Warning", "Invalid date format! Use YYYY-MM-DD", parent=dialog)
                    return
            
            self.save_tasks()
            self.refresh_task_list()
            dialog.destroy()
            self.set_status(f"✅ Task '{new_title}' updated successfully!")
            messagebox.showinfo("Success", "✅ Task updated successfully!", parent=self.root)
        
        save_btn = AnimatedButton(button_frame, text="💾 Save", command=save_updates,
                                  bg_color="#27ae60", hover_color="#229954", width=140, height=38)
        save_btn.pack(side=tk.LEFT, padx=(0, 15))
        
        cancel_btn = AnimatedButton(button_frame, text="❌ Cancel", command=dialog.destroy,
                                    bg_color="#e74c3c", hover_color="#c0392b", width=140, height=38)
        cancel_btn.pack(side=tk.LEFT)
        
        title_entry.bind('<Return>', lambda e: save_updates())
        due_entry.bind('<Return>', lambda e: save_updates())
        
        title_entry.focus_set()
        title_entry.select_range(0, tk.END)
    
    def delete_task(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a task to delete!", parent=self.root)
            return
        
        item = self.tree.item(selection[0])
        task_id = item['values'][0]
        task_title = item['values'][1]
        
        if messagebox.askyesno("Confirm Delete", f"⚠️ Are you sure you want to delete '{task_title}'?", parent=self.root):
            for i, task in enumerate(self.tasks):
                if task['id'] == task_id:
                    self.tasks.pop(i)
                    for idx, t in enumerate(self.tasks, 1):
                        t['id'] = idx
                    self.save_tasks()
                    self.refresh_task_list()
                    self.set_status(f"🗑️ Task '{task_title}' deleted successfully!")
                    messagebox.showinfo("Success", f"🗑️ Task '{task_title}' deleted successfully!", parent=self.root)
                    return
            
            messagebox.showerror("Error", "Task not found!", parent=self.root)
    
    def clear_all_tasks(self):
        if not self.tasks:
            messagebox.showinfo("Info", "No tasks to clear!", parent=self.root)
            return
        
        if messagebox.askyesno("Confirm Clear All", 
                              "⚠️ Are you sure you want to delete ALL tasks?\nThis action cannot be undone!", 
                              parent=self.root):
            self.tasks = []
            self.save_tasks()
            self.refresh_task_list()
            self.set_status("🗑️ All tasks cleared!")
            messagebox.showinfo("Success", "All tasks cleared successfully!", parent=self.root)

def main():
    root = tk.Tk()
    app = TodoApp(root)
    
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    root.mainloop()

if __name__ == "__main__":
    main()