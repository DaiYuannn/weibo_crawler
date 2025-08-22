# 微博爬虫配置文件 v2.0

# 爬取设置
MAX_PAGES_PER_KEYWORD = 2      # 每个关键词最多爬取页数
MAX_WEIBOS_PER_PAGE = 5        # 每页最多处理微博数量
# 注意：评论数量控制改用层级控制，不再使用总数限制
# MAX_COMMENTS_PER_WEIBO 参数已废弃，改用层级控制

# 延迟设置（秒）
DELAY_BETWEEN_REQUESTS = (2, 4)    # 请求间延迟范围
DELAY_BETWEEN_PAGES = (3, 5)       # 翻页间延迟范围  
DELAY_BETWEEN_KEYWORDS = (5, 8)    # 关键词间延迟范围

# 输出设置
OUTPUT_ENCODING = 'utf-8-sig'      # CSV文件编码
LOG_LEVEL = 'INFO'                 # 日志级别: DEBUG, INFO, WARNING, ERROR

# 时间过滤设置
# 设置为None表示不限制时间，设置日期字符串表示过滤该日期之后的内容
# 日期格式示例：'2025-01-01', '2025-08-15' 
WEIBO_TIME_FILTER = None           # 微博发布时间过滤，只爬取此日期之后的微博
COMMENT_TIME_FILTER = None         # 评论发布时间过滤，只爬取此日期之后的评论

# 评论爬取层级控制（v2.0增强版）
# 支持四种控制模式的精确配置

# 基础开关控制
CRAWL_FIRST_LEVEL_COMMENTS = True  # 是否爬取一级评论
CRAWL_SECOND_LEVEL_COMMENTS = True # 是否爬取二级评论

# 高级数量控制
# 设置为 -1 表示不限制数量（爬取全部）
# 设置为 0 表示不爬取
# 设置为正整数表示最大数量限制
MAX_FIRST_LEVEL_COMMENTS = 5       # 每条微博最多爬取一级评论数量（-1=不限制）
MAX_SECOND_LEVEL_COMMENTS = 3      # 每个一级评论最多爬取二级评论数量（-1=不限制）

# 四种控制模式示例：
# 模式1: 一级+二级数量控制
#   MAX_FIRST_LEVEL_COMMENTS = 5, MAX_SECOND_LEVEL_COMMENTS = 3
# 模式2: 一级数量控制+二级不控制  
#   MAX_FIRST_LEVEL_COMMENTS = 5, MAX_SECOND_LEVEL_COMMENTS = -1
# 模式3: 一级不控制+二级控制
#   MAX_FIRST_LEVEL_COMMENTS = -1, MAX_SECOND_LEVEL_COMMENTS = 3
# 模式4: 一级+二级都不控制
#   MAX_FIRST_LEVEL_COMMENTS = -1, MAX_SECOND_LEVEL_COMMENTS = -1

# 预设配置模板选择
# 可选: 'full', 'basic', 'weibo_only', 'comment_only', 'minimal', 'user'
ACTIVE_TEMPLATE = 'full'

# 用户自定义模板 - 当 ACTIVE_TEMPLATE = 'user' 时生效
# 用户可以自由配置每个字段是否保存
USER_TEMPLATE = {
    # 基本信息
    'keyword': True,              # 关键词
    'weibo_id': True,            # 微博ID
    'weibo_time': True,          # 微博发布时间
    'weibo_url': True,           # 微博URL
    'weibo_content': True,       # 微博内容
    
    # 微博统计数据
    'forward_count': True,       # 转发数
    'comment_count': True,       # 评论数
    'like_count': True,          # 点赞数
    'weibo_author': True,        # 发布者
    
    # 评论信息
    'comment_id': True,          # 评论ID
    'comment_level': True,       # 评论层级
    'comment_time': True,        # 评论时间
    'comment_content': True,     # 评论内容
    'comment_like_count': True,  # 评论点赞数
    'comment_author': True,      # 评论者
}

