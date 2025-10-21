#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MediaCrawler 增强版 GUI 启动器
整合了关键词搜索、指定链接爬取等所有功能
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import threading
import queue
import os
import sys
import json
from datetime import datetime


class MediaCrawlerEnhancedGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MediaCrawler 增强版控制面板")
        self.root.geometry("1100x850")  # 增大窗口尺寸
        self.root.resizable(True, True)
        
        # 进程管理
        self.process = None
        self.is_running = False
        self.log_queue = queue.Queue()
        
        # 设置样式
        self.setup_styles()
        
        # 创建界面
        self.create_widgets()
        
        # 启动日志更新
        self.update_log()
        
    def setup_styles(self):
        """设置界面样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 配置颜色
        style.configure('Title.TLabel', font=('微软雅黑', 14, 'bold'), foreground='#2c3e50')
        style.configure('Section.TLabel', font=('微软雅黑', 10, 'bold'), foreground='#34495e')
        style.configure('Start.TButton', font=('微软雅黑', 10, 'bold'))
        style.configure('Stop.TButton', font=('微软雅黑', 10, 'bold'))
        
    def create_widgets(self):
        """创建所有界面组件"""
        # 主容器
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置grid权重 - 让日志区域占据更多空间
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=3)  # 日志区域权重更大
        
        # 标题
        title_label = ttk.Label(main_frame, text="🕷️ MediaCrawler 增强版控制面板", style='Title.TLabel')
        title_label.grid(row=0, column=0, pady=(0, 5), sticky=tk.W)
        
        # 配置区域 - 使用Notebook实现标签页，减小padding
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N), pady=(0, 5))
        
        # 标签页1：关键词搜索
        search_tab = self.create_search_tab(notebook)
        notebook.add(search_tab, text="🔍 关键词搜索")
        
        # 标签页2：指定链接爬取
        link_tab = self.create_link_tab(notebook)
        notebook.add(link_tab, text="🔗 指定链接")
        
        # 标签页3：高级设置
        advanced_tab = self.create_advanced_tab(notebook)
        notebook.add(advanced_tab, text="⚙️ 高级设置")
        
        # 控制按钮 - 调整位置和间距
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, sticky=tk.E, pady=(5, 5))
        
        self.start_btn = ttk.Button(button_frame, text="▶ 开始爬取", command=self.start_crawler, 
                                    width=15, style='Start.TButton')
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(button_frame, text="⏹ 停止爬取", command=self.stop_crawler, 
                                   width=15, state=tk.DISABLED, style='Stop.TButton')
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="📁 打开数据目录", command=self.open_data_folder, 
                  width=15).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="🗑️ 清空日志", command=self.clear_log, 
                  width=15).pack(side=tk.LEFT, padx=5)
        
        # 日志区域 - 增加高度和改进布局
        log_frame = ttk.LabelFrame(main_frame, text="运行日志", padding="8")
        log_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 5))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # 增加日志窗口高度，使用更好的字体设置
        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, height=30, 
                                                  font=('Consolas', 9), 
                                                  bg='#f8f9fa', fg='#2c3e50')
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置日志文本标签
        self.log_text.tag_config("info", foreground="#2c3e50")
        self.log_text.tag_config("success", foreground="#27ae60", font=('Consolas', 9, 'bold'))
        self.log_text.tag_config("warning", foreground="#f39c12")
        self.log_text.tag_config("error", foreground="#e74c3c", font=('Consolas', 9, 'bold'))
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪 | 提示：二级评论已默认开启")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # 添加初始日志
        self.add_log("🎉 欢迎使用 MediaCrawler 增强版控制面板！", "success")
        self.add_log("💡 新功能：支持指定链接爬取、二级评论默认开启", "info")
        self.add_log("📝 请在上方标签页中配置参数，然后点击「开始爬取」", "info")
        
    def create_search_tab(self, parent):
        """创建关键词搜索标签页"""
        tab = ttk.Frame(parent, padding="8")  # 减小padding让界面更紧凑
        tab.columnconfigure(1, weight=1)
        
        row = 0
        
        # 平台选择
        ttk.Label(tab, text="目标平台:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.search_platform_var = tk.StringVar(value="xhs")
        platform_combo = ttk.Combobox(tab, textvariable=self.search_platform_var, state='readonly', width=30)
        platform_combo['values'] = ('xhs (小红书)', 'dy (抖音)', 'ks (快手)', 'bili (B站)', 
                                     'wb (微博)', 'tieba (贴吧)', 'zhihu (知乎)')
        platform_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), padx=(0, 5), pady=5)
        platform_combo.current(0)
        row += 1
        
        # 登录方式
        ttk.Label(tab, text="登录方式:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.login_var = tk.StringVar(value="cookie")
        login_combo = ttk.Combobox(tab, textvariable=self.login_var, state='readonly', width=30)
        login_combo['values'] = ('cookie (Cookie)', 'qrcode (二维码)', 'phone (手机号)')
        login_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), padx=(0, 5), pady=5)
        login_combo.current(0)
        ttk.Label(tab, text="推荐Cookie（稳定）", font=('微软雅黑', 8), foreground='#27ae60').grid(
            row=row, column=2, sticky=tk.W, pady=5)
        row += 1
        
        # 搜索关键词
        ttk.Label(tab, text="搜索关键词:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.keywords_var = tk.StringVar(value="编程副业,编程兼职")
        ttk.Entry(tab, textvariable=self.keywords_var).grid(row=row, column=1, sticky=(tk.W, tk.E), padx=(0, 5), pady=5)
        ttk.Label(tab, text="多个关键词用逗号分隔", font=('微软雅黑', 8), foreground='#7f8c8d').grid(
            row=row, column=2, sticky=tk.W, pady=5)
        row += 1
        
        # 起始页
        ttk.Label(tab, text="起始页码:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.start_page_var = tk.StringVar(value="1")
        ttk.Entry(tab, textvariable=self.start_page_var, width=10).grid(
            row=row, column=1, sticky=tk.W, padx=(0, 5), pady=5)
        row += 1
        
        # 评论选项
        ttk.Label(tab, text="评论设置:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        comment_frame = ttk.Frame(tab)
        comment_frame.grid(row=row, column=1, sticky=tk.W, pady=5)
        
        self.get_comment_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(comment_frame, text="获取一级评论", variable=self.get_comment_var).pack(side=tk.LEFT, padx=(0, 15))
        
        self.get_sub_comment_var = tk.BooleanVar(value=True)  # 默认开启
        ttk.Checkbutton(comment_frame, text="获取二级评论（默认开启）", 
                       variable=self.get_sub_comment_var).pack(side=tk.LEFT)
        row += 1
        
        # 数据保存方式
        ttk.Label(tab, text="数据保存:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.save_var = tk.StringVar(value="json")
        save_combo = ttk.Combobox(tab, textvariable=self.save_var, state='readonly', width=30)
        save_combo['values'] = ('json (JSON文件)', 'csv (CSV文件)', 'sqlite (SQLite数据库)', 'db (MySQL数据库)')
        save_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), padx=(0, 5), pady=5)
        save_combo.current(0)
        row += 1
        
        # 说明文字 - 操作流程提示
        info_text = """💡 操作提示：配置参数 → 点击顶部"开始爬取" → 浏览器中登录（如选择qrcode/phone）→ 等待完成"""
        info_label = ttk.Label(tab, text=info_text, font=('微软雅黑', 8), foreground='#3498db', 
                              justify=tk.LEFT, wraplength=750)
        info_label.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=(10, 0))
        
        return tab
    
    def create_link_tab(self, parent):
        """创建指定链接标签页"""
        tab = ttk.Frame(parent, padding="8")  # 减小padding
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(2, weight=1)
        tab.rowconfigure(4, weight=1)
        
        row = 0
        
        # 平台选择
        ttk.Label(tab, text="目标平台:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.link_platform_var = tk.StringVar(value="xhs")
        platform_combo = ttk.Combobox(tab, textvariable=self.link_platform_var, state='readonly', width=30)
        platform_combo['values'] = ('xhs (小红书)', 'dy (抖音)')
        platform_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), padx=(0, 5), pady=5)
        platform_combo.current(0)
        platform_combo.bind('<<ComboboxSelected>>', self.on_link_platform_change)
        row += 1
        
        # 小红书链接输入
        self.xhs_label = ttk.Label(tab, text="小红书链接:")
        self.xhs_label.grid(row=row, column=0, sticky=(tk.W, tk.N), padx=(0, 5), pady=5)
        
        xhs_info = ttk.Label(tab, text="每行一个链接，支持直接粘贴分享内容（自动提取URL）", 
                            font=('微软雅黑', 8), foreground='#7f8c8d')
        xhs_info.grid(row=row, column=1, sticky=tk.W, pady=(0, 5))
        row += 1
        
        self.xhs_links_text = scrolledtext.ScrolledText(tab, wrap=tk.WORD, height=6, 
                                                        font=('Consolas', 9),
                                                        bg='#ffffff', relief=tk.SOLID, borderwidth=1)
        self.xhs_links_text.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), 
                                padx=(0, 5), pady=3)
        placeholder = "示例1：https://www.xiaohongshu.com/explore/xxx?xsec_token=xxx&xsec_source=pc_search\n"
        placeholder += "示例2：直接粘贴分享内容，会自动提取链接"
        self.xhs_links_text.insert(1.0, placeholder)
        row += 1
        
        # 抖音链接输入
        self.dy_label = ttk.Label(tab, text="抖音链接:")
        
        dy_info_frame = ttk.Frame(tab)
        dy_info = ttk.Label(dy_info_frame, text="支持完整链接、短链接、纯ID，或直接粘贴分享内容", 
                           font=('微软雅黑', 8), foreground='#7f8c8d')
        dy_info.pack(side=tk.LEFT)
        
        self.dy_links_text = scrolledtext.ScrolledText(tab, wrap=tk.WORD, height=6, 
                                                       font=('Consolas', 9),
                                                       bg='#ffffff', relief=tk.SOLID, borderwidth=1)
        
        # 示例文字（初始隐藏）
        dy_example = """示例格式：
