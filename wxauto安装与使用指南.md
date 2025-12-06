# wxauto 安装与使用指南

## 📋 目录结构

```
wxauto-bot/
├── wxauto/                    # wxauto 包目录
│   ├── pyproject.toml        # 包配置文件
│   ├── wxauto/               # 实际的 Python 模块
│   │   ├── __init__.py       # 导出 WeChat 和 WxParam 类
│   │   ├── wx.py             # WeChat 类实现
│   │   ├── param.py          # WxParam 类实现
│   │   ├── uiautomation.py   # UI 自动化功能
│   │   ├── exceptions.py     # 异常定义
│   │   ├── languages.py      # 多语言支持
│   │   ├── logger.py         # 日志功能
│   │   ├── msgs/             # 消息处理模块
│   │   │   ├── __init__.py
│   │   │   ├── msg.py        # 消息类定义
│   │   │   ├── type.py       # 消息类型定义
│   │   │   └── ...
│   │   ├── ui/               # UI 组件模块
│   │   │   ├── __init__.py
│   │   │   ├── chatbox.py    # 聊天框组件
│   │   │   └── ...
│   │   └── utils/            # 工具模块
│   │       ├── __init__.py
│   │       ├── tools.py      # 工具函数
│   │       └── win32.py      # Windows API 封装
│   └── wxauto.egg-info/      # 包信息
├── wechat_auto_bot_env_v4.py  # 微信机器人主程序
├── config.toml               # 配置文件
└── requirements.txt          # 依赖列表
```

## 🔧 安装方法

### 方法一：使用本地 wxauto 包（推荐）

```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
.\venv\Scripts\activate

# 3. 安装 wxauto 本地包
pip install -e ./wxauto --no-deps

# 4. 安装其他依赖
pip install -i https://pypi.org/simple/ tenacity pywin32 pyperclip pillow psutil colorama comtypes

# 5. 验证安装
.\venv\Scripts\python.exe -c "from wxauto import WeChat, WxParam; print('wxauto 安装成功')"
```

### 方法二：手动安装（如果方法一失败）

```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
.\venv\Scripts\activate

# 3. 手动复制 wxauto 包到虚拟环境
xcopy /E /I /Y "./wxauto/wxauto" "./venv/Lib/site-packages/wxauto"

# 4. 安装其他依赖
pip install -i https://pypi.org/simple/ tenacity pywin32 pyperclip pillow psutil colorama comtypes

# 5. 验证安装
.\venv\Scripts\python.exe -c "from wxauto import WeChat, WxParam; print('wxauto 安装成功')"
```

## 📦 依赖说明

### 必需依赖

- **wxauto** - 微信自动化核心库（本地包）
- **pywin32** - Windows API 支持
- **comtypes** - COM 组件支持
- **tenacity** - 重试机制
- **pyperclip** - 剪贴板操作
- **pillow** - 图像处理
- **psutil** - 进程管理
- **colorama** - 控制台颜色输出

### 可选依赖

- **requests** - HTTP 请求（用于 AI 智能回复）
- **pymem** - 内存操作（用于版本补丁）
- **apscheduler** - 定时任务调度

## 🚀 使用方法

### 基本使用

```python
# 导入 wxauto 模块
from wxauto import WeChat, WxParam

# 初始化微信
wx = WeChat()

# 获取所有聊天
chats = wx.GetSessionList()

# 发送消息
wx.SendMsg("你好", "文件传输助手")

# 获取消息
msgs = wx.GetMessage()
```

### 参数配置

```python
# 设置参数
param = WxParam(language="zh", enable_log=True)

# 使用参数初始化微信
wx = WeChat(param=param)
```

## 🔍 常见问题

### 1. wxauto 导入错误

**问题**: `ImportError: cannot import name 'WeChat' from 'wxauto'`

**原因**: wxauto 包路径映射错误，导致无法正确导入 WeChat 和 WxParam 类

**解决方案**:
```bash
# 1. 卸载当前安装的 wxauto
.\venv\Scripts\pip.exe uninstall -y wxauto

# 2. 重新安装 wxauto
.\venv\Scripts\pip.exe install -e ./wxauto

# 3. 手动复制 wxauto 包到虚拟环境（如果上述方法无效）
xcopy /E /I /Y "./wxauto/wxauto" "./venv/Lib/site-packages/wxauto"

# 4. 验证安装是否成功
.\venv\Scripts\python.exe -c "from wxauto import WeChat, WxParam; print('wxauto 安装成功')"
```

### 2. 网络连接超时

**问题**: 安装依赖时出现 "Read timed out" 错误

**解决方案**:
```bash
# 选项1：使用官方源（最稳定，适合大多数情况）
pip install -i https://pypi.org/simple/ [包名]

# 选项2：增加超时时间（适用于网络不稳定的情况）
pip install --timeout 100 [包名]

# 选项3：使用国内镜像源（如果官方源访问慢）
pip install -i https://mirrors.aliyun.com/pypi/simple/ [包名]
```

### 3. SSL 证书错误

**问题**: 安装依赖时出现 SSL 证书错误

**解决方案**:
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### 4. pywin32 安装失败

**问题**: pywin32 安装失败

**解决方案**:
```bash
# 使用预编译版本
pip install pywin32 --only-binary :all:
```

### 5. pillow 安装失败

**问题**: pillow 安装失败

**解决方案**:
```bash
# 安装 Visual C++ 构建工具
# 或使用预编译版本
pip install pillow --only-binary :all:
```

### 6. 微信版本不兼容

**问题**: 微信版本不兼容，无法自动化

**解决方案**:
```bash
# 运行版本补丁脚本
python patch_like_ce.py
```

支持的微信版本：
- 3.9.11 (0x63090B11)
- 3.9.12 (0x63090C39)

## 🔧 兼容性

- **Python 版本**: 3.7+
- **操作系统**: Windows 10/11
- **微信版本**: 3.9.11 / 3.9.12（推荐）

## 📝 更新日志

### v2.1
- 🐛 修复 wxauto 导入错误
- 📝 添加详细的安装指南
- 🔧 优化依赖管理

### v2.0
- ✨ 新增消息转发功能
- 🎨 优化用户界面
- 🚀 提升性能

## 🤝 贡献指南

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- 感谢 wxauto 原作者提供的优秀库
- 感谢所有贡献者的努力

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件
- 加入讨论群

---

*最后更新: 2025年10月28日*