import requests
import csv
import time
import json
import re
from datetime import datetime, timedelta
from urllib.parse import quote, urljoin
import random
from bs4 import BeautifulSoup
import logging

# 智能配置导入系统
import os
import sys

def load_config():
    """
    智能加载配置文件
    优先使用config.py中的配置，缺失的参数使用默认值
    """
    # 默认配置字典
    default_config = {
        'MAX_PAGES_PER_KEYWORD': 2,
        'MAX_WEIBOS_PER_PAGE': 5,
        'DELAY_BETWEEN_REQUESTS': (2, 4),
        'DELAY_BETWEEN_PAGES': (3, 5),
        'DELAY_BETWEEN_KEYWORDS': (5, 8),
        'OUTPUT_ENCODING': 'utf-8-sig',
        'LOG_LEVEL': 'INFO',
        'WEIBO_TIME_FILTER': None,
        'COMMENT_TIME_FILTER': None,
        'CRAWL_FIRST_LEVEL_COMMENTS': True,
        'CRAWL_SECOND_LEVEL_COMMENTS': True,
        'MAX_FIRST_LEVEL_COMMENTS': 5,
        'MAX_SECOND_LEVEL_COMMENTS': 3,
        'ACTIVE_TEMPLATE': 'full',
        'SAVE_FIELDS': {},
        'FIELD_HEADERS': {}
    }
    
    try:
        # 尝试导入config模块
        import config
        
        # 使用config中的配置，如果不存在则使用默认值
        config_dict = {}
        for key, default_value in default_config.items():
            config_dict[key] = getattr(config, key, default_value)
            
        # 检查并报告缺失的配置项（仅在DEBUG模式显示）
        missing_configs = []
        for key in default_config.keys():
            if not hasattr(config, key):
                missing_configs.append(key)
                
        if missing_configs and LOG_LEVEL == 'DEBUG':
            print(f"⚠️ 配置项使用默认值: {', '.join(missing_configs)}")
        
        # 返回配置字典和config模块
        return config_dict, config
        
    except ImportError:
        print("⚠️ 未找到config.py，使用默认配置")
        return default_config, None
        
    except Exception as e:
        print(f"❌ 配置加载出错: {e}")
        return default_config, None

# 加载配置
config_dict, config_module = load_config()

# 将配置项设置为全局变量（确保在模块级别可用）
MAX_PAGES_PER_KEYWORD = config_dict['MAX_PAGES_PER_KEYWORD']
MAX_WEIBOS_PER_PAGE = config_dict['MAX_WEIBOS_PER_PAGE']
DELAY_BETWEEN_REQUESTS = config_dict['DELAY_BETWEEN_REQUESTS']
DELAY_BETWEEN_PAGES = config_dict['DELAY_BETWEEN_PAGES']
DELAY_BETWEEN_KEYWORDS = config_dict['DELAY_BETWEEN_KEYWORDS']
OUTPUT_ENCODING = config_dict['OUTPUT_ENCODING']
LOG_LEVEL = config_dict['LOG_LEVEL']
WEIBO_TIME_FILTER = config_dict['WEIBO_TIME_FILTER']
COMMENT_TIME_FILTER = config_dict['COMMENT_TIME_FILTER']
CRAWL_FIRST_LEVEL_COMMENTS = config_dict['CRAWL_FIRST_LEVEL_COMMENTS']
CRAWL_SECOND_LEVEL_COMMENTS = config_dict['CRAWL_SECOND_LEVEL_COMMENTS']
MAX_FIRST_LEVEL_COMMENTS = config_dict['MAX_FIRST_LEVEL_COMMENTS']
MAX_SECOND_LEVEL_COMMENTS = config_dict['MAX_SECOND_LEVEL_COMMENTS']
ACTIVE_TEMPLATE = config_dict['ACTIVE_TEMPLATE']
SAVE_FIELDS = config_dict['SAVE_FIELDS']
FIELD_HEADERS = config_dict['FIELD_HEADERS']

