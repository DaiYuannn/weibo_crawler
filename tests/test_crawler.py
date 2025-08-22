#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from weibo_crawler import WeiboCrawler

def test_crawler():
    """测试爬虫功能"""
    crawler = WeiboCrawler()
    
    print("开始测试爬虫...")
    print("只爬取1页数据进行测试")
    
    # 修改关键词文件
    keywords = ['人工智能']
    
    # 模拟爬取过程
    all_data = []
    
    for keyword in keywords:
        print(f"测试关键词: {keyword}")
        
        # 搜索微博
        cards = crawler.search_weibo(keyword, page=1)
        print(f"获取到 {len(cards)} 个卡片")
        
        if not cards:
            continue
            
        # 只处理前3个卡片进行测试
        for i, card in enumerate(cards[:3]):
            print(f"处理第 {i+1} 个卡片")
            
            weibo_info = crawler.parse_weibo_item(card)
            if not weibo_info:
                print(f"  - 跳过无效卡片")
                continue
            
            print(f"  - 微博ID: {weibo_info['id']}")
            print(f"  - 微博内容: {weibo_info['text'][:50]}...")
            
            # 获取评论
            comments_data = crawler.get_comments(weibo_info['id'])
            print(f"  - 获取到 {len(comments_data)} 条评论")
            
            if not comments_data:
                # 没有评论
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
                print(f"    - 已添加微博数据（无评论）")
            else:
                # 有评论
                has_valid_comments = False
                for j, comment_data in enumerate(comments_data[:2]):  # 只处理前2条评论
                    comments = crawler.parse_comment(comment_data)
                    
                    if comments:
                        has_valid_comments = True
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
                            print(f"    - 已添加评论数据: {comment['text'][:30]}...")
                
                if not has_valid_comments:
                    # 评论解析失败，仍保存微博数据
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
                    print(f"    - 已添加微博数据（评论解析失败）")
    
    # 保存测试数据
    if all_data:
        filename = "test_weibo_data.csv"
        crawler.save_to_csv(all_data, filename)
        print(f"\n测试完成！共获得 {len(all_data)} 条数据，已保存到 {filename}")
    else:
        print("\n测试完成，但没有获取到数据")

if __name__ == "__main__":
    test_crawler()
