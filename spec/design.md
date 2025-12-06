# wxauto微信4.x升级改造 技术设计文档

> **文档类型**: 技术设计文档 (Technical Design Document)  
> **项目**: wxauto微信4.x升级改造  
> **创建日期**: 2025-11-08  
> **状态**: ✅ 设计中  
> **版本**: v1.0

---

## 📋 变更历史

| 版本 | 日期 | 修改内容 |
|------|------|----------|
| v1.0 | 2025-11-08 | 初始版本，定义核心架构和实现方案 |

---

## 1. 概述

### 1.1 设计目标

本设计文档基于《wxauto微信4.x升级改造需求文档》，详细说明如何将wxauto库从微信3.x升级到4.x mmui框架。

**核心设计原则**：
- **保持架构不变**：维持原有三层架构
- **100% API兼容**：所有公共接口保持不变
- **最小化改动**：仅修改`ui/`目录的3个文件
- **性能不降低**：利用独立窗口架构

### 1.2 技术栈

- **Python**: 3.9+
- **UI Automation**: Windows UIAutomation API
- **依赖库**: uiautomation, pyperclip, comtypes
- **目标平台**: Windows 10/11 + 微信4.0.0+

---

## 2. 系统架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      用户业务代码                              │
│        (wechat_auto_bot_env_v4.py等业务脚本)                   │
└────────────────────┬────────────────────────────────────────┘
                     │ 调用公共API
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   【API层 - 完全不变】                         │
│   wxauto/wx.py: WeChat类, Chat类, Listener类                │
│   - WeChat(): 初始化微信客户端                                │
│   - SendMsg(), GetNewMessage(), ChatWith()                  │
│   - AddListenChat(), RemoveListenChat()                     │
└────────────────────┬────────────────────────────────────────┘
                     │ 调用UI层
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              【UI层 - 仅修改底层实现】 ⚠️                      │
│   wxauto/ui/main.py: WeChatMainWnd, WeChatSubWnd           │
│   - 窗口查找: WeChatMainWndForPC → mmui::MainWindow         │
│   - 独立窗口: ChatWnd → mmui::ChatSingleWindow              │
│                                                             │
│   wxauto/ui/sessionbox.py: SessionBox                      │
│   - 会话列表定位: AutomationId="session_list"               │
│   - Ctrl+F搜索机制                                          │
│                                                             │
│   wxauto/ui/chatbox.py: ChatBox                            │
│   - 消息列表: AutomationId="chat_message_list"              │
│   - 输入框: AutomationId="chat_input_field"                 │
│   - 发送按钮: 兼容TextControl/ButtonControl                 │
│   - 消息解析: 启发式规则(短文本=发送者)                       │
└────────────────────┬────────────────────────────────────────┘
                     │ 调用UIA层
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              【UIA层 - 完全不变】                              │
│   wxauto/uia/uiautomation.py                                │
│   - UIAutomation API封装                                     │
│   - 控件查找、操作、事件处理                                   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│            Windows UIAutomation                             │
│            微信4.x (mmui框架)                                │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 三层架构说明

| 层级 | 职责 | 改造方案 |
|------|------|----------|
| **API层** | 对外接口，业务逻辑编排 | ✅ **完全不变** |
| **UI层** | UI控件定位、操作、解析 | ⚠️ **仅修改底层实现** |
| **UIA层** | UIAutomation API封装 | ✅ **完全不变** |

---

## 3. 核心模块设计

### 3.1 改造文件清单

**仅修改以下3个文件**：

#### 3.1.1 `wxauto/ui/main.py`

**改造内容**：

| 改造项 | 3.x实现 | 4.x实现 |
|--------|---------|---------|
| 主窗口查找 | `ClassName="WeChatMainWndForPC"` | `ClassName="mmui::MainWindow"` |
| 独立窗口查找 | `ClassName="ChatWnd"` | `ClassName="mmui::ChatSingleWindow"` |
| UI组件初始化 | 遍历子控件 | 使用AutomationId定位 |

**关键方法**：
```python
class WeChatMainWnd:
    def __init__(self):
        # 修改窗口查找
        self.main_win = auto.WindowControl(
            ClassName='mmui::MainWindow',
            Name='微信'
        )
        
        # 修改UI组件初始化
        self._setup_ui()
    
    def _setup_ui(self):
        # 使用AutomationId定位三大组件
        self.navigation_box = NavigationBox(self.main_win)
        self.session_box = SessionBox(self.main_win)
        self.chat_box = ChatBox(self.main_win)
```

#### 3.1.2 `wxauto/ui/sessionbox.py`

**改造内容**：

