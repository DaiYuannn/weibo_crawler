# 微博爬虫配置文件

# 爬取设置
MAX_PAGES_PER_KEYWORD = 2      # 每个关键词最多爬取页数
MAX_WEIBOS_PER_PAGE = 5        # 每页最多处理微博数量
MAX_COMMENTS_PER_WEIBO = 3     # 每条微博最多处理评论数量

# 延迟设置（秒）
DELAY_BETWEEN_REQUESTS = (2, 4)    # 请求间延迟范围
DELAY_BETWEEN_PAGES = (3, 5)       # 翻页间延迟范围  
DELAY_BETWEEN_KEYWORDS = (5, 8)    # 关键词间延迟范围

# 输出设置
OUTPUT_ENCODING = 'utf-8-sig'      # CSV文件编码
LOG_LEVEL = 'INFO'                 # 日志级别: DEBUG, INFO, WARNING, ERROR
