import tkinter as tk
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import threading
from simple_converter import SimpleMarkdownToPDFConverter

class MD2PDFApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Markdown to PDF Converter - 支持中文")
        self.root.geometry("600x500")
        self.root.configure(bg='#f0f0f0')
        
        # 初始化转换器
        self.converter = SimpleMarkdownToPDFConverter()
        
        # 创建界面
        self.create_widgets()
        
    def create_widgets(self):
        # 标题
        title_label = tk.Label(
            self.root, 
            text="Markdown to PDF/Word Converter", 
            font=("Arial", 16, "bold"),
            bg='#f0f0f0',
            fg='#333333'
        )
        title_label.pack(pady=20)
        
        # 说明文字
        desc_label = tk.Label(
            self.root, 
            text="支持OpenAPI格式的Markdown文件转换为PDF或Word，完美支持中文显示",
            font=("SimHei", 10),
            bg='#f0f0f0',
            fg='#666666'
        )
        desc_label.pack(pady=10)
        
        # 文件选择区域
        file_frame = tk.Frame(self.root, bg='#f0f0f0')
        file_frame.pack(pady=20, padx=20, fill='x')
        
        tk.Label(file_frame, text="选择Markdown文件:", font=("SimHei", 12), bg='#f0f0f0').pack(anchor='w')
        
        file_select_frame = tk.Frame(file_frame, bg='#f0f0f0')
        file_select_frame.pack(fill='x', pady=10)
        
        self.file_path_var = tk.StringVar()
        self.file_entry = tk.Entry(
            file_select_frame, 
            textvariable=self.file_path_var,
            font=("SimHei", 10),
            width=50
        )
        self.file_entry.pack(side='left', fill='x', expand=True)
        
        browse_btn = tk.Button(
            file_select_frame,
            text="浏览",
            command=self.browse_file,
            bg='#4CAF50',
            fg='white',
            font=("SimHei", 10),
            padx=20
        )
        browse_btn.pack(side='right', padx=(10, 0))
        
        # 选项设置
        options_frame = tk.LabelFrame(
            self.root, 
            text="转换选项", 
            font=("SimHei", 12),
            bg='#f0f0f0',
            fg='#333333'
        )
        options_frame.pack(pady=20, padx=20, fill='x')
        
        # 输出格式选择
        format_frame = tk.Frame(options_frame, bg='#f0f0f0')
        format_frame.pack(fill='x', padx=10, pady=10)
        
        self.output_format_var = tk.StringVar(value="PDF")
        tk.Label(format_frame, text="输出格式:", font=("SimHei", 10), bg='#f0f0f0').pack(side='left')
        format_combo = ttk.Combobox(
            format_frame,
            textvariable=self.output_format_var,
            values=["PDF", "Word"],
            state="readonly",
            width=15
        )
        format_combo.pack(side='left', padx=(10, 0))
        
        # CSS样式选择
        self.css_var = tk.StringVar(value="github")
        css_frame = tk.Frame(options_frame, bg='#f0f0f0')
        css_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(css_frame, text="样式主题:", font=("SimHei", 10), bg='#f0f0f0').pack(side='left')
        css_combo = ttk.Combobox(
            css_frame, 
            textvariable=self.css_var,
            values=["github", "default", "minimal", "professional"],
            state="readonly",
            width=15
        )
        css_combo.pack(side='left', padx=(10, 0))
        
        # 页面设置
        page_frame = tk.Frame(options_frame, bg='#f0f0f0')
        page_frame.pack(fill='x', padx=10, pady=10)
        
        self.page_size_var = tk.StringVar(value="A4")
        tk.Label(page_frame, text="页面大小:", font=("SimHei", 10), bg='#f0f0f0').pack(side='left')
        page_combo = ttk.Combobox(
            page_frame,
            textvariable=self.page_size_var,
            values=["A4", "A3", "Letter"],
            state="readonly",
            width=15
        )
        page_combo.pack(side='left', padx=(10, 0))
        
        # 转换按钮
        convert_btn = tk.Button(
            self.root,
            text="开始转换",
            command=self.convert_file,
            bg='#2196F3',
            fg='white',
            font=("SimHei", 14, "bold"),
            pady=10,
            padx=30
        )
        convert_btn.pack(pady=30)
        
        # 进度条
        self.progress = ttk.Progressbar(
            self.root, 
            mode='indeterminate',
            length=400
        )
        self.progress.pack(pady=10)
        
        # 状态标签
        self.status_label = tk.Label(
            self.root,
            text="准备就绪",
            font=("SimHei", 10),
            bg='#f0f0f0',
            fg='#666666'
        )
        self.status_label.pack(pady=10)
        
        # 日志区域
        log_frame = tk.LabelFrame(
            self.root,
            text="转换日志",
            font=("SimHei", 10),
            bg='#f0f0f0'
        )
        log_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        self.log_text = tk.Text(
            log_frame,
            height=8,
            font=("Consolas", 9),
            bg='#1e1e1e',
            fg='#ffffff',
            insertbackground='white'
        )
        
        log_scrollbar = tk.Scrollbar(log_frame, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        self.log_text.pack(side="left", fill="both", expand=True)
        log_scrollbar.pack(side="right", fill="y")
        
    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="选择Markdown文件",
            filetypes=[
                ("Markdown files", "*.md"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.file_path_var.set(file_path)
            self.log_message(f"已选择文件: {os.path.basename(file_path)}")
    
    def log_message(self, message):
        """添加日志消息"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def update_status(self, message):
        """更新状态"""
        self.status_label.config(text=message)
        self.root.update_idletasks()
    
    def convert_file(self):
        """转换文件"""
        file_path = self.file_path_var.get().strip()
        
        if not file_path:
            messagebox.showerror("错误", "请先选择一个Markdown文件！")
            return
            
        if not os.path.exists(file_path):
            messagebox.showerror("错误", "所选文件不存在！")
            return
        
        # 在新线程中执行转换
        thread = threading.Thread(target=self._convert_thread, args=(file_path,))
        thread.daemon = True
        thread.start()
    
    def _convert_thread(self, file_path):
        """在线程中执行转换"""
        try:
            self.progress.start()
            self.update_status("正在转换...")
            self.log_message("开始转换过程...")
            
            # 设置输出路径
            file_dir = os.path.dirname(file_path)
            file_name = os.path.splitext(os.path.basename(file_path))[0]
            
            # 根据选择的格式设置扩展名
            output_format = self.output_format_var.get().lower()
            if output_format == "word":
                output_path = os.path.join(file_dir, f"{file_name}.docx")
            else:
                output_path = os.path.join(file_dir, f"{file_name}.pdf")
            
            self.log_message(f"输入文件: {file_path}")
            self.log_message(f"输出文件: {output_path}")
            self.log_message(f"输出格式: {output_format.upper()}")
            
            # 执行转换
            success = self.converter.convert(
                input_path=file_path,
                output_path=output_path,
                css_style=self.css_var.get(),
                page_size=self.page_size_var.get(),
                output_format=output_format,
                log_callback=self.log_message
            )
            
            if success:
                self.update_status("转换完成！")
                self.log_message("✓ 转换成功完成!")
                messagebox.showinfo("成功", f"{output_format.upper()}文件已保存到:\n{output_path}")
                
                # 询问是否打开文件夹
                if messagebox.askyesno("打开文件夹", "是否打开文件所在的文件夹？"):
                    os.startfile(file_dir)
            else:
                self.update_status("转换失败")
                self.log_message("✗ 转换失败!")
                messagebox.showerror("错误", "转换过程中出现错误，请查看日志获取详细信息。")
                
        except Exception as e:
            self.update_status("转换出错")
            self.log_message(f"✗ 错误: {str(e)}")
            messagebox.showerror("错误", f"转换过程中出现异常:\n{str(e)}")
        finally:
            self.progress.stop()

def main():
    root = tk.Tk()
    app = MD2PDFApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()