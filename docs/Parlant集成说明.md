# Parlant 思路与舌象诊断应用集成说明

## 1. Parlant 概览

### 1.1 项目定位

Parlant 是一个开源的对话式 AI 引擎/Agent 框架，核心目标是：

- 在 **真实业务场景**（尤其是金融、法律、医疗、政府等强合规领域）中，
- 让基于 LLM 的聊天机器人（Agent）**稳定、可靠地遵守业务规则与合规要求**，
- 而不是依赖一段超长 Prompt 或简单的“违规就全盘拒答”的 Guardrail。

官方网站：https://www.parlant.io/

典型使用场景包括：

- 受监管金融服务的客服与顾问；
- 法律咨询与合同解释；
- 品牌形象要求高的客服与市场沟通；
- 医疗健康沟通与随访；
- 政府与公共服务代理；
- 个人事务代理等。

### 1.2 主要痛点与 Parlant 的解决思路

常见的 LLM Agent 实践中，经常遇到的问题：

- **可靠性差**：同一问题多次问答结果不一致，容易跑题；
- **合规风险**：在金融/医疗等场景中乱给建议，带来法律和声誉风险；
- **调试困难**：
  - 依赖巨长 Prompt，一旦新增规则或例外，很难预测对整体行为的影响；
  - Guardrail 过于“粗暴”，一违规就整轮拒答，用户体验差。

Parlant 的核心解决方案可以概括为：

1. **Guideline（行为准则）驱动**：
   - 把对 Agent 的各种约束拆分为一条条独立的 Guideline：
     - 语气和风格约束；
     - 知识边界和允许/禁止信息；
     - 合规条款和敏感内容限制；
     - 针对特定业务流程的操作规程等。
2. **动态匹配与组合**：
   - 在每一轮对话中，根据当前上下文动态选择“本轮需要生效的 Guideline 子集”，
   - 而不是让模型一次性读完所有规则。
3. **自检（Self-Critique）与持续重检**：
   - 在生成最终答复前，让 Agent 根据已匹配的 Guideline 对自己进行一轮或多轮“自审”；
   - 如果发现不符合 Guideline，则进行重写或外层拦截。
4. **可解释性与调试友好**：
   - 记录每轮对话中激活了哪些 Guideline、发生过哪些违规、自检的过程等，
   - 便于开发者快速定位问题：是 Guideline 写得不清晰、知识库内容有误，还是模型没有遵守规则。

从工程视角看，Parlant 提供的是一种：

> **“基于 Guideline 的动态控制系统 + 自检机制”，
> 把大模型从“黑盒胡思乱想”变成“在规则轨道上运行”的 Agent。**

---

## 2. 舌象诊断应用的核心约束与 Parlant 思路的天然契合点

舌象诊断应用的核心特点：

- **强知识边界**：
  - 所有诊断与用药建议必须“基于且限于” `docs/舌象知识库.md`；
  - 严禁引用外部中医知识，也不能发明新的膏方或证候名称。
- **强格式约束**：
  - 输出固定为四行：
    1. 舌象概述；
    2. 诊断结论；
    3. 用药安排；
    4. 功效说明。
- **合规与安全约束**：
  - 不给出确诊用语，仅提供“调理建议级别”的描述；
  - 无法判断时必须回退到“信息不足，建议线下就医”的保底模板；
  - 不涉及与医学无关的敏感话题。

这些要求与 Parlant 面向金融/医疗等强合规场景的诉求高度一致，自然适合引入 Guideline + 自检 的设计思路。

---

## 3. 在需求文档中的集成（高层需求）

在《舌象诊断应用需求说明.md》中，已经增加了三块与 Parlant 思路直接相关的内容：

### 3.1 舌象特征字段值域（B7）

- 明确约定多模态模型输出的舌象 JSON 字段与取值范围：
  - `tongue_type_codes`：只能取 `T01` ~ `T12`；
  - `body_color`：淡白/淡红/红/绛红/紫暗 等；
  - `body_shape`：正常/略胖/胖大/瘦薄；
  - `coating_color`：白/黄/灰黑；
  - `coating_thickness`：无苔/薄/中等/稍厚/厚腻；
  - 以及齿痕、裂纹、红点、瘀点/瘀斑等布尔或小枚举。