# 显示当前使用的模板（仅在DEBUG模式或有特殊配置时显示）
if config_module and hasattr(config_module, 'ACTIVE_TEMPLATE') and LOG_LEVEL == 'DEBUG':
    print(f"🎯 数据模板: {config_module.ACTIVE_TEMPLATE}")
elif not config_module:
    print("🔧 使用默认配置")

class WeiboCrawler:
    def __init__(self):
        # 确保输出文件夹存在
        import os
        if not os.path.exists('output'):
            os.makedirs('output')
            
        # 设置请求头，模拟真实浏览器
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # 设置日志
        log_level = getattr(logging, LOG_LEVEL.upper(), logging.INFO)
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('output/weibo_crawler.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # 验证配置合理性（仅在DEBUG模式显示详细信息）
        if LOG_LEVEL == 'DEBUG':
            self.validate_config()
        
    def validate_config(self):
        """验证配置的合理性（仅在DEBUG模式调用）"""
        # 验证评论控制配置
        if CRAWL_FIRST_LEVEL_COMMENTS and MAX_FIRST_LEVEL_COMMENTS == 0:
            self.logger.warning("一级评论开关为True但数量限制为0")
        
        if CRAWL_SECOND_LEVEL_COMMENTS and MAX_SECOND_LEVEL_COMMENTS == 0:
            self.logger.warning("二级评论开关为True但数量限制为0")
            
        if not CRAWL_FIRST_LEVEL_COMMENTS and CRAWL_SECOND_LEVEL_COMMENTS:
            self.logger.warning("不爬取一级评论但要爬取二级评论，逻辑不合理")
            
        # 记录当前控制模式（仅在DEBUG模式）
        mode = self.get_comment_control_mode()
        self.logger.debug(f"评论控制模式: {mode}")
    
    def get_comment_control_mode(self):
        """获取当前的评论控制模式描述"""
        if not CRAWL_FIRST_LEVEL_COMMENTS:
            return "模式0: 不爬取任何评论"
        
        first_unlimited = (MAX_FIRST_LEVEL_COMMENTS == -1)
        second_unlimited = (MAX_SECOND_LEVEL_COMMENTS == -1) if CRAWL_SECOND_LEVEL_COMMENTS else False
        
        if not CRAWL_SECOND_LEVEL_COMMENTS:
            if first_unlimited:
                return "模式: 一级评论不限制+不爬取二级评论"
            else:
                return f"模式: 一级评论限制{MAX_FIRST_LEVEL_COMMENTS}条+不爬取二级评论"
        
        if first_unlimited and second_unlimited:
            return "模式4: 一级+二级都不控制（全部爬取）"
        elif first_unlimited and not second_unlimited:
            return f"模式3: 一级不控制+二级控制（每个一级最多{MAX_SECOND_LEVEL_COMMENTS}条二级）"
        elif not first_unlimited and second_unlimited:
            return f"模式2: 一级控制（{MAX_FIRST_LEVEL_COMMENTS}条）+二级不控制"
        else:
            return f"模式1: 一级+二级数量控制（{MAX_FIRST_LEVEL_COMMENTS}条一级，每个最多{MAX_SECOND_LEVEL_COMMENTS}条二级）"
        
    def load_keywords(self, filename='search_keywords.txt'):
        """从文件中加载关键词，忽略注释行"""
        keywords = []
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    # 忽略空行和以#开头的注释行
                    if line and not line.startswith('#'):
                        keywords.append(line)
            self.logger.info(f"成功加载 {len(keywords)} 个关键词")
            return keywords
        except FileNotFoundError:
            self.logger.error(f"关键词文件 {filename} 不存在")
            return []
        except Exception as e:
            self.logger.error(f"加载关键词时出错: {e}")
            return []
    
    def search_weibo(self, keyword, page=1):
        """搜索微博"""
        try:
            # 微博搜索URL（使用m.weibo.cn移动版，相对容易爬取）
            search_url = f"https://m.weibo.cn/api/container/getIndex"
            
            params = {
                'type': 'wb',
                'queryVal': keyword,
                'featurecode': '20000320',
                'luicode': '10000011',
                'lfid': '100103type%3D1%26q%3D{}'.format(quote(keyword)),
                'title': keyword,
                'containerid': '100103type%3D1%26q%3D{}'.format(quote(keyword)),
                'page': page
            }
            
            response = self.session.get(search_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data.get('ok') == 1:
                return data.get('data', {}).get('cards', [])
            else:
                self.logger.warning(f"搜索 '{keyword}' 返回错误: {data}")
                return []
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"搜索 '{keyword}' 时网络错误: {e}")
            return []
        except json.JSONDecodeError as e:
            self.logger.error(f"搜索 '{keyword}' 时JSON解析错误: {e}")
            return []
        except Exception as e:
            self.logger.error(f"搜索 '{keyword}' 时未知错误: {e}")
            return []
    
    def parse_weibo_item(self, card):
        """解析单条微博信息"""
        try:
            if card.get('card_type') != 9:  # 只处理微博类型的卡片
                return None
                
            mblog = card.get('mblog', {})
            if not mblog:
                return None
            
            # 提取基本信息
            weibo_info = {
                'id': mblog.get('id', ''),
                'created_at': self.parse_time(mblog.get('created_at', '')),
                'text': self.clean_text(mblog.get('text', '')),
                'source': mblog.get('source', ''),
                'reposts_count': mblog.get('reposts_count', 0),
                'comments_count': mblog.get('comments_count', 0),
                'attitudes_count': mblog.get('attitudes_count', 0),
                'user_name': mblog.get('user', {}).get('screen_name', ''),
                'user_id': mblog.get('user', {}).get('id', ''),
                'scheme': mblog.get('scheme', ''),
            }
            
            # 构建微博URL
            if weibo_info['id'] and weibo_info['user_id']:
                weibo_info['url'] = f"https://weibo.com/{weibo_info['user_id']}/{weibo_info['id']}"
            else:
                weibo_info['url'] = weibo_info.get('scheme', '')
            
            return weibo_info
            
        except Exception as e:
            self.logger.error(f"解析微博信息时出错: {e}")
            return None
    
    def clean_text(self, text):
        """清理文本内容"""
        if not text:
            return ''
        
        # 移除HTML标签
        soup = BeautifulSoup(text, 'html.parser')
        text = soup.get_text()
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def parse_time(self, time_str):
        """解析时间字符串，返回标准化的时间格式"""
        if not time_str:
            return ''
        
        try:
            current_time = datetime.now()
            
            # 处理相对时间
            if '分钟前' in time_str:
                minutes = int(re.findall(r'(\d+)', time_str)[0]) if re.findall(r'(\d+)', time_str) else 0
                result_time = current_time - timedelta(minutes=minutes)
                return result_time.strftime('%Y-%m-%d %H:%M:%S')
            elif '小时前' in time_str:
                hours = int(re.findall(r'(\d+)', time_str)[0]) if re.findall(r'(\d+)', time_str) else 0
                result_time = current_time - timedelta(hours=hours)
                return result_time.strftime('%Y-%m-%d %H:%M:%S')
            elif '今天' in time_str:
                today = current_time.strftime('%Y-%m-%d')
                time_part = time_str.replace('今天', '').strip()
                return f"{today} {time_part}"
            elif '昨天' in time_str:
                yesterday = (current_time - timedelta(days=1)).strftime('%Y-%m-%d')
                time_part = time_str.replace('昨天', '').strip()
                return f"{yesterday} {time_part}" if time_part else yesterday
            elif re.match(r'\d{4}-\d{2}-\d{2}', time_str):
                # 已经是标准格式，直接返回
                return time_str
            elif re.match(r'\d{2}-\d{2}', time_str):
                # MM-DD格式，加上当前年份
                year = current_time.year
                return f"{year}-{time_str}"
            else:
                # 其他格式直接返回
                return time_str
                
        except Exception as e:
            self.logger.error(f"解析时间 '{time_str}' 时出错: {e}")
            return time_str
    
    def is_time_after_filter(self, time_str, filter_date):
        """检查时间是否在过滤日期之后"""
        if not filter_date or not time_str:
            return True
        
        try:
            # 提取时间字符串中的日期部分
            if ' ' in time_str:
                date_part = time_str.split(' ')[0]
            else:
                date_part = time_str
            
            # 转换为datetime对象进行比较
            if re.match(r'\d{4}-\d{2}-\d{2}', date_part):
                item_date = datetime.strptime(date_part, '%Y-%m-%d')
                filter_datetime = datetime.strptime(filter_date, '%Y-%m-%d')
                return item_date >= filter_datetime
            else:
                # 如果日期格式不标准，默认通过过滤
                return True
                
        except Exception as e:
            self.logger.debug(f"时间过滤检查出错: {e}")
            return True
    
    def extract_comments_from_response(self, response_data):
        """从响应数据中提取评论列表"""
        comments = []
        
        def extract_from_any(data, path=""):
            """递归提取评论数据"""
            if isinstance(data, dict):
                # 检查是否是评论对象
                if 'id' in data and 'text' in data and 'user' in data:
                    comments.append(data)
                    return
                
                # 递归检查字典的值
                for key, value in data.items():
                    extract_from_any(value, f"{path}.{key}")
                    
            elif isinstance(data, list):
                # 递归检查列表中的每个元素
                for i, item in enumerate(data):
                    extract_from_any(item, f"{path}[{i}]")
        
        extract_from_any(response_data)
        return comments
    
    def get_comments(self, weibo_id, page=1):
        """获取微博评论"""
        try:
            comments_url = "https://m.weibo.cn/comments/hotflow"
            params = {
                'id': weibo_id,
                'mid': weibo_id,
                'max_id_type': 0,
                'page': page
            }
            
            response = self.session.get(comments_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data.get('ok') == 1:
                # 使用新的提取方法
                comments = self.extract_comments_from_response(data.get('data', {}))
                self.logger.debug(f"从响应中提取到 {len(comments)} 条评论")
                return comments
            else:
                self.logger.warning(f"获取评论失败: {data}")
                return []
                
        except Exception as e:
            self.logger.error(f"获取微博 {weibo_id} 评论时出错: {e}")
            return []
    
    def parse_comment(self, comment_data, level=1):
        """解析评论数据 - 支持层级控制和时间过滤"""
        try:
            # 检查comment_data是否为字典类型
            if not isinstance(comment_data, dict):
                self.logger.warning(f"评论数据类型错误，期望dict，实际为: {type(comment_data)}")
                return []
            
            # 检查是否需要爬取当前层级的评论
            if level == 1 and not CRAWL_FIRST_LEVEL_COMMENTS:
                return []
            if level == 2 and not CRAWL_SECOND_LEVEL_COMMENTS:
                return []
            
            comment_time = self.parse_time(comment_data.get('created_at', ''))
            
            # 时间过滤检查
            if not self.is_time_after_filter(comment_time, COMMENT_TIME_FILTER):
                self.logger.debug(f"评论时间 {comment_time} 早于过滤日期 {COMMENT_TIME_FILTER}，跳过")
                return []
            
            comment_info = {
                'id': comment_data.get('id', ''),
                'text': self.clean_text(comment_data.get('text', '')),
                'created_at': comment_time,
                'like_count': comment_data.get('like_count', 0),
                'user_name': comment_data.get('user', {}).get('screen_name', '') if comment_data.get('user') else '',
                'user_id': comment_data.get('user', {}).get('id', '') if comment_data.get('user') else '',
                'level': level  # 评论层级：1为一级评论，2为二级评论
            }
            
            comments = [comment_info]
            
            # 处理二级评论 - 根据配置控制
            if (level == 1 and CRAWL_SECOND_LEVEL_COMMENTS and 
                comment_data.get('comments') and 
                len(comment_data.get('comments', [])) > 0):
                
                sub_comment_count = 0
                for sub_comment in comment_data.get('comments', []):
                    # 检查是否超出二级评论数量限制（-1表示不限制）
                    if MAX_SECOND_LEVEL_COMMENTS != -1 and sub_comment_count >= MAX_SECOND_LEVEL_COMMENTS:
                        break
                        
                    sub_comment_info = self.parse_comment(sub_comment, level=2)
                    if sub_comment_info:  # 只有解析成功才计数
                        comments.extend(sub_comment_info)
                        sub_comment_count += len(sub_comment_info)
            
            return comments
            
        except Exception as e:
            self.logger.error(f"解析评论时出错: {e}")
            return []
    
    def save_to_csv(self, data, filename):
        """保存数据到CSV文件 - 支持可配置字段"""
        try:
            # 获取配置的保存字段
            save_fields = getattr(config_module, 'SAVE_FIELDS', {})
            field_headers = getattr(config_module, 'FIELD_HEADERS', {})
            
            # 如果没有配置，使用默认的全部字段
            if not save_fields:
                fieldnames = [
                    '关键词', '微博ID', '微博发布时间', '微博URL', '微博内容', 
                    '转发数', '评论数', '点赞数', '发布者', 
                    '评论ID', '评论层级', '评论时间', '评论内容', '评论点赞数', '评论者'
                ]
            else:
                # 根据配置生成字段名列表
                fieldnames = []
                field_mapping = {
                    'keyword': '关键词', 'weibo_id': '微博ID', 'weibo_time': '微博发布时间',
                    'weibo_url': '微博URL', 'weibo_content': '微博内容', 'forward_count': '转发数',
                    'comment_count': '评论数', 'like_count': '点赞数', 'weibo_author': '发布者',
                    'comment_id': '评论ID', 'comment_level': '评论层级', 'comment_time': '评论时间',
                    'comment_content': '评论内容', 'comment_like_count': '评论点赞数', 'comment_author': '评论者'
                }
                
                # 使用自定义表头名称或默认名称
                for field, enabled in save_fields.items():
                    if enabled:
                        header = field_headers.get(field, field_mapping.get(field, field))
                        fieldnames.append(header)
            
            with open(filename, 'w', newline='', encoding=OUTPUT_ENCODING) as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for item in data:
                    # 如果有字段配置，则过滤数据
                    if save_fields:
                        filtered_item = {}
                        for field, enabled in save_fields.items():
                            if enabled:
                                field_key = field_headers.get(field, {
                                    'keyword': '关键词', 'weibo_id': '微博ID', 'weibo_time': '微博发布时间',
                                    'weibo_url': '微博URL', 'weibo_content': '微博内容', 'forward_count': '转发数',
                                    'comment_count': '评论数', 'like_count': '点赞数', 'weibo_author': '发布者',
                                    'comment_id': '评论ID', 'comment_level': '评论层级', 'comment_time': '评论时间',
                                    'comment_content': '评论内容', 'comment_like_count': '评论点赞数', 'comment_author': '评论者'
                                }.get(field, field))
                                
                                if field_key in item:
                                    filtered_item[field_key] = item[field_key]
                        writer.writerow(filtered_item)
                    else:
                        writer.writerow(item)
                    
            # 统计保存的字段
            enabled_fields = [k for k, v in save_fields.items() if v] if save_fields else ['全部字段']
            self.logger.info(f"💾 数据已保存到 {filename}")
            self.logger.debug(f"包含字段: {', '.join(enabled_fields)}")
            
        except Exception as e:
            self.logger.error(f"保存CSV文件时出错: {e}")
    
    def crawl_by_keywords(self, max_pages=None, delay_range=None):
        """根据关键词爬取微博"""
        # 使用配置文件中的默认值
        if max_pages is None:
            max_pages = MAX_PAGES_PER_KEYWORD
        if delay_range is None:
            delay_range = DELAY_BETWEEN_REQUESTS
            
        keywords = self.load_keywords()
        if not keywords:
            self.logger.error("没有可用的关键词")
            return
        
        all_data = []
        
        for keyword in keywords:
            self.logger.info(f"🔍 开始爬取关键词: {keyword}")
            
            for page in range(1, max_pages + 1):
                self.logger.debug(f"爬取第 {page} 页")
                
                # 搜索微博
                cards = self.search_weibo(keyword, page)
                if not cards:
                    self.logger.debug(f"关键词 '{keyword}' 第 {page} 页没有数据")
                    break
                
                # 限制每页处理的微博数量
                processed_count = 0
                for card in cards:
                    if processed_count >= MAX_WEIBOS_PER_PAGE:
                        self.logger.debug(f"已处理 {MAX_WEIBOS_PER_PAGE} 条微博，跳过剩余")
                        break
                        
                    weibo_info = self.parse_weibo_item(card)
                    if not weibo_info:
                        continue
                    
                    # 微博时间过滤检查
                    if not self.is_time_after_filter(weibo_info['created_at'], WEIBO_TIME_FILTER):
                        self.logger.debug(f"微博时间 {weibo_info['created_at']} 早于过滤日期 {WEIBO_TIME_FILTER}，跳过")
                        continue
                    
                    processed_count += 1
                    self.logger.debug(f"处理第 {processed_count} 条微博: {weibo_info['id']}")
                    
                    # 根据配置决定是否获取评论
                    if not CRAWL_FIRST_LEVEL_COMMENTS and not CRAWL_SECOND_LEVEL_COMMENTS:
                        # 不爬取评论，只保存微博信息
                        row_data = {
                            '关键词': keyword,
                            '微博ID': weibo_info['id'],
                            '微博发布时间': weibo_info['created_at'],
                            '微博URL': weibo_info['url'],
                            '微博内容': weibo_info['text'],
                            '转发数': weibo_info['reposts_count'],
                            '评论数': weibo_info['comments_count'],
                            '点赞数': weibo_info['attitudes_count'],
                            '发布者': weibo_info['user_name'],
                            '评论ID': '',
                            '评论层级': '',
                            '评论时间': '',
                            '评论内容': '',
                            '评论点赞数': '',
                            '评论者': ''
                        }
                        all_data.append(row_data)
                    else:
                        # 获取评论
                        comments_data = self.get_comments(weibo_info['id'])
                        
                        if not comments_data:
                            # 没有评论的情况下，也保存微博信息
                            row_data = {
                                '关键词': keyword,
                                '微博ID': weibo_info['id'],
                                '微博发布时间': weibo_info['created_at'],
                                '微博URL': weibo_info['url'],
                                '微博内容': weibo_info['text'],
                                '转发数': weibo_info['reposts_count'],
                                '评论数': weibo_info['comments_count'],
                                '点赞数': weibo_info['attitudes_count'],
                                '发布者': weibo_info['user_name'],
                                '评论ID': '',
                                '评论层级': '',
                                '评论时间': '',
                                '评论内容': '',
                                '评论点赞数': '',
                                '评论者': ''
                            }
                            all_data.append(row_data)
                        else:
                            # 处理评论，应用新的层级控制
                            has_valid_comments = False
                            first_level_count = 0
                            
                            for comment_data in comments_data:
                                # 检查是否超出一级评论数量限制（-1表示不限制）
                                if MAX_FIRST_LEVEL_COMMENTS != -1 and first_level_count >= MAX_FIRST_LEVEL_COMMENTS:
                                    break
                                    
                                comments = self.parse_comment(comment_data)
                                
                                if comments:  # 只有当解析成功时才添加数据
                                    has_valid_comments = True
                                    first_level_count += 1
                                    
                                    for comment in comments:
                                        row_data = {
                                            '关键词': keyword,
                                            '微博ID': weibo_info['id'],
                                            '微博发布时间': weibo_info['created_at'],
                                            '微博URL': weibo_info['url'],
                                            '微博内容': weibo_info['text'],
                                            '转发数': weibo_info['reposts_count'],
                                            '评论数': weibo_info['comments_count'],
                                            '点赞数': weibo_info['attitudes_count'],
                                            '发布者': weibo_info['user_name'],
                                            '评论ID': comment['id'],
                                            '评论层级': f"{comment['level']}级评论",
                                            '评论时间': comment['created_at'],
                                            '评论内容': comment['text'],
                                            '评论点赞数': comment['like_count'],
                                            '评论者': comment['user_name']
                                        }
                                        all_data.append(row_data)
                            
                            # 如果没有有效评论，仍然保存微博信息
                            if not has_valid_comments:
                                row_data = {
                                    '关键词': keyword,
                                    '微博ID': weibo_info['id'],
                                    '微博发布时间': weibo_info['created_at'],
                                    '微博URL': weibo_info['url'],
                                    '微博内容': weibo_info['text'],
                                    '转发数': weibo_info['reposts_count'],
                                    '评论数': weibo_info['comments_count'],
                                    '点赞数': weibo_info['attitudes_count'],
                                    '发布者': weibo_info['user_name'],
                                    '评论ID': '',
                                    '评论层级': '',
                                    '评论时间': '',
                                    '评论内容': '',
                                    '评论点赞数': '',
                                    '评论者': ''
                                }
                                all_data.append(row_data)
                    
                    # 添加延迟，避免被封IP
                    delay = random.uniform(*delay_range)
                    time.sleep(delay)
                
                # 页面间延迟
                page_delay = random.uniform(*DELAY_BETWEEN_PAGES)
                time.sleep(page_delay)
            
            # 关键词间延迟
            keyword_delay = random.uniform(*DELAY_BETWEEN_KEYWORDS)
            time.sleep(keyword_delay)
        
        # 保存数据
        if all_data:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"output/weibo_data_{timestamp}.csv"
            self.save_to_csv(all_data, filename)
            self.logger.info(f"✅ 爬取完成，共获得 {len(all_data)} 条数据")
        else:
            self.logger.warning("⚠️  没有获取到任何数据")

def main():
    """主函数"""
    crawler = WeiboCrawler()
    
    print("🚀 微博评论爬取工具 v2.1")
    print("=" * 40)
    
    # 显示核心配置信息
    print(f"📊 爬取设置: {MAX_PAGES_PER_KEYWORD}页/关键词, {MAX_WEIBOS_PER_PAGE}微博/页")
    
    # 显示评论配置
    if not CRAWL_FIRST_LEVEL_COMMENTS:
        print(f"💬 评论设置: 关闭")
    else:
        first_text = "不限" if MAX_FIRST_LEVEL_COMMENTS == -1 else f"{MAX_FIRST_LEVEL_COMMENTS}条"
        if not CRAWL_SECOND_LEVEL_COMMENTS:
            print(f"💬 评论设置: 一级{first_text}")
        else:
            second_text = "不限" if MAX_SECOND_LEVEL_COMMENTS == -1 else f"{MAX_SECOND_LEVEL_COMMENTS}条"
            print(f"💬 评论设置: 一级{first_text}, 二级{second_text}")
    
    # 显示模板配置
    active_template = getattr(config_module, 'ACTIVE_TEMPLATE', '自定义')
    print(f"📋 数据模板: {active_template}")
    
    print("=" * 40)
    
    try:
        # 开始爬取
        crawler.crawl_by_keywords()
        
    except KeyboardInterrupt:
        print("\n⏹️  用户中断爬取")
    except Exception as e:
        print(f"❌ 程序运行出错: {e}")
        logging.error(f"程序运行出错: {e}")

if __name__ == "__main__":
    main()