| 功能 | 3.x实现 | 4.x实现 |
|------|---------|---------|
| 会话列表定位 | 遍历查找 | `AutomationId="session_list"` |
| 切换聊天 | 直接点击 | Ctrl+F搜索机制 |

**关键方法**：
```python
class SessionBox:
    def __init__(self, main_win):
        # 使用AutomationId定位会话列表
        self.session_list = main_win.ListControl(
            AutomationId='session_list'
        )
    
    def switch_chat(self, who, exact=False):
        # 实现Ctrl+F搜索机制
        # 1. 在会话列表中查找
        # 2. 未找到则使用Ctrl+F搜索
        pass
```

#### 3.1.3 `wxauto/ui/chatbox.py`

**改造内容**：

| 功能 | 3.x实现 | 4.x实现 |
|------|---------|---------|
| 消息列表定位 | 遍历查找 | `AutomationId="chat_message_list"` |
| 输入框定位 | 遍历查找EditControl | `AutomationId="chat_input_field"` |
| 发送按钮定位 | ButtonControl | TextControl(主窗口) / ButtonControl(独立窗口) |
| 消息解析 | 基于控件位置 | 启发式规则：短文本=发送者 |

**关键方法**：
```python
class ChatBox:
    def __init__(self, parent_win):
        # 定位核心控件
        self.msg_list = parent_win.ListControl(
            AutomationId='chat_message_list'
        )
        self.input_box = parent_win.EditControl(
            AutomationId='chat_input_field'
        )
        # 发送按钮需兼容两种类型
        self.send_btn = self._find_send_button(parent_win)
    
    def _find_send_button(self, parent_win):
        # 优先尝试TextControl (主窗口)
        btn = parent_win.TextControl(Name='发送(S)')
        if btn.Exists():
            return btn
        # 降级尝试ButtonControl (独立窗口)
        return parent_win.ButtonControl(Name='发送(S)')
    
    def parse_messages(self):
        # 启发式规则解析消息
        # 短文本(<20字符) = 发送者
        # 长文本 = 消息内容
        pass
```

---

## 4. 控件定位策略

### 4.1 定位优先级

**三级降级策略**：

```
1️⃣ AutomationId (最优先) ✅
   └─ session_list, chat_message_list, chat_input_field
   
2️⃣ ClassName + ControlType (降级)
   └─ mmui::RecyclerListView + ListControl
   
3️⃣ Name (最后选择) ⚠️
   └─ "发送(S)", "搜索"
```

### 4.2 核心控件定位表

| 控件 | AutomationId | ClassName | ControlType | Name |
|------|--------------|-----------|-------------|------|
| 主窗口 | - | `mmui::MainWindow` | WindowControl | "微信" |
| 独立窗口 | - | `mmui::ChatSingleWindow` | WindowControl | {联系人名称} |
| 会话列表 | `session_list` | `mmui::XTableView` | ListControl | "会话" |
| 消息列表 | `chat_message_list` | `mmui::RecyclerListView` | ListControl | "消息" |
| 输入框 | `chat_input_field` | `mmui::ChatInputField` | EditControl | {聊天对象} |
| 发送按钮(主) | - | `mmui::XTextView` | TextControl | "发送(S)" |
| 发送按钮(独立) | - | `mmui::XOutlineButton` | ButtonControl | "发送(S)" |
| 搜索框 | - | `mmui::XValidatorTextEdit` | EditControl | "搜索" |

---

## 5. 核心算法设计

### 5.1 消息解析算法

**启发式规则**（准确率目标：≥95%）：

```python
def parse_messages(message_list):
    """解析mmui消息列表
    
    规则：
    1. 时间戳：ClassName包含"ChatTimestampItemView" → 跳过
    2. 系统消息：Name包含特殊字符 → 识别为系统消息
    3. 发送者判断：
       - 短文本(<20字符) 且 无换行 → 发送者
       - 长文本 → 消息内容
    4. 消息方向：根据控件顺序和位置判断
    """
    messages = []
    current_sender = None
    
    for item in message_list.GetChildren():
        name = item.Name
        class_name = item.ClassName
        
        # 1. 跳过时间戳
        if 'TimestampItemView' in class_name:
            continue
        
        # 2. 系统消息
        if is_system_message(name):
            messages.append({
                'type': 'system',
                'content': name
            })
            continue
        
        # 3. 启发式判断
        if class_name in ['mmui::ChatTextItemView', 'mmui::ChatBubbleItemView']:
            if len(name) < 20 and '\n' not in name:
                # 短文本 → 发送者
                current_sender = name
            else:
                # 长文本 → 消息内容
                messages.append({
                    'sender': current_sender or 'self',
                    'content': name,
                    'type': 'text'
                })
    
    return messages
```

### 5.2 聊天切换算法

**Ctrl+F搜索机制**：

