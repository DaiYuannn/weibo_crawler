import requests
import json
from urllib.parse import quote

def test_weibo_api():
    """测试微博API，查看数据结构"""
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
    }
    
    session = requests.Session()
    session.headers.update(headers)
    
    # 测试搜索API
    keyword = "人工智能"
    search_url = f"https://m.weibo.cn/api/container/getIndex"
    
    params = {
        'type': 'wb',
        'queryVal': keyword,
        'featurecode': '20000320',
        'luicode': '10000011',
        'lfid': f'100103type%3D1%26q%3D{quote(keyword)}',
        'title': keyword,
        'containerid': f'100103type%3D1%26q%3D{quote(keyword)}',
        'page': 1
    }
    
    try:
        print("=== 测试搜索API ===")
        response = session.get(search_url, params=params, timeout=10)
        data = response.json()
        
        print(f"API响应状态: {data.get('ok')}")
        print(f"返回消息: {data.get('msg', 'N/A')}")
        
        cards = data.get('data', {}).get('cards', [])
        print(f"获取到 {len(cards)} 个卡片")
        
        # 分析所有卡片类型
        card_types = {}
        weibo_cards = []
        
        for i, card in enumerate(cards):
            card_type = card.get('card_type')
            card_types[card_type] = card_types.get(card_type, 0) + 1
            
            if card_type == 9 and card.get('mblog'):
                weibo_cards.append((i, card))
        
        print(f"卡片类型统计: {card_types}")
        print(f"找到 {len(weibo_cards)} 个微博卡片")
        
        if weibo_cards:
            # 使用第一个微博卡片进行测试
            card_index, first_card = weibo_cards[0]
            print(f"使用第 {card_index} 个卡片进行测试")
            
            mblog = first_card['mblog']
            weibo_id = mblog.get('id')
            print(f"微博ID: {weibo_id}")
            print(f"微博内容预览: {mblog.get('text', '')[:50]}...")
            
            # 测试评论API
            if weibo_id:
                print("\n=== 测试评论API ===")
                comments_url = "https://m.weibo.cn/comments/hotflow"
                comment_params = {
                    'id': weibo_id,
                    'mid': weibo_id,
                    'max_id_type': 0,
                    'page': 1
                }
                
                comment_response = session.get(comments_url, params=comment_params, timeout=10)
                comment_data = comment_response.json()
                
                print(f"评论API响应状态: {comment_data.get('ok')}")
                print(f"评论返回消息: {comment_data.get('msg', 'N/A')}")
                
                comments = comment_data.get('data', [])
                print(f"获取到评论数据，类型: {type(comments)}")
                
                if isinstance(comments, dict):
                    # 如果data是字典，查看其结构
                    print(f"评论数据字典的键: {list(comments.keys())}")
                    # 尝试获取实际的评论列表
                    if 'data' in comments:
                        actual_comments = comments['data']
                        print(f"实际评论数据类型: {type(actual_comments)}")
                        if isinstance(actual_comments, list):
                            print(f"找到 {len(actual_comments)} 条评论")
                            for i, comment in enumerate(actual_comments[:3]):
                                print(f"评论 {i+1} 类型: {type(comment)}")
                                if isinstance(comment, dict):
                                    print(f"  - ID: {comment.get('id', 'N/A')}")
                                    print(f"  - 文本: {comment.get('text', 'N/A')[:30]}...")
                                    print(f"  - 用户: {comment.get('user', {}).get('screen_name', 'N/A')}")
                                else:
                                    print(f"  - 内容: {str(comment)[:50]}...")
                    else:
                        # 直接遍历字典
                        for key, value in list(comments.items())[:3]:
                            print(f"键 '{key}' 的值类型: {type(value)}")
                            if isinstance(value, dict):
                                print(f"  - ID: {value.get('id', 'N/A')}")
                                print(f"  - 文本: {value.get('text', 'N/A')[:30]}...")
                elif isinstance(comments, list):
                    print(f"获取到 {len(comments)} 条评论数据")
                    for i, comment in enumerate(comments[:3]):  # 只看前3条
                        print(f"评论 {i+1} 类型: {type(comment)}")
                        if isinstance(comment, dict):
                            print(f"  - ID: {comment.get('id', 'N/A')}")
                            print(f"  - 文本: {comment.get('text', 'N/A')[:30]}...")
                            print(f"  - 用户: {comment.get('user', {}).get('screen_name', 'N/A')}")
                        else:
                            print(f"  - 内容: {str(comment)[:50]}...")
                else:
                    print("没有评论数据")
        else:
            print("没有找到微博卡片")
    
    except Exception as e:
        print(f"测试出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_weibo_api()
