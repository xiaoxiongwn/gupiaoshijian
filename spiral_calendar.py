import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import json
import os
import tkinter.font as tkfont

class SpiralCalendarApp:
    def __init__(self, root):
        self.root = root
        self.root.title("时间排序日历生成器 v2.0")
        self.root.geometry("850x850")
        
        # 获取系统可用字体
        self.font_families = sorted(tkfont.families())
        
        # ========= 控制区 =========
        self.control_frame = tk.Frame(root, padx=10, pady=10)
        self.control_frame.pack(fill=tk.X)
        
        # 第一行：日期和基本设置
        tk.Label(self.control_frame, text="中心日期 (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.date_entry = tk.Entry(self.control_frame, width=15)
        self.date_entry.insert(0, "2026-05-14")
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(self.control_frame, text="日期增减:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.operation_var = tk.StringVar(value="增加")
        self.operation_combo = ttk.Combobox(self.control_frame, textvariable=self.operation_var, values=["增加", "减少"], width=5, state="readonly")
        self.operation_combo.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(self.control_frame, text="圈数(层数):").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        self.layers_entry = tk.Entry(self.control_frame, width=5)
        self.layers_entry.insert(0, "3")
        self.layers_entry.grid(row=0, column=5, padx=5, pady=5)
        
        # 第二行：字体设置和操作按钮
        tk.Label(self.control_frame, text="字体:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.font_var = tk.StringVar(value="Arial")
        self.font_combo = ttk.Combobox(self.control_frame, textvariable=self.font_var, values=self.font_families, width=15, state="readonly")
        self.font_combo.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(self.control_frame, text="字体大小:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.size_var = tk.StringVar(value="11")
        self.size_combo = ttk.Combobox(self.control_frame, textvariable=self.size_var, values=[str(i) for i in range(6, 30)], width=5)
        self.size_combo.grid(row=1, column=3, padx=5, pady=5)
        
        # 按钮区
        self.generate_btn = tk.Button(self.control_frame, text="生成日历", command=self.generate, bg="#4CAF50", fg="white")
        self.generate_btn.grid(row=1, column=4, padx=5, pady=5)
        
        self.save_btn = tk.Button(self.control_frame, text="保存项目", command=self.save_project, bg="#2196F3", fg="white")
        self.save_btn.grid(row=1, column=5, padx=5, pady=5)
        
        self.load_btn = tk.Button(self.control_frame, text="打开项目", command=self.load_project, bg="#FF9800", fg="white")
        self.load_btn.grid(row=1, column=6, padx=5, pady=5)
        
        # ========= 画布区（支持滚动）=========
        self.canvas_frame = tk.Frame(root)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="white")
        self.scroll_y = tk.Scrollbar(self.canvas_frame, orient="vertical", command=self.canvas.yview)
        self.scroll_x = tk.Scrollbar(self.canvas_frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=self.scroll_y.set, xscrollcommand=self.scroll_x.set)
        
        self.scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def generate_spiral_coords(self, n_layers):
        """生成从中心向外旋转的螺旋坐标 (x, y)"""
        yield (0, 0)
        x, y = 0, 0
        dirs = [(1, 0), (0, -1), (-1, 0), (0, 1)] # 右, 下, 左, 上
        d = 0
        step_len = 1
        
        while True:
            for i in range(2):
                for _ in range(step_len):
                    x += dirs[d][0]
                    y += dirs[d][1]
                    ring = max(abs(x), abs(y))
                    if ring > n_layers:
                        return
                    yield (x, y)
                d = (d + 1) % 4
            step_len += 1

    def get_settings(self):
        """从界面获取当前设置并验证"""
        date_str = self.date_entry.get().strip()
        operation = self.operation_var.get()
        layers_str = self.layers_entry.get().strip()
        font_name = self.font_var.get()
        font_size_str = self.size_var.get().strip()
        
        try:
            base_date = datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("输入错误", "日期格式不正确，请使用 YYYY-MM-DD 格式")
            return None
            
        try:
            n_layers = int(layers_str)
            if n_layers < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("输入错误", "圈数必须为大于或等于0的整数")
            return None
            
        try:
            font_size = int(font_size_str)
            if font_size < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("输入错误", "字体大小必须为正整数")
            return None
            
        return {
            "date": date_str,
            "operation": operation,
            "layers": n_layers,
            "font": font_name,
            "size": font_size
        }

    def generate(self):
        settings = self.get_settings()
        if not settings:
            return
            
        base_date = datetime.strptime(settings["date"], "%Y-%m-%d")
        operation = settings["operation"]
        n_layers = settings["layers"]
        font_name = settings["font"]
        font_size = settings["size"]
        delta = 1 if operation == "增加" else -1
        
        # 清空旧画布
        self.canvas.delete("all")
        
        # 根据字体大小动态调整格子大小，保证文字能放下
        cell_size = max(60, font_size * 5)
        grid_size = 2 * n_layers + 1
        canvas_width = grid_size * cell_size
        canvas_height = grid_size * cell_size
        
        self.canvas.config(scrollregion=(0, 0, canvas_width, canvas_height))
        
        colors = ["#FFCCCC", "#CCFFCC", "#CCCCFF", "#FFFFCC", "#FFCCFF", "#CCFFFF", "#E6E6FA", "#FFE4B5"]
        
        current_date = base_date
        coords = self.generate_spiral_coords(n_layers)
        
        center_x = n_layers * cell_size + cell_size / 2
        center_y = n_layers * cell_size + cell_size / 2
        
        for i, (gx, gy) in enumerate(coords):
            if i == 0:
                date_to_show = base_date
            else:
                current_date += timedelta(days=delta)
                date_to_show = current_date
                
            x1 = center_x + gx * cell_size - cell_size / 2
            y1 = center_y + gy * cell_size - cell_size / 2
            x2 = x1 + cell_size
            y2 = y1 + cell_size
            
            ring = max(abs(gx), abs(gy))
            color = colors[ring % len(colors)]
            
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black")
            
            date_text = date_to_show.strftime("%m/%d/%y")
            self.canvas.create_text(
                x1 + cell_size/2, 
                y1 + cell_size/2, 
                text=date_text, 
                font=(font_name, font_size, "bold")
            )
            
            if i == 0:
                self.canvas.create_rectangle(x1, y1, x2, y2, outline="red", width=3)

    def save_project(self):
        settings = self.get_settings()
        if not settings:
            return
            
        # 弹出保存对话框
        file_path = filedialog.asksaveasfilename(
            defaultextension=".scproj",
            filetypes=[("日历项目文件", "*.scproj"), ("所有文件", "*.*")],
            title="保存日历项目"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(settings, f, ensure_ascii=False, indent=4)
                messagebox.showinfo("成功", f"项目已成功保存至:\n{file_path}")
            except Exception as e:
                messagebox.showerror("保存失败", f"写入文件时出错:\n{str(e)}")

    def load_project(self):
        # 弹出打开对话框
        file_path = filedialog.askopenfilename(
            filetypes=[("日历项目文件", "*.scproj"), ("所有文件", "*.*")],
            title="打开日历项目"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    
                # 回填数据到界面
                self.date_entry.delete(0, tk.END)
                self.date_entry.insert(0, settings.get("date", ""))
                
                self.operation_var.set(settings.get("operation", "增加"))
                
                self.layers_entry.delete(0, tk.END)
                self.layers_entry.insert(0, str(settings.get("layers", 3)))
                
                self.font_var.set(settings.get("font", "Arial"))
                
                self.size_var.set(str(settings.get("size", 11)))
                
                # 自动生成一次图像
                self.generate()
                
            except Exception as e:
                messagebox.showerror("加载失败", f"读取项目文件时出错:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SpiralCalendarApp(root)
    root.mainloop()