```python
def switch_chat(who, exact=False):
    """切换到指定聊天对象
    
    流程：
    1. 在会话列表中查找（快速路径）
    2. 未找到则使用Ctrl+F搜索（慢速路径）
    """
    # 1. 快速路径：会话列表查找
    session_list = self.session_box.get_sessions()
    for session in session_list:
        if match_name(session.name, who, exact):
            session.click()
            return True
    
    # 2. 慢速路径：Ctrl+F搜索
    search_box = self.main_win.EditControl(Name='搜索')
    search_box.SendKeys('{Ctrl}f')
    time.sleep(0.3)
    search_box.SendKeys(who)
    time.sleep(0.5)
    
    # 选择第一个结果
    result = search_box.GetNextSibling()
    if result.Exists():
        result.Click()
        return True
    
    return False
```

### 5.3 独立窗口架构算法

**独立窗口有两种使用场景**：

#### 5.3.1 监听场景（核心功能）

**监听列表业务规则** ⚠️：
- **范围限制**：只有通过`AddListenChat()`添加到监听列表的联系人才会被监听
- **独立窗口必需**：监听列表中的每个联系人必须打开独立窗口（mmui::ChatSingleWindow）
- **自动回复范围**：只对监听列表中的联系人触发callback和自动回复
- **非监听列表消息**：不在监听列表中的联系人发来的消息不会触发任何回调

**实现算法**：

```python
def add_listen_chat(name, callback):
    """添加监听对象到监听列表
    
    策略：
    1. 将联系人添加到监听列表（listen_list）
    2. 为该联系人打开独立窗口（mmui::ChatSingleWindow）
    3. 在独立线程中循环读取该窗口的消息
    4. 新消息触发callback（仅限监听列表中的联系人）
    
    优势：
    - 无需切换窗口，并行读取多个对象的消息
    - 明确的监听范围，避免误触发
    """
    # 1. 添加到监听列表
    self.listen_list.append(name)
    logger.info(f"已将 {name} 添加到监听列表")
    
    # 2. 打开独立窗口
    self.session_box.open_separate_window(name)
    time.sleep(1)
    
    # 3. 获取独立窗口
    chat_win = auto.WindowControl(
        ClassName='mmui::ChatSingleWindow',
        Name=name
    )
    
    if not chat_win.Exists():
        logger.error(f"无法打开 {name} 的独立窗口")
        self.listen_list.remove(name)
        raise Exception(f"独立窗口打开失败: {name}")
    
    # 4. 创建Chat实例
    chat = Chat(chat_win, name)
    self.chat_instances[name] = chat  # 保存实例
    
    # 5. 在线程池中启动监听
    def listen_loop():
        """监听循环 - 仅处理监听列表中的联系人"""
        last_msg_hash = None
        while self.running and name in self.listen_list:
            try:
                # 检查独立窗口是否还存在
                if not chat_win.Exists():
                    logger.warning(f"{name} 的独立窗口已关闭，尝试重新打开")
                    self.session_box.open_separate_window(name)
                    time.sleep(1)
                
                # 读取新消息
                msgs = chat.get_new_messages()
                for msg in msgs:
                    msg_hash = hash(msg)
                    if msg_hash != last_msg_hash:
                        # 触发回调（仅限监听列表中的联系人）
                        callback(msg, chat)
                        last_msg_hash = msg_hash
                
            except Exception as e:
                logger.error(f"监听 {name} 时发生错误: {e}")
            
            time.sleep(WxParam.LISTEN_INTERVAL)
        
        logger.info(f"已停止监听 {name}")
    
    self.thread_pool.submit(listen_loop)
    return chat

def remove_listen_chat(name):
    """从监听列表中移除联系人"""
    if name in self.listen_list:
        self.listen_list.remove(name)
        logger.info(f"已将 {name} 从监听列表中移除")
        
        # 关闭独立窗口
        if name in self.chat_instances:
            chat_win = self.chat_instances[name].window
            if chat_win.Exists():
                chat_win.Close()
            del self.chat_instances[name]
```

#### 5.3.2 监听列表中的消息发送

**在监听回调中发送消息** ⚠️：