- 要求：多模态 Prompt 必须明确告知模型：
  - **只能在给定枚举中选择值**，不能输出自由自然语言描述。

这相当于为 Agent 建立了一套“**输入特征 Guideline**”：

> 舌象结构描述必须被限制在知识库定义的有限特征空间内，
> 为后续的规则打分和 Guideline 检查奠定基础。

### 3.2 舌象类型与膏方匹配打分（B8）

- **舌象 JSON → T 码**：
  - 为每个 Txx 配置 `must/good/bad` 特征集合；
  - 根据命中情况打分，选得分最高的 1~2 个 T 码。
- **T 码 + 主诉 → 候选膏方**：
  - 从第 4 章膏方条目中提取“典型适用人群/症状”关键词；
  - 把用户主诉归一化为症状标签（用一个小同义词表，如“大便干结”→“便秘”）；
  - 对每个膏方计算：`total_score = a*symptom_score + b*tongue_score`；
  - 选 1～3 个得分最高的膏方作为候选。

这里的打分规则类似于 Parlant 中基于 Guideline 的“**策略选择与工具选择**”：

- 舌象特征决定“属于哪一类 T 码 Guideline”；
- 主诉决定“应该激活哪一类膏方相关 Guideline”；
- 最终由打分结果确定本轮对话里需要重点参考的 KB 片段。

### 3.3 Guideline 驱动与自检机制（3.4）

新增了 **3.4 Guideline 驱动与自检机制（参考 Parlant 思路）**，从需求层明确：

1. **Guideline 概念（G1）**
   - 把约束拆成多个可组合的 Guideline 单元，例如：
     - 知识边界 Guideline：只能使用《舌象知识库》中出现的舌型、证候、膏方名称；
     - 输出格式 Guideline：必须严格输出 4 行；
     - 合规 Guideline：不得给出确诊性措辞与真实处方；
     - 安全 Guideline：屏蔽与医学无关的敏感话题。

2. **Guideline 动态选择（G2）**
   - 每次请求根据：
     - 主诉关键词（便秘、失眠、颈肩痛等）；
     - 舌象 T 码（T02 脾虚舌、T05 痰湿舌等）；
     - 使用场景（普通科普/教学演示）；
   - 动态决定需要激活的 Guideline 集合，用结构化形式写入 Prompt。

3. **自检流程（G3）**
   - 第一轮：文本模型生成候选四行；
   - 第二轮：
     - 使用模型或规则程序逐条检查是否：
       - 严格 4 行且字段含义正确；
       - 未引用 KB 外膏方/证候；
       - 未违反合规/安全 Guideline；
     - 不通过则在相同 Guideline + KB 约束下重写一次；
     - 若仍不合格，则回退“信息不足，建议线下就医”。

4. **可解释性日志（G4）**
   - 日志中记录：
     - 激活的 Guideline 列表；
     - 自检结论与失败原因；
     - 最终输出文本。

---

## 4. 在架构设计中的集成（实现级方案）

在《舌象诊断应用架构设计.md》中，Parlant 思路主要体现在以下几个小节：

### 4.1 舌象特征字段值域（4.3）

- 对 `TongueFeature` 中各字段的枚举值做了实现级定义：
  - `body_color`、`body_shape`、`coating_color`、`coating_thickness`、`teeth_mark`、`cracks`、`special_signs` 等；
- 指明这些枚举值来自 `docs/舌象知识库.md` 中的 1.1 和 1.2；
- 要求 `mllm_client` 在 Prompt 中显式给出“允许值列表”，引导多模态模型只在这些值中选择。

这让“特征空间”与知识库完全对齐，为 Guideline 控制奠定基础。

### 4.2 T 码与膏方打分算法（4.4）

- 给出了 `rules[code].must/good/bad` 的数据结构和伪代码：

