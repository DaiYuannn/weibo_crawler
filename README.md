# 微博评论爬取工具 v2.1

一个功能强大的微博评论爬取工具，提供**智能配置系统**、**六种数据模板**、**可配置数据保存功能**、**时间过滤控制**和**评论层级控制**，让您可以精确控制爬取内容。

## 🆕 v2.1 核心特性

- 🧠 **智能配置系统**：优先使用config.py配置，缺失参数自动使用默认值
- 🎯 **六种数据模板**：full、basic、weibo_only、comment_only、minimal、user自定义
- 🚀 **简洁启动界面**：优化用户体验，显示核心信息
- ✨ **可配置字段保存**：自由选择要保存的数据字段
- 🕒 **时间过滤控制**：只爬取指定日期之后的微博和评论
- 📝 **评论层级控制**：精确控制一级、二级评论的爬取

## 📁 项目结构

```
微博爬虫 v2.1/
├── main.py                    # 主程序文件
├── config.py                  # 配置文件
├── search_keywords.txt        # 搜索关键词文件
├── requirements.txt           # 依赖包列表
├── README.md                  # 项目说明文档
├── CONFIG_GUIDE.md           # 配置系统详细使用指南
├── CHANGELOG.md              # 版本更新日志
├── archive/                   # 存档文件夹（原版本文件）
└── output/                    # 输出文件夹
    ├── weibo_data_*.csv      # 爬取的数据文件
    └── weibo_crawler.log     # 运行日志
```

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置关键词
编辑 `search_keywords.txt` 文件，每行一个关键词：
```
人工智能
深度学习
# 机器学习    # 以#开头的行会被忽略
```

### 3. 选择数据模板
在 `config.py` 中选择模板：
```python
ACTIVE_TEMPLATE = 'basic'  # 可选: full, basic, weibo_only, comment_only, minimal, user
```

### 4. 运行程序
```bash
python main.py
```

## ⚙️ 配置说明

### 🎯 数据模板

| 模板 | 说明 | 适用场景 |
|------|------|----------|
| `full` | 完整模式，保存所有字段 | 深度分析 |
| `basic` | 基础模式，保存核心信息 | 日常使用 |
| `weibo_only` | 仅微博模式 | 微博内容分析 |
| `comment_only` | 仅评论模式 | 评论分析 |
| `minimal` | 精简模式 | 文本挖掘 |
| `user` | 自定义模式 | 个性化需求 |

### 🛠️ 关键参数

```python
# 爬取控制
MAX_PAGES_PER_KEYWORD = 2      # 每关键词页数
MAX_WEIBOS_PER_PAGE = 5        # 每页微博数

# 评论控制 (-1=不限制, 0=不爬取, 正整数=限制数量)
MAX_FIRST_LEVEL_COMMENTS = 5   # 一级评论数
MAX_SECOND_LEVEL_COMMENTS = 3  # 二级评论数

# 时间过滤 (格式: YYYY-MM-DD)
WEIBO_TIME_FILTER = '2024-01-01'    # 微博时间过滤
COMMENT_TIME_FILTER = '2024-01-01'  # 评论时间过滤
```

### 📝 常用场景配置

#### 舆情监控
```python
ACTIVE_TEMPLATE = 'basic'
MAX_FIRST_LEVEL_COMMENTS = 8
MAX_SECOND_LEVEL_COMMENTS = 2
```

#### 深度分析
```python
ACTIVE_TEMPLATE = 'full'
MAX_FIRST_LEVEL_COMMENTS = -1  # 不限制
MAX_SECOND_LEVEL_COMMENTS = -1
```

#### 快速采样
```python
ACTIVE_TEMPLATE = 'minimal'
MAX_FIRST_LEVEL_COMMENTS = 3
MAX_SECOND_LEVEL_COMMENTS = 0  # 不爬取二级评论
```

## 📚 详细文档

- **[CONFIG_GUIDE.md](CONFIG_GUIDE.md)** - 配置系统详细使用指南
- **[CHANGELOG.md](CHANGELOG.md)** - 版本更新日志

## ⚠️ 注意事项

1. **延时设置**：为避免被封IP，建议保持适当的请求延时
2. **数据量控制**：根据需求调整爬取数量，避免过度爬取
3. **配置备份**：修改配置前建议备份原文件

---

**版本**: v2.1 | **更新日期**: 2025年8月22日

---

**版本**: v2.1 | **更新日期**: 2025年8月22日