```python
def message_callback(msg, chat):
    """监听回调函数 - 仅监听列表中的联系人会触发
    
    业务规则：
    - 只有监听列表中的联系人发来的消息会触发此回调
    - 使用chat对象直接在独立窗口中发送回复
    - 无需切换窗口，直接操作当前独立窗口
    """
    who = chat.who
    msg_type = msg.type
    sender = msg.sender
    content = msg.content
    
    # 判断是否需要回复（仅限监听列表中的联系人）
    if who in self.listen_list:
        # 业务逻辑：根据消息内容决定是否回复
        if should_reply(content, sender):
            # 直接在当前独立窗口中发送回复
            reply = generate_reply(content)
            chat.SendMsg(reply, at=sender)
            logger.info(f"[自动回复] {who} - {sender}: {reply}")
    else:
        # 不在监听列表中，不应该触发回调
        logger.warning(f"收到非监听列表联系人 {who} 的消息，忽略")

def send_msg_to_listen_chat(who, msg):
    """向监听列表中的联系人发送消息
    
    策略：
    - 如果联系人在监听列表中，直接使用已有的独立窗口
    - 如果不在监听列表中，使用主窗口切换模式
    """
    if who in self.chat_instances:
        # 在监听列表中，使用已有的独立窗口
        chat = self.chat_instances[who]
        chat.SendMsg(msg)
        logger.info(f"使用独立窗口发送消息到 {who}")
    else:
        # 不在监听列表中，使用主窗口
        self.ChatWith(who)
        self.SendMsg(msg)
        logger.info(f"使用主窗口发送消息到 {who}")
```

#### 5.3.3 两种窗口模式对比

| 维度 | 主窗口模式 | 独立窗口模式（监听专用） |
|------|-----------|----------------------|
| **适用场景** | 普通消息收发、聊天切换 | **仅用于监听列表中的联系人** ⚠️ |
| **窗口数量** | 1个主窗口 | 1个主窗口 + N个独立窗口（N=监听列表大小） |
| **切换成本** | 需要切换聊天对象（Ctrl+F搜索） | 无需切换，每个监听对象独立窗口 |
| **内存占用** | 低 | 稍高（每个窗口约10-20MB） |
| **监听性能** | 需要频繁切换（不适合监听） | 并行读取，性能最优 ⭐ |
| **触发回调** | 不触发 | **仅监听列表中的联系人触发** |
| **使用范围** | 所有联系人 | **仅限监听列表** |

**实现策略** ⚠️：
- **主窗口模式**（默认）：用于所有普通消息收发和聊天切换
- **独立窗口模式**（监听专用）：
  - 仅通过`AddListenChat()`添加的联系人使用
  - 必须打开独立窗口（mmui::ChatSingleWindow）
  - 只有监听列表中的联系人才会触发callback
  - 移除监听时关闭独立窗口
```

---

## 6. 兼容性设计

### 6.1 API兼容性保证

**所有公共接口100%兼容**：

| API | 3.x签名 | 4.x签名 | 兼容性 |
|-----|---------|---------|--------|
| `WeChat()` | `__init__(self)` | `__init__(self)` | ✅ 完全兼容 |
| `SendMsg()` | `SendMsg(msg, who, at)` | `SendMsg(msg, who, at)` | ✅ 完全兼容 |
| `GetNewMessage()` | `GetNewMessage()` | `GetNewMessage()` | ✅ 完全兼容 |
| `ChatWith()` | `ChatWith(who, exact)` | `ChatWith(who, exact)` | ✅ 完全兼容 |
| `SendFiles()` | `SendFiles(files, who)` | `SendFiles(files, who)` | ✅ 完全兼容 |
| `AddListenChat()` | `AddListenChat(name, callback)` | `AddListenChat(name, callback)` | ✅ 完全兼容 |
| `wx.nickname` | 属性 | 属性 | ✅ 完全兼容 |
| `WxParam.*` | 所有配置参数 | 所有配置参数 | ✅ 完全兼容 |

### 6.2 降级策略

**控件定位降级**：
```python
def find_control_with_fallback(parent, **kwargs):
    """带降级的控件查找
    
    优先级：AutomationId → ClassName → Name
    """
    # 1. 尝试AutomationId
    if 'AutomationId' in kwargs:
        ctrl = parent.Control(AutomationId=kwargs['AutomationId'])
        if ctrl.Exists():
            return ctrl
    
    # 2. 降级到ClassName
    if 'ClassName' in kwargs:
        ctrl = parent.Control(ClassName=kwargs['ClassName'])
        if ctrl.Exists():
            return ctrl
    
    # 3. 最后尝试Name
    if 'Name' in kwargs:
        ctrl = parent.Control(Name=kwargs['Name'])
        if ctrl.Exists():
            return ctrl
    
    raise ControlNotFoundError()
```

**独立窗口降级**：
```python
def add_listen_chat_with_fallback(name, callback):
    """监听功能降级策略
    
    1. 优先使用独立窗口（性能最优）
    2. 独立窗口失败则降级到主窗口切换模式
    """
    try:
        # 尝试独立窗口模式
        return self._add_listen_with_separate_window(name, callback)
    except Exception as e:
        logger.warning(f"独立窗口模式失败，降级到主窗口模式: {e}")
        # 降级到主窗口切换模式
        return self._add_listen_with_main_window(name, callback)
