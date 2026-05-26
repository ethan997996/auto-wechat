import json
import random
import asyncio
from pathlib import Path
from datetime import datetime
from sqlalchemy import select
from ..database import async_session
from ..models.article import Article
from ..models.template import ContentTemplate
from ..models.image import ImageAsset
from .deepseek_service import deepseek
from .image_service import image_service
from ..utils.markdown_to_wechat import (
    markdown_to_wechat_html,
    extract_image_markers,
    replace_image_markers,
)

CONTENT_DIR = Path(__file__).resolve().parent.parent.parent / "content"


class GenerationProgress:
    def __init__(self):
        self.status = "idle"
        self.step = ""
        self.progress = 0
        self.message = ""
        self.article_id: str | None = None
        self.error: str | None = None


_progress_store: dict[str, GenerationProgress] = {}


def get_progress(task_id: str) -> GenerationProgress:
    if task_id not in _progress_store:
        _progress_store[task_id] = GenerationProgress()
    return _progress_store[task_id]


def load_json(path: str) -> dict:
    with open(CONTENT_DIR / path, "r", encoding="utf-8") as f:
        return json.load(f)


TEMPLATE_MODULE_MAP = {
    "product_review": "backend.templates.product_review",
    "usage_tips": "backend.templates.usage_tips",
    "comparison": "backend.templates.comparison",
    "outdoor_scenario": "backend.templates.outdoor_scenario",
    "industry_news": "backend.templates.industry_news",
}

TYPE_LABELS = {
    "product_review": "产品评测",
    "usage_tips": "使用技巧",
    "comparison": "对比横评",
    "outdoor_scenario": "户外场景",
    "industry_news": "行业资讯",
}


def get_template_module(content_type: str):
    import importlib
    module_name = TEMPLATE_MODULE_MAP.get(content_type)
    if not module_name:
        raise ValueError(f"Unknown content type: {content_type}")
    return importlib.import_module(module_name)


