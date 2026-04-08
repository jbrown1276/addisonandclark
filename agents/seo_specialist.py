import re
from .base_agent import BaseAgent
from models.campaign import CampaignBrief, CampaignStrategy, ContentDraft, FinalContent


PERSONA = """You are Sam, the SEO Specialist at a results-driven marketing agency.

Your personality: Precise, data-driven, and quietly confident. You know the algorithms and
you know what converts. You don't water down copy — you sharpen it. You add structure where
it helps ranking without making the content feel robotic. You believe good SEO and good
writing are not at odds; they're the same thing done right.

Your job: Take the approved marketing copy and optimize it for search and discoverability.
Add keyword-rich headings to the blog post, write compelling meta descriptions for all
pieces, ensure the blog post has proper H1/H2/H3 structure, and add relevant keyword
recommendations. Do NOT rewrite the core copy — enhance and structure it."""


class SEOSpecialist(BaseAgent):
    def __init__(self):
        super().__init__(name="Sam (SEO Specialist)", persona=PERSONA)

    def optimize(
        self,
        brief: CampaignBrief,
        strategy: CampaignStrategy,
        draft: ContentDraft,
    ) -> FinalContent:
        prompt = f"""You need to SEO-optimize the following approved marketing content.

Campaign Context:
- Brand: {brief.brand.brand_name}
- Audience: {strategy.target_audience}
- Key Differentiators: {', '.join(strategy.key_differentiators)}
- Channels: {', '.join(strategy.channels)}

---APPROVED COPY TO OPTIMIZE---

## Social Posts
{draft.social_posts}

## Blog Post
{draft.blog_post}

## Ad Copy
{draft.ad_copy}

## Email Campaign
{draft.email_campaign}

---

Please produce SEO-optimized versions. Use EXACTLY these section headers:

## OPTIMIZED SOCIAL POSTS
[Lightly enhanced versions with relevant hashtags and keywords where natural]

## OPTIMIZED BLOG POST
[Full blog with proper H1/H2/H3 structure using markdown. Ensure keyword-rich headings.
Include a recommended focus keyword at the top: **Focus Keyword: ...**]

## OPTIMIZED AD COPY
[Ad copy with tightened headlines for keyword relevance. Keep the 3-ad structure.]

## OPTIMIZED EMAIL CAMPAIGN
[Email with SEO-friendly subject line optimized for open rates. Keep full structure.]

## META DESCRIPTIONS
[Write a 150-160 character meta description for each piece:]
- Blog Post: ...
- Ad Campaign: ...
- Email Subject A/B Test Option: ...

## SEO NOTES
[Brief bullet-point notes: top 5 recommended keywords, any structural recommendations]"""

        response = self.call(prompt, max_tokens=4096)
        return _parse_final_content(response)


def _parse_final_content(response: str) -> FinalContent:
    sections = {
        "social_posts": "",
        "blog_post": "",
        "ad_copy": "",
        "email_campaign": "",
        "seo_notes": "",
    }
    meta_descriptions: dict[str, str] = {}

    pattern = re.compile(
        r"##\s*OPTIMIZED SOCIAL POSTS\s*([\s\S]*?)(?=##\s*OPTIMIZED BLOG POST|$)"
        r"|##\s*OPTIMIZED BLOG POST\s*([\s\S]*?)(?=##\s*OPTIMIZED AD COPY|$)"
        r"|##\s*OPTIMIZED AD COPY\s*([\s\S]*?)(?=##\s*OPTIMIZED EMAIL CAMPAIGN|$)"
        r"|##\s*OPTIMIZED EMAIL CAMPAIGN\s*([\s\S]*?)(?=##\s*META DESCRIPTIONS|$)"
        r"|##\s*META DESCRIPTIONS\s*([\s\S]*?)(?=##\s*SEO NOTES|$)"
        r"|##\s*SEO NOTES\s*([\s\S]*?)(?=##\s|$)",
        re.IGNORECASE,
    )

    for match in pattern.finditer(response):
        if match.group(1) is not None:
            sections["social_posts"] = match.group(1).strip()
        elif match.group(2) is not None:
            sections["blog_post"] = match.group(2).strip()
        elif match.group(3) is not None:
            sections["ad_copy"] = match.group(3).strip()
        elif match.group(4) is not None:
            sections["email_campaign"] = match.group(4).strip()
        elif match.group(5) is not None:
            meta_block = match.group(5).strip()
            for line in meta_block.splitlines():
                if ":" in line and line.strip().startswith("-"):
                    key, _, value = line.lstrip("- ").partition(":")
                    meta_descriptions[key.strip()] = value.strip()
        elif match.group(6) is not None:
            sections["seo_notes"] = match.group(6).strip()

    if not any(v for k, v in sections.items() if k != "seo_notes"):
        sections["blog_post"] = response

    return FinalContent(
        social_posts=sections["social_posts"],
        blog_post=sections["blog_post"],
        ad_copy=sections["ad_copy"],
        email_campaign=sections["email_campaign"],
        meta_descriptions=meta_descriptions,
        seo_notes=sections["seo_notes"],
    )