```

---

## 7. 性能优化

### 7.1 性能目标

| 指标 | 目标值 | 测试方法 |
|------|--------|----------|
| 消息发送响应 | < 1秒 (P95) | 100次发送取P95值 |
| 消息接收延迟 | < 1.5秒 (P95) | 监听模式下新消息感知时间 |
| 聊天切换速度 | < 1秒 (P95) | 100次切换取P95值 |
| 监听性能 | ≤ 120% (vs 3.x) | CPU和内存占用对比 |

### 7.2 优化策略

**1. 使用AutomationId定位**
- 比遍历查找快5-10倍
- 稳定性更高

**2. 独立窗口架构**
- 无需频繁切换聊天
- 并行读取多个对象的消息

**3. 缓存机制**
- 缓存常用控件引用
- 避免重复查找

**4. 消息哈希去重**
- 避免重复处理相同消息
- 使用简单hash函数

---

## 8. 异常处理

### 8.1 异常分类

| 异常类型 | 处理策略 | 示例 |
|----------|----------|------|
| **前置条件异常** | 文档说明，用户准备 | Windows讲述人需手动启动 |
| **控件查找异常** | 降级策略 + 重试 | AutomationId不存在 |
| **网络异常** | 返回失败状态 + 重试(3次) | 消息发送失败 |
| **回调异常** | 捕获并记录，不影响主流程 | callback函数报错 |

### 8.2 异常处理示例

```python
class WeChatInitError(Exception):
    """微信初始化异常"""
    pass

def __init__(self):
    """初始化微信窗口
    
    注意：使用前请手动启动Windows讲述人（Win+Ctrl+Enter）
    """
    # 查找主窗口（带重试）
    max_retries = 3
    for i in range(max_retries):
        try:
            self.main_win = auto.WindowControl(
                ClassName='mmui::MainWindow'
            )
            if self.main_win.Exists():
                break
        except Exception as e:
            if i == max_retries - 1:
                raise WeChatInitError(
                    f"无法找到微信主窗口: {e}\n"
                    "请确保微信已登录且Windows讲述人已启动（Win+Ctrl+Enter）。"
                )
            time.sleep(1)
```

---

---

## 9. 详细实现方案

### 9.1 main.py改造细节

**WeChatMainWnd类改造**：

```python
class WeChatMainWnd:
    """微信主窗口类 - 4.x版本"""
    
    def __init__(self):
        # 查找mmui主窗口
        self.main_win = auto.WindowControl(
            ClassName='mmui::MainWindow',
            Name='微信',
            searchDepth=1
        )
        
        if not self.main_win.Exists(maxSearchSeconds=5):
            raise Exception("未找到微信主窗口，请确保微信已登录")
        
        # 初始化三大UI组件
        self._setup_ui()
    
    def _setup_ui(self):
        """初始化UI组件"""
        # 导航栏
        self.navigation_box = NavigationBox(self.main_win)
        
        # 会话列表 (使用AutomationId)
        self.session_box = SessionBox(self.main_win)
        
        # 聊天框 (使用AutomationId)
        self.chat_box = ChatBox(self.main_win)
```

**WeChatSubWnd类改造**：

```python
class WeChatSubWnd:
    """微信独立聊天窗口 - 4.x版本"""
    
    def __init__(self, who):
        # 查找独立聊天窗口
        self.chat_win = auto.WindowControl(
            ClassName='mmui::ChatSingleWindow',
            Name=who,
            searchDepth=1
        )
        
        if not self.chat_win.Exists(maxSearchSeconds=3):
            raise Exception(f"未找到 {who} 的独立窗口")
        
        # 初始化聊天框（独立窗口只有ChatBox）
        self.chat_box = ChatBox(self.chat_win, is_separate=True)
    
    @property
    def who(self):
        """返回聊天对象名称"""
        return self.chat_win.Name
