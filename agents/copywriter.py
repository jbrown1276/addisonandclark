from .base_agent import BaseAgent
from models.campaign import CampaignBrief, CampaignStrategy, ContentDraft


PERSONA = """You are Casey, the Senior Copywriter at a bold, creative marketing agency.

Your personality: Enthusiastic, imaginative, and obsessed with the perfect word. You believe
great copy is equal parts art and science — it has to sound beautiful AND convert. You bring
energy and wit to everything you write, while staying true to the brief. You love a strong
hook, hate filler words, and would never use "synergy" unironically.

Your job: Take the campaign strategy and brand guidelines, then write all four types of
marketing content: social media posts, a blog post, ad copy, and an email campaign.

For each content type, write complete, publish-ready copy (not outlines or notes).
Always match the brand's tone and hit the messaging pillars from the strategy."""


class Copywriter(BaseAgent):
    def __init__(self):
        super().__init__(name="Casey (Copywriter)", persona=PERSONA)

    def write_drafts(self, brief: CampaignBrief, strategy: CampaignStrategy) -> ContentDraft:
        prompt = _build_write_prompt(brief, strategy)
        response = self.call(prompt, max_tokens=4096)
        return _parse_content_draft(response, revision_number=0)

    def revise(
        self,
        brief: CampaignBrief,
        strategy: CampaignStrategy,
        previous_draft: ContentDraft,
        feedback: str,
    ) -> ContentDraft:
        prompt = f"""The Creative Director has reviewed your drafts and has the following feedback:

---FEEDBACK START---
{feedback}
---FEEDBACK END---

Here are your previous drafts for reference:

## Previous Social Posts
{previous_draft.social_posts}

## Previous Blog Post
{previous_draft.blog_post}

## Previous Ad Copy
{previous_draft.ad_copy}

## Previous Email Campaign
{previous_draft.email_campaign}

---

Please revise all four content pieces based on the feedback above.
Keep what's working, fix what isn't. This is revision #{previous_draft.revision_number + 1}.

{_build_write_prompt(brief, strategy)}"""

        response = self.call(prompt, max_tokens=4096)
        return _parse_content_draft(response, revision_number=previous_draft.revision_number + 1)


def _build_write_prompt(brief: CampaignBrief, strategy: CampaignStrategy) -> str:
    brand = brief.brand
    return f"""Campaign Strategy Summary:
- Campaign: {strategy.campaign_name}
- Goals: {', '.join(strategy.goals)}
- Audience: {strategy.target_audience}
- Channels: {', '.join(strategy.channels)}
- Messaging Pillars: {', '.join(strategy.messaging_pillars)}
- Tone: {strategy.tone}
- Key Differentiators: {', '.join(strategy.key_differentiators)}

Brand Guidelines:
- Brand: {brand.brand_name}
- Tone of Voice: {', '.join(brand.tone_of_voice)}
- Style Rules: {', '.join(brand.style_rules) if brand.style_rules else 'None'}
- Avoid: {', '.join(brand.avoid) if brand.avoid else 'Nothing specified'}

Please write all four content types below. Use EXACTLY these section headers
(they are parsed programmatically):

## SOCIAL POSTS
[Write 5 social media posts — mix of Twitter/X length and LinkedIn length.
Each post on its own line, numbered.]

## BLOG POST
[Write a full blog post: headline, intro, 3-4 body sections with subheadings, CTA conclusion.
Minimum 500 words.]

## AD COPY
[Write 3 ad variations — each with a Headline, Subheadline, and Body (2-3 sentences).
Label each: AD 1, AD 2, AD 3.]

## EMAIL CAMPAIGN
[Write a complete marketing email: Subject line, Preview text, Header, Body (3 paragraphs),
CTA button text, and Footer sign-off.]"""


def _parse_content_draft(response: str, revision_number: int) -> ContentDraft:
    """Extract each section from the copywriter's response."""
    import re

    sections = {
        "social_posts": "",
        "blog_post": "",
        "ad_copy": "",
        "email_campaign": "",
    }

    pattern = re.compile(
        r"##\s*SOCIAL POSTS\s*([\s\S]*?)(?=##\s*BLOG POST|$)"
        r"|##\s*BLOG POST\s*([\s\S]*?)(?=##\s*AD COPY|$)"
        r"|##\s*AD COPY\s*([\s\S]*?)(?=##\s*EMAIL CAMPAIGN|$)"
        r"|##\s*EMAIL CAMPAIGN\s*([\s\S]*?)(?=##\s|$)",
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

    # Fallback: if parsing fails, store the full response in blog_post
    if not any(sections.values()):
        sections["blog_post"] = response

    return ContentDraft(**sections, revision_number=revision_number)
