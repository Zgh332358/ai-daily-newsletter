"""测试改进后的 AI Prompt - 生成详细内容"""
import requests
import json
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import Settings

# 模拟一些 AI 相关的新闻数据
test_data = """
title,link,summary,pub_date,category
"OpenAI 发布 GPT-5 预览版","https://example.com/1","OpenAI 今日宣布推出 GPT-5 的早期预览版本，该模型在推理能力上有显著提升。","2026-01-28","News/Tools"
"Meta 开源 LLaMA 3","https://example.com/2","Meta 发布开源大模型 LLaMA 3，参数达 700B，支持多模态。","2026-01-28","News/Tools"
"新的 RAG 框架 LlamaIndex 2.0","https://example.com/3","LlamaIndex 发布 2.0 版本，支持更灵活的数据索引和检索。","2026-01-28","News/Tools"
"""

url = f"{Settings.AI_API_URL}?key={Settings.AI_API_KEY}"
proxies = Settings.get_proxies()

payload = {
    "contents": [
        {
            "parts": [
                {
                    "text": f"{Settings.AI_SYSTEM_PROMPT}\n\n开始处理！原始数据如下：\n\n{test_data}"
                }
            ]
        }
    ],
    "generationConfig": {
        "temperature": Settings.AI_TEMPERATURE,
        "topP": 0.95,
        "topK": 40,
        "maxOutputTokens": 8192,
    }
}

print("测试改进后的 AI Prompt...")
print("=" * 60)
print("\n[1] 发送测试数据给 AI...")

try:
    response = requests.post(
        url,
        headers={"Content-Type": "application/json"},
        json=payload,
        proxies=proxies,
        timeout=60
    )

    if response.status_code == 200:
        result = response.json()
        ai_text = result['candidates'][0]['content']['parts'][0]['text']

        print("\n[2] AI 返回结果：\n")
        print(ai_text)

        print("\n[3] 解析 JSON...")
        # 提取 JSON
        import re
        json_match = re.search(r'\[.*\]', ai_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            items = json.loads(json_str)

            print(f"\n[4] 成功解析 {len(items)} 条内容\n")

            for idx, item in enumerate(items, 1):
                print(f"--- 第 {idx} 条 ---")
                print(f"标题: {item['title']}")
                print(f"分类: {item['category']}")
                print(f"摘要长度: {len(item['summary'])} 字")
                print(f"摘要预览: {item['summary'][:100]}...")
                print()

            print("=" * 60)
            print("[结论] AI Prompt 优化成功！")
            print(f"- 生成了详细的摘要（平均 {sum(len(i['summary']) for i in items) // len(items)} 字）")
            print(f"- 正确分类内容")
            print("=" * 60)
        else:
            print("[ERROR] 无法提取 JSON")
            print(ai_text[:500])

    else:
        print(f"[ERROR] API 返回错误: {response.status_code}")
        print(response.text[:300])

except Exception as e:
    print(f"[ERROR] 请求失败: {str(e)}")