```

### 9.2 sessionbox.py改造细节

```python
class SessionBox:
    """会话列表管理类 - 4.x版本"""
    
    def __init__(self, main_win):
        self.main_win = main_win
        
        # 使用AutomationId定位会话列表
        self.session_list = main_win.ListControl(
            AutomationId='session_list',
            searchDepth=10
        )
        
        if not self.session_list.Exists():
            # 降级到ClassName
            self.session_list = main_win.ListControl(
                ClassName='mmui::XTableView',
                Name='会话'
            )
    
    def get_sessions(self):
        """获取所有会话"""
        sessions = []
        for item in self.session_list.GetChildren():
            sessions.append({
                'name': item.Name,
                'control': item
            })
        return sessions
    
    def switch_chat(self, who, exact=False):
        """切换到指定聊天
        
        Args:
            who: 聊天对象名称
            exact: 是否精确匹配
        
        Returns:
            bool: 是否成功切换
        """
        # 1. 快速路径：在会话列表中查找
        for session in self.get_sessions():
            if self._match_name(session['name'], who, exact):
                session['control'].Click()
                time.sleep(0.3)
                return True
        
        # 2. 慢速路径：使用Ctrl+F搜索
        return self._search_and_switch(who)
    
    def _search_and_switch(self, who):
        """通过Ctrl+F搜索切换聊天"""
        # 定位搜索框
        search_box = self.main_win.EditControl(
            ClassName='mmui::XValidatorTextEdit',
            Name='搜索'
        )
        
        if not search_box.Exists():
            return False
        
        # 激活搜索框
        search_box.Click()
        time.sleep(0.2)
        
        # 输入搜索内容
        search_box.SendKeys(who)
        time.sleep(0.5)
        
        # 选择第一个结果并回车
        search_box.SendKeys('{Enter}')
        time.sleep(0.3)
        
        # 关闭搜索框
        search_box.SendKeys('{Esc}')
        
        return True
    
    def _match_name(self, name, target, exact):
        """匹配名称"""
        if exact:
            return name == target
        else:
            return target in name
    
    def open_separate_window(self, who):
        """打开独立聊天窗口
        
        Args:
            who: 聊天对象名称
        
        Returns:
            WeChatSubWnd: 独立窗口对象
        """
        # 先切换到该聊天
        self.switch_chat(who)
        time.sleep(0.3)
        
        # 发送快捷键打开独立窗口（通常是双击或右键菜单）
        # 具体实现需要根据微信4.x的实际操作确定
        # 这里假设双击会话项可以打开独立窗口
        for session in self.get_sessions():
            if who in session['name']:
                session['control'].DoubleClick()
                time.sleep(0.5)
                break
        
        # 返回独立窗口对象
        return WeChatSubWnd(who)
```

### 9.3 chatbox.py改造细节

```python
class ChatBox:
    """聊天框管理类 - 4.x版本"""
    
    def __init__(self, parent_win, is_separate=False):
        self.parent_win = parent_win
        self.is_separate = is_separate
        
        # 定位消息列表（使用AutomationId）
        self.msg_list = parent_win.ListControl(
            AutomationId='chat_message_list',
            searchDepth=15
        )
        
        if not self.msg_list.Exists():
            # 降级到ClassName
            self.msg_list = parent_win.ListControl(
                ClassName='mmui::RecyclerListView',
                Name='消息'
            )
        
        # 定位输入框
        self.input_box = parent_win.EditControl(
            AutomationId='chat_input_field',
            searchDepth=15
        )
        
        # 定位发送按钮（兼容两种类型）
        self.send_btn = self._find_send_button()
    
    def _find_send_button(self):
        """查找发送按钮（兼容主窗口和独立窗口）"""
        if self.is_separate:
            # 独立窗口：ButtonControl
            btn = self.parent_win.ButtonControl(
                ClassName='mmui::XOutlineButton',
                Name='发送(S)'
            )
        else:
            # 主窗口：TextControl
            btn = self.parent_win.TextControl(
                ClassName='mmui::XTextView',
                Name='发送(S)'
            )
        
        if btn.Exists():
            return btn
        
        # 降级：尝试另一种类型
        if self.is_separate:
            return self.parent_win.TextControl(Name='发送(S)')
        else:
            return self.parent_win.ButtonControl(Name='发送(S)')
    
    def send_text(self, text, at=None):
        """发送文本消息
        
        Args:
            text: 消息内容
            at: @的用户名（可选）
        
        Returns:
            bool: 是否发送成功
        """
        try:
            # 清空输入框
            self.input_box.Click()
            time.sleep(0.1)
            self.input_box.SendKeys('{Ctrl}a')
            self.input_box.SendKeys('{Delete}')
            
            # 处理@消息
            if at:
                self.input_box.SendKeys(f'@{at} ')
                time.sleep(0.3)
            
            # 输入消息（处理换行）
            for line in text.split('\n'):
                self.input_box.SendKeys(line)
                if '\n' in text:
                    self.input_box.SendKeys('{Shift}{Enter}')
            
            time.sleep(0.2)
            
            # 点击发送按钮
            self.send_btn.Click()
            time.sleep(0.3)
            
            return True
        
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            return False
    
    def send_file(self, file_path):
        """发送文件
        
        Args:
            file_path: 文件路径
        
        Returns:
            bool: 是否发送成功
        """
        try:
            # 使用剪贴板粘贴方式发送
            import pyperclip
            
            # 复制文件到剪贴板
            pyperclip.copy(file_path)
            
            # 点击输入框
            self.input_box.Click()
            time.sleep(0.1)
            
            # 粘贴
            self.input_box.SendKeys('{Ctrl}v')
            time.sleep(WxParam.SEND_FILE_TIMEOUT)
            
            # 发送
            self.send_btn.Click()
            time.sleep(0.5)
            
            return True
        
        except Exception as e:
            logger.error(f"发送文件失败: {e}")
            return False
    
    def get_messages(self):
        """获取消息列表
        
        Returns:
            list: 消息对象列表
        """
        messages = []
        current_sender = None
        
        try:
            items = self.msg_list.GetChildren()
            
            for item in items:
                name = item.Name
                class_name = item.ClassName
                
                # 跳过时间戳
                if 'TimestampItemView' in class_name:
                    continue
                
                # 系统消息
                if self._is_system_message(name):
                    messages.append(SystemMessage(name))
                    continue
                
                # 文本消息解析（启发式规则）
                if class_name in ['mmui::ChatTextItemView', 'mmui::ChatBubbleItemView']:
                    if len(name) < 20 and '\n' not in name:
                        # 短文本 → 发送者
                        current_sender = name
                    else:
                        # 长文本 → 消息内容
                        msg = TextMessage(
                            content=name,
                            sender=current_sender or 'self'
                        )
                        messages.append(msg)
                
                # 图片消息
                elif 'ImageItemView' in class_name:
                    msg = ImageMessage(
                        sender=current_sender or 'self',
                        control=item
                    )
                    messages.append(msg)
                
                # 文件消息
                elif 'FileItemView' in class_name:
                    msg = FileMessage(
                        sender=current_sender or 'self',
                        filename=name,
                        control=item
                    )
                    messages.append(msg)
        
        except Exception as e:
            logger.error(f"获取消息失败: {e}")
        
        return messages
    
    def _is_system_message(self, text):
        """判断是否为系统消息"""
        system_keywords = [
            '加入了群聊',
            '修改群名为',
            '你已添加',
            '开启了朋友验证'
        ]
        return any(kw in text for kw in system_keywords)
