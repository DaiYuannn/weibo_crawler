# 微博评论爬取工具

一个高效的微博评论爬取工具，支持关键词搜索、多级评论获取和数据导出。

## 📋 功能特性

- 🔍 **关键词搜索**：支持多关键词搜索，可通过注释灵活控制
- 💬 **多级评论**：获取一级和二级评论内容
- 📊 **数据完整**：包含微博内容、发布时间、互动数据等完整信息
- 📁 **CSV导出**：支持中文字符，可用Excel直接打开
- ⚙️ **参数可配**：灵活调整爬取数量和延时参数
- 🛡️ **反爬保护**：随机延时，模拟真实用户行为
- 📝 **日志记录**：详细的运行日志，便于调试和监控

## 📁 项目结构

```
微博爬虫/
├── main.py                    # 主程序文件
├── config.py                  # 配置文件
├── search_keywords.txt        # 搜索关键词文件
├── requirements.txt           # 依赖包列表
├── README.md                  # 项目说明文档
├── output/                    # 输出文件夹
│   ├── weibo_data_*.csv      # 爬取的数据文件
│   └── weibo_crawler.log     # 运行日志
└── tests/                     # 测试文件夹
    ├── test_api.py           # API测试脚本
    ├── test_crawler.py       # 爬虫功能测试
    ├── test_keywords.txt     # 测试关键词
    └── test_weibo_data.csv   # 测试数据样本
```

## 🚀 快速开始

### 1. 环境准备

确保您的Python版本 >= 3.7

```bash
# 安装依赖
pip install -r requirements.txt
```

### 2. 配置关键词

编辑 `search_keywords.txt` 文件，每行一个关键词：

```
人工智能
深度学习
Python编程
# 机器学习    # 以#开头的行会被忽略
科技新闻
```

### 3. 调整配置

编辑 `config.py` 文件调整爬取参数：

```python
# 爬取数量控制
MAX_PAGES_PER_KEYWORD = 2      # 每个关键词最多爬取页数
MAX_WEIBOS_PER_PAGE = 5        # 每页最多爬取微博数
MAX_COMMENTS_PER_WEIBO = 3     # 每条微博最多爬取评论数

# 延时设置（秒）
DELAY_BETWEEN_REQUESTS = (2, 4)  # 请求间延时
DELAY_BETWEEN_PAGES = (3, 5)     # 翻页延时
DELAY_BETWEEN_KEYWORDS = (5, 8)  # 关键词间延时
```

### 4. 运行程序

```bash
python main.py
```

## 📊 输出数据格式

CSV文件包含以下字段：

| 字段名 | 说明 |
|--------|------|
| 关键词 | 搜索使用的关键词 |
| 微博ID | 微博唯一标识符 |
| 微博发布时间 | 微博发布的时间 |
| 微博URL | 微博的完整链接 |
| 微博内容 | 微博的文本内容 |
| 转发数 | 微博转发次数 |
| 评论数 | 微博评论总数 |
| 点赞数 | 微博获赞次数 |
| 发布者 | 微博发布者昵称 |
| 评论ID | 评论唯一标识符 |
| 评论层级 | 1级评论或2级评论 |
| 评论时间 | 评论发布时间 |
| 评论内容 | 评论的文本内容 |
| 评论点赞数 | 评论获赞次数 |
| 评论者 | 评论发布者昵称 |

## ⚙️ 配置说明

### 基本配置

- **MAX_PAGES_PER_KEYWORD**: 控制每个关键词爬取的页数
- **MAX_WEIBOS_PER_PAGE**: 控制每页爬取的微博数量
- **MAX_COMMENTS_PER_WEIBO**: 控制每条微博爬取的评论数量

### 延时配置

为避免被反爬虫机制检测，建议设置合理的延时：

- **DELAY_BETWEEN_REQUESTS**: 单次请求间的延时
- **DELAY_BETWEEN_PAGES**: 翻页操作间的延时  
- **DELAY_BETWEEN_KEYWORDS**: 切换关键词间的延时

### 输出配置

- **OUTPUT_ENCODING**: 输出文件编码（默认utf-8-sig，支持Excel直接打开）
- **LOG_LEVEL**: 日志级别（DEBUG/INFO/WARNING/ERROR）

## 🛠️ 开发与测试

### 运行测试

```bash
# 测试API连接
python tests/test_api.py

# 测试爬虫功能
python tests/test_crawler.py
```

### 调试模式

修改 `config.py` 中的日志级别：

```python
LOG_LEVEL = 'DEBUG'  # 开启详细日志
```

## ⚠️ 注意事项

1. **合法使用**：请遵守微博的使用条款和相关法律法规
2. **频率控制**：避免过于频繁的请求，建议设置合理的延时
3. **数据用途**：仅用于学习研究目的，请勿用于商业用途
4. **网络环境**：确保网络连接稳定，程序会自动重试失败的请求

## 🔧 故障排除

### 常见问题

1. **获取不到数据**
   - 检查网络连接是否正常
   - 确认关键词是否正确
   - 适当增加延时设置

2. **程序运行缓慢**
   - 调整延时参数
   - 减少爬取数量配置

3. **CSV文件乱码**
   - 确保使用支持UTF-8的编辑器
   - Excel用户请选择"UTF-8"编码打开

### 日志分析

查看 `output/weibo_crawler.log` 文件了解详细运行情况：

```bash
# 查看最新日志
tail -f output/weibo_crawler.log
```

## 📄 许可证

本项目仅供学习和研究使用，请遵守相关法律法规和网站使用条款。

## 🤝 贡献

欢迎提交Issue和Pull Request来改进项目！

---

**最后更新时间**: 2025年8月18日
