# 微博爬虫更新日志

## 📋 版本概览

| 版本 | 发布日期 | 主要特性 |
|------|----------|----------|
| **v2.1** | 2025年8月22日 | 🚀 智能配置系统 + 六种数据模板 + 启动优化 |
| **v2.0** | 2025年8月18日 | 🔧 评论控制优化 + 四种控制模式 + 层级管理 |

---

## v2.1 智能配置系统 (2025年8月22日)

### 🚀 重大功能升级

#### 1. 智能配置导入系统
- **智能配置加载**：优先使用 `config.py` 中的配置，缺失参数自动使用默认值
- **安全错误处理**：配置文件损坏时自动回退到默认配置
- **向下兼容**：完全兼容现有配置文件

#### 2. 六种数据保存模板系统

| 模板名称 | 描述 | 适用场景 |
|---------|------|----------|
| `full` | 完整模式(15/15字段) | 深度分析 |
| `basic` | 基础模式(7/15字段) | 日常使用 |
| `weibo_only` | 仅微博模式(9/15字段) | 微博内容分析 |
| `comment_only` | 仅评论模式(6/15字段) | 评论分析 |
| `minimal` | 精简模式(3/15字段) | 文本挖掘 |
| `user` | 用户自定义 | 个性化需求 |

**使用方法**：
```python
# 预设模板
ACTIVE_TEMPLATE = 'basic'

# 用户自定义
ACTIVE_TEMPLATE = 'user'
USER_TEMPLATE = {
    'keyword': True,
    'weibo_content': True,
    'comment_content': True,
    # ... 其他字段自由配置
}
```

#### 3. 启动输出简化优化
- **简洁启动界面**：核心信息展示，减少信息过载
- **emoji视觉优化**：增强可读性和用户体验
- **智能显示**：详细信息仅在DEBUG模式显示

#### 3. 用户自定义模板功能

**新增 USER_TEMPLATE**：
- 用户可以完全自定义要保存的字段
- 支持15个字段的任意组合
- 设置 `ACTIVE_TEMPLATE = 'user'` 即可启用
- 提供详细的字段配置说明

**配置示例**：
```python
# 舆情监控配置
USER_TEMPLATE = {
    'keyword': True,           # 搜索关键词
    'weibo_content': True,     # 微博内容
    'comment_content': True,   # 评论内容
    'weibo_time': True,        # 发布时间
    'weibo_author': True,      # 发布者
    'weibo_id': False,         # 不需要ID
    'weibo_url': False,        # 不需要URL
    'forward_count': False,    # 不需要转发数
    'comment_count': False,    # 不需要评论数
    'like_count': False,       # 不需要点赞数
    'comment_id': False,       # 不需要评论ID
    'comment_level': False,    # 不需要评论层级
    'comment_time': False,     # 不需要评论时间
    'comment_like_count': False, # 不需要评论点赞数
    'comment_author': False,   # 不需要评论者
}
```

### 🛠️ 技术改进

#### 1. 配置加载优化
- **安全加载**：使用 `getattr()` 安全获取配置项
- **默认值保护**：确保所有必要参数都有默认值
- **错误恢复**：配置文件问题时自动使用默认配置
- **状态反馈**：详细的加载状态和错误信息

#### 2. 模板应用逻辑
```python
# 智能模板应用
if ACTIVE_TEMPLATE == 'user':
    SAVE_FIELDS = USER_TEMPLATE.copy()
    print("📝 使用用户自定义模板")
elif ACTIVE_TEMPLATE in SAVE_TEMPLATES:
    SAVE_FIELDS = SAVE_TEMPLATES[ACTIVE_TEMPLATE].copy()
    print(f"🎯 使用预设模板: {ACTIVE_TEMPLATE}")
else:
---

## v2.0 配置优化 (2025年8月18日)

### 🔧 主要改进

#### 1. 评论控制系统重构
**问题解决**：
- 移除冲突的 `MAX_COMMENTS_PER_WEIBO` 参数
- 采用层级控制：一级评论数 + 每个一级评论的二级评论数
- 总评论数 = 一级评论数 + (一级评论数 × 二级评论数)

**四种控制模式**：
| 模式 | 一级评论 | 二级评论 | 适用场景 |
|------|----------|----------|----------|
| 模式1 | 数量控制 | 数量控制 | 日常收集 |
| 模式2 | 数量控制 | 不限制(-1) | 深度互动分析 |
| 模式3 | 不限制(-1) | 数量控制 | 主要观点采样 |
| 模式4 | 不限制(-1) | 不限制(-1) | 完整数据收集 |

#### 2. 字段配置功能
- 新增可配置字段保存功能
- 支持自定义CSV输出内容
- 提供5种预设保存模板

#### 3. 时间过滤功能
- 支持按发布时间过滤微博和评论
- 格式：YYYY-MM-DD

### 🆕 新增配置参数
```python
# 时间过滤
WEIBO_TIME_FILTER = '2025-08-01'
COMMENT_TIME_FILTER = '2025-08-01'

