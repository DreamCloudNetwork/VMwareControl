import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading

class ServerManagementGUI:
    def __init__(self, root, connect_server, disconnect_server, get_vmids, get_vm_data, get_command, run_ssh_command, get_vmx_files, reg_vm):
        self.root = root
        self.root.title("服务器管理工具")
        self.root.geometry("1000x600")
        self.root.resizable(True, True)
        self.connect_server = connect_server
        self.disconnect_server = disconnect_server
        self.get_vmids = get_vmids
        self.get_vm_data = get_vm_data
        self.get_command = get_command
        self.run_ssh_command = run_ssh_command
        self.get_vmx_files = get_vmx_files
        self.reg_vm = reg_vm
        self.get_power_status = tk.BooleanVar()
        self.statusbar = tk.Label(root, text="就绪", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 连接状态
        self.connected = False
        
        # 创建主框架
        self.create_widgets()
        
    def create_widgets(self):
        # 上半部分：连接信息和运行配置
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill='x', padx=10, pady=10)
        
        # 左侧：连接信息
        self.create_connection_frame(top_frame)
        
        # 右侧：运行配置
        self.create_runtime_config_frame(top_frame)
        
        # 分隔线
        separator = ttk.Separator(self.root, orient='horizontal')
        separator.pack(fill='x', padx=10, pady=5)
        
        # 下半部分：选项卡
        self.create_notebook_frame()
        
    def create_connection_frame(self, parent):
        """创建连接信息输入框架"""
        conn_frame = ttk.LabelFrame(parent, text="连接信息", padding="10")
        conn_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        # 创建输入字段
        # 服务器地址
        ttk.Label(conn_frame, text="服务器地址:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.server_entry = ttk.Entry(conn_frame, width=20)
        self.server_entry.grid(row=0, column=1, padx=5, pady=5)
        self.server_entry.insert(0, "localhost")  # 默认值
        
        # 端口
        ttk.Label(conn_frame, text="端口:").grid(row=0, column=2, sticky='w', padx=5, pady=5)
        self.port_entry = ttk.Entry(conn_frame, width=10)
        self.port_entry.grid(row=0, column=3, padx=5, pady=5)
        self.port_entry.insert(0, "22")  # 默认值
        
        # 用户名
        ttk.Label(conn_frame, text="用户名:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.username_entry = ttk.Entry(conn_frame, width=20)
        self.username_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # 密码
        ttk.Label(conn_frame, text="密码:").grid(row=1, column=2, sticky='w', padx=5, pady=5)
        self.password_entry = ttk.Entry(conn_frame, width=20, show="*")
        self.password_entry.grid(row=1, column=3, padx=5, pady=5)
        
        # 连接按钮和状态
        button_frame = ttk.Frame(conn_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        self.connect_button = ttk.Button(button_frame, text="连接", command=self.toggle_connection)
        self.connect_button.pack(side='left', padx=5)
        
        self.status_label = ttk.Label(button_frame, text="未连接", foreground="red")
        self.status_label.pack(side='left', padx=20)
        
    def create_runtime_config_frame(self, parent):
        """创建运行配置框架"""
        config_frame = ttk.LabelFrame(parent, text="运行配置", padding="10")
        config_frame.pack(side='right', fill='y', padx=(5, 0))
        
        # 操作间隔延迟设置
        ttk.Label(config_frame, text="操作间隔(秒):").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.delay_entry = ttk.Entry(config_frame, width=10)
        self.delay_entry.grid(row=0, column=1, padx=5, pady=5)
        self.delay_entry.insert(0, "2")  # 默认2秒延迟
        
        # 添加说明文字
        help_label = ttk.Label(config_frame, text="批量操作时每台VM\n之间的等待时间", 
                              font=('Arial', 8), foreground="gray")
        #help_label.grid(row=1, column=0, columnspan=2, pady=(5, 0))

        tk.Checkbutton(config_frame,text="获取VM电源状态",variable=self.get_power_status).grid(row=1,column=0,sticky='w',padx=5,pady=5)

        # tk.Button(config_frame,command=lambda:print(self.get_vmx_files()),text="    ").grid()
        
    def create_notebook_frame(self):
        """创建选项卡框架"""
        # 主框架
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 创建选项卡控件
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # 第一个选项卡：管理
        self.create_management_tab()
        
        # 第二个选项卡：注册
        self.create_registration_tab()
        
        # 初始状态设为禁用
        self.set_notebook_state('disabled')
        
    def create_management_tab(self):
        """创建管理选项卡"""
        self.management_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.management_frame, text="管理")
        
        # 创建左右分栏
        # 左侧框架
        left_frame = ttk.LabelFrame(self.management_frame, text="数据列表", padding="5")
        left_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        
        # Treeview（支持多选）
        treeview_frame = ttk.Frame(left_frame)
        treeview_frame.pack(fill='both', expand=True)
        
        # 创建滚动条
        scrollbar = ttk.Scrollbar(treeview_frame)
        scrollbar.pack(side='right', fill='y')
        
        # 创建Treeview
        self.data_treeview = ttk.Treeview(
            treeview_frame,
            columns=('name', 'status', 'file', 'guest_os', 'version', 'annotation'),
            show='tree headings',
            selectmode='extended',  # 支持多选
            yscrollcommand=scrollbar.set
        )
        
        # 设置列标题和宽度
        self.data_treeview.heading('#0', text='VMID')
        self.data_treeview.heading('name', text='名称')
        self.data_treeview.heading('status', text="电源状态")
        self.data_treeview.heading('file', text='文件')
        self.data_treeview.heading('guest_os', text='客户机OS')
        self.data_treeview.heading('version', text='版本')
        self.data_treeview.heading('annotation', text='注释')
        
        # 设置列宽度
        self.data_treeview.column('#0', width=60, minwidth=50)
        self.data_treeview.column('name', width=120, minwidth=80)
        self.data_treeview.column('status', width=60, minwidth=50)
        self.data_treeview.column('file', width=200, minwidth=150)
        self.data_treeview.column('guest_os', width=100, minwidth=80)
        self.data_treeview.column('version', width=80, minwidth=60)
        self.data_treeview.column('annotation', width=150, minwidth=100)
        
        self.data_treeview.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.data_treeview.yview)
        
        # 获取数据按钮
        self.get_data_button = ttk.Button(left_frame, text="获取数据", command=self.get_data)
        self.get_data_button.pack(pady=5)
        
        # 右侧操作按钮框架
        right_frame = ttk.LabelFrame(self.management_frame, text="操作", padding="5")
        right_frame.pack(side='right', fill='y', padx=5, pady=5)
        
        # 操作按钮（可通过修改代码添加更多）
        self.create_operation_buttons(right_frame)
            
    def create_registration_tab(self):
        """创建注册选项卡"""
        self.registration_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.registration_frame, text="注册")
        
        """
        # 暂时留空，显示占位文字
        placeholder_label = ttk.Label(
            self.registration_frame, 
            text="注册功能待开发...",
            font=('Arial', 14),
            foreground="gray"
        )
        placeholder_label.pack(expand=True)
        """
        left_frame = ttk.LabelFrame(self.registration_frame, text="数据列表", padding="5")
        left_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)

        right_frame = ttk.LabelFrame(self.registration_frame, text="操作", padding="5")
        right_frame.pack(side='right', fill='y', padx=5, pady=5)

        self.vmx_file_list = tk.Listbox(left_frame,selectmode='extended')
        self.vmx_file_list.pack(side='left',fill='both',expand=True)

        def fill_vmx_file_list():
            if not self.connected:
                messagebox.showwarning("警告", "请先连接服务器")
                return
                
            # 在线程中执行VMX文件获取
            def fetch_vmx_files():
                try:
                    # 更新状态栏
                    self.root.after(0, lambda: self.statusbar.configure(text="正在获取VMX文件列表..."))
                    
                    # 清空现有列表
                    self.root.after(0, lambda: self.vmx_file_list.delete(0, tk.END))
                    
                    # 获取VMX文件列表
                    vmx_files = self.get_vmx_files()
                    
                    # 更新列表（线程安全）
                    def update_list():
                        for vmx_file in vmx_files:
                            self.vmx_file_list.insert(tk.END, vmx_file)
                        self.statusbar.configure(text="就绪")
                        messagebox.showinfo("成功", f"已获取 {len(vmx_files)} 个VMX文件")
                    
                    self.root.after(0, update_list)
                    
                except Exception as e:
                    # 错误处理
                    self.root.after(0, lambda: messagebox.showerror("错误", f"获取VMX文件失败: {str(e)}"))
                    self.root.after(0, lambda: self.statusbar.configure(text="就绪"))
            
            # 启动线程
            thread = threading.Thread(target=fetch_vmx_files, daemon=True)
            thread.start()
        
        self.get_vmx_button = ttk.Button(right_frame,text="获取数据",command=fill_vmx_file_list)
        self.get_vmx_button.pack(pady=5, padx=5, fill='x')

        def reg_vms():
            select_vmx_files = []
            for i in self.vmx_file_list.curselection():
                select_vmx_files.append(self.vmx_file_list.get(i))
            
            if not select_vmx_files:
                messagebox.showwarning("警告", "请先选择要注册的VMX文件")
                return
                
            # 在线程中执行注册操作
            def register_vms():
                try:
                    for i, vmx_file in enumerate(select_vmx_files, 1):
                        # 更新状态栏（线程安全）
                        self.root.after(0, lambda f=vmx_file, idx=i, total=len(select_vmx_files): 
                                       self.statusbar.configure(text=f"正在注册VM {f} ({idx}/{total})"))
                        
                        # 执行注册命令
                        self.reg_vm(vmx_file)
                        
                    # 注册完成，更新状态栏
                    self.root.after(0, lambda: self.statusbar.configure(text="就绪"))
                    self.root.after(0, lambda: messagebox.showinfo("成功", f"已成功注册 {len(select_vmx_files)} 个VM"))
                    
                except Exception as e:
                    # 错误处理
                    self.root.after(0, lambda: messagebox.showerror("错误", f"注册VM失败: {str(e)}"))
                    self.root.after(0, lambda: self.statusbar.configure(text="就绪"))
            
            # 启动线程
            thread = threading.Thread(target=register_vms, daemon=True)
            thread.start()

        self.reg_vm_button = ttk.Button(right_frame,text="注册",command=reg_vms)
        self.reg_vm_button.pack(pady=5,padx=5,fill='x')

        
    def toggle_connection(self):
        """切换连接状态"""
        if not self.connected:
            # 验证输入
            if not self.validate_connection_info():
                return
                
            # 连接过程
            self.connect_to_server()
        else:
            # 断开连接
            self.disconnect_from_server()
            
    def validate_connection_info(self):
        """验证连接信息"""
        if not self.server_entry.get().strip():
            messagebox.showerror("错误", "请输入服务器地址")
            return False
        if not self.port_entry.get().strip():
            messagebox.showerror("错误", "请输入端口")
            return False
        if not self.username_entry.get().strip():
            messagebox.showerror("错误", "请输入用户名")
            return False
        if not self.password_entry.get().strip():
            messagebox.showerror("错误", "请输入密码")
            return False
            
        try:
            port = int(self.port_entry.get())
            if port < 1 or port > 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("错误", "端口必须是1-65535之间的数字")
            return False
            
        # 验证延迟时间
        try:
            delay = float(self.delay_entry.get())
            if delay < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("错误", "操作间隔必须是大于等于0的数字")
            return False
            
        return True
        
    def connect_to_server(self):
        """连接到服务器"""
        # 在线程中执行连接操作
        def connect_thread():
            try:
                # 更新状态栏
                self.root.after(0, lambda: self.statusbar.configure(text="正在连接服务器..."))
                
                # 执行连接
                success = self.connect_server(self.server_entry.get(),self.port_entry.get(),self.username_entry.get(),self.password_entry.get())
                
                if success:
                    # 连接成功的UI更新
                    def on_success():
                        self.connected = True
                        self.connect_button.config(text="断开")
                        self.status_label.config(text="已连接", foreground="green")
                        
                        # 启用下半部分
                        self.set_notebook_state('normal')
                        
                        # 禁用连接信息输入（防止连接时修改）
                        self.set_connection_entries_state('disabled')
                        
                        self.statusbar.configure(text="就绪")
                        messagebox.showinfo("成功", "连接成功！")
                    
                    self.root.after(0, on_success)
                else:
                    # 连接失败的UI更新
                    self.root.after(0, lambda: self.statusbar.configure(text="就绪"))
                    self.root.after(0, lambda: messagebox.showerror("错误", "连接失败"))
                    
            except Exception as e:
                # 错误处理
                self.root.after(0, lambda: messagebox.showerror("错误", f"连接过程中发生错误: {str(e)}"))
                self.root.after(0, lambda: self.statusbar.configure(text="就绪"))
        
        # 启动连接线程
        thread = threading.Thread(target=connect_thread, daemon=True)
        thread.start()
        
    def disconnect_from_server(self):
        """断开服务器连接"""
        # 在线程中执行断开连接操作
        def disconnect_thread():
            try:
                # 更新状态栏
                self.root.after(0, lambda: self.statusbar.configure(text="正在断开连接..."))
                
                # 执行断开连接
                self.disconnect_server()
                
                # 更新UI（线程安全）
                def on_disconnect():
                    self.connected = False
                    self.connect_button.config(text="连接")
                    self.status_label.config(text="未连接", foreground="red")
                    
                    # 禁用下半部分
                    self.set_notebook_state('disabled')
                    
                    # 启用连接信息输入
                    self.set_connection_entries_state('normal')
                    
                    # 清空数据
                    for item in self.data_treeview.get_children():
                        self.data_treeview.delete(item)
                    self.vmx_file_list.delete(0, tk.END)
                    
                    self.statusbar.configure(text="就绪")
                    messagebox.showinfo("提示", "已断开连接")
                
                self.root.after(0, on_disconnect)
                
            except Exception as e:
                # 错误处理
                self.root.after(0, lambda: messagebox.showerror("错误", f"断开连接时发生错误: {str(e)}"))
                self.root.after(0, lambda: self.statusbar.configure(text="就绪"))
        
        # 启动断开连接线程
        thread = threading.Thread(target=disconnect_thread, daemon=True)
        thread.start()
        
    def set_connection_entries_state(self, state):
        """设置连接信息输入框状态"""
        self.server_entry.config(state=state)
        self.port_entry.config(state=state)
        self.username_entry.config(state=state)
        self.password_entry.config(state=state)
        
    def set_notebook_state(self, state):
        """设置选项卡状态"""
        if state == 'disabled':
            # 禁用所有子控件
            for child in self.management_frame.winfo_children():
                self.disable_widget_recursively(child)
            for child in self.registration_frame.winfo_children():
                self.disable_widget_recursively(child)
        else:
            # 启用所有子控件
            for child in self.management_frame.winfo_children():
                self.enable_widget_recursively(child)
            for child in self.registration_frame.winfo_children():
                self.enable_widget_recursively(child)
                
    def disable_widget_recursively(self, widget):
        """递归禁用控件"""
        try:
            widget.config(state='disabled')
        except:
            pass
        for child in widget.winfo_children():
            self.disable_widget_recursively(child)
            
    def enable_widget_recursively(self, widget):
        """递归启用控件"""
        try:
            widget.config(state='normal')
        except:
            pass
        for child in widget.winfo_children():
            self.enable_widget_recursively(child)
            
    def get_data(self):
        """获取数据并填充到Treeview"""
        if not self.connected:
            messagebox.showwarning("警告", "请先连接服务器")
            return
            
        # 在线程中执行数据获取
        def fetch_data():
            try:
                # 更新状态栏 - 第一步：获取VM列表
                self.root.after(0, lambda: self.statusbar.configure(text="正在获取VM列表..."))
                
                # 清空现有数据
                self.root.after(0, lambda: [self.data_treeview.delete(item) for item in self.data_treeview.get_children()])
                
                # 获取详细VM数据
                self.root.after(0, lambda: self.statusbar.configure(text="正在获取VM详细信息..."))
                data = self.get_vm_data()
                
                # 如果启用了电源状态获取，显示更详细的进度
                if hasattr(self, 'get_power_status') and self.get_power_status.get():
                    self.root.after(0, lambda: self.statusbar.configure(text=f"正在获取VM电源状态... (共{len(data)}台)"))
                
                # 添加数据到Treeview（线程安全）
                def update_treeview():
                    for i, row in enumerate(data, 1):
                        vmid, name, status, file_path, guest_os, version, annotation = row
                        self.data_treeview.insert('', 'end', text=str(vmid), values=(name, status, file_path, guest_os, version, annotation))
                        # 如果数据较多，显示添加进度
                        if len(data) > 10 and i % 5 == 0:
                            self.root.after(0, lambda idx=i, total=len(data): 
                                           self.statusbar.configure(text=f"正在加载数据... ({idx}/{total})"))
                    
                    messagebox.showinfo("成功", f"已获取 {len(data)} 条数据")
                    self.statusbar.configure(text="就绪")
                    
                self.root.after(0, update_treeview)
                
            except Exception as e:
                # 错误处理
                self.root.after(0, lambda: messagebox.showerror("错误", f"获取数据失败: {str(e)}"))
                self.root.after(0, lambda: self.statusbar.configure(text="就绪"))
        
        # 启动线程
        thread = threading.Thread(target=fetch_data, daemon=True)
        thread.start()
        
    def get_selected_items(self):
        """获取选中的Treeview项的VMID"""
        selection = self.data_treeview.selection()
        selected_items = [self.data_treeview.item(item)['text'] for item in selection]
        return selected_items
        
    def get_delay_time(self):
        """获取设置的延迟时间"""
        try:
            delay = float(self.delay_entry.get())
            return max(0, delay)  # 确保延迟时间不为负数
        except ValueError:
            return 2.0  # 默认2秒延迟
        
    def select_all_data(self):
        select = []
        for item in self.data_treeview.get_children():
            select.append(item)
        self.data_treeview.selection_set(select)
        
    def execute_vm_operations_thread(self, operation_type_cn, operation_type_en, selected_vms, delay_time):
        """在单独线程中执行VM操作"""
        def run_operations():
            try:
                for i, vm in enumerate(selected_vms, 1):
                    # 更新状态栏（线程安全）
                    self.root.after(0, lambda v=vm, idx=i, total=len(selected_vms), op=operation_type_cn: 
                                   self.statusbar.configure(text=f"正在{op}VM{v} {idx}/{total}"))
                    
                    # 执行SSH命令
                    self.run_ssh_command(self.get_command(vm, operation_type_en))
                    
                    # 如果不是最后一台VM，则等待延迟时间
                    if i < len(selected_vms):
                        time.sleep(delay_time)
                        
                # 操作完成，更新状态栏
                self.root.after(0, lambda: self.statusbar.configure(text="就绪"))
                
            except Exception as e:
                # 错误处理
                self.root.after(0, lambda: messagebox.showerror("错误", f"操作执行失败: {str(e)}"))
                self.root.after(0, lambda: self.statusbar.configure(text="就绪"))
        
        # 启动线程
        thread = threading.Thread(target=run_operations, daemon=True)
        thread.start()
    
    def create_operation_buttons(self, parent):
        """创建操作按钮"""
        # 这里可以添加各种操作按钮
        operations = [
            ("刷新", self.refresh_data),
            ("全选", self.select_all_data),
            ("开机", self.start_vm),
            ("关机", self.poweroff_vm),
            ("重启", self.restart_vm),
        ]
        
        for text, command in operations:
            button = ttk.Button(parent, text=text, command=command, width=15)
            button.pack(pady=5, padx=5, fill='x')
    
    # 操作按钮的回调函数
    def start_vm(self):
        selected_vms = self.get_selected_items()
        if not selected_vms:
            messagebox.showwarning("警告", "请先选择要操作的VM")
            return
            
        delay_time = self.get_delay_time()
        self.execute_vm_operations_thread("启动", "start", selected_vms, delay_time)
        
    def poweroff_vm(self):
        selected_vms = self.get_selected_items()
        if not selected_vms:
            messagebox.showwarning("警告", "请先选择要操作的VM")
            return
            
        delay_time = self.get_delay_time()
        self.execute_vm_operations_thread("关闭", "poweroff", selected_vms, delay_time)
        
    def restart_vm(self):
        selected_vms = self.get_selected_items()
        if not selected_vms:
            messagebox.showwarning("警告", "请先选择要操作的VM")
            return
            
        delay_time = self.get_delay_time()
        self.execute_vm_operations_thread("重启", "restart", selected_vms, delay_time)

            
    def refresh_data(self):
        """刷新数据"""
        self.get_data()
    
    """
    def view_details(self):

        selected = self.get_selected_items()
        if not selected:
            messagebox.showwarning("警告", "请先选择要查看的项目")
            return
        messagebox.showinfo("详情", f"选中项目：\n" + "\n".join(selected))
        
    def edit_item(self):

        selected = self.get_selected_items()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的项目")
            return
        if len(selected) > 1:
            messagebox.showwarning("警告", "编辑操作只能选择一个项目")
            return
        messagebox.showinfo("编辑", f"正在编辑：{selected[0]}")
        
    def delete_item(self):

        selected = self.get_selected_items()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的项目")
            return
        
        if messagebox.askyesno("确认", f"确定要删除选中的 {len(selected)} 个项目吗？"):
            # 从后往前删除，避免索引变化
            selection = self.data_listbox.curselection()
            for i in reversed(selection):
                self.data_listbox.delete(i)
            messagebox.showinfo("成功", "删除完成")
    def export_data(self):

        if self.data_listbox.size() == 0:
            messagebox.showwarning("警告", "没有数据可导出")
            return
        messagebox.showinfo("导出", "数据导出功能待实现")
    """

# 使用示例
def main():
    root = tk.Tk()
    app = ServerManagementGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()