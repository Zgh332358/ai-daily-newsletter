"""AI 内容筛选模块"""
import json
import re
import requests
from typing import List, Dict
from config.settings import Settings
from utils.logger import get_logger

logger = get_logger(__name__)


class AICurator:
    """AI 内容策展人"""

    def __init__(self):
        self.api_url = Settings.AI_API_URL
        self.api_key = Settings.AI_API_KEY
        self.model = Settings.AI_MODEL
        self.provider = Settings.AI_PROVIDER
        self.temperature = Settings.AI_TEMPERATURE
        self.system_prompt = Settings.AI_SYSTEM_PROMPT
        self.bilingual_output = Settings.NEWSLETTER_BILINGUAL
        if self.bilingual_output:
            self.system_prompt = f"{self.system_prompt}\n\n{Settings.AI_BILINGUAL_APPEND_PROMPT}"
        self.target_count = Settings.AI_TARGET_COUNT
        self.batch_retry_size = 12
        self.batch_retry_limit = 4

        self._allowed_categories = ("模型侧", "工具侧")

    def _mask_secrets(self, text: str) -> str:
        """避免在日志中泄露 API Key 等敏感信息"""
        try:
            key = self.api_key or ""
            if key:
                return (text or "").replace(key, "****")
        except Exception:
            pass
        return text or ""

    def _contains_chinese(self, text: str) -> bool:
        return bool(re.search(r'[\u4e00-\u9fff]', text or ""))

    def _translate_text_to_zh(self, text: str) -> str:
        """Translate short text into simplified Chinese for fallback scenarios."""
        source = (text or "").strip()
        if not source or self._contains_chinese(source):
            return source

        url = "https://translate.googleapis.com/translate_a/single"
        params = {
            "client": "gtx",
            "sl": "auto",
            "tl": "zh-CN",
            "dt": "t",
            "q": source,
        }
        headers = {"User-Agent": "Mozilla/5.0"}

        proxy_candidates = []
        try:
            cfg_proxies = Settings.get_proxies()
            if cfg_proxies:
                proxy_candidates.append(cfg_proxies)
        except Exception:
            cfg_proxies = None

        proxy_candidates.append(None)

        for proxies in proxy_candidates:
            try:
                resp = requests.get(url, params=params, headers=headers, timeout=10, proxies=proxies)
                resp.raise_for_status()
                payload = resp.json()
                translated_chunks = []
                if isinstance(payload, list) and payload and isinstance(payload[0], list):
                    for part in payload[0]:
                        if isinstance(part, list) and part and isinstance(part[0], str):
                            translated_chunks.append(part[0])
                translated = "".join(translated_chunks).strip()
                if translated:
                    return translated
            except Exception:
                continue

        return source

    def _extract_complete_json_objects(self, text: str) -> List[str]:
        """Extract complete JSON objects from possibly truncated model output."""
        objects: List[str] = []
        depth = 0
        in_string = False
        escaped = False
        start_idx = -1

        for idx, ch in enumerate(text or ""):
            if in_string:
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == '"':
                    in_string = False
                continue

            if ch == '"':
                in_string = True
                continue

            if ch == '{':
                if depth == 0:
                    start_idx = idx
                depth += 1
            elif ch == '}' and depth > 0:
                depth -= 1
                if depth == 0 and start_idx >= 0:
                    obj = text[start_idx:idx + 1].strip()
                    if obj:
                        objects.append(obj)
                    start_idx = -1

        return objects

    def _normalize_bilingual_fields(self, item: Dict) -> Dict:
        """Normalize bilingual fields and keep backward-compatible title/summary."""
        title = (item.get('title') or '').strip()
        summary = (item.get('summary') or '').strip()

        title_zh = (item.get('title_zh') or item.get('title_cn') or item.get('zh_title') or item.get('titleZh') or '').strip()
        title_en = (item.get('title_en') or item.get('en_title') or item.get('titleEn') or '').strip()
        summary_zh = (item.get('summary_zh') or item.get('summary_cn') or item.get('zh_summary') or item.get('summaryZh') or '').strip()
        summary_en = (item.get('summary_en') or item.get('en_summary') or item.get('summaryEn') or '').strip()

        if not title_en:
            if title and not self._contains_chinese(title):
                title_en = title
            elif title:
                title_en = title

        if not title_zh:
            if title and self._contains_chinese(title):
                title_zh = title
            elif title_en:
                title_zh = self._translate_text_to_zh(title_en)
            elif title:
                title_zh = self._translate_text_to_zh(title)
        elif not self._contains_chinese(title_zh):
            title_zh = self._translate_text_to_zh(title_zh)

        if not summary_zh and summary and self._contains_chinese(summary):
            summary_zh = summary
        if not summary_en and summary and not self._contains_chinese(summary):
            summary_en = summary

        if not summary_zh:
            summary_zh = summary or summary_en
        if not summary_en:
            summary_en = summary or summary_zh

        item['title_zh'] = title_zh
        item['title_en'] = title_en or title_zh or title
        item['summary_zh'] = summary_zh
        item['summary_en'] = summary_en

        # Prefer Chinese as canonical field.
        item['title'] = item['title_zh'] or item['title_en'] or title
        item['summary'] = item['summary_zh'] or item['summary_en'] or summary
        return item

    def _ensure_title_translations(self, items: List[Dict]) -> None:
        """Ensure title_zh is a real Chinese translation for bilingual output."""
        if not self.bilingual_output or not items:
            return

        pending_sources: List[str] = []
        pending_idx: List[int] = []

        for idx, item in enumerate(items):
            title_zh = (item.get('title_zh') or '').strip()
            if self._contains_chinese(title_zh):
                continue
            source = (item.get('title_en') or item.get('title') or '').strip()
            if not source:
                continue

            translated = self._translate_text_to_zh(source)
            if self._contains_chinese(translated):
                item['title_zh'] = translated
                item['title'] = translated
            else:
                pending_sources.append(source)
                pending_idx.append(idx)

        if not pending_sources:
            return

        ai_translations = self._translate_titles_with_ai(pending_sources)
        if not ai_translations:
            return

        for offset, idx in enumerate(pending_idx):
            zh = (ai_translations[offset] or '').strip()
            if self._contains_chinese(zh):
                items[idx]['title_zh'] = zh
                items[idx]['title'] = zh

    def _translate_titles_with_ai(self, titles: List[str]) -> List[str]:
        """Batch translate titles to zh-CN using the configured AI provider."""
        if not titles:
            return []

        prompt = (
            "Translate the following titles to Simplified Chinese. "
            "Return ONLY a JSON array of strings in the same order. "
            "No extra text, no markdown.\n\nTitles:\n"
            + "\n".join(f"- {t}" for t in titles)
        )

        if self.provider == 'google':
            return self._call_google_translate(prompt)
        return self._call_openai_translate(prompt)

    def _call_google_translate(self, prompt: str) -> List[str]:
        url = f"{self.api_url}?key={self.api_key}"
        headers = {'Content-Type': 'application/json'}
        payload = {
            'contents': [{'parts': [{'text': prompt}]}],
            'generationConfig': {
                'temperature': 0.2,
                'topP': 0.95,
                'topK': 40,
                'maxOutputTokens': 2048,
                'response_mime_type': 'application/json',
            }
        }

        proxies = Settings.get_proxies()
        try:
            response = requests.post(url, headers=headers, json=payload, proxies=proxies, timeout=60)
            response.raise_for_status()
        except requests.RequestException:
            response = requests.post(url, headers=headers, json=payload, proxies=None, timeout=60)
            response.raise_for_status()

        result = response.json()
        raw = result['candidates'][0]['content']['parts'][0]['text']
        try:
            data = json.loads(raw)
            if isinstance(data, list):
                return [str(x) for x in data]
        except Exception:
            return []
        return []

    def _call_openai_translate(self, prompt: str) -> List[str]:
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        payload = {
            'model': self.model,
            'messages': [
                {'role': 'user', 'content': prompt}
            ],
            'temperature': 0.2,
            'stream': False
        }

        proxies = Settings.get_proxies()
        try:
            response = requests.post(self.api_url, headers=headers, json=payload, proxies=proxies, timeout=60)
            response.raise_for_status()
        except requests.RequestException:
            response = requests.post(self.api_url, headers=headers, json=payload, proxies=None, timeout=60)
            response.raise_for_status()

        result = response.json()
        raw = result['choices'][0]['message']['content']
        try:
            data = json.loads(raw)
            if isinstance(data, list):
                return [str(x) for x in data]
        except Exception:
            return []
        return []

    def _guess_category_model_tool(self, item: Dict) -> str:
        """规则兜底：把内容归类到 模型侧/工具侧（二选一）"""
        title = (item.get("title") or "").strip()
        summary = (item.get("summary") or "").strip()
        url = (item.get("url") or item.get("link") or "").strip()

        text = f"{title}\n{summary}".lower()
        url_l = url.lower()

        tool_domains = (
            "github.com",
            "producthunt.com",
            "chromewebstore.google.com",
            "addons.mozilla.org",
            "pypi.org",
            "npmjs.com",
            "huggingface.co/spaces",
        )
        model_domains = (
            "openai.com",
            "anthropic.com",
            "ai.google.dev",
            "deepmind.google",
            "arxiv.org",
        )

        tool_keywords = (
            "tool",
            "工具",
            "框架",
            "framework",
            "library",
            "sdk",
            "api",
            "plugin",
            "插件",
            "extension",
            "扩展",
            "workflow",
            "工作流",
            "agent",
            "代理",
            "app",
            "应用",
            "开源",
            "github",
            "release",
            "版本",
            "教程",
            "how to",
            "guide",
            "starter",
            "template",
            "demo",
        )
        model_keywords = (
            "model",
            "模型",
            "llm",
            "大模型",
            "multimodal",
            "多模态",
            "benchmark",
            "评测",
            "sota",
            "weights",
            "权重",
            "checkpoint",
            "参数",
            "训练",
            "pretrain",
            "finetune",
            "inference",
            "推理",
            "alignment",
            "对齐",
            "safety",
            "安全",
            "paper",
            "论文",
            "arxiv",
            "gpt",
            "claude",
            "gemini",
            "llama",
            "qwen",
            "mistral",
        )

        tool_score = 0
        model_score = 0

        if any(d in url_l for d in tool_domains):
            tool_score += 3
        if any(d in url_l for d in model_domains):
            model_score += 2

        if any(k in text for k in tool_keywords):
            tool_score += 1
        if any(k in text for k in model_keywords):
            model_score += 1

        # 默认更偏“模型侧”，工具信号更强才判为工具侧
        return "工具侧" if tool_score > model_score else "模型侧"

    def _normalize_category(self, raw_category: str, item: Dict) -> str:
        """将 AI 返回的 category 归一到 模型侧/工具侧（二选一）"""
        c = (raw_category or "").strip()
        if c in self._allowed_categories:
            return c

        # 兼容历史分类
        legacy_map = {
            "好玩": "工具侧",
            "好用": "工具侧",
            "教程": "工具侧",
            "新鲜": "模型侧",
            "热门": "模型侧",
        }
        if c in legacy_map:
            return legacy_map[c]

        # 宽松匹配
        if "模型" in c:
            return "模型侧"
        if "工具" in c:
            return "工具侧"

        c_l = c.lower()
        if c_l in ("model", "models", "model_side", "model-side"):
            return "模型侧"
        if c_l in ("tool", "tools", "tool_side", "tool-side", "product", "products"):
            return "工具侧"

        return self._guess_category_model_tool(item)

    def curate(self, items: List[Dict]) -> List[Dict]:
        """
        使用 AI 筛选精华内容

        Args:
            items: 待筛选的条目列表

        Returns:
            AI 筛选后的精华条目列表
        """
        if not items:
            logger.warning("没有内容可供筛选")
            return []

        logger.info(f"准备 AI 筛选: {len(items)} 条内容 -> 目标 {self.target_count} 条")

        # 1. 准备数据
        csv_data = self._prepare_data(items)

        # 2. 调用 AI API
        try:
            response = self._call_ai_api(csv_data, requested_count=self.target_count)
            curated_items = self._parse_response(response)
            curated_items = self._dedupe_curated_items(curated_items)

            logger.info(f"✓ AI 筛选完成: {len(curated_items)} 条精选内容")

            # 3. 智能补充：如果AI返回数量不足，用规则补充
            if len(curated_items) < self.target_count:
                curated_items = self._ai_batch_refill(items, curated_items)
            if len(curated_items) < self.target_count:
                curated_items = self._smart_supplement(curated_items, items, self.target_count)

            curated_items = self._dedupe_curated_items(curated_items)
            if len(curated_items) > self.target_count:
                curated_items = curated_items[:self.target_count]

            self._ensure_title_translations(curated_items)

            return curated_items

        except Exception as e:
            err = self._mask_secrets(str(e))
            logger.error(f"AI 筛选失败: {err}")
            logger.debug(f"错误详情: {err[:200]}")
            # 失败时返回前 N 条作为降级方案
            logger.warning(f"使用降级方案: 返回前 {self.target_count} 条")
            fallback_items = items[:self.target_count]
            # 添加默认字段并做“模型侧/工具侧”归类
            for it in fallback_items:
                if 'url' not in it:
                    it['url'] = it.get('link', '')
                if 'title' not in it:
                    it['title'] = it.get('title', '无标题')
                if 'summary' not in it or len(it.get('summary', '')) < 50:
                    it['summary'] = it.get('summary', '') or it.get('description', '') or '暂无详细信息'

                it['category'] = self._normalize_category(it.get('category', ''), it)
                it.update(self._normalize_bilingual_fields(it))

            self._ensure_title_translations(fallback_items)
            fallback_items = self._dedupe_curated_items(fallback_items)
            if len(fallback_items) > self.target_count:
                fallback_items = fallback_items[:self.target_count]

            logger.info(f"降级方案返回 {len(fallback_items)} 条内容")
            return fallback_items

    def _prepare_data(self, items: List[Dict]) -> str:
        """
        准备发送给 AI 的数据（CSV 格式）

        Args:
            items: 条目列表

        Returns:
            CSV 格式文本
        """
        if not items:
            return ""

        lines = ['title,link,summary,pub_date,category']
        for item in items:
            title = self._escape_csv_value(item.get('title', ''))
            link = (item.get('link') or item.get('url') or '').strip()
            summary = self._escape_csv_value((item.get('summary') or item.get('description') or '')[:160])
            pub_date = self._escape_csv_value(item.get('pub_date', ''))
            lines.append(f'"{title}","{link}","{summary}","{pub_date}","News/Tools"')
        return '\n'.join(lines)

    def _escape_csv_value(self, text: str) -> str:
        return str(text or '').replace('"', '""').replace('\n', ' ').replace('\r', ' ')

    def _call_ai_api(self, csv_data: str, requested_count: int = None) -> str:
        """
        调用 AI API

        Args:
            csv_data: CSV 格式的数据

        Returns:
            AI 返回的原始响应文本
        """
        if requested_count is None:
            requested_count = self.target_count
        if self.provider == 'google':
            return self._call_google_api(csv_data, requested_count=requested_count)
        else:
            return self._call_openai_api(csv_data, requested_count=requested_count)

    def _call_google_api(self, csv_data: str, requested_count: int = None) -> str:
        """调用 Google Gemini API"""
        # Google Gemini API 的 URL 格式包含 API key
        url = f"{self.api_url}?key={self.api_key}"

        headers = {
            'Content-Type': 'application/json'
        }

        # 合并系统提示和用户内容
        if requested_count is None:
            requested_count = self.target_count
        combined_prompt = (
            f"{self.system_prompt}\n\n"
            f"Selection target: around {requested_count} items "
            f"(at least {max(1, requested_count - 2)}, at most {requested_count + 2}).\n\n"
            f"Raw data CSV:\n\n{csv_data}\n\n"
            "IMPORTANT: return ONLY a JSON array. No greeting, no explanation, no markdown fences."
        )

        payload = {
            'contents': [
                {
                    'parts': [
                        {
                            'text': combined_prompt
                        }
                    ]
                }
            ],
            'generationConfig': {
                'temperature': self.temperature,
                'topP': 0.95,
                'topK': 40,
                'maxOutputTokens': 8192,
                'response_mime_type': 'application/json',
            }
        }

        # 获取代理配置
        proxies = Settings.get_proxies()
        if proxies:
            logger.info(f"使用代理: {proxies['http']}")

        logger.info(f"调用 Google Gemini API: {self.model}")
        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                proxies=proxies,
                timeout=120
            )
            response.raise_for_status()
        except requests.RequestException as e:
            if proxies:
                logger.warning(f"代理请求失败，重试直连。 {str(e)[:120]}")
                response = requests.post(
                    url,
                    headers=headers,
                    json=payload,
                    proxies=None,
                    timeout=120
                )
                response.raise_for_status()
            else:
                raise

        result = response.json()

        # 提取 Gemini 回复内容
        ai_response = result['candidates'][0]['content']['parts'][0]['text']
        return ai_response

    def _call_openai_api(self, csv_data: str, requested_count: int = None) -> str:
        """调用 OpenAI 兼容 API"""
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

        if requested_count is None:
            requested_count = self.target_count

        payload = {
            'model': self.model,
            'messages': [
                {
                    'role': 'system',
                    'content': self.system_prompt
                },
                {
                    'role': 'user',
                    'content': (
                        f'Selection target: around {requested_count} items '
                        f'(at least {max(1, requested_count - 2)}, at most {requested_count + 2}).\n\n'
                        f'开始处理！原始数据如下：\n\n{csv_data}\n\n'
                        'IMPORTANT: return ONLY a JSON array. No greeting, no explanation, no markdown fences.'
                    )
                }
            ],
            'temperature': self.temperature,
            'stream': False
        }

        # 获取代理配置
        proxies = Settings.get_proxies()
        if proxies:
            logger.info(f"使用代理: {proxies['http']}")

        logger.info(f"调用 OpenAI API: {self.api_url}")
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                proxies=proxies,
                timeout=120
            )
            response.raise_for_status()
        except requests.RequestException as e:
            if proxies:
                logger.warning(f"代理请求失败，重试直连。 {str(e)[:120]}")
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    proxies=None,
                    timeout=120
                )
                response.raise_for_status()
            else:
                raise

        result = response.json()

        # 提取 OpenAI 回复内容
        ai_response = result['choices'][0]['message']['content']
        return ai_response

    def _parse_response(self, response: str) -> List[Dict]:
        """
        解析 AI 返回的 JSON

        Args:
            response: AI 返回的原始文本

        Returns:
            解析后的条目列表
        """
        try:
            # 记录原始响应（用于调试）
            logger.debug(f"AI 原始响应长度: {len(response)} 字符")
            logger.debug(f"响应开头: {response[:200]}")

            # 提取 JSON 数组部分（去除可能的 markdown 代码块标记）
            json_str = self._extract_json(response)

            if not json_str:
                logger.error("无法提取JSON内容")
                logger.debug(f"完整响应: {response[:1000]}")
                raise ValueError("未找到有效的JSON内容")

            # 解析 JSON
            try:
                items_list = json.loads(json_str)
            except json.JSONDecodeError:
                # Try to recover complete objects from raw response
                objects = self._extract_complete_json_objects(response)
                if objects:
                    json_str = '[' + ','.join(objects) + ']'
                    items_list = json.loads(json_str)
                else:
                    raise

            if not isinstance(items_list, list):
                items_list = [items_list]

            # 标准化字段
            standardized_items = []
            for item in items_list:
                title = item.get('title') or item.get('Title') or item.get('标题', '无标题')
                summary = item.get('summary') or item.get('Summary') or item.get('简介', '暂无简介')
                url = item.get('url') or item.get('link') or item.get('链接', '')
                normalized = {
                    'title': title,
                    'summary': summary,
                    'url': url,
                    'category': self._normalize_category(item.get('category', ''), {'title': title, 'summary': summary, 'url': url}),
                }
                normalized['title_zh'] = item.get('title_zh') or item.get('titleZh') or item.get('title_cn') or item.get('zh_title') or ''
                normalized['title_en'] = item.get('title_en') or item.get('titleEn') or item.get('en_title') or ''
                normalized['summary_zh'] = item.get('summary_zh') or item.get('summaryZh') or item.get('summary_cn') or item.get('zh_summary') or ''
                normalized['summary_en'] = item.get('summary_en') or item.get('summaryEn') or item.get('en_summary') or ''
                standardized_items.append(self._normalize_bilingual_fields(normalized))

            logger.info(f"✓ 成功解析 {len(standardized_items)} 条精选内容")
            return standardized_items

        except json.JSONDecodeError as e:
            logger.error(f"JSON 格式错误: {str(e)}")
            logger.error(f"错误位置: 第{e.lineno}行, 第{e.colno}列")

            # 保存失败的响应到文件，方便调试
            from datetime import datetime
            from pathlib import Path
            debug_file = Path(__file__).parent.parent / f"debug_ai_response_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            try:
                with open(debug_file, 'w', encoding='utf-8') as f:
                    f.write("=" * 60 + "\n")
                    f.write("AI 原始响应\n")
                    f.write("=" * 60 + "\n")
                    f.write(response)
                    f.write("\n\n" + "=" * 60 + "\n")
                    f.write("提取的JSON\n")
                    f.write("=" * 60 + "\n")
                    f.write(json_str if 'json_str' in locals() else '未提取到JSON')
                logger.info(f"调试信息已保存到: {debug_file}")
            except:
                pass

            raise
        except Exception as e:
            logger.error(f"JSON 解析失败: {str(e)}")
            logger.debug(f"原始响应前500字符: {response[:500]}")
            raise

    def _extract_json(self, text: str) -> str:
        """
        浠?AI 鍝嶅簲涓彁鍙?JSON 閮ㄥ垎锛堝寮虹増锛?

        Args:
            text: AI 杩斿洖鐨勫師濮嬫枃鏈?

        Returns:
            绾?JSON 瀛楃涓?
        """
        if not text or not text.strip():
            logger.warning("AI杩斿洖鍐呭涓虹┖")
            return ""

        original_text = text
        text = text.strip()

        # Remove markdown code fences if present.
        if '```' in text:
            text = re.sub(r'^```(?:json)?\s*\n?', '', text)
            text = re.sub(r'\n?```\s*$', '', text)
            text = text.strip()

        first_bracket = text.find('[')
        last_bracket = text.rfind(']')

        if first_bracket != -1 and last_bracket != -1 and first_bracket < last_bracket:
            json_str = text[first_bracket:last_bracket + 1]
            logger.debug(f"鎻愬彇鐨凧SON闀垮害: {len(json_str)} 瀛楃")
            return json_str

        # Truncated array: recover complete objects already returned.
        if first_bracket != -1:
            partial = text[first_bracket:]
            objects = self._extract_complete_json_objects(partial)
            if objects:
                json_str = '[' + ','.join(objects) + ']'
                logger.debug(f"浠庢埅鏂搷搴斾腑鎭㈠瀹屾暣JSON瀵硅薄: {len(objects)} 涓?{len(json_str)} 瀛楃")
                return json_str

        first_brace = text.find('{')
        last_brace = text.rfind('}')
        if first_brace != -1 and last_brace != -1 and first_brace < last_brace:
            json_str = '[' + text[first_brace:last_brace + 1] + ']'
            logger.debug(f"鎻愬彇鍗曚釜瀵硅薄骞跺寘瑁呮垚鏁扮粍: {len(json_str)} 瀛楃")
            return json_str

        objects = self._extract_complete_json_objects(text)
        if objects:
            json_str = '[' + ','.join(objects) + ']'
            logger.debug(f"浠绘剰鏂囨湰涓仮澶峂SON瀵硅薄: {len(objects)} 涓?{len(json_str)} 瀛楃")
            return json_str

        if text.startswith('[') or text.startswith('{'):
            logger.debug("鍐呭鏈韩灏辨槸JSON鏍煎紡")
            return text

        logger.warning("鏃犳硶浠庡搷搴斾腑鎻愬彇JSON")
        logger.debug(f"鍘熷鍝嶅簲鍓?00瀛楃: {original_text[:300]}")
        logger.debug(f"澶勭悊鍚庢枃鏈墠300瀛楃: {text[:300]}")

        return text
    def _item_identity(self, item: Dict) -> str:
        url = (item.get('url') or item.get('link') or '').strip()
        if url:
            return f"url:{url}"
        title = (item.get('title_en') or item.get('title') or '').strip().lower()
        if title:
            return f"title:{title}"
        return ""

    def _dedupe_curated_items(self, items: List[Dict]) -> List[Dict]:
        deduped: List[Dict] = []
        seen = set()
        for item in items or []:
            key = self._item_identity(item)
            if not key or key in seen:
                continue
            seen.add(key)
            deduped.append(item)
        return deduped

    def _ai_batch_refill(self, original_items: List[Dict], current_items: List[Dict]) -> List[Dict]:
        curated = self._dedupe_curated_items(current_items)
        selected = {self._item_identity(it) for it in curated if self._item_identity(it)}

        if len(curated) >= self.target_count:
            return curated[:self.target_count]

        logger.warning(
            f"⚠️ AI 首轮返回 {len(curated)} 条，启动分批补充（目标 {self.target_count} 条）"
        )

        batch_size = max(6, int(self.batch_retry_size))
        for round_idx in range(max(1, int(self.batch_retry_limit))):
            if len(curated) >= self.target_count:
                break

            remaining = []
            for raw in original_items:
                key = self._item_identity({'url': raw.get('link', ''), 'title': raw.get('title', '')})
                if key and key in selected:
                    continue
                remaining.append(raw)

            if not remaining:
                break

            total_batches = (len(remaining) + batch_size - 1) // batch_size
            requested_each = max(3, min(8, (self.target_count + total_batches - 1) // total_batches))
            before_count = len(curated)

            logger.info(
                f"AI 分批补充: round {round_idx + 1}, remaining={len(remaining)}, "
                f"batch_size={batch_size}, request_each={requested_each}"
            )

            for i in range(0, len(remaining), batch_size):
                if len(curated) >= self.target_count:
                    break

                batch = remaining[i:i + batch_size]
                batch_csv = self._prepare_data(batch)
                try:
                    response = self._call_ai_api(
                        batch_csv,
                        requested_count=min(requested_each, self.target_count - len(curated) + 1)
                    )
                    parsed = self._parse_response(response)
                except Exception as e:
                    logger.warning(f"AI 分批补充失败: {self._mask_secrets(str(e))[:160]}")
                    continue

                for item in self._dedupe_curated_items(parsed):
                    key = self._item_identity(item)
                    if not key or key in selected:
                        continue
                    selected.add(key)
                    curated.append(item)
                    if len(curated) >= self.target_count:
                        break

            if len(curated) == before_count:
                logger.warning("AI 分批补充未新增条目，提前结束补充")
                break

        return curated[:self.target_count]

    def _smart_supplement(self, ai_items: List[Dict], original_items: List[Dict], target_count: int) -> List[Dict]:
        """
        智能补充：当AI返回数量不足时，用规则筛选补充

        Args:
            ai_items: AI已筛选的条目
            original_items: 原始条目列表
            target_count: 目标数量

        Returns:
            补充后的条目列表
        """
        if len(ai_items) >= target_count:
            return ai_items

        needed = target_count - len(ai_items)
        logger.warning(f"⚠️ AI返回 {len(ai_items)} 条，目标 {target_count} 条，启动智能补充（需要 {needed} 条）")

        # 提取AI已选择的URL，避免重复
        selected_urls = {item.get('url', '') for item in ai_items if item.get('url')}

        # 候选池：从原始数据中排除已选择的
        candidates = [item for item in original_items if item.get('link', '') not in selected_urls]

        if not candidates:
            logger.warning("没有可补充的候选内容")
            return ai_items

        # 评分规则
        def score_item(item):
            score = 0
            title = item.get('title', '').lower()
            summary = item.get('summary', '').lower()

            # 高价值关键词（+10分）
            high_value_keywords = ['gpt-5', 'gpt-4', 'claude', 'gemini', 'openai', 'anthropic', 'deepmind', 'sora']
            for keyword in high_value_keywords:
                if keyword in title or keyword in summary:
                    score += 10
                    break

            # AI相关关键词（+5分）
            ai_keywords = ['ai ', 'llm', '大模型', '机器学习', 'neural', 'transformer', '人工智能']
            for keyword in ai_keywords:
                if keyword in title or keyword in summary:
                    score += 5
                    break

            # 开源/工具关键词（+3分）
            tool_keywords = ['开源', 'open source', 'github', 'tool', '工具', 'release', '发布']
            for keyword in tool_keywords:
                if keyword in title or keyword in summary:
                    score += 3
                    break

            # 新鲜度：优先最近发布的（时间戳越大越好）
            published = item.get('published_parsed')
            if published:
                from time import mktime, time
                timestamp = mktime(published)
                # 计算距离现在的小时数，越近分数越高
                hours_ago = (time() - timestamp) / 3600
                if hours_ago < 24:
                    score += 5  # 24小时内 +5分
                elif hours_ago < 48:
                    score += 3  # 48小时内 +3分

            return score

        # 排序候选池
        candidates_scored = [(item, score_item(item)) for item in candidates]
        candidates_scored.sort(key=lambda x: x[1], reverse=True)

        # 选择前N个
        supplement_items = []
        for item, score in candidates_scored[:needed]:
            supplement_items.append({
                'title': item.get('title', '无标题'),
                'summary': item.get('summary', '') or item.get('description', '') or '暂无详细信息',
                'url': item.get('link', ''),
                'category': self._guess_category_model_tool(item)
            })

        logger.info(f"✓ 规则补充了 {len(supplement_items)} 条内容（评分排序）")
        supplement_items = [self._normalize_bilingual_fields(item) for item in supplement_items]
        return ai_items + supplement_items