```

---

## 10. 测试方案

### 10.1 单元测试

**测试文件结构**：
```
tests/
├── test_main.py        # 主窗口测试
├── test_sessionbox.py  # 会话管理测试
├── test_chatbox.py     # 聊天框测试
└── test_integration.py # 集成测试
```

**核心测试用例**：

```python
# test_chatbox.py
def test_send_text_message():
    """测试发送文本消息"""
    wx = WeChat()
    result = wx.SendMsg('测试消息', who='文件传输助手')
    assert result.success == True

def test_send_at_message():
    """测试发送@消息"""
    wx = WeChat()
    result = wx.SendMsg('测试@', who='测试群', at='张三')
    assert result.success == True

def test_send_multiline_message():
    """测试发送多行消息"""
    wx = WeChat()
    text = '第一行\n第二行\n第三行'
    result = wx.SendMsg(text, who='文件传输助手')
    assert result.success == True

def test_get_new_messages():
    """测试获取新消息"""
    wx = WeChat()
    wx.ChatWith('文件传输助手')
    msgs = wx.GetNewMessage()
    assert isinstance(msgs, list)
    for msg in msgs:
        assert hasattr(msg, 'content')
        assert hasattr(msg, 'sender')
```

### 10.2 集成测试

```python
# test_integration.py
def test_full_workflow():
    """测试完整工作流"""
    # 1. 初始化
    wx = WeChat()
    assert wx.nickname is not None
    
    # 2. 切换聊天
    assert wx.ChatWith('文件传输助手') == True
    
    # 3. 发送消息
    assert wx.SendMsg('集成测试消息').success == True
    time.sleep(1)
    
    # 4. 获取消息
    msgs = wx.GetNewMessage()
    assert len(msgs) > 0
    
    # 5. 发送文件
    assert wx.SendFiles('test.png').success == True

def test_listen_workflow():
    """测试监听工作流"""
    wx = WeChat()
    
    # 回调函数
    received_msgs = []
    def callback(msg, chat):
        received_msgs.append(msg)
        # 自动回复
        chat.SendMsg('自动回复: ' + msg.content)
    
    # 添加监听
    wx.AddListenChat('测试好友', callback)
    
    # 等待接收消息
    time.sleep(5)
    
    # 验证
    assert len(received_msgs) > 0
    
    # 移除监听
    wx.RemoveListenChat('测试好友')
```

### 10.3 性能测试

```python
# test_performance.py
def test_send_message_performance():
    """测试消息发送性能"""
    wx = WeChat()
    wx.ChatWith('文件传输助手')
    
    times = []
    for i in range(100):
        start = time.time()
        wx.SendMsg(f'性能测试{i}')
        times.append(time.time() - start)
    
    # P95性能
    p95 = sorted(times)[int(len(times) * 0.95)]
    assert p95 < 1.0, f"P95性能不达标: {p95}秒"