https://www.douyin.com/video/7525082444551310602
https://v.douyin.com/iF12345ABC/
7525082444551310602"""
        
        # 操作按钮区 - 放在输入框下方，更加突出
        button_frame = ttk.Frame(tab)
        button_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(8, 8))
        
        # 左侧：辅助按钮
        left_btn_frame = ttk.Frame(button_frame)
        left_btn_frame.pack(side=tk.LEFT)
        
        ttk.Button(left_btn_frame, text="📋 从JSON提取链接", command=self.extract_from_json, 
                  width=18).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(left_btn_frame, text="🗑️ 清空输入", command=self.clear_links, 
                  width=13).pack(side=tk.LEFT)
        
        # 右侧：主要按钮（保存配置）
        save_btn = ttk.Button(button_frame, text="💾 保存配置并继续", 
                             command=self.save_link_config, width=18)
        save_btn.pack(side=tk.RIGHT)
        # 设置主要按钮的样式（如果可能）
        
        row += 1
        
        # 说明文字 - 放在按钮下方
        info_frame = ttk.Frame(tab)
        info_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 5))
        
        info_text = """💡 操作提示：粘贴链接 → 点击"保存配置" → 切换到「关键词搜索」标签页点击"开始爬取"（或直接在顶部点击）"""
        ttk.Label(info_frame, text=info_text, font=('微软雅黑', 8), foreground='#3498db', 
                 justify=tk.LEFT, wraplength=750).pack(side=tk.LEFT)
        
        return tab
    
    def create_advanced_tab(self, parent):
        """创建高级设置标签页"""
        tab = ttk.Frame(parent, padding="8")  # 减小padding
        tab.columnconfigure(1, weight=1)
        
        row = 0
        
        # CDP模式
        ttk.Label(tab, text="CDP模式:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.cdp_mode_var = tk.BooleanVar(value=True)
        cdp_check = ttk.Checkbutton(tab, text="启用CDP模式（使用本地Chrome，抖音必需）", 
                                   variable=self.cdp_mode_var)
        cdp_check.grid(row=row, column=1, sticky=tk.W, pady=5)
        row += 1
        
        # 爬取间隔
        ttk.Label(tab, text="爬取间隔:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.crawl_interval_var = tk.StringVar(value="1")
        interval_frame = ttk.Frame(tab)
        interval_frame.grid(row=row, column=1, sticky=tk.W, pady=5)
        ttk.Entry(interval_frame, textvariable=self.crawl_interval_var, width=10).pack(side=tk.LEFT)
        ttk.Label(interval_frame, text="秒（避免被限流）", font=('微软雅黑', 8)).pack(side=tk.LEFT, padx=(5, 0))
        row += 1
        
        # 单个笔记最大评论数
        ttk.Label(tab, text="单笔记最大评论数:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.max_comments_var = tk.StringVar(value="1000")
        comments_frame = ttk.Frame(tab)
        comments_frame.grid(row=row, column=1, sticky=tk.W, pady=5)
        ttk.Entry(comments_frame, textvariable=self.max_comments_var, width=10).pack(side=tk.LEFT)
        ttk.Label(comments_frame, text="条（0表示不限制）", font=('微软雅黑', 8)).pack(side=tk.LEFT, padx=(5, 0))
        row += 1
        
        # 无头模式
        ttk.Label(tab, text="浏览器显示:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.headless_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(tab, text="无头模式（不显示浏览器窗口）", 
                       variable=self.headless_var).grid(row=row, column=1, sticky=tk.W, pady=5)
        row += 1
        
        # IP代理
        ttk.Label(tab, text="IP代理:").grid(row=row, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.proxy_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(tab, text="启用IP代理（需配置代理池）", 
                       variable=self.proxy_var).grid(row=row, column=1, sticky=tk.W, pady=5)
        row += 1
        
        # 说明文字 - 紧凑显示
        info_text = """⚙️ 高级设置说明：CDP模式（抖音必需）| 间隔1-3秒防限流 | 评论数0=不限 | 无头模式用于后台运行 | IP代理用于大规模爬取"""
        ttk.Label(tab, text=info_text, font=('微软雅黑', 8), foreground='#7f8c8d', 
                 justify=tk.LEFT, wraplength=850).grid(row=row, column=0, columnspan=2, 
                                                       sticky=tk.W, pady=(5, 0))
        
        return tab
    
    def on_link_platform_change(self, event=None):
        """链接平台切换时的处理"""
        platform = self.link_platform_var.get().split()[0]
        
        # 根据平台显示/隐藏对应的输入框
        if platform == 'xhs':
            self.xhs_label.grid()
            self.xhs_links_text.grid()
            # 隐藏抖音相关
            if hasattr(self, 'dy_label'):
                self.dy_label.grid_remove()
                self.dy_links_text.grid_remove()
        else:  # dy
            # 显示抖音相关
            if not hasattr(self, 'dy_label_placed'):
                self.dy_label.grid(row=3, column=0, sticky=(tk.W, tk.N), padx=(0, 5), pady=5)
                self.dy_links_text.grid(row=4, column=0, columnspan=2, 
                                       sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5), pady=5)
                placeholder = """示例1：https://www.douyin.com/video/7525082444551310602
