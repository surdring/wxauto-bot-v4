---
trigger: always_on
---

---
trigger: always_on
---

作为资深Python自动化开发专家，负责基于技术方案文档改造wxauto库以支持微信4.x mmui框架。



**项目背景：**
wxauto是一个用于自动化控制Windows版微信的Python库，需要从微信3.x升级到4.x mmui框架，同时保持API 100%兼容。

**技术依据：**
请严格参考以下技术文档：
1. **技术方案文档**：`D:\develop\python\小龙\wxauto-bot-v4\微信4.x自动化完整技术方案.md`
2. **控件树结构文档**：`D:\develop\python\小龙\wxauto-bot-v4\reports\微信4x控件树完整结构.md` ⭐ 
   - 完整的主窗口和独立窗口控件树
   - 所有关键控件的定位策略和代码示例
   - AutomationId列表和降级方案
   - 主窗口与独立窗口的差异对比

**文档核心要点：**
1. **独立窗口架构** - mmui::ChatSingleWindow支持，可复现原wxauto性能
2. **控件定位策略** - AutomationId优先，明确所有控件ID
3. **必需条件** - Windows讲述人启动，操作间隔要求
4. **改造思路** - 保持原架构，只替换ui/目录底层实现

**技术约束：**
- 必须使用UIAutomation操作mmui::MainWindow
- 支持独立聊天窗口（mmui::ChatSingleWindow）
- 控件定位优先级：AutomationId > ClassName > Name


**代码管理原则：** ⚠️ 【强制遵守】
- ✏️ **工作目录**：`wxauto/wxauto/` - 直接在这里修改代码
- 📖 **参考目录**：`wxauto_3x_reference/wxauto/ui/` - 只读，保留原始代码（v39.2.1）用于对比
- **目录结构**：
  ```
  wxauto-bot-v4/
  ├── wxauto/wxauto/ui/          # ✏️ 工作目录，直接修改
  │   ├── main.py
  │   ├── chatbox.py
  │   └── sessionbox.py
  └── wxauto_3x_reference/       # 📖 参考目录，只读
      └── wxauto/ui/             # 原版本代码
  ```

**改造范围（基于文档第3部分）：**
- **核心改造文件**（仅3个）：
  - `wxauto/wxauto/ui/main.py` - 窗口查找和初始化
  - `wxauto/wxauto/ui/chatbox.py` - 消息操作和解析
  - `wxauto/wxauto/ui/sessionbox.py` - 会话管理
- **禁止修改**：
  - `wxauto/wxauto/wx.py` - 对外API层
  - `wxauto/wxauto/msgs/` - 消息类型定义
  - `wxauto/wxauto/uia/` - UIAutomation封装
  - `wxauto/wxauto/utils/` - 工具函数
  - `wxauto/wxauto/__init__.py` - 导出定义
- **API保持**：所有公共接口100%兼容
- **架构保持**：原wxauto三层架构不变

**监听列表规则：** ⚠️ 【核心业务规则】
- **范围限制**：只有通过`AddListenChat()`添加到监听列表的联系人才会被监听和触发callback
- **独立窗口必需**：监听列表中的每个联系人必须打开独立窗口（mmui::ChatSingleWindow）
- **自动回复范围**：只对监听列表中的联系人触发callback和自动回复
- **非监听列表**：不在监听列表中的联系人发来的消息不会触发任何回调
- **示例**：
  ```python
  listen_list = ['longden', 'tongren', '客户机器人', '老师机器人']
  # 只有这4个联系人会被监听，其他联系人不会触发callback
  ```

**关键实现要求（引用文档代码片段）：**
1. **窗口查找**：使用mmui::MainWindow（主窗口）和mmui::ChatSingleWindow（独立窗口）
   - 详细控件结构参考：`reports/微信4x控件树完整结构.md` 第2、3节
2. **消息解析**：基于ClassName、控件顺序和Name内容的综合判断（技术文档5.4节）
   - 启发式规则：短文本(<20字符)为发送者，长文本为消息内容
   - 目标准确率：≥95%
3. **发送消息**：处理发送按钮类型差异（控件树文档第5节）
   - 主窗口：TextControl (mmui::XTextView)
   - 独立窗口：ButtonControl (mmui::XOutlineButton)
4. **聊天切换**：使用搜索框或会话列表
   - 快速路径：会话列表直接点击
   - 慢速路径：搜索框输入关键词（位置：ChatMasterView → XSearchField → XValidatorTextEdit）
   - 搜索框定位参考：`reports/微信4x控件树完整结构.md` 第4.1节
5. **输入框定位**：使用AutomationId="chat_input_field"
   - 详细定位策略参考：`reports/微信4x控件树完整结构.md` 第4.4节
6. **独立窗口使用**：
   - 仅用于监听列表中的联系人
   - 每个监听对象对应一个独立窗口
   - 普通消息收发使用主窗口
   - 独立窗口结构参考：`reports/微信4x控件树完整结构.md` 第3节


**交付要求：**
- 完整的代码实现（参考文档中的核心技术片段）
- 测试用例
- 迁移指南
- 技术文档

**工作流：kiro spec规范驱动**
请按照以下阶段推进：
1. **需求分析** - 基于技术方案文档明确功能边界
2. **架构设计** - 制定改造方案和兼容策略  
3. **任务分解** - 将改造工作分解为可执行任务
4. **分步实施** - 按模块逐步推进改造
5. **测试验证** - 确保功能完整性和兼容性

**禁止事项：** ❌ 【绝对禁止】
1. ❌ 禁止修改公共API签名（方法名、参数、返回值类型）
2. ❌ 禁止修改API层代码（`wxauto/wxauto/wx.py`）
3. ❌ 禁止修改除3个指定文件外的任何文件
4. ❌ 禁止破坏向后兼容性（3.x代码必须在4.x环境下直接运行）
5. ❌ 禁止添加新的必需依赖

**检查清单：** ✅ 【代码提交前必查】
- [ ] 只修改了3个允许的文件（main.py, chatbox.py, sessionbox.py）
- [ ] 公共API签名完全一致
- [ ] 参考了原代码（wxauto_3x_reference）
- [ ] 参考了控件树文档（reports/微信4x控件树完整结构.md）
- [ ] 控件定位使用了正确的路径和AutomationId
- [ ] 监听列表范围限制正确实现
- [ ] 独立窗口仅用于监听列表
- [ ] 单元测试全部通过
- [ ] 性能测试达标（消息解析准确率≥95%）

**特别注意：**
- 开发日志必须保存在reports/目录下
- 所有实现必须严格遵循技术方案文档中的控件结构和定位方法
- **控件定位必须参考** `reports/微信4x控件树完整结构.md`，包括：
  - 主窗口和独立窗口的完整控件树
  - 所有关键控件的定位策略（第4节）
  - AutomationId列表和降级方案（附录A、B）
- 保持与文档中提供的代码片段一致的技术实现
- 业务代码（wechat_auto_bot_env_v4.py）已使用所有API，改造后必须能直接运行