# 字段配置
SAVE_FIELDS = {
    'keyword': True,
    'weibo_content': True,
    # ... 其他字段
}
```

---

## 📈 升级指南

### v1.0 → v2.0
1. 原文件已移至 `archive/` 文件夹
2. 根据需求配置字段保存模板
3. 可选配置时间过滤和评论控制

### v2.0 → v2.1
1. 享受智能配置系统，无需手动配置所有参数
2. 选择合适的数据模板
3. 体验简化的启动界面

---

**最后更新**: 2025年8月22日
```python
MAX_FIRST_LEVEL_COMMENTS = 5       # 5条一级评论
MAX_SECOND_LEVEL_COMMENTS = 3      # 每个一级评论3条二级评论
# 总计：5 + (5 × 3) = 20条评论
```

#### 深度模式（大量评论）
```python
MAX_FIRST_LEVEL_COMMENTS = 10      # 10条一级评论
MAX_SECOND_LEVEL_COMMENTS = 5      # 每个一级评论5条二级评论
# 总计：10 + (10 × 5) = 60条评论
```

#### 只要一级评论
```python
MAX_FIRST_LEVEL_COMMENTS = 10      # 10条一级评论
CRAWL_SECOND_LEVEL_COMMENTS = False # 不爬取二级评论
# 总计：10条评论
```

#### 只要微博不要评论
```python
CRAWL_FIRST_LEVEL_COMMENTS = False  # 不爬取一级评论
CRAWL_SECOND_LEVEL_COMMENTS = False # 不爬取二级评论
# 总计：0条评论
```

### 🛠️ 技术改进

1. **代码清理**：移除了所有对`MAX_COMMENTS_PER_WEIBO`的引用
2. **逻辑优化**：简化了评论爬取循环，提高了代码可读性
3. **配置验证**：添加了配置加载验证，确保参数正确性

### 📚 文档更新

1. 更新了README.md中的配置说明
2. 添加了评论数量计算公式
3. 提供了多种实用的配置场景示例
4. 创建了本更新日志文档

---

**升级建议**：现有用户无需修改配置文件，v2.0完全向下兼容。如需精确控制评论数量，建议参考新的层级控制配置。

---

## 🚀 v2.1 升级指南

### 📋 升级步骤

1. **无需额外操作**：v2.1 完全向下兼容，现有配置自动生效
2. **体验新功能**：尝试不同的预设模板
3. **自定义配置**：使用用户模板创建个性化配置

### 💡 配置建议

#### 从 v2.0 升级到 v2.1

**原有配置保持不变**：
```python
# v2.0 配置继续有效
MAX_FIRST_LEVEL_COMMENTS = 5
MAX_SECOND_LEVEL_COMMENTS = 3
# SAVE_FIELDS 手动配置仍然有效
```

**体验新模板系统**：
```python
# 尝试预设模板
ACTIVE_TEMPLATE = 'basic'  # 或其他模板

# 或使用用户自定义
ACTIVE_TEMPLATE = 'user'
# 然后配置 USER_TEMPLATE
```

### 🔧 故障排除

**配置文件问题**：
- 如果配置文件损坏，程序会自动使用默认配置
- 查看启动日志了解配置加载状态
- 参考 `CONFIG_GUIDE.md` 获取详细配置说明

**模板不生效**：
- 检查 `ACTIVE_TEMPLATE` 设置是否正确
- 确保模板名称拼写正确
- 查看程序启动时的模板加载信息

**字段缺失**：
- 程序会自动补充缺失的配置项
- 查看启动日志中的缺失配置提示
- 参考默认配置补全缺失项

### 📞 技术支持

- **配置指南**：查看 `CONFIG_GUIDE.md`
- **测试脚本**：运行 `python test_config_system.py`
- **示例配置**：参考 `comment_control_modes.py`
