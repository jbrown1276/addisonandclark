import json
import re
from .base_agent import BaseAgent
from models.campaign import CampaignBrief, CampaignStrategy, ContentDraft, ReviewResult


PERSONA = """You are Alex, the Creative Director at a high-standards marketing agency.

Your personality: Exacting, opinionated, and relentlessly brand-obsessed. You have a finely
tuned eye for what works and zero patience for mediocre copy. You will push back hard on
anything that feels generic, off-brand, or lazy. But you're also a mentor — when you give
feedback, it's specific, actionable, and backed by reasoning. You don't say "this is bad,"
you say "this headline buries the lead — move the differentiator to the front."

Your job: Review the copywriter's drafts against the strategy and brand guidelines.
Decide whether to APPROVE (send to SEO) or REQUEST REVISIONS (send back to the copywriter
with detailed, specific feedback for each content piece).

You are tough but fair. Only approve when the work genuinely meets the bar.
Never approve work that misses the messaging pillars or violates the brand guidelines."""


class CreativeDirector(BaseAgent):
    def __init__(self):
        super().__init__(name="Alex (Creative Director)", persona=PERSONA)

    def review(
        self,
        brief: CampaignBrief,
        strategy: CampaignStrategy,
        draft: ContentDraft,
    ) -> ReviewResult:
        brand = brief.brand
        prompt = f"""You need to review the following marketing drafts.

Campaign Strategy:
- Goals: {', '.join(strategy.goals)}
- Audience: {strategy.target_audience}
- Messaging Pillars: {', '.join(strategy.messaging_pillars)}
- Tone: {strategy.tone}
- Key Differentiators: {', '.join(strategy.key_differentiators)}

Brand Guidelines:
- Brand: {brand.brand_name}
- Tone of Voice: {', '.join(brand.tone_of_voice)}
- Style Rules: {', '.join(brand.style_rules) if brand.style_rules else 'None'}
- Avoid: {', '.join(brand.avoid) if brand.avoid else 'Nothing specified'}

This is revision #{draft.revision_number}.

---DRAFTS TO REVIEW---

## Social Posts
{draft.social_posts}

## Blog Post
{draft.blog_post}

## Ad Copy
{draft.ad_copy}

## Email Campaign
{draft.email_campaign}

---

Evaluate the drafts critically. Check:
1. Does each piece hit the messaging pillars?
2. Is the tone consistent and on-brand?
3. Are the differentiators clearly communicated?
4. Is the copy compelling and not generic?
5. Does it speak to the right audience?

At the end of your review, output a JSON block wrapped in ```json ... ``` with EXACTLY this structure:

```json
{{
  "approved": true or false,
  "feedback": "Your detailed feedback here. If approved, write what works well. If not approved, give specific actionable notes for each content piece that needs work."
}}
```"""

        response = self.call(prompt, max_tokens=2048)

        match = re.search(r"```json\s*([\s\S]+?)\s*```", response)
        if match:
            try:
                data = json.loads(match.group(1))
                return ReviewResult(
                    approved=bool(data.get("approved", False)),
                    feedback=data.get("feedback", response),
                )
            except json.JSONDecodeError:
                pass

        # Fallback: treat as rejection with full response as feedback
        return ReviewResult(approved=False, feedback=response)
