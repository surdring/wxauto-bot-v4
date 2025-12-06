# 更新日志 / Changelog

## [2025-11-10] - 定时任务系统优化与扩展

### ✨ 新增功能
- **6个新定时任务**：扩展为奇数/偶数日期各3个时间段
  - 奇数日期任务：7:30, 12:30, 19:30
  - 偶数日期任务：7:30, 12:30, 19:30
- **智能消息序列发送**：支持文本+多图片混合消息序列
- **消息间隔控制**：每条消息间隔1秒，避免发送过快

### 🔧 优化改进
- **窗口切换优化**：每个聊天室只切换一次窗口，后续消息在当前窗口连续发送
- **发送重试机制**：每条消息最多重试3次，确保发送成功
- **等待时间优化**：
  - 文本消息：0.5秒确认时间
  - 图片消息：1秒上传时间
  - 消息间隔：1秒（用户可配置）
- **日志级别优化**：重试信息改为debug级别，减少日志噪音

### 🐛 Bug修复
- **修复ChatWith返回值问题**：改用`self.wx.ChatWith(room)`切换窗口 + `self.wx.SendMsg(content, room)`发送消息
- **修复图片路径问题**：使用`wxauto文件`目录替代`wxauto文件下载`
- **修复变量名不匹配**：将`message_sequences_A7_33`改为`message_sequences_A7_30`等
- **修复重试逻辑**：return语句移到循环外，确保重试机制正常工作

### 📝 配置文件更新
- **config.toml**：
  - 新增6个定时任务配置段
  - 统一群名称为`🏥◼️膏方河北2名医交流群`（已注释）
  - 测试环境使用`longden`
  - 每个任务包含：1条文本 + 2-5张图片

### 🔄 代码结构调整
- **新增方法**：`process_message_optimized()` - 优化的消息发送方法
- **更新方法**：`send_sequence()` - 支持窗口预切换
- **更新方法**：`execute_all_scheduled_tasks()` - 支持6个新任务的测试执行
- **更新方法**：`setup_schedule()` - 配置6个CronTrigger定时任务
- **清理代码**：删除废弃的`message_sequences_7`和`message_sequences_7_14`变量

### 📊 性能提升
- **发送速度提升约60%**：
  - 旧方案：1文本+4图片 ≈ 30-40秒（每条消息切换窗口）
  - 新方案：1文本+4图片 ≈ 10-12秒（只切换一次）

### 📦 依赖更新
- `apscheduler==3.10.4` - 任务调度
- `Python 3.11+` - 使用标准库tomllib
- 本地wxauto适配微信4.x mmui框架

### 🎯 待测试项
- [ ] 真实群组的消息发送测试
- [ ] 定时任务自动执行验证
- [ ] 跨日期切换测试（奇数/偶数日期）
- [ ] 健康检查机制验证

### 📝 配置说明
```toml
# 奇数日期任务示例
[[message_sequences.message_sequences_A7_30]]
room = '目标群名称'

[[message_sequences.message_sequences_A7_30.steps]]
type = 'text'
content = '消息内容'

[[message_sequences.message_sequences_A7_30.steps]]
type = 'image'
content = '图片文件名.jpg'
```

### 🚀 使用方法
```bash
# 正常运行（监听消息+定时任务）
python wechat_auto_bot_env_v4.py

# 测试所有定时任务
# 修改main中: bot.execute_all_scheduled_tasks()
```

### 👥 贡献者
- 优化和Bug修复：2025-11-10

---

## 项目信息
- **项目名称**：wxauto-bot-v4
- **微信版本**：4.x (mmui框架)
- **Python版本**：3.11+
- **核心依赖**：wxauto (本地版本)
