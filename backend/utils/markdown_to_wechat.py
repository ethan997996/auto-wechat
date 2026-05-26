import re
import mistune


class WeChatRenderer(mistune.HTMLRenderer):
    """Custom mistune renderer that outputs WeChat-compatible HTML.

    WeChat supports: section, p, h1-h6, img, ul, ol, li, strong, em, blockquote, table, br, span.
    Not supported: external CSS, style tags, script, div (use section instead).
    Images must use WeChat CDN URLs with data-src attribute.
    """

    def heading(self, text, level):
        tag = f"h{level}"
        return f"<{tag}>{text}</{tag}>\n"

    def paragraph(self, text):
        return f"<p>{text}</p>\n"

    def block_text(self, text):
        return text

    def image(self, src, alt="", title=None, **kwargs):
        url = kwargs.get("url") or src
        # If src/url is not a valid path/URL (e.g. Chinese description), use an empty placeholder
        if url and not url.startswith(("http", "/", "data:", ".")) and "\\" not in url:
            url = ""
        if url:
            return f'<img src="{url}" data-src="{url}" alt="{alt}" style="max-width:100%;display:block;margin:10px auto;">\n'
        else:
            return f'<p style="color:#999;text-align:center;font-size:14px;padding:20px;">[ 配图：{alt} ]</p>\n'

    def link(self, link, text=None, title=None, **kwargs):
        return f'<a href="{link}">{text or link}</a>'

    def list(self, text, ordered, **attrs):
        tag = "ol" if ordered else "ul"
        return f"<{tag}>\n{text}</{tag}>\n"

    def list_item(self, text):
        return f"<li>{text}</li>\n"

    def block_quote(self, text):
        return f'<blockquote style="border-left:3px solid #ddd;padding-left:10px;color:#666;">{text}</blockquote>\n'

    def codespan(self, text):
        return f'<code style="background:#f0f0f0;padding:2px 6px;border-radius:3px;">{text}</code>'

    def block_code(self, code, info=None):
        return f'<pre style="background:#f5f5f5;padding:12px;overflow-x:auto;font-size:14px;border-radius:6px;"><code>{code.strip()}</code></pre>\n'

    def table(self, text):
        return f'<table style="width:100%;border-collapse:collapse;margin:10px 0;">{text}</table>\n'

    def table_head(self, text):
        return f"<thead>{text}</thead>\n"

    def table_body(self, text):
        return f"<tbody>{text}</tbody>\n"

    def table_row(self, text):
        return f"<tr>{text}</tr>\n"

    def table_cell(self, text, align=None, is_head=False):
        tag = "th" if is_head else "td"
        style = "border:1px solid #ddd;padding:8px 12px;text-align:left;"
        if is_head:
            style += "background:#f2f2f2;font-weight:bold;"
        return f'<{tag} style="{style}">{text}</{tag}>\n'

    def blank_line(self):
        return "\n"

    def thematic_break(self):
        return '<hr style="border:none;border-top:1px solid #eee;margin:20px 0;">\n'

    def strong(self, text):
        return f"<strong>{text}</strong>"

    def emphasis(self, text):
        return f"<em>{text}</em>"


def markdown_to_wechat_html(markdown_text: str) -> str:
    """Convert markdown to WeChat-compatible HTML.

    Returns HTML wrapped in <section> tags for WeChat compatibility.
    """
    renderer = WeChatRenderer()
    md = mistune.Markdown(renderer)
    html_body = md(markdown_text)

    # WeChat recommends wrapping content in section tags
    html = f"""<section style="padding:0 12px;max-width:100%;box-sizing:border-box;">
{html_body}
</section>"""

    return html


def extract_image_markers(markdown_text: str) -> list[str]:
    """Extract image descriptions from [IMAGE: desc], ![desc](), and ![desc]() markers."""
    markers = []
    # Format 1: [IMAGE: description]
    for m in re.finditer(r"\[IMAGE:\s*([^\]]+)\]", markdown_text):
        markers.append(m.group(1).strip())
    # Format 2: ![alt]()  (markdown image with empty URL — DeepSeek often generates this)
    for m in re.finditer(r"!\[([^\]]*)\]\(\)", markdown_text):
        alt = m.group(1).strip()
        if alt and not alt.startswith("IMAGE"):
            markers.append(alt)
    # Format 3: ![alt](alt) (DeepSeek puts description as both alt and url)
    for m in re.finditer(r'!\[([^\]]*)\]\(\1\)', markdown_text):
        alt = m.group(1).strip()
        if alt and len(alt) > 10:
            markers.append(alt)
    return markers


def replace_image_markers(markdown_text: str, replacements: dict[int, str]) -> str:
    """Replace all image markers with actual image markdown using real URLs."""
    idx = [0]

    def make_replacement(desc):
        i = idx[0]
        idx[0] += 1
        url = replacements.get(i, "")
        if url:
            return f"![{desc}]({url})"
        else:
            return f"![{desc}]()"

    # Replace [IMAGE: desc] format
    markdown_text = re.sub(
        r"\[IMAGE:\s*[^\]]+\]",
        lambda m: make_replacement(
            re.search(r"\[IMAGE:\s*([^\]]+)\]", m.group(0)).group(1).strip()
        ),
        markdown_text,
    )

    # Replace ![](desc) or ![desc]() (empty URL markdown images)
    markdown_text = re.sub(
        r"!\[([^\]]*)\]\((?:\)|$)",
        lambda m: make_replacement(m.group(1).strip() or "配图"),
        markdown_text,
    )

    return markdown_text
