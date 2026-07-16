import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

class SpiralCalendarApp:
    def __init__(self, root):
        self.root = root
        self.root.title("时间排序日历生成器")
        self.root.geometry("800x800")
        
        # 控制区
        self.control_frame = tk.Frame(root, padx=10, pady=10)
        self.control_frame.pack(fill=tk.X)
        
        tk.Label(self.control_frame, text="中心日期 (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5)
        self.date_entry = tk.Entry(self.control_frame, width=15)
        self.date_entry.insert(0, "2026-05-14")
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(self.control_frame, text="日期增减:").grid(row=0, column=2, padx=5, pady=5)
        self.operation_var = tk.StringVar(value="增加")
        self.operation_combo = ttk.Combobox(self.control_frame, textvariable=self.operation_var, values=["增加", "减少"], width=5, state="readonly")
        self.operation_combo.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(self.control_frame, text="圈数(层数):").grid(row=0, column=4, padx=5, pady=5)
        self.layers_entry = tk.Entry(self.control_frame, width=5)
        self.layers_entry.insert(0, "3")
        self.layers_entry.grid(row=0, column=5, padx=5, pady=5)
        
        self.generate_btn = tk.Button(self.control_frame, text="生成日历", command=self.generate, bg="#4CAF50", fg="white")
        self.generate_btn.grid(row=0, column=6, padx=15, pady=5)
        
        # 画布区（支持滚动）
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
        # 起始点为中心 (0, 0)
        yield (0, 0)
        x, y = 0, 0
        # 方向：右(1,0) -> 下(0,-1) -> 左(-1,0) -> 上(0,1) -> 右(1,0)...
        dirs = [(1, 0), (0, -1), (-1, 0), (0, 1)]
        d = 0
        step_len = 1
        
        while True:
            for i in range(2):
                for _ in range(step_len):
                    x += dirs[d][0]
                    y += dirs[d][1]
                    ring = max(abs(x), abs(y))
                    if ring > n_layers:
                        return # 超过指定圈数则停止
                    yield (x, y)
                d = (d + 1) % 4 # 转向
            step_len += 1 # 每两次转向后，步长加1

    def generate(self):
        # 获取并验证输入
        date_str = self.date_entry.get()
        operation = self.operation_var.get()
        layers_str = self.layers_entry.get()
        
        try:
            base_date = datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("输入错误", "日期格式不正确，请使用 YYYY-MM-DD 格式")
            return
            
        try:
            n_layers = int(layers_str)
            if n_layers < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("输入错误", "圈数必须为大于或等于0的整数")
            return
            
        delta = 1 if operation == "增加" else -1
        
        # 清空旧画布
        self.canvas.delete("all")
        
        cell_size = 60
        grid_size = 2 * n_layers + 1
        canvas_width = grid_size * cell_size
        canvas_height = grid_size * cell_size
        
        # 设置画布滚动区域
        self.canvas.config(scrollregion=(0, 0, canvas_width, canvas_height))
        
        # 各圈层的不同颜色
        colors = ["#FFCCCC", "#CCFFCC", "#CCCCFF", "#FFFFCC", "#FFCCFF", "#CCFFFF", "#E6E6FA", "#FFE4B5"]
        
        current_date = base_date
        coords = self.generate_spiral_coords(n_layers)
        
        # 计算画布中心基准点
        center_x = n_layers * cell_size + cell_size / 2
        center_y = n_layers * cell_size + cell_size / 2
        
        for i, (gx, gy) in enumerate(coords):
            if i == 0:
                date_to_show = base_date
            else:
                current_date += timedelta(days=delta)
                date_to_show = current_date
                
            # 计算实际像素坐标
            x1 = center_x + gx * cell_size - cell_size / 2
            y1 = center_y + gy * cell_size - cell_size / 2
            x2 = x1 + cell_size
            y2 = y1 + cell_size
            
            # 确定该圈颜色
            ring = max(abs(gx), abs(gy))
            color = colors[ring % len(colors)]
            
            # 绘制矩形
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black")
            
            # 绘制日期文本 (格式: 月/日/年)
            date_text = date_to_show.strftime("%m/%d/%y")
            self.canvas.create_text(x1 + cell_size/2, y1 + cell_size/2, text=date_text, font=("Arial", 11, "bold"))
            
            # 如果是中心点，画红色框
            if i == 0:
                self.canvas.create_rectangle(x1, y1, x2, y2, outline="red", width=3)

if __name__ == "__main__":
    root = tk.Tk()
    app = SpiralCalendarApp(root)
    root.mainloop()