# 配置模板定义
SAVE_TEMPLATES = {
    'full': {  # 完整模式 - 保存所有字段
        'keyword': True, 'weibo_id': True, 'weibo_time': True, 'weibo_url': True,
        'weibo_content': True, 'forward_count': True, 'comment_count': True,
        'like_count': True, 'weibo_author': True, 'comment_id': True,
        'comment_level': True, 'comment_time': True, 'comment_content': True,
        'comment_like_count': True, 'comment_author': True
    },
    
    'basic': {  # 基础模式 - 只保存核心信息
        'keyword': True, 'weibo_content': True, 'comment_content': True,
        'weibo_time': True, 'comment_time': True, 'weibo_author': True,
        'comment_author': True, 'weibo_id': False, 'weibo_url': False,
        'forward_count': False, 'comment_count': False, 'like_count': False,
        'comment_id': False, 'comment_level': False, 'comment_like_count': False
    },
    
    'weibo_only': {  # 仅微博模式 - 不保存评论
        'keyword': True, 'weibo_id': True, 'weibo_time': True, 'weibo_url': True,
        'weibo_content': True, 'forward_count': True, 'comment_count': True,
        'like_count': True, 'weibo_author': True, 'comment_id': False,
        'comment_level': False, 'comment_time': False, 'comment_content': False,
        'comment_like_count': False, 'comment_author': False
    },
    
    'comment_only': {  # 仅评论模式 - 只保存评论相关
        'keyword': True, 'weibo_content': True, 'comment_content': True,
        'comment_time': True, 'comment_author': True, 'comment_level': True,
        'weibo_id': False, 'weibo_time': False, 'weibo_url': False,
        'forward_count': False, 'comment_count': False, 'like_count': False,
        'weibo_author': False, 'comment_id': False, 'comment_like_count': False
    },
    
    'minimal': {  # 精简模式 - 只保存关键词和内容
        'keyword': True, 'weibo_content': True, 'comment_content': True,
        'weibo_id': False, 'weibo_time': False, 'weibo_url': False,
        'forward_count': False, 'comment_count': False, 'like_count': False,
        'weibo_author': False, 'comment_id': False, 'comment_level': False,
        'comment_time': False, 'comment_like_count': False, 'comment_author': False
    }
}

# 应用选择的模板
if ACTIVE_TEMPLATE == 'user':
    # 使用用户自定义模板
    SAVE_FIELDS = USER_TEMPLATE.copy()
    print("📝 使用用户自定义模板")
elif ACTIVE_TEMPLATE in SAVE_TEMPLATES:
    # 使用预设模板
    SAVE_FIELDS = SAVE_TEMPLATES[ACTIVE_TEMPLATE].copy()
    print(f"🎯 使用预设模板: {ACTIVE_TEMPLATE}")
else:
    # 默认使用完整模式
    print(f"⚠️ 未知模板 '{ACTIVE_TEMPLATE}'，使用默认的full模板")
    SAVE_FIELDS = SAVE_TEMPLATES['full'].copy()

# 字段映射 - CSV表头名称
FIELD_HEADERS = {
    'keyword': '关键词',
    'weibo_id': '微博ID',
    'weibo_time': '微博发布时间',
    'weibo_url': '微博URL',
    'weibo_content': '微博内容',
    'forward_count': '转发数',
    'comment_count': '评论数',
    'like_count': '点赞数',
    'weibo_author': '发布者',
    'comment_id': '评论ID',
    'comment_level': '评论层级',
    'comment_time': '评论时间',
    'comment_content': '评论内容',
    'comment_like_count': '评论点赞数',
    'comment_author': '评论者'
}

# ================== 模板使用说明 ==================
#
# 🎯 六种模板选择：
# 1. 'full' - 完整模式：保存所有15个字段
# 2. 'basic' - 基础模式：保存关键信息（内容、时间、作者）
# 3. 'weibo_only' - 仅微博模式：只保存微博信息，不保存评论
# 4. 'comment_only' - 仅评论模式：主要保存评论相关信息
# 5. 'minimal' - 精简模式：只保存关键词和内容文本
# 6. 'user' - 用户自定义模式：使用 USER_TEMPLATE 中的配置
#
# 💡 使用方法：
# 修改 ACTIVE_TEMPLATE = '模板名称'
#
# 📝 自定义用户模板：
# 1. 设置 ACTIVE_TEMPLATE = 'user'
# 2. 修改 USER_TEMPLATE 字典中的字段配置
# 3. True=保存该字段，False=不保存该字段
#
# 🔧 示例配置：
# 
# # 使用预设模板
# ACTIVE_TEMPLATE = 'basic'  # 使用基础模式
#
# # 使用用户自定义模板
# ACTIVE_TEMPLATE = 'user'
# USER_TEMPLATE = {
#     'keyword': True,
#     'weibo_content': True,
#     'comment_content': True,
#     'weibo_time': False,      # 不保存微博时间
#     'comment_time': False,    # 不保存评论时间
#     # ... 其他字段
# }