```python
score = {code: 0 for code in all_tongue_types}
for code, rule in rules.items():
    if hit_all(rule.must_features, feature_json):
        score[code] += 3 * len(rule.must_features)
    score[code] += count_hits(rule.good_features, feature_json) * 1
    score[code] -= count_hits(rule.bad_features, feature_json) * 2

tongue_type_codes = top_k(score, k=2, threshold=0)
```

- 同时说明了 `symptom_score(f)`、`tongue_score(f)` 与 `total_score(f)` 的组合方式，并使用简单的同义词表归一化主诉。

这部分就是“Parlant 风格的策略选择”，只是我们用的是舌象/膏方规则，而不是通用业务流程。

### 4.3 Guideline 引擎与自检流程（5.3）

在 Prompt 设计章节之后，增加了 **5.3 Guideline 引擎与自检流程（Parlant 风格）**，从实现角度规定：

1. **Guideline 引擎所在模块**
   - 作为 `app/services/reasoning.py` 的一部分，负责：
     - Guideline 配置（知识边界/输出格式/合规/安全）；
     - 基于主诉、T 码、场景的 Guideline 匹配；
     - 将激活的 Guideline 注入 Prompt（以结构化列表形式，而非大段自然语言）。

2. **两阶段推理**
   - 阶段 1：根据 `TongueFeature` + 主诉 + KB + Guideline 构造 Prompt，调用 `llm_client.generate_diagnosis()` 得到候选四行答案；
   - 阶段 2：
     - 方案 A：调用模型，对候选答案 + Guideline 做一次“是否合规 + 不合规原因 + 修订建议”的检查；
     - 方案 B：用规则程序做格式与关键词层面的快速检查；
     - 失败则在同一 Guideline + KB 前提下重写一次，多次失败则回退保底模板。

3. **日志与错误处理衔接**
   - 与第 6 章的“错误处理与回退策略”联动：
     - 每次请求结束时写入：激活 Guideline、各轮自检结论、最终输出；
     - 方便事后判断是 Guideline 问题、知识库问题还是模型输出问题。

---

## 5. 对后续实现的具体指导

基于上述设计，未来编写代码时可以按以下步骤落地 Parlant 思路：

1. **模型与数据结构层**
   - 在 `app/models.py` 中增加：
     - `Guideline` 数据类（包含 ID、类型、描述、适用条件、检查逻辑标识等）；
     - 扩展 `Formula` 结构，增加 `symptom_keywords: list[str]`；
     - 确保 `TongueFeature` 与文档一致。

2. **Guideline 配置层**
   - 在一个独立的 YAML/JSON 中配置所有 Guideline，例如：
     - `guideline_knowledge_boundary`：禁止使用 KB 外证候词；
     - `guideline_output_format_4lines`：必须输出 4 行；
     - `guideline_medical_safety`：禁止出现“确诊”“治愈”等措辞；
     - …

3. **Guideline 匹配层**
   - 在 `reasoning` 中实现：
     - 根据主诉关键词、T 码列表和应用模式（DEBUG/PROD）筛选出需要激活的 Guideline；
     - 将 Guideline 列表嵌入 Prompt 中，使用固定格式（例如 JSON 数组）。

4. **两阶段推理与自检实现**
   - 封装 `generate_candidate()` 与 `self_critique()`：
     - `generate_candidate()`：构造主 Prompt，获取候选四行；
     - `self_critique()`：
       - 调用模型或规则执行 Guideline 检查；
       - 决定是否触发重写或回退保底结果。

5. **日志与监控**
   - 在日志中记录：
     - T 码打分结果；
     - 候选膏方打分；
     - 激活的 Guideline；
     - 自检通过/失败及原因；
     - 最终输出四行文本。

通过以上步骤，你的舌象诊断应用就不仅在“文档层面”参考了 Parlant，
而是在**架构设计与实现层**真正具备了 Parlant 风格的：

- Guideline 驱动行为控制；
- 动态规则匹配；
- 自检与回退机制；
- 可解释的日志与调试路径。
