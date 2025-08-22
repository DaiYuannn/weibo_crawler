# 微博爬虫 v2.1 配置系统使用指南

## 🎯 配置系统特性

### ✨ 智能配置加载
- **优先使用** `config.py` 中的配置
- **自动回退** 缺失参数使用默认值
- **错误处理** 配置文件损坏时自动使用默认配置

### 🎨 六种数据保存模板

| 模板名称 | 描述 | 保存字段数 | 适用场景 |
|---------|------|-----------|----------|
| `full` | 完整模式 | 15/15 | 完整数据收集，深度分析 |
| `basic` | 基础模式 | 7/15 | 日常使用，核心信息 |
| `weibo_only` | 仅微博模式 | 9/15 | 只关注微博内容 |
| `comment_only` | 仅评论模式 | 6/15 | 专注评论分析 |
| `minimal` | 精简模式 | 3/15 | 快速采样，文本挖掘 |
| `user` | 用户自定义 | 自定义 | 个性化需求 |

## 🛠️ 配置使用方法

### 方法1：使用预设模板（推荐）
```python
# 在 config.py 中修改
ACTIVE_TEMPLATE = 'basic'  # 选择你需要的模板
```

### 方法2：使用用户自定义模板
```python
# 在 config.py 中设置
ACTIVE_TEMPLATE = 'user'

# 自定义你的字段配置
USER_TEMPLATE = {
    'keyword': True,              # 保存关键词
    'weibo_content': True,        # 保存微博内容
    'comment_content': True,      # 保存评论内容
    'weibo_time': False,          # 不保存微博时间
    'comment_time': False,        # 不保存评论时间
    'weibo_author': True,         # 保存微博作者
    'comment_author': False,      # 不保存评论作者
    # ... 其他字段
}
```

## 📊 各模板配置概览

### 🔗 Full 模板（完整模式）
保存所有15个字段，适合完整数据收集

### 🎯 Basic 模板（基础模式）
保存核心信息：关键词、微博内容、评论内容、时间、作者信息

### 📝 Weibo_only 模板（仅微博模式）
只保存微博信息，不保存评论相关字段

### 💬 Comment_only 模板（仅评论模式）
主要保存评论相关信息和基础微博内容

### ⚡ Minimal 模板（精简模式）
只保存最核心的内容：关键词、微博内容、评论内容

## 🔧 使用场景配置

### 💡 舆情监控场景
```python
ACTIVE_TEMPLATE = 'basic'
MAX_FIRST_LEVEL_COMMENTS = 10
MAX_SECOND_LEVEL_COMMENTS = 2
```

### 📊 数据研究场景
```python
ACTIVE_TEMPLATE = 'full'
MAX_FIRST_LEVEL_COMMENTS = -1  # 不限制
MAX_SECOND_LEVEL_COMMENTS = -1  # 不限制
```

### ⚡ 快速采样场景
```python
ACTIVE_TEMPLATE = 'minimal'
MAX_FIRST_LEVEL_COMMENTS = 3
MAX_SECOND_LEVEL_COMMENTS = 1
```

### 📝 内容分析场景
```python
ACTIVE_TEMPLATE = 'user'
USER_TEMPLATE = {
    'keyword': True,
    'weibo_content': True,
    'comment_content': True,
    'weibo_time': True,
    'comment_time': True,
    # 其他统计字段设为 False
}
```

## 🚨 注意事项

### ⚠️ 配置文件安全
- 修改 `config.py` 前建议备份
- 确保语法正确，避免 Python 语法错误
- 如果配置文件损坏，程序会自动使用默认配置

### 💾 性能考虑
- 保存字段越多，CSV文件越大
- 网络请求和处理时间会增加
- 建议根据实际需求选择合适的模板

## 🎉 使用示例

### 示例1：切换到基础模式
```python
# 编辑 config.py
ACTIVE_TEMPLATE = 'basic'
```

### 示例2：自定义用户模板
```python
# 编辑 config.py
ACTIVE_TEMPLATE = 'user'

USER_TEMPLATE = {
    'keyword': True,           # 必须保存关键词
    'weibo_content': True,     # 保存微博内容
    'comment_content': True,   # 保存评论内容
    'weibo_author': True,      # 保存作者信息
    'comment_author': True,    # 保存评论者信息
    # 其他字段根据需要设置
}
```

这样就能灵活使用新的配置系统了！ 🚀