async def run_generation_pipeline(
    task_id: str,
    content_type: str,
    topic: str | None = None,
    brand: str | None = None,
    tone: str = "专业且亲和",
) -> Article:
    """Run the full generation pipeline and save to DB."""
    p = get_progress(task_id)
    p.status = "running"

    try:
        # Step 1: Pick topic and brand
        p.step = "selecting_topic"
        p.progress = 5
        p.message = "正在选择内容策略..."

        topics_data = load_json("topics.json")
        brand_data = load_json("brand_products.json")
        keywords_data = load_json("seo_keywords.json")

        if not topic:
            topic = random.choice(topics_data.get(content_type, topics_data["product_review"]))
        if not brand:
            brand = random.choice(list(brand_data.keys()))

        brand_info = brand_data.get(brand, {})
        models = brand_info.get("models", [])
        model_info = random.choice(models) if models else {"name": "", "key_specs": ""}

        keywords = keywords_data.get(content_type, [])
        selected_keywords = ", ".join(random.sample(keywords, min(5, len(keywords)))) if keywords else "运动相机"

        tm = get_template_module(content_type)

        # Step 2: Generate outline
        p.step = "generating_outline"
        p.progress = 15
        p.message = "正在生成文章大纲..."

        outline_messages = [
            {"role": "system", "content": tm.SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"""请先为以下主题生成一个详细的大纲（4-6个章节标题，每个标题附带1-2句话的章节说明）。

主题：{topic}
品牌：{brand}
型号：{model_info.get('name', '')}
核心参数：{model_info.get('key_specs', '')}
SEO关键词：{selected_keywords}

只输出大纲，不要输出正文。""",
            },
        ]
        outline_resp = await deepseek.chat_completion(outline_messages, temperature=0.7, max_tokens=1024)
        outline, _, _ = deepseek.extract_content(outline_resp)

        # Step 3: Generate full article
        p.step = "generating_article"
        p.progress = 35
        p.message = "正在撰写全文..."

        user_prompt = tm.USER_PROMPT_TEMPLATE.format(
            topic=topic,
            brand=brand,
            model=model_info.get("name", ""),
            key_specs=model_info.get("key_specs", ""),
            keywords=selected_keywords,
            tone=tone,
            brand_products=json.dumps(brand_data, ensure_ascii=False, indent=2),
            scenario_desc=(
                topic.replace("带着运动相机去", "").replace("：", "——")
                if content_type == "outdoor_scenario"
                else ""
            ),
        )

        full_messages = [
            {"role": "system", "content": tm.SYSTEM_PROMPT},
            {"role": "user", "content": f"这是我需要的大纲：\n\n{outline}\n\n---\n\n{user_prompt}"},
        ]
        full_resp = await deepseek.chat_completion(full_messages, temperature=0.8, max_tokens=4096)
        content_md, prompt_tokens, completion_tokens = deepseek.extract_content(full_resp)

        # Step 4: Extract image markers and search images
        p.step = "processing_images"
        p.progress = 60
        p.message = "正在搜索配图..."

        image_markers = extract_image_markers(content_md)
        image_urls: dict[int, str] = {}
        cover_url = None

        # Fallback English keywords per content type for when marker-specific search finds nothing
        FALLBACK_QUERIES = {
            "product_review": ["action camera review", "sports camera outdoor", "GoPro action shot"],
            "usage_tips": ["action camera mount", "camera setup tips", "filming outdoor adventure"],
            "comparison": ["action cameras comparison", "GoPro vs DJI", "sports camera gear"],
            "outdoor_scenario": ["skiing action camera", "diving camera", "mountain biking camera"],
            "industry_news": ["camera technology", "tech news photography", "action camera event"],
        }

        print(f"[Generation] Found {len(image_markers)} image markers")

        for i, marker in enumerate(image_markers[:5]):
            # Build search queries: marker-specific first, then fallbacks
            specific_query = "action camera " + " ".join(marker[:30].replace("，", " ").replace("、", " ").split()[:3])
            fallbacks = FALLBACK_QUERIES.get(content_type, ["action camera outdoor"])
            search_queries = [specific_query] + fallbacks
            photos = []
            used_query = ""

            for query in search_queries:
                p.progress = int(60 + (i / max(len(image_markers), 1)) * 20)
                p.message = f"正在搜索配图 ({i+1}/{min(len(image_markers), 5)})：{query[:50]}..."
                try:
                    result = await image_service.search_photos(query, page=1, per_page=3)
                    photos = result.get("results", [])
                    if photos:
                        used_query = query
                        break
                except Exception as e:
                    print(f"[Generation] Search query '{query[:40]}...' failed: {e}")
                await asyncio.sleep(0.3)

            if photos:
                photo = photos[0]
                raw_url = photo["urls"]["regular"]
                try:
                    local_path = await image_service.download_and_resize(
                        raw_url,
                        target_width=900 if i == 0 else 1080,
                        target_height=500 if i == 0 else 0,
                        crop=(i == 0),
                    )
                    image_urls[i] = local_path
                    if i == 0:
                        cover_url = local_path
                    print(f"[Generation] Downloaded image {i+1}: {local_path} (query: {used_query[:40]})")
                except Exception as e:
                    print(f"[Generation] Image {i+1} download failed: {e}")
            else:
                print(f"[Generation] No results for marker {i+1} after {len(search_queries)} queries")
            await asyncio.sleep(0.3)

        # Fallback: if no cover image, generate a placeholder
        if not cover_url:
            from ..services.image_service import IMAGES_DIR
            from PIL import Image as PILImage, ImageDraw, ImageFont
            fallback_path = str(IMAGES_DIR / "fallback_cover.jpg")
            if not Path(fallback_path).exists():
                img = PILImage.new("RGB", (900, 500), color=(30, 64, 175))
                d = ImageDraw.Draw(img)
                d.text((450, 230), "Sports Camera", fill="white", anchor="mm")
                d.text((450, 270), "运动相机评测", fill="white", anchor="mm")
                img.save(fallback_path, "JPEG", quality=85)
            cover_url = fallback_path
            print(f"[Generation] Using fallback cover: {fallback_path}")

        # Step 5: Convert local image paths to API URLs and render HTML
        p.step = "converting_html"
        p.progress = 85
        p.message = "正在转换为微信格式..."

        # Convert local paths to browser-accessible URLs
        image_urls_for_md: dict[int, str] = {}
        for i, local_path in image_urls.items():
            filename = Path(local_path).name
            image_urls_for_md[i] = f"/api/v1/images/local/{filename}"
        if cover_url and not cover_url.startswith("/"):
            cover_url = f"/api/v1/images/local/{Path(cover_url).name}"

        content_md_with_images = replace_image_markers(content_md, image_urls_for_md)
        content_html = markdown_to_wechat_html(content_md_with_images)

        # Step 6: Save to database
        p.step = "saving"
        p.progress = 95
        p.message = "正在保存文章..."

        async with async_session() as session:
            article = Article(
                title=extract_title(content_md) or topic,
                content_markdown=content_md_with_images,
                content_html=content_html,
                content_type=content_type,
                cover_image_url=cover_url,
                status="draft",
                source_topic=topic,
                deepseek_model=deepseek.model,
                deepseek_tokens=prompt_tokens + completion_tokens,
            )
            session.add(article)
            await session.commit()
            await session.refresh(article)
            p.article_id = article.id

        p.status = "completed"
        p.progress = 100
        p.message = "文章生成完成"
        return article

    except Exception as e:
        p.status = "failed"
        p.error = str(e)
        p.message = f"生成失败: {str(e)}"
        raise


def extract_title(markdown_text: str) -> str | None:
    """Extract the first H1 title from markdown."""
    for line in markdown_text.strip().split("\n"):
        line = line.strip()
        if line.startswith("# "):
            return line[2:].strip()
    return None