示例2：https://v.douyin.com/iF12345ABC/
示例3：7525082444551310602
示例4：直接粘贴分享内容，会自动提取链接"""
                self.dy_links_text.insert(1.0, placeholder)
                self.dy_label_placed = True
            else:
                self.dy_label.grid()
                self.dy_links_text.grid()
            # 隐藏小红书相关
            self.xhs_label.grid_remove()
            self.xhs_links_text.grid_remove()
    
    def extract_from_json(self):
        """从JSON文件中提取链接"""
        # 弹出新窗口
        extract_window = tk.Toplevel(self.root)
        extract_window.title("从JSON提取链接")
        extract_window.geometry("600x400")
        
        ttk.Label(extract_window, text="选择提取方式:", font=('微软雅黑', 10, 'bold')).pack(pady=10)
        
        # 这里可以添加具体的提取逻辑
        ttk.Label(extract_window, text="功能开发中...", font=('微软雅黑', 9)).pack(pady=20)
        
        self.add_log("💡 提示：可以双击「提取笔记链接.bat」从JSON中提取链接", "info")
    
    def clear_links(self):
        """清空链接输入"""
        platform = self.link_platform_var.get().split()[0]
        if platform == 'xhs':
            self.xhs_links_text.delete(1.0, tk.END)
        else:
            self.dy_links_text.delete(1.0, tk.END)
        self.add_log("已清空链接输入", "info")
    
    def extract_urls_from_text(self, text):
        """从文本中提取URL链接"""
        import re
        # 匹配http或https开头的URL
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, text)
        return urls
    
    def save_link_config(self):
        """保存链接配置到配置文件"""
        try:
            platform = self.link_platform_var.get().split()[0]
            
            if platform == 'xhs':
                # 保存小红书配置 - 自动提取URL
                raw_text = self.xhs_links_text.get(1.0, tk.END).strip()
                lines = raw_text.split('\n')
                
                links = []
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    # 如果是纯URL，直接使用
                    if line.startswith('http'):
                        links.append(line)
                    else:
                        # 尝试从文本中提取URL
                        extracted = self.extract_urls_from_text(line)
                        if extracted:
                            # 只取小红书链接
                            xhs_links = [url for url in extracted if 'xiaohongshu.com' in url]
                            links.extend(xhs_links)
                
                if not links:
                    messagebox.showwarning("警告", "没有有效的小红书链接\n\n请确保链接包含 xiaohongshu.com")
                    return
                
                config_file = 'config/xhs_config.py'
                self.update_config_file(config_file, 'XHS_SPECIFIED_NOTE_URL_LIST', links)
                self.add_log(f"✅ 已保存 {len(links)} 个小红书链接到配置文件", "success")
                for i, link in enumerate(links, 1):
                    self.add_log(f"  {i}. {link[:60]}...", "info")
                
            else:  # dy
                # 保存抖音配置 - 自动提取URL或ID
                raw_text = self.dy_links_text.get(1.0, tk.END).strip()
                lines = raw_text.split('\n')
                
                links = []
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    
                    # 如果是纯数字ID
                    if line.isdigit():
                        links.append(line)
                    # 如果是URL
                    elif line.startswith('http'):
                        links.append(line)
                    else:
                        # 尝试从文本中提取抖音URL
                        extracted = self.extract_urls_from_text(line)
                        if extracted:
                            # 只取抖音链接
                            dy_links = [url for url in extracted if 'douyin.com' in url or 'v.douyin.com' in url]
                            links.extend(dy_links)
                
                if not links:
                    messagebox.showwarning("警告", "没有有效的抖音链接或ID\n\n支持格式：\n• 完整URL\n• 短链接(v.douyin.com)\n• 纯数字ID")
                    return
                
                config_file = 'config/dy_config.py'
                self.update_config_file(config_file, 'DY_SPECIFIED_ID_LIST', links)
                self.add_log(f"✅ 已保存 {len(links)} 个抖音链接到配置文件", "success")
                for i, link in enumerate(links, 1):
                    self.add_log(f"  {i}. {link[:60]}...", "info")
            
            messagebox.showinfo("成功", f"配置已保存！\n已提取 {len(links)} 个有效链接\n\n可以开始爬取了！")
            
        except Exception as e:
            self.add_log(f"❌ 保存配置失败: {e}", "error")
            messagebox.showerror("错误", f"保存配置失败: {e}")
    
    def update_config_file(self, config_file, var_name, links):
        """更新配置文件"""
        file_path = os.path.join(os.path.dirname(__file__), config_file)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # 找到配置项位置
        start_idx = -1
        end_idx = -1
        for i, line in enumerate(lines):
            if var_name in line and '=' in line:
                start_idx = i
            if start_idx != -1 and ']' in line and i > start_idx:
                end_idx = i
                break
        
        if start_idx == -1:
            raise Exception(f"配置文件中找不到 {var_name}")
        
        # 构建新配置
        new_config = [f'{var_name} = [\n']
        for link in links:
            new_config.append(f'    "{link}",\n')
        new_config.append(']\n')
        
        # 替换配置
        new_lines = lines[:start_idx] + new_config + lines[end_idx+1:]
        
        # 写回文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
    
    def get_platform_code(self, platform_var):
        """从选择的平台文本中提取代码"""
        platform_text = platform_var.get()
        return platform_text.split()[0]
    
    def get_code_from_combo(self, combo_var):
        """从下拉框文本中提取代码"""
        text = combo_var.get()
        return text.split()[0]
    
    def build_command(self):
        """构建命令行"""
        # 判断使用哪个标签页的配置
        # 简单判断：如果链接输入框有内容，则使用detail模式
        platform_code = self.get_platform_code(self.search_platform_var)
        
        # 检查是否在使用链接模式
        link_platform = self.get_platform_code(self.link_platform_var)
        is_link_mode = False
        
        if link_platform == 'xhs':
            links_content = self.xhs_links_text.get(1.0, tk.END).strip()
            if links_content and not links_content.startswith('https://www.xiaohongshu.com/explore/xxx'):
                is_link_mode = True
                platform_code = 'xhs'
        elif link_platform == 'dy':
            links_content = self.dy_links_text.get(1.0, tk.END).strip()
            if links_content and 'douyin.com' in links_content.lower():
                is_link_mode = True
                platform_code = 'dy'
        
        cmd = [sys.executable, "main.py"]
        
        # 平台
        cmd.extend(["--platform", platform_code])
        
        # 类型
        crawler_type = "detail" if is_link_mode else "search"
        cmd.extend(["--type", crawler_type])
        
        # 登录方式
        cmd.extend(["--lt", self.get_code_from_combo(self.login_var)])
        
        # 如果是搜索模式
        if not is_link_mode:
            # 起始页
            cmd.extend(["--start", self.start_page_var.get()])
            
            # 关键词
            keywords = self.keywords_var.get().strip()
            if keywords:
                cmd.extend(["--keywords", keywords])
        
        # 数据保存方式
        cmd.extend(["--save_data_option", self.get_code_from_combo(self.save_var)])
        
        # 评论选项
        cmd.extend(["--get_comment", "yes" if self.get_comment_var.get() else "no"])
        cmd.extend(["--get_sub_comment", "yes" if self.get_sub_comment_var.get() else "no"])
        
        return cmd, is_link_mode
    
    def start_crawler(self):
        """启动爬虫"""
        if self.is_running:
            messagebox.showwarning("警告", "爬虫正在运行中")
            return
        
        # 检查并保存链接配置
        link_platform = self.get_platform_code(self.link_platform_var)
        if link_platform == 'xhs':
            links_content = self.xhs_links_text.get(1.0, tk.END).strip()
            if links_content and not links_content.startswith('https://www.xiaohongshu.com/explore/xxx'):
                # 自动保存配置
                self.save_link_config()
        elif link_platform == 'dy':
            links_content = self.dy_links_text.get(1.0, tk.END).strip()
            if links_content and 'douyin' in links_content.lower():
                # 自动保存配置
                self.save_link_config()
        
        cmd, is_link_mode = self.build_command()
        
        # 显示命令
        cmd_str = ' '.join(cmd)
        self.add_log("=" * 60, "info")
        self.add_log(f"启动命令: {cmd_str}", "info")
        if is_link_mode:
            self.add_log(f"模式: 指定链接爬取", "success")
        else:
            self.add_log(f"模式: 关键词搜索", "success")
        self.add_log("=" * 60, "info")
        self.add_log("爬虫已启动！", "success")
        
        # 启动进程
        try:
            # 切换到正确的工作目录
            work_dir = os.path.dirname(__file__) or '.'
            
            # 使用UTF-8编码避免中文乱码
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                cwd=work_dir,
                encoding='utf-8',
                errors='ignore',  # 忽略编码错误
                env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}  # 设置Python输出编码
            )
            
            self.is_running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.status_var.set("运行中...")
            
            # 启动输出读取线程
            threading.Thread(target=self.read_process_output, args=(self.process,), daemon=True).start()
            
        except Exception as e:
            self.add_log(f"启动失败: {e}", "error")
            messagebox.showerror("错误", f"启动爬虫失败: {e}")
    
    def stop_crawler(self):
        """停止爬虫"""
        if self.process:
            self.process.terminate()
            self.add_log("正在停止爬虫...", "warning")
            self.process.wait()
            self.process = None
        
        self.is_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_var.set("已停止")
        self.add_log("爬虫已停止", "warning")
    
    def read_process_output(self, process):
        """读取进程输出"""
        try:
            for line in iter(process.stdout.readline, ''):
                if line:
                    line = line.strip()
                    # 根据内容判断日志级别
                    if 'error' in line.lower() or 'failed' in line.lower() or 'exception' in line.lower():
                        self.add_log(line, "error")
                    elif 'warning' in line.lower():
                        self.add_log(line, "warning")
                    elif 'success' in line.lower() or '成功' in line or '完成' in line:
                        self.add_log(line, "success")
                    else:
                        self.add_log(line, "info")
            
            # 进程结束
            exit_code = process.wait()
            if exit_code == 0:
                self.add_log("进程正常退出", "success")
            else:
                self.add_log(f"进程异常退出 (代码: {exit_code})", "error")
            
        except Exception as e:
            self.add_log(f"读取输出错误: {e}", "error")
        finally:
            self.is_running = False
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.status_var.set("就绪")
    
    def add_log(self, message, tag="info"):
        """添加日志消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        self.log_queue.put((log_message, tag))
    
    def update_log(self):
        """更新日志显示"""
        try:
            while True:
                message, tag = self.log_queue.get_nowait()
                self.log_text.insert(tk.END, message, tag)
                self.log_text.see(tk.END)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.update_log)
    
    def clear_log(self):
        """清空日志"""
        self.log_text.delete(1.0, tk.END)
        self.add_log("日志已清空", "info")
    
    def open_data_folder(self):
        """打开数据目录"""
        data_dir = os.path.join(os.path.dirname(__file__), "data")
        if os.path.exists(data_dir):
            os.startfile(data_dir)
        else:
            messagebox.showinfo("提示", "数据目录尚未创建，请先运行爬虫")


def main():
    """主函数"""
    root = tk.Tk()
    app = MediaCrawlerEnhancedGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

