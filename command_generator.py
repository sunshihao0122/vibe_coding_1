#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
命令行生成器和SecureCRT脚本生成器
作者: AI Assistant
版本: 1.0
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import re
import os
from datetime import datetime


class CommandGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("命令行生成器 & SecureCRT脚本生成器 v1.0")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        # 设置主题样式
        style = ttk.Style()
        style.theme_use('clam')
        
        self.setup_ui()
        
    def setup_ui(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # 创建选项卡
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 功能1：命令行生成器
        self.create_command_generator_tab(notebook)
        
        # 功能2：SecureCRT脚本生成器
        self.create_securecrt_tab(notebook)
        
        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
    def create_command_generator_tab(self, notebook):
        # 命令生成器标签页
        cmd_frame = ttk.Frame(notebook, padding="10")
        notebook.add(cmd_frame, text="命令行生成器")
        
        # 配置网格
        cmd_frame.columnconfigure(1, weight=1)
        cmd_frame.rowconfigure(6, weight=1)
        
        # 命令模板输入（多行支持）
        ttk.Label(cmd_frame, text="命令模板 (支持多行):").grid(row=0, column=0, sticky=(tk.W, tk.N), pady=(0, 5))
        
        template_frame = ttk.Frame(cmd_frame)
        template_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 5))
        template_frame.columnconfigure(0, weight=1)
        template_frame.rowconfigure(0, weight=1)
        
        self.template_text = scrolledtext.ScrolledText(template_frame, wrap=tk.WORD, height=6, width=80)
        self.template_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.template_text.insert('1.0', "ip nat-sa add 12.9.17.4 l4-port 3670 l4-type 2 new-ip 192.168.1.4 new-l4-port 7792\nnexthop add ipuc 106 ifid 100 gport 12 macda 0000.0a08.0006")
        
        # 绑定模板内容变化事件（只在内容真正变化时触发）
        self.template_text.bind('<KeyRelease>', self.on_template_change)
        # 移除点击事件绑定，避免点击就刷新
        # self.template_text.bind('<Button-1>', self.on_template_change)
        
        # 递增参数配置框架
        param_frame = ttk.LabelFrame(cmd_frame, text="递增参数配置", padding="5")
        param_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 5))
        param_frame.columnconfigure(1, weight=1)
        
        # 逐行参数配置区域
        self.per_line_param_frame = ttk.LabelFrame(param_frame, text="逐行参数配置（每行独立配置4个参数）", padding="5")
        self.per_line_param_frame.grid(row=0, column=0, columnspan=6, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))
        self.per_line_param_canvas = tk.Canvas(self.per_line_param_frame, height=200)
        self.per_line_param_scrollbar = ttk.Scrollbar(self.per_line_param_frame, orient="vertical", command=self.per_line_param_canvas.yview)
        self.per_line_param_canvas.configure(yscrollcommand=self.per_line_param_scrollbar.set)
        
        self.per_line_param_inner_frame = ttk.Frame(self.per_line_param_canvas)
        self.per_line_param_canvas.create_window((0, 0), window=self.per_line_param_inner_frame, anchor="nw")
        
        # 初始化逐行参数配置
        self.per_line_param_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.per_line_param_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 存储逐行参数控件
        self.line_param_widgets = []
        
        # 初始化时更新逐行参数配置
        self.update_per_line_params()
        
        # 总数设置和选项
        settings_frame = ttk.Frame(cmd_frame)
        settings_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 5))
        
        ttk.Label(settings_frame, text="生成总数:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.count_entry = tk.Entry(settings_frame, width=15)
        self.count_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        self.count_entry.insert(0, "1024")
        
        # 多行选项
        self.add_batch_separator_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="添加批次分隔符", variable=self.add_batch_separator_var).grid(row=0, column=2, sticky=tk.W, padx=(0, 20))
        
        self.multiline_mode_var = tk.StringVar(value="batch")
        ttk.Label(settings_frame, text="多行模式:").grid(row=0, column=3, sticky=tk.W, padx=(0, 5))
        mode_frame = ttk.Frame(settings_frame)
        mode_frame.grid(row=0, column=4, sticky=tk.W)
        ttk.Radiobutton(mode_frame, text="批次递增", variable=self.multiline_mode_var, value="batch").pack(side=tk.LEFT, padx=(0, 5))
        ttk.Radiobutton(mode_frame, text="逐行递增", variable=self.multiline_mode_var, value="line").pack(side=tk.LEFT)
        
        # 按钮框架
        btn_frame = ttk.Frame(cmd_frame)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=(10, 5))
        
        ttk.Button(btn_frame, text="生成命令", command=self.generate_commands).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btn_frame, text="清空结果", command=self.clear_commands).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btn_frame, text="保存到文件", command=self.save_commands).pack(side=tk.LEFT)
        
        # 结果显示区域
        ttk.Label(cmd_frame, text="生成结果:").grid(row=4, column=0, sticky=tk.W, pady=(10, 5))
        
        # 创建文本框和滚动条
        result_frame = ttk.Frame(cmd_frame)
        result_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, wrap=tk.WORD, height=15)
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    def create_securecrt_tab(self, notebook):
        # SecureCRT脚本生成器标签页
        crt_frame = ttk.Frame(notebook, padding="10")
        notebook.add(crt_frame, text="SecureCRT脚本生成器")
        
        # 配置网格
        crt_frame.columnconfigure(1, weight=1)
        crt_frame.rowconfigure(6, weight=1)
        
        # 命令输入区域
        ttk.Label(crt_frame, text="命令列表 (每行一个命令):").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        cmd_input_frame = ttk.Frame(crt_frame)
        cmd_input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        cmd_input_frame.columnconfigure(0, weight=1)
        cmd_input_frame.rowconfigure(0, weight=1)
        
        self.crt_commands_text = scrolledtext.ScrolledText(cmd_input_frame, wrap=tk.WORD, height=8)
        self.crt_commands_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 参数配置框架
        config_frame = ttk.LabelFrame(crt_frame, text="脚本参数配置", padding="5")
        config_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        config_frame.columnconfigure(1, weight=1)
        
        # 脚本类型选择
        script_type_frame = ttk.LabelFrame(config_frame, text="脚本类型", padding="5")
        script_type_frame.grid(row=0, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.script_type_var = tk.StringVar(value="normal")
        ttk.Radiobutton(script_type_frame, text="普通脚本（执行一次）", variable=self.script_type_var, value="normal").pack(side=tk.LEFT, padx=(0, 20))
        ttk.Radiobutton(script_type_frame, text="循环脚本（无限重复）", variable=self.script_type_var, value="loop").pack(side=tk.LEFT)
        
        # 等待时间
        ttk.Label(config_frame, text="命令间等待时间(毫秒):").grid(row=1, column=0, sticky=tk.W, padx=(0, 5))
        self.wait_time_entry = tk.Entry(config_frame, width=10)
        self.wait_time_entry.grid(row=1, column=1, sticky=tk.W, padx=(0, 20))
        self.wait_time_entry.insert(0, "500")
        
        # 超时时间
        ttk.Label(config_frame, text="命令超时时间(秒):").grid(row=1, column=2, sticky=tk.W, padx=(0, 5))
        self.timeout_entry = tk.Entry(config_frame, width=10)
        self.timeout_entry.grid(row=1, column=3, sticky=tk.W, padx=(0, 20))
        self.timeout_entry.insert(0, "30")
        
        # 提示符
        ttk.Label(config_frame, text="命令提示符:").grid(row=2, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        self.prompt_entry = tk.Entry(config_frame, width=20)
        self.prompt_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(0, 20), pady=(5, 0))
        self.prompt_entry.insert(0, "#")
        
        # 日志选项
        self.enable_log_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(config_frame, text="启用日志记录", variable=self.enable_log_var).grid(row=2, column=2, sticky=tk.W, pady=(5, 0))
        
        # 按钮框架
        crt_btn_frame = ttk.Frame(crt_frame)
        crt_btn_frame.grid(row=3, column=0, columnspan=3, pady=(10, 5))
        
        ttk.Button(crt_btn_frame, text="生成脚本", command=self.generate_crt_script).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(crt_btn_frame, text="清空脚本", command=self.clear_crt_script).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(crt_btn_frame, text="保存脚本", command=self.save_crt_script).pack(side=tk.LEFT)
        
        # 脚本结果显示区域
        ttk.Label(crt_frame, text="生成的Python脚本:").grid(row=4, column=0, sticky=tk.W, pady=(10, 5))
        
        script_result_frame = ttk.Frame(crt_frame)
        script_result_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        script_result_frame.columnconfigure(0, weight=1)
        script_result_frame.rowconfigure(0, weight=1)
        
        self.crt_script_text = scrolledtext.ScrolledText(script_result_frame, wrap=tk.WORD, height=15)
        self.crt_script_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    def generate_commands(self):
        """生成命令行列表（使用逐行参数模式）"""
        try:
            template_content = self.template_text.get('1.0', tk.END).strip()
            if not template_content:
                messagebox.showerror("错误", "请输入命令模板")
                return
            
            # 分解为多行模板
            template_lines = [line.strip() for line in template_content.split('\n') if line.strip()]
            if not template_lines:
                messagebox.showerror("错误", "没有有效的命令模板")
                return
                
            count = int(self.count_entry.get())
            if count <= 0:
                messagebox.showerror("错误", "生成总数必须大于0")
                return
            
            # 使用逐行参数模式
            result = self._generate_with_per_line_params(template_lines, count)
            
            if result:
                # 显示结果
                self.result_text.delete('1.0', tk.END)
                self.result_text.insert('1.0', result)
                
                total_commands = len(template_lines) * count
                self.status_var.set(f"成功生成 {total_commands} 条命令（逐行参数模式）")
            
        except ValueError as e:
            messagebox.showerror("错误", f"参数错误：{str(e)}")
        except Exception as e:
            messagebox.showerror("错误", f"生成命令时发生错误：{str(e)}")
    
    def _generate_with_per_line_params(self, template_lines, count):
        """使用逐行参数生成命令"""
        # 检查逐行参数是否已配置
        if not hasattr(self, 'line_param_widgets') or len(self.line_param_widgets) != len(template_lines):
            messagebox.showerror("错误", "请先配置每行的参数")
            return None
        
        # 获取选项
        add_separator = self.add_batch_separator_var.get()
        multiline_mode = self.multiline_mode_var.get()
        
        all_commands = []
        
        if multiline_mode == "batch":
            # 批次递增模式
            for i in range(count):
                batch_commands = []
                
                for line_idx, template_line in enumerate(template_lines):
                    current_cmd = self._process_line_with_params(template_line, i, line_idx)
                    batch_commands.append(current_cmd)
                
                if add_separator and i > 0:
                    all_commands.append("")
                    all_commands.append(f"# === 批次 {i + 1} 开始 ===")
                elif add_separator and i == 0:
                    all_commands.append(f"# === 批次 {i + 1} 开始 ===")
                
                all_commands.extend(batch_commands)
                
                if add_separator:
                    all_commands.append(f"# === 批次 {i + 1} 结束 ===")
        else:
            # 逐行递增模式
            for line_idx, template_line in enumerate(template_lines):
                if add_separator:
                    all_commands.append(f"# --- 模板行 {line_idx + 1} 递增系列 ---")
                
                for i in range(count):
                    current_cmd = self._process_line_with_params(template_line, i, line_idx)
                    all_commands.append(current_cmd)
                
                if add_separator and line_idx < len(template_lines) - 1:
                    all_commands.append("")
        
        return '\n'.join(all_commands)
    
    def _process_line_with_params(self, template_line, increment_index, line_index):
        """使用指定行的参数处理命令"""
        current_cmd = template_line
        errors = []
        
        # 获取该行的参数配置
        if line_index < len(self.line_param_widgets):
            line_params = self.line_param_widgets[line_index]
            
            # 处理该行的4个参数
            for param_config in line_params:
                param_name = param_config['param'].get().strip()
                param_start = param_config['start'].get().strip()
                
                # 检查是否启用随机模式
                is_random = param_config['random_var'].get()
                
                if param_name and param_start:
                    try:
                        if is_random:
                            # 随机模式
                            new_value = self._generate_random_value(param_start)
                        else:
                            # 递增模式
                            # 获取步长值
                            try:
                                param_step = int(param_config['step_entry'].get().strip()) if param_config['step_entry'].get().strip() else 1
                            except ValueError:
                                param_step = 1  # 如果步长不是数字，默认为1
                            
                            # 计算新值
                            if self.is_numeric(param_start):
                                new_value = str(int(param_start) + increment_index * param_step)
                            elif self.is_mac_address(param_start):
                                new_value = self.increment_mac_address(param_start, increment_index * param_step)
                            elif self.is_ip_address(param_start):
                                new_value = self.increment_ip_address(param_start, increment_index * param_step)
                            else:
                                new_value = self.increment_generic(param_start, increment_index * param_step)
                        
                        # 替换参数（使用更精确的替换方式，避免部分匹配）
                        if param_name in current_cmd:
                            # 使用正则表达式进行精确匹配，避免部分替换
                            import re
                            # 确保只替换完整的匹配，而不是字符串的一部分
                            if self.is_numeric(param_name):
                                # 对于数字，使用单词边界\b确保完整匹配
                                pattern = r'\b' + re.escape(param_name) + r'\b'
                                current_cmd = re.sub(pattern, new_value, current_cmd)
                            elif '.' in param_name and (self.is_ip_address(param_name) or self.is_mac_address(param_name)):
                                # 对于IP和MAC地址，直接替换（通常不会有部分匹配问题）
                                current_cmd = current_cmd.replace(param_name, new_value)
                            else:
                                # 对于其他类型，使用精确匹配
                                current_cmd = current_cmd.replace(param_name, new_value)
                        
                    except Exception as e:
                        errors.append(f"参数 '{param_name}' 处理错误: {str(e)}")
        
        # 如果有错误，在命令后添加注释
        if errors:
            error_comment = "  # " + "; ".join(errors)
            current_cmd += error_comment
        
        return current_cmd

    def _generate_random_value(self, base_value):
        """根据基础值生成随机值（完全随机化）"""
        import random
        
        try:
            if self.is_numeric(base_value):
                # 数字完全随机生成：1-65535范围内
                return str(random.randint(1, 65535))
                
            elif self.is_ip_address(base_value):
                # IP地址完全随机生成：所有字段都随机化
                # 避免特殊地址范围：0.x.x.x, 127.x.x.x, 224-255.x.x.x
                valid_ranges = [
                    (1, 126),    # A类地址
                    (128, 191),  # B类地址  
                    (192, 223)   # C类地址
                ]
                range_choice = random.choice(valid_ranges)
                first_octet = random.randint(range_choice[0], range_choice[1])
                
                return f"{first_octet}.{random.randint(1, 254)}.{random.randint(1, 254)}.{random.randint(1, 254)}"
                
            elif self.is_mac_address(base_value):
                # MAC地址完全随机生成
                if '.' in base_value:  # Cisco格式
                    # 生成完全随机的MAC地址，但保持单播地址格式
                    part1 = random.randint(0x0000, 0xFFFE) & 0xFFFE  # 确保最后一位为0（单播）
                    part2 = random.randint(0x0000, 0xFFFF)
                    part3 = random.randint(0x0000, 0xFFFF)
                    return f"{part1:04x}.{part2:04x}.{part3:04x}"
                elif ':' in base_value:  # 标准格式
                    # 生成完全随机的MAC地址
                    mac_bytes = []
                    for i in range(6):
                        if i == 0:
                            # 第一个字节确保是单播地址
                            mac_bytes.append(random.randint(0x00, 0xFE) & 0xFE)
                        else:
                            mac_bytes.append(random.randint(0x00, 0xFF))
                    return ':'.join([f"{b:02x}" for b in mac_bytes])
                    
            else:
                # 通用字符串随机化：完全替换其中的数字
                import re
                def random_replace(match):
                    # 生成与原数字相同位数的随机数字
                    original_length = len(match.group())
                    min_val = 10**(original_length-1) if original_length > 1 else 1
                    max_val = 10**original_length - 1
                    return str(random.randint(min_val, max_val))
                
                result = re.sub(r'\d+', random_replace, base_value)
                return result if result != base_value else f"{base_value}_{random.randint(1, 999)}"
                
        except Exception as e:
            # 如果随机生成失败，生成一个简单的随机数字
            print(f"随机值生成错误: {str(e)}")
            return f"{base_value}_{random.randint(1, 999)}"
        
        return base_value
    
    def _show_param_type_hint(self, entry_widget):
        """显示参数类型提示"""
        try:
            value = entry_widget.get().strip()
            if not value:
                return
                
            # 检测参数类型
            param_type = "未知类型"
            color = "black"
            
            if self.is_ip_address(value):
                param_type = "IP地址"
                color = "blue"
            elif self.is_mac_address(value):
                if '.' in value:
                    param_type = "MAC地址 (Cisco格式)"
                else:
                    param_type = "MAC地址 (标准格式)"
                color = "green"
            elif self.is_numeric(value):
                param_type = "数字"
                color = "orange"
            else:
                param_type = "字符串"
                color = "gray"
            
            # 更新状态栏显示类型信息
            self.status_var.set(f"检测到参数类型: {param_type} - {value}")
            
        except Exception as e:
            pass  # 静默处理错误
    
    def on_template_change(self, event=None):
        """模板内容变化事件处理（优化：只在内容真正变化时才刷新）"""
        # 获取当前模板内容
        current_content = self.template_text.get('1.0', tk.END).strip()
        
        # 检查内容是否真正发生了变化
        if not hasattr(self, '_last_template_content'):
            self._last_template_content = current_content
        
        if current_content == self._last_template_content:
            return  # 内容没有变化，不需要刷新
        
        # 更新最后一次的内容
        self._last_template_content = current_content
        
        # 延迟更新，避免频繁触发。增加延迟时间到800ms
        if hasattr(self, '_update_timer'):
            self.root.after_cancel(self._update_timer)
        self._update_timer = self.root.after(800, self.update_per_line_params)
    
    def validate_parameters(self, param1, param1_start, param1_step, param2, param2_start, param2_step, count):
        """验证递增参数的有效性"""
        errors = []
        warnings = []
        
        # 获取模板内容用于参数检查
        template_content = self.template_text.get('1.0', tk.END).strip()
        
        # 验证参数1
        if param1 and param1_start:
            # 检查参数是否在模板中
            if param1 not in template_content:
                # 尝试查找相似的参数
                similar_params = self._find_similar_parameters(param1, template_content)
                if similar_params:
                    warnings.append(f"参数1 '{param1}' 在模板中未找到。可能的参数: {', '.join(similar_params)}")
                else:
                    warnings.append(f"参数1 '{param1}' 在模板中未找到")
            
            if self.is_numeric(param1_start):
                try:
                    start_val = int(param1_start)
                    end_val = start_val + (count - 1) * param1_step
                    if end_val < 0:
                        errors.append(f"参数1递增后为负数: {start_val} + {(count-1) * param1_step} = {end_val}")
                    elif end_val > 65535:  # 常见端口范围
                        warnings.append(f"参数1递增后超出常见范围: {end_val} > 65535")
                except ValueError:
                    errors.append(f"参数1起始值不是有效数字: {param1_start}")
            
            elif self.is_ip_address(param1_start):
                try:
                    # 测试最大递增值
                    test_result = self.increment_ip_address(param1_start, (count - 1) * param1_step)
                    if test_result == param1_start:  # 返回原值表示出错
                        errors.append(f"参数1 IP地址递增将超出有效范围")
                except Exception:
                    errors.append(f"参数1 IP地址格式错误: {param1_start}")
            
            elif self.is_mac_address(param1_start):
                try:
                    # 测试最大递增值
                    test_result = self.increment_mac_address(param1_start, (count - 1) * param1_step)
                    if test_result == param1_start:  # 返回原值表示出错
                        errors.append(f"参数1 MAC地址递增将超出有效范围")
                except Exception:
                    errors.append(f"参数1 MAC地址格式错误: {param1_start}")
        
        # 验证参数2
        if param2 and param2_start and param2 != param1:
            # 检查参数是否在模板中
            if param2 not in template_content:
                # 尝试查找相似的参数
                similar_params = self._find_similar_parameters(param2, template_content)
                if similar_params:
                    warnings.append(f"参数2 '{param2}' 在模板中未找到。可能的参数: {', '.join(similar_params)}")
                else:
                    warnings.append(f"参数2 '{param2}' 在模板中未找到")
            
            if self.is_numeric(param2_start):
                try:
                    start_val = int(param2_start)
                    end_val = start_val + (count - 1) * param2_step
                    if end_val < 0:
                        errors.append(f"参数2递增后为负数: {start_val} + {(count-1) * param2_step} = {end_val}")
                    elif end_val > 65535:
                        warnings.append(f"参数2递增后超出常见范围: {end_val} > 65535")
                except ValueError:
                    errors.append(f"参数2起始值不是有效数字: {param2_start}")
            
            elif self.is_ip_address(param2_start):
                try:
                    test_result = self.increment_ip_address(param2_start, (count - 1) * param2_step)
                    if test_result == param2_start:
                        errors.append(f"参数2 IP地址递增将超出有效范围")
                except Exception:
                    errors.append(f"参数2 IP地址格式错误: {param2_start}")
            
            elif self.is_mac_address(param2_start):
                try:
                    test_result = self.increment_mac_address(param2_start, (count - 1) * param2_step)
                    if test_result == param2_start:
                        errors.append(f"参数2 MAC地址递增将超出有效范围")
                except Exception:
                    errors.append(f"参数2 MAC地址格式错误: {param2_start}")
        
        # 检查参数是否重复
        if param1 and param2 and param1 == param2:
            warnings.append(f"参数1和参数2相同，可能会发生重复替换: {param1}")
        
        return errors, warnings
    
    def _find_similar_parameters(self, target_param, template_content):
        """在模板中查找相似的参数"""
        similar_params = []
        
        # 如果是MAC地址，查找其他MAC地址格式
        if self.is_mac_address(target_param):
            # 查找所有MAC地址模式
            mac_patterns = [
                r'[0-9a-fA-F]{4}\.[0-9a-fA-F]{4}\.[0-9a-fA-F]{4}',
                r'[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}'
            ]
            for pattern in mac_patterns:
                matches = re.findall(pattern, template_content)
                similar_params.extend(matches)
        
        # 如果是IP地址，查找其他IP地址
        elif self.is_ip_address(target_param):
            ip_pattern = r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'
            matches = re.findall(ip_pattern, template_content)
            similar_params.extend(matches)
        
        # 如果是数字，查找相似的数字
        elif self.is_numeric(target_param):
            # 查承相似长度的数字
            target_len = len(target_param)
            number_pattern = r'\b\d{' + str(max(1, target_len-1)) + ',' + str(target_len+2) + '}\b'
            matches = re.findall(number_pattern, template_content)
            similar_params.extend(matches)
        
        # 移除重复和目标参数本身
        similar_params = list(set(similar_params))
        if target_param in similar_params:
            similar_params.remove(target_param)
        
        return similar_params[:5]  # 最多迕5个建议
    
    def on_param_mode_change(self):
        """参数模式切换事件"""
        mode = self.param_mode_var.get()
        if mode == "global":
            # 显示全局参数，隐藏逐行参数
            self.global_param_frame.grid()
            self.per_line_param_frame.grid_remove()
        else:
            # 显示逐行参数，隐藏全局参数
            self.global_param_frame.grid_remove()
            self.per_line_param_frame.grid(row=1, column=0, columnspan=6, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))
            self.per_line_param_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            self.per_line_param_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            # 更新逐行参数配置
            self.update_per_line_params()
    
    def update_per_line_params(self):
        """根据模板内容更新逐行参数配置"""
        # 清空旧的控件
        for widget in self.per_line_param_inner_frame.winfo_children():
            widget.destroy()
        self.line_param_widgets.clear()
        
        # 获取模板内容
        template_content = self.template_text.get('1.0', tk.END).strip()
        if not template_content:
            return
        
        template_lines = [line.strip() for line in template_content.split('\n') if line.strip()]
        
        # 为每行创建参数配置
        for i, line in enumerate(template_lines):
            # 显示完整的命令内容，不截断
            line_frame = ttk.LabelFrame(self.per_line_param_inner_frame, text=f"第 {i+1} 行: {line}", padding="5")
            line_frame.grid(row=i, column=0, sticky=(tk.W, tk.E), pady=(0, 5), padx=(0, 5))
            line_frame.columnconfigure(0, weight=1)
            
            # 创建参数表格的表头
            headers_frame = ttk.Frame(line_frame)
            headers_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
            
            # 配置表头框架的列权重
            for col in range(8):
                headers_frame.columnconfigure(col, weight=1, minsize=80)
            
            # 表头标签 - 两行布局
            ttk.Label(headers_frame, text="参数名称", font=('', 8, 'bold'), anchor='center').grid(row=0, column=0, padx=2, sticky=(tk.W, tk.E))
            ttk.Label(headers_frame, text="起始值", font=('', 8, 'bold'), anchor='center').grid(row=0, column=1, padx=2, sticky=(tk.W, tk.E))
            ttk.Label(headers_frame, text="步长", font=('', 8, 'bold'), anchor='center').grid(row=0, column=2, padx=2, sticky=(tk.W, tk.E))
            ttk.Label(headers_frame, text="随机", font=('', 8, 'bold'), anchor='center').grid(row=0, column=3, padx=2, sticky=(tk.W, tk.E))
            
            ttk.Label(headers_frame, text="参数名称", font=('', 8, 'bold'), anchor='center').grid(row=0, column=4, padx=2, sticky=(tk.W, tk.E))
            ttk.Label(headers_frame, text="起始值", font=('', 8, 'bold'), anchor='center').grid(row=0, column=5, padx=2, sticky=(tk.W, tk.E))
            ttk.Label(headers_frame, text="步长", font=('', 8, 'bold'), anchor='center').grid(row=0, column=6, padx=2, sticky=(tk.W, tk.E))
            ttk.Label(headers_frame, text="随机", font=('', 8, 'bold'), anchor='center').grid(row=0, column=7, padx=2, sticky=(tk.W, tk.E))
            
            # 为该行创建4个参数配置
            line_params = []
            suggested_params = self._extract_parameters_from_line(line)
            
            # 创建参数配置网格
            params_frame = ttk.Frame(line_frame)
            params_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
            
            # 配置参数框架的列权重
            for col in range(8):
                params_frame.columnconfigure(col, weight=1, minsize=80)
            
            for j in range(4):
                # 计算位置：前两个参数在上行，后两个在下行
                param_row = j // 2
                param_col_offset = (j % 2) * 4  # 每组参数占4列（名称、起始值、步长、随机）
                
                # 参数名称输入框（添加事件监听）
                param_entry = tk.Entry(params_frame, width=10, justify='center')
                param_entry.grid(
                    row=param_row, column=param_col_offset, sticky=(tk.W, tk.E), padx=2, pady=2
                )
                
                # 起始值输入框（添加事件监听）
                start_entry = tk.Entry(params_frame, width=10, justify='center')
                start_entry.grid(
                    row=param_row, column=param_col_offset+1, sticky=(tk.W, tk.E), padx=2, pady=2
                )
                
                # 绑定事件监听，优化：只在失去焦点时显示参数类型
                def on_param_change(event, entry=start_entry):
                    self._show_param_type_hint(entry)
                
                # 只绑定失去焦点事件，避免输入过程中频繁触发
                param_entry.bind('<FocusOut>', on_param_change)
                start_entry.bind('<FocusOut>', on_param_change)
                # 移除KeyRelease事件，避免输入过程中频繁刷新
                # start_entry.bind('<KeyRelease>', on_param_change)
                
                # 步长输入框
                step_entry = tk.Entry(params_frame, width=6, justify='center')
                step_entry.grid(
                    row=param_row, column=param_col_offset+2, sticky=(tk.W, tk.E), padx=2, pady=2
                )
                step_entry.insert(0, "1")  # 默认步长为1
                
                # 随机复选框
                random_var = tk.BooleanVar()
                random_check = ttk.Checkbutton(params_frame, variable=random_var)
                random_check.grid(
                    row=param_row, column=param_col_offset+3, sticky=tk.W+tk.E, padx=2, pady=2
                )
                
                # 参数名称和起始值初始为空，不自动填充
                # 只在用户需要时才提供参考建议（通过其他方式）
                
                line_params.append({
                    'param': param_entry,
                    'start': start_entry,
                    'step_entry': step_entry,
                    'random_var': random_var  # 新增随机选项
                })
            
            self.line_param_widgets.append(line_params)
        
        # 更新滚动区域
        self.per_line_param_inner_frame.update_idletasks()
        self.per_line_param_canvas.configure(scrollregion=self.per_line_param_canvas.bbox("all"))
    
    def _extract_parameters_from_line(self, line):
        """从命令行中提取可能的参数"""
        params = []
        
        # 提取数字参数
        numbers = re.findall(r'\b\d+\b', line)
        params.extend(numbers)
        
        # 提取IP地址
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        ips = re.findall(ip_pattern, line)
        params.extend(ips)
        
        # 提取MAC地址
        mac_patterns = [
            r'\b[0-9a-fA-F]{4}\.[0-9a-fA-F]{4}\.[0-9a-fA-F]{4}\b',
            r'\b[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\b'
        ]
        for pattern in mac_patterns:
            macs = re.findall(pattern, line)
            params.extend(macs)
        
        # 移除重复并返回前4个
        unique_params = []
        for param in params:
            if param not in unique_params:
                unique_params.append(param)
        
        return unique_params[:4]
    
    def is_numeric(self, value):
        """检查是否为数字"""
        try:
            int(value)
            return True
        except ValueError:
            return False
    
    def is_mac_address(self, value):
        """检查是否为MAC地址格式"""
        # 支持格式：0000.0a08.0006, 00:00:0a:08:00:06
        mac_patterns = [
            r'^[0-9a-fA-F]{4}\.[0-9a-fA-F]{4}\.[0-9a-fA-F]{4}$',
            r'^[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}$'
        ]
        return any(re.match(pattern, value) for pattern in mac_patterns)
    
    def is_ip_address(self, value):
        """检查是否为有效的IP地址格式"""
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if not re.match(ip_pattern, value):
            return False
        
        # 检查每个字段是否在有效范围内 (0-255)
        parts = value.split('.')
        try:
            for part in parts:
                num = int(part)
                if num < 0 or num > 255:
                    return False
            return True
        except ValueError:
            return False
    
    def increment_mac_address(self, mac_addr, increment):
        """递增MAC地址（加入检测和错误处理）"""
        try:
            original_mac = mac_addr
            
            if '.' in mac_addr:  # 0000.0a08.0006 格式 (Cisco 格式)
                # 验证格式：xxxx.xxxx.xxxx
                if not re.match(r'^[0-9a-fA-F]{4}\.[0-9a-fA-F]{4}\.[0-9a-fA-F]{4}$', mac_addr):
                    raise ValueError(f"无效的MAC地址格式: {mac_addr}")
                
                parts = mac_addr.split('.')
                # 转换为整数
                mac_int = int(''.join(parts), 16)
                
                # 检查递增后是否超出MAC地址范围
                new_mac_int = mac_int + increment
                if increment < 0 and new_mac_int < 0:
                    raise ValueError(f"MAC地址递增后为负数: {mac_addr} + {increment}")
                if new_mac_int > 0xFFFFFFFFFFFF:  # 48位最大值
                    raise ValueError(f"MAC地址递增后超出范围: {mac_addr} + {increment} > FFFFFFFFFFFF")
                
                # 转换回格式
                hex_str = f"{new_mac_int:012x}"
                result = f"{hex_str[0:4]}.{hex_str[4:8]}.{hex_str[8:12]}"
                
                # 验证结果格式
                if not self.is_mac_address(result):
                    raise ValueError(f"生成的MAC地址格式错误: {result}")
                
                return result
                
            elif ':' in mac_addr:  # 00:00:0a:08:00:06 格式 (标准格式)
                # 验证格式：xx:xx:xx:xx:xx:xx
                if not re.match(r'^[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}$', mac_addr):
                    raise ValueError(f"无效的MAC地址格式: {mac_addr}")
                
                parts = mac_addr.split(':')
                mac_int = int(''.join(parts), 16)
                
                # 检查递增后是否超出MAC地址范围
                new_mac_int = mac_int + increment
                if increment < 0 and new_mac_int < 0:
                    raise ValueError(f"MAC地址递增后为负数: {mac_addr} + {increment}")
                if new_mac_int > 0xFFFFFFFFFFFF:  # 48位最大值
                    raise ValueError(f"MAC地址递增后超出范围: {mac_addr} + {increment} > FF:FF:FF:FF:FF:FF")
                
                hex_str = f"{new_mac_int:012x}"
                result = ':'.join([hex_str[i:i+2] for i in range(0, 12, 2)])
                
                # 验证结果格式
                if not self.is_mac_address(result):
                    raise ValueError(f"生成的MAC地址格式错误: {result}")
                
                return result
            else:
                raise ValueError(f"不支持的MAC地址格式: {mac_addr}")
                
        except ValueError as e:
            # 记录错误信息并返回原值
            print(f"MAC地址递增错误: {str(e)}")
            return original_mac
        except Exception as e:
            print(f"MAC地址递增未知错误: {str(e)}")
            return original_mac
    
    def increment_ip_address(self, ip_addr, increment):
        """递增IP地址（加入检测和错误处理）"""
        try:
            original_ip = ip_addr
            
            # 验证IP地址格式
            if not self.is_ip_address(ip_addr):
                raise ValueError(f"无效的IP地址格式: {ip_addr}")
            
            parts = list(map(int, ip_addr.split('.')))
            
            # 转换为32位无符号整数
            ip_int = (parts[0] << 24) + (parts[1] << 16) + (parts[2] << 8) + parts[3]
            
            # 递增
            new_ip_int = ip_int + increment
            
            # 检查范围
            if increment < 0 and new_ip_int < 0:
                raise ValueError(f"IP地址递增后为负数: {ip_addr} + {increment}")
            if new_ip_int > 0xFFFFFFFF:  # 32位最大值
                raise ValueError(f"IP地址递增后超出范围: {ip_addr} + {increment} > 255.255.255.255")
            
            # 转换回IP格式
            result = f"{(new_ip_int >> 24) & 0xFF}.{(new_ip_int >> 16) & 0xFF}.{(new_ip_int >> 8) & 0xFF}.{new_ip_int & 0xFF}"
            
            # 验证结果格式
            if not self.is_ip_address(result):
                raise ValueError(f"生成的IP地址格式错误: {result}")
            
            # 检查是否为特殊地址范围（可选检查）
            result_parts = list(map(int, result.split('.')))
            
            # 检查是否为特殊地址
            special_ranges = {
                "0.0.0.0": "网络地址",
                "255.255.255.255": "广播地址",
                "127.": "本地环回地址",
                "224.": "多播地址",
                "240.": "E类保留地址"
            }
            
            for special_prefix, desc in special_ranges.items():
                if result.startswith(special_prefix):
                    print(f"警告: 生成的IP地址 {result} 可能是{desc}")
                    break
            
            return result
            
        except ValueError as e:
            # 记录错误信息并返回原值
            print(f"IP地址递增错误: {str(e)}")
            return original_ip
        except Exception as e:
            print(f"IP地址递增未知错误: {str(e)}")
            return original_ip
    
    def increment_generic(self, value, increment):
        """通用递增，尝试提取数字部分递增"""
        try:
            # 查找数字部分
            numbers = re.findall(r'\d+', value)
            if numbers:
                # 递增最后一个数字
                last_num = int(numbers[-1])
                new_num = last_num + increment
                # 替换最后一个数字
                pattern = r'(\d+)(?!.*\d)'
                return re.sub(pattern, str(new_num), value)
        except:
            pass
        return value
    
    def clear_commands(self):
        """清空命令结果"""
        self.result_text.delete('1.0', tk.END)
        self.status_var.set("已清空结果")
    
    def save_commands(self):
        """保存命令到文件"""
        content = self.result_text.get('1.0', tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "没有命令可保存")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            title="保存命令列表"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.status_var.set(f"命令已保存到：{filename}")
                messagebox.showinfo("成功", "命令列表已保存")
            except Exception as e:
                messagebox.showerror("错误", f"保存文件失败：{str(e)}")
    
    def generate_crt_script(self):
        """生成SecureCRT Python脚本"""
        try:
            commands_text = self.crt_commands_text.get('1.0', tk.END).strip()
            if not commands_text:
                messagebox.showerror("错误", "请输入命令列表")
                return
            
            commands = [cmd.strip() for cmd in commands_text.split('\n') if cmd.strip()]
            if not commands:
                messagebox.showerror("错误", "没有有效的命令")
                return
            
            wait_time = int(self.wait_time_entry.get())
            timeout = int(self.timeout_entry.get())
            prompt = self.prompt_entry.get().strip()
            enable_log = self.enable_log_var.get()
            script_type = self.script_type_var.get()
            
            # 生成Python脚本
            script_content = self.create_securecrt_script(commands, wait_time, timeout, prompt, enable_log, script_type)
            
            # 显示结果
            self.crt_script_text.delete('1.0', tk.END)
            self.crt_script_text.insert('1.0', script_content)
            
            script_type_desc = "循环脚本" if script_type == "loop" else "普通脚本"
            self.status_var.set(f"成功生成{script_type_desc}，包含 {len(commands)} 条命令")
            
        except ValueError as e:
            messagebox.showerror("错误", f"参数错误：{str(e)}")
        except Exception as e:
            messagebox.showerror("错误", f"生成脚本时发生错误：{str(e)}")
    
    def create_securecrt_script(self, commands, wait_time, timeout, prompt, enable_log, script_type):
        """创建SecureCRT Python脚本内容"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 根据脚本类型选择模板
        if script_type == "loop":
            return self._create_loop_script(commands, wait_time, timeout, prompt, enable_log, timestamp)
        else:
            return self._create_normal_script(commands, wait_time, timeout, prompt, enable_log, timestamp)
        
    def _create_loop_script(self, commands, wait_time, timeout, prompt, enable_log, timestamp):
        """创建循环类型SecureCRT脚本（简洁版本，类似用户示例）"""
        script = f'''# $language = "Python"

# $interface = "1.0"



def main():

    time = {wait_time}

    while 1:
'''
        
        # 添加命令列表
        for cmd in commands:
            script += '\n        crt.Screen.Send("' + cmd + '\\r\\n")\n\n        crt.Sleep(time)'
        
        script += '''

main()'''
        
        return script
    
    def _create_normal_script(self, commands, wait_time, timeout, prompt, enable_log, timestamp):
        """创建普通类型SecureCRT脚本"""
        script = f'''# -*- coding: utf-8 -*-
"""
SecureCRT 自动化脚本
生成时间：{timestamp}
命令数量：{len(commands)}
等待时间：{wait_time}毫秒
超时时间：{timeout}秒
提示符：{prompt}
日志记录：{"开启" if enable_log else "关闭"}
"""

import time
import datetime

def main():
    """主函数"""
    # 获取当前活动的标签页
    tab = crt.GetActiveTab()
    screen = tab.Screen
    
    # 检查连接状态
    if not tab.Session.Connected:
        crt.Dialog.MessageBox("请先连接到设备")
        return
    
    # 脚本参数配置
    WAIT_TIME = {wait_time}  # 命令间等待时间(毫秒)
    TIMEOUT = {timeout}      # 命令超时时间(秒)
    PROMPT = "{prompt}"      # 命令提示符
    ENABLE_LOG = {str(enable_log).lower()}  # 是否开启日志
    
    # 命令列表
    commands = [
'''
        
        # 添加命令列表
        for i, cmd in enumerate(commands):
            script += f'        "{cmd}",  # 命令 {i+1}\n'
        
        script += f'''    ]
    
    # 日志设置
    log_filename = ""
    if ENABLE_LOG:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"securecrt_log_{{timestamp}}.txt"
        screen.Synchronous = True
        tab.Session.LogFileName = log_filename
        tab.Session.Log(True, True)
        log_message(f"开始执行脚本，日志文件：{{log_filename}}")
    
    try:
        # 执行命令
        success_count = 0
        failed_count = 0
        
        for i, command in enumerate(commands, 1):
            try:
                log_message(f"正在执行命令 {{i}}/{{len(commands)}}: {{command}}")
                
                # 发送命令
                screen.Send(command + "\\r")
                
                # 等待命令执行完成
                if PROMPT:
                    result = screen.WaitForString(PROMPT, TIMEOUT)
                    if result:
                        log_message(f"命令 {{i}} 执行成功")
                        success_count += 1
                    else:
                        log_message(f"命令 {{i}} 执行超时")
                        failed_count += 1
                else:
                    # 如果没有指定提示符，则简单等待
                    crt.Sleep(WAIT_TIME)
                    success_count += 1
                
                # 命令间等待
                if i < len(commands):  # 最后一条命令后不等待
                    crt.Sleep(WAIT_TIME)
                    
            except Exception as e:
                log_message(f"执行命令 {{i}} 时发生错误: {{str(e)}}")
                failed_count += 1
                continue
        
        # 输出统计信息
        log_message(f"脚本执行完成！")
        log_message(f"总命令数：{{len(commands)}}")
        log_message(f"成功数：{{success_count}}")
        log_message(f"失败数：{{failed_count}}")
        
        # 显示完成对话框
        if failed_count == 0:
            crt.Dialog.MessageBox(f"脚本执行成功！\\n\\n所有 {{len(commands)}} 条命令均执行成功。")
        else:
            crt.Dialog.MessageBox(f"脚本执行完成！\\n\\n成功: {{success_count}} 条\\n失败: {{failed_count}} 条\\n\\n请检查日志查看详细信息。")
        
    except Exception as e:
        log_message(f"脚本执行过程中发生错误: {{str(e)}}")
        crt.Dialog.MessageBox(f"脚本执行失败：{{str(e)}}")
    
    finally:
        # 关闭日志
        if ENABLE_LOG and tab.Session.Logging:
            tab.Session.Log(False)
            log_message(f"日志已保存到: {{log_filename}}")

def log_message(message):
    """输出日志信息"""
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    formatted_message = f"[{{timestamp}}] {{message}}"
    
    # 输出到SecureCRT的状态栏
    crt.Dialog.Prompt(formatted_message, "日志信息", "确定", False)

# 执行主函数
if __name__ == "__main__":
    main()
'''
        
        return script
    
    def clear_crt_script(self):
        """清空脚本结果"""
        self.crt_script_text.delete('1.0', tk.END)
        self.status_var.set("已清空脚本")
    
    def save_crt_script(self):
        """保存SecureCRT脚本"""
        content = self.crt_script_text.get('1.0', tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "没有脚本可保存")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".py",
            filetypes=[("Python文件", "*.py"), ("所有文件", "*.*")],
            title="保存SecureCRT脚本"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.status_var.set(f"脚本已保存到：{filename}")
                messagebox.showinfo("成功", "脚本已保存")
            except Exception as e:
                messagebox.showerror("错误", f"保存文件失败：{str(e)}")


def main():
    """主程序入口"""
    root = tk.Tk()
    app = CommandGeneratorApp(root)
    
    # 设置窗口居中
    try:
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
    except:
        pass
    
    root.mainloop()


if __name__ == "__main__":
    main()