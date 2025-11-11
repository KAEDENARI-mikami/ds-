#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
武蔵野大学Webサイトのクローラー
トップページから同一ドメインの全リンクを辿り、URLとタイトルを収集する
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import deque
import time


def is_same_domain(url1, url2):
    """2つのURLが同一ドメインかどうかを判定"""
    domain1 = urlparse(url1).netloc
    domain2 = urlparse(url2).netloc
    return domain1 == domain2


def get_title(soup):
    """HTMLから<title>タグの内容を取得"""
    title_tag = soup.find('title')
    if title_tag:
        return title_tag.get_text(strip=True)
    return "タイトルなし"


def extract_links(soup, base_url):
    """HTMLから同一ドメインのリンクを抽出（コメントアウトされていないもの）"""
    links = set()
    base_domain = urlparse(base_url).netloc
    
    # 全ての<a>タグを取得
    for tag in soup.find_all('a', href=True):
        href = tag['href']
        # 相対URLを絶対URLに変換
        absolute_url = urljoin(base_url, href)
        
        # フラグメント（#以降）を除去
        absolute_url = absolute_url.split('#')[0]
        
        # 同一ドメインかチェック
        if urlparse(absolute_url).netloc == base_domain:
            # HTTP/HTTPSのURLのみ
            if absolute_url.startswith(('http://', 'https://')):
                links.add(absolute_url)
    
    return links


def crawl_website(start_url):
    """
    指定されたURLから開始して、同一ドメインの全ページをクロール
    
    Args:
        start_url: クロール開始URL
    
    Returns:
        dict: URLをキー、タイトルを値とする辞書
    """
    visited = set()  # 訪問済みURL
    result = {}  # URL: タイトルの辞書
    queue = deque([start_url])  # クロール待ちキュー
    
    print(f"クロール開始: {start_url}")
    
    while queue:
        current_url = queue.popleft()
        
        # 既に訪問済みの場合はスキップ
        if current_url in visited:
            continue
        
        try:
            # HTTPリクエスト
            print(f"アクセス中: {current_url}")
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(current_url, timeout=10, headers=headers)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            
            # HTMLをパース
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # タイトルを取得
            title = get_title(soup)
            result[current_url] = title
            visited.add(current_url)
            
            print(f"  → タイトル: {title}")
            
            # リンクを抽出
            links = extract_links(soup, current_url)
            
            # 未訪問のリンクをキューに追加
            for link in links:
                if link not in visited:
                    queue.append(link)
            
            # サーバーに負荷をかけないように少し待機（短縮）
            time.sleep(0.1)
            
        except requests.exceptions.RequestException as e:
            print(f"  → エラー: {e}")
            visited.add(current_url)  # エラーでも訪問済みとして記録
            continue
        except Exception as e:
            print(f"  → 予期しないエラー: {e}")
            visited.add(current_url)
            continue
    
    return result


def main():
    """メイン処理"""
    # 武蔵野大学のトップページURL
    top_url = "https://www.musashino-u.ac.jp/"
    
    # クロール実行
    url_title_dict = crawl_website(top_url)
    
    # 結果を表示
    print("\n" + "="*80)
    print("クロール結果")
    print("="*80)
    print()
    
    for url, title in sorted(url_title_dict.items()):
        print(f"{url}: {title}")
    
    print("\n" + "="*80)
    print(f"合計ページ数: {len(url_title_dict)}")
    print("="*80)
    
    # 辞書型変数をprint()で表示（要件通り）
    print("\n辞書型変数の内容:")
    print(url_title_dict)


if __name__ == "__main__":
    main()