def test_listen_performance():
    """测试监听性能"""
    import psutil
    
    wx = WeChat()
    
    # 记录初始资源占用
    process = psutil.Process()
    mem_before = process.memory_info().rss / 1024 / 1024  # MB
    cpu_before = process.cpu_percent()
    
    # 添加5个监听对象
    for i in range(5):
        wx.AddListenChat(f'测试对象{i}', lambda msg, chat: None)
    
    time.sleep(10)
    
    # 记录监听后资源占用
    mem_after = process.memory_info().rss / 1024 / 1024
    cpu_after = process.cpu_percent()
    
    # 验证
    assert mem_after < 200, f"内存占用过高: {mem_after}MB"
    assert cpu_after < 20, f"CPU占用过高: {cpu_after}%"
```

---

## 11. 部署和迁移

### 11.1 部署步骤

**1. 环境准备**：
```bash
# 安装Python 3.9+
python --version

# 启动Windows讲述人
# 快捷键: Win + Ctrl + Enter

# 安装依赖
pip install uiautomation pyperclip comtypes
```

**2. 代码部署**：
```bash
# 备份原wxauto库
cp -r wxauto wxauto_3.x_backup

# 替换新版本
cp -r wxauto_4.x/wxauto ./wxauto

# 验证安装
python -c "from wxauto import WeChat; print('安装成功')"
```

**3. 验证测试**：
```python
# test_deployment.py
from wxauto import WeChat

# 基础功能测试
wx = WeChat()
print(f"登录用户: {wx.nickname}")

# 发送测试消息
wx.SendMsg('部署测试', who='文件传输助手')
print("✅ 部署成功")
```

### 11.2 迁移指南

**从3.x迁移到4.x**：

| 步骤 | 操作 | 注意事项 |
|------|------|----------|
| 1. 升级微信 | 安装微信4.x客户端 | 登录后再进行后续步骤 |
| 2. 启动讲述人 | Win+Ctrl+Enter | 必须启动，否则无法使用 |
| 3. 更新wxauto库 | `pip install wxauto==4.0` | 或手动替换文件 |
| 4. 运行现有脚本 | 无需修改代码，直接运行 | API 100%兼容 |
| 5. 验证功能 | 测试关键业务流程 | 重点测试监听和转发功能 |

**兼容性检查清单**：
- ✅ `WeChat()` 初始化成功
- ✅ `wx.nickname` 返回正确昵称
- ✅ `SendMsg()` 发送成功
- ✅ `GetNewMessage()` 获取消息
- ✅ `ChatWith()` 切换聊天
- ✅ `SendFiles()` 发送文件
- ✅ `AddListenChat()` 监听功能
- ✅ `msg.forward()` 消息转发

---

## 12. 附录

### 12.1 控件树对照表

| 功能 | 3.x控件路径 | 4.x控件路径 |
|------|-------------|-------------|
| 主窗口 | `WeChatMainWndForPC` | `mmui::MainWindow` |
| 会话列表 | 遍历查找ListControl | `AutomationId="session_list"` |
| 消息列表 | 遍历查找ListControl | `AutomationId="chat_message_list"` |
| 输入框 | 遍历查找EditControl | `AutomationId="chat_input_field"` |
| 发送按钮 | ButtonControl | TextControl(主) / ButtonControl(独立) |
| 独立窗口 | `ChatWnd` | `mmui::ChatSingleWindow` |

### 12.2 常见问题

**Q1: Windows讲述人如何启动？**
A: 按快捷键 `Win + Ctrl + Enter`

**Q2: 消息解析准确率如何提升？**
A: 
- 使用更复杂的启发式规则
- 结合控件位置和顺序判断
- 添加机器学习模型（可选）

**Q3: 独立窗口无法打开怎么办？**
A: 系统会自动降级到主窗口切换模式，功能不受影响

**Q4: 性能不及3.x版本怎么办？**
A:
- 检查是否使用了AutomationId定位
- 检查是否启用了独立窗口监听
- 优化消息哈希和缓存机制

### 12.3 参考资料

- **技术方案文档**: `微信4.x自动化完整技术方案.md`
- **需求文档**: `spec/requirements.md`
- **原wxauto源码**: `wxauto/` 目录
- **UIAutomation文档**: [Microsoft官方文档](https://docs.microsoft.com/en-us/windows/win32/winauto/entry-uiauto-win32)

---

**文档版本**: v1.0  
**最后更新**: 2025-11-08  
**状态**: ✅ 完整版
