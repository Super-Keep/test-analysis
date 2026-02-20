"""LLM 服务 - 通过 Amazon Bedrock API Key 调用 Claude"""
import json
import os
import httpx


BEDROCK_API_KEY = os.getenv("AWS_BEARER_TOKEN_BEDROCK", "")
BEDROCK_REGION = os.getenv("BEDROCK_REGION", "us-east-1")
MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "us.anthropic.claude-3-5-haiku-20241022-v1:0")

BEDROCK_URL = (
    f"https://bedrock-runtime.{BEDROCK_REGION}.amazonaws.com"
    f"/model/{MODEL_ID}/converse"
)


def ask_llm(prompt: str, max_tokens: int = 2000) -> str:
    """调用 Claude via Bedrock API Key + Converse API"""
    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {BEDROCK_API_KEY}",
        }
        body = {
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": prompt}],
                }
            ],
            "inferenceConfig": {
                "maxTokens": max_tokens,
            },
        }
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(BEDROCK_URL, json=body, headers=headers)
            resp.raise_for_status()
        result = resp.json()
        return result["output"]["message"]["content"][0]["text"]
    except Exception as e:
        print(f"LLM error: {e}")
        return ""


def analyze_competitor_info(name: str, raw_texts: list) -> dict:
    """用 LLM 从原始文本中提取结构化竞品信息"""
    combined = "\n---\n".join(t[:1500] for t in raw_texts[:5])
    prompt = f"""分析以下关于"{name}"的网页内容，提取结构化信息。

网页内容：
{combined}

请用 JSON 格式返回，包含以下字段：
{{
  "company_summary": "公司简介（2-3句话）",
  "main_products": ["主要产品/服务列表"],
  "key_features": ["核心功能列表，最多8个"],
  "pricing_info": "定价信息（如有）",
  "target_customers": "目标客户群",
  "strengths": ["优势，最多5个"],
  "weaknesses": ["劣势/不足，最多3个"]
}}

只返回 JSON，不要其他内容。"""

    result = ask_llm(prompt)
    try:
        start = result.find("{")
        end = result.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(result[start:end])
    except json.JSONDecodeError:
        pass
    return {}


def enhance_search_results(query: str, raw_results: list) -> dict:
    """用 LLM 增强搜索结果，返回竞争对手列表和多维度详细对比"""
    if not raw_results:
        return {"results": raw_results, "analysis": None}

    items = "\n".join(
        f"- 标题: {r['title']}\n  URL: {r['url']}\n  摘要: {r['snippet']}"
        for r in raw_results[:8]
    )
    prompt = f"""用户搜索了"{query}"，以下是搜索到的相关信息：

{items}

重要要求：
- 用户搜索的是一个具体的"产品/平台/工具"，不是一家公司。
- 请先从搜索结果中识别出用户关注的那个具体产品是什么，它属于什么细分品类。
- 然后找出该产品在同一细分品类中的直接竞品（功能相似、解决同类问题的其他产品/平台），而不是母公司层面的竞争对手。
- 所有维度的对比都要聚焦在产品功能和使用体验层面，不要做公司层面的宏观分析。

返回 JSON 格式：
{{
  "target_product": "用户关注的具体产品名称",
  "product_category": "该产品所属的细分品类（如：户用储能监控平台、项目管理工具等）",
  "summary": "该细分品类的竞争格局概述，说明有哪些主要玩家，各自侧重点是什么（150字左右）",
  "competitors": [
    {{
      "name": "竞品产品名称（不是公司名）",
      "company": "所属公司",
      "website": "产品官网URL（如有）",
      "description": "该产品的一句话定位，说明它具体做什么"
    }}
  ],
  "dimensions": [
    {{
      "name": "产品定位与核心场景",
      "icon": "🎯",
      "comparison": [
        {{"competitor": "产品A", "detail": "该产品解决什么具体问题，核心使用场景是什么（2-3句话，要具体）"}}
      ]
    }},
    {{
      "name": "核心功能对比",
      "icon": "⚙️",
      "comparison": [
        {{"competitor": "产品A", "detail": "列举该产品的3-5个核心功能点，说明每个功能的具体作用"}}
      ]
    }},
    {{
      "name": "数据与技术能力",
      "icon": "🔧",
      "comparison": [
        {{"competitor": "产品A", "detail": "数据来源、数据精度、技术架构特点、API/集成能力等"}}
      ]
    }},
    {{
      "name": "目标用户与适用场景",
      "icon": "👥",
      "comparison": [
        {{"competitor": "产品A", "detail": "主要服务哪类用户，适合什么规模/场景，有什么使用门槛"}}
      ]
    }},
    {{
      "name": "定价与商业模式",
      "icon": "💰",
      "comparison": [
        {{"competitor": "产品A", "detail": "免费/付费模式、价格区间、计费方式等（如有公开信息）"}}
      ]
    }},
    {{
      "name": "差异化优势",
      "icon": "🏆",
      "comparison": [
        {{"competitor": "产品A", "detail": "相比其他同类产品，该产品最突出的2-3个差异化优势"}}
      ]
    }},
    {{
      "name": "局限性与不足",
      "icon": "⚠️",
      "comparison": [
        {{"competitor": "产品A", "detail": "该产品的主要局限性、用户常见抱怨、功能缺失等"}}
      ]
    }}
  ]
}}

注意：
- competitors 数组第一个应该是用户搜索的目标产品本身，后面是它的竞品。
- 每个维度的 comparison 必须包含目标产品和所有竞品。
- detail 要具体、有信息量，基于搜索结果中的实际信息，不要编造。如果信息不足就说明"基于公开信息有限，暂无详细数据"。
- 只返回 JSON，不要其他内容。"""

    result = ask_llm(prompt, max_tokens=4000)
    try:
        start = result.find("{")
        end = result.rfind("}") + 1
        if start >= 0 and end > start:
            parsed = json.loads(result[start:end])
            return {
                "results": raw_results,
                "analysis": parsed,
            }
    except (json.JSONDecodeError, Exception) as e:
        print(f"Parse error: {e}")
    return {"results": raw_results, "analysis": None}
