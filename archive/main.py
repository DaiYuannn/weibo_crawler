import requests
import csv
import time
import json
import re
from datetime import datetime
from urllib.parse import quote, urljoin
import random
from bs4 import BeautifulSoup
import logging

# 导入配置
try:
    from config import *
except ImportError:
    # 默认配置
    MAX_PAGES_PER_KEYWORD = 2
    MAX_WEIBOS_PER_PAGE = 5
    MAX_COMMENTS_PER_WEIBO = 3
    DELAY_BETWEEN_REQUESTS = (2, 4)
    DELAY_BETWEEN_PAGES = (3, 5)
    DELAY_BETWEEN_KEYWORDS = (5, 8)
    OUTPUT_ENCODING = 'utf-8-sig'
    LOG_LEVEL = 'INFO'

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
        """解析时间字符串"""
        if not time_str:
            return ''
        
        try:
            # 处理相对时间
            if '分钟前' in time_str:
                return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            elif '小时前' in time_str:
                return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            elif '今天' in time_str:
                today = datetime.now().strftime('%Y-%m-%d')
                time_part = time_str.replace('今天', '').strip()
                return f"{today} {time_part}"
            elif '昨天' in time_str:
                # 简化处理，返回原始字符串
                return time_str
            else:
                # 其他格式直接返回
                return time_str
                
        except Exception as e:
            self.logger.error(f"解析时间 '{time_str}' 时出错: {e}")
            return time_str
    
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
        """解析评论数据"""
        try:
            # 检查comment_data是否为字典类型
            if not isinstance(comment_data, dict):
                self.logger.warning(f"评论数据类型错误，期望dict，实际为: {type(comment_data)}")
                return []
            
            comment_info = {
                'id': comment_data.get('id', ''),
                'text': self.clean_text(comment_data.get('text', '')),
                'created_at': self.parse_time(comment_data.get('created_at', '')),
                'like_count': comment_data.get('like_count', 0),
                'user_name': comment_data.get('user', {}).get('screen_name', '') if comment_data.get('user') else '',
                'user_id': comment_data.get('user', {}).get('id', '') if comment_data.get('user') else '',
                'level': level  # 评论层级：1为一级评论，2为二级评论
            }
            
            comments = [comment_info]
            
            # 处理二级评论
            if level == 1 and comment_data.get('comments'):
                for sub_comment in comment_data.get('comments', []):
                    sub_comment_info = self.parse_comment(sub_comment, level=2)
                    comments.extend(sub_comment_info)
            
            return comments
            
        except Exception as e:
            self.logger.error(f"解析评论时出错: {e}")
            return []
    
    def save_to_csv(self, data, filename):
        """保存数据到CSV文件"""
        try:
            with open(filename, 'w', newline='', encoding=OUTPUT_ENCODING) as csvfile:
                fieldnames = [
                    '关键词', '微博ID', '微博发布时间', '微博URL', '微博内容', 
                    '转发数', '评论数', '点赞数', '发布者', 
                    '评论ID', '评论层级', '评论时间', '评论内容', '评论点赞数', '评论者'
                ]
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for item in data:
                    writer.writerow(item)
                    
            self.logger.info(f"数据已保存到 {filename}")
            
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
            self.logger.info(f"开始爬取关键词: {keyword}")
            
            for page in range(1, max_pages + 1):
                self.logger.info(f"爬取第 {page} 页")
                
                # 搜索微博
                cards = self.search_weibo(keyword, page)
                if not cards:
                    self.logger.warning(f"关键词 '{keyword}' 第 {page} 页没有数据")
                    break
                
                # 限制每页处理的微博数量
                processed_count = 0
                for card in cards:
                    if processed_count >= MAX_WEIBOS_PER_PAGE:
                        self.logger.info(f"已处理 {MAX_WEIBOS_PER_PAGE} 条微博，跳过剩余")
                        break
                        
                    weibo_info = self.parse_weibo_item(card)
                    if not weibo_info:
                        continue
                    
                    processed_count += 1
                    self.logger.debug(f"处理第 {processed_count} 条微博: {weibo_info['id']}")
                    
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
                        # 处理评论，限制数量
                        has_valid_comments = False
                        comment_count = 0
                        
                        for comment_data in comments_data:
                            if comment_count >= MAX_COMMENTS_PER_WEIBO:
                                break
                                
                            comments = self.parse_comment(comment_data)
                            
                            if comments:  # 只有当解析成功时才添加数据
                                has_valid_comments = True
                                for comment in comments:
                                    comment_count += 1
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
                                    
                                    if comment_count >= MAX_COMMENTS_PER_WEIBO:
                                        break
                        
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
            self.logger.info(f"爬取完成，共获得 {len(all_data)} 条数据")
        else:
            self.logger.warning("没有获取到任何数据")

def main():
    """主函数"""
    crawler = WeiboCrawler()
    
    print("微博评论爬取工具")
    print("=" * 50)
    print("配置说明：")
    print("1. 在 search_keywords.txt 中配置搜索关键词")
    print("2. 在关键词前加 # 可以注释掉该关键词")
    print("3. 在 config.py 中调整爬取参数")
    print("4. 爬取结果将保存为 CSV 文件到 output 文件夹")
    print("=" * 50)
    print(f"当前配置：")
    print(f"  - 每个关键词最多爬取 {MAX_PAGES_PER_KEYWORD} 页")
    print(f"  - 每页最多处理 {MAX_WEIBOS_PER_PAGE} 条微博")
    print(f"  - 每条微博最多处理 {MAX_COMMENTS_PER_WEIBO} 条评论")
    print(f"  - 请求延迟: {DELAY_BETWEEN_REQUESTS[0]}-{DELAY_BETWEEN_REQUESTS[1]} 秒")
    print("=" * 50)
    
    try:
        # 开始爬取
        crawler.crawl_by_keywords()
        
    except KeyboardInterrupt:
        print("\n用户中断爬取")
    except Exception as e:
        print(f"程序运行出错: {e}")
        logging.error(f"程序运行出错: {e}")

if __name__ == "__main__":
    main()
