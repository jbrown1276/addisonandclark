from typing import Optional
from pydantic import BaseModel, Field


class BrandGuidelines(BaseModel):
    brand_name: str = ""
    tone_of_voice: list[str] = Field(default_factory=list)
    target_audience: str = ""
    style_rules: list[str] = Field(default_factory=list)
    avoid: list[str] = Field(default_factory=list)
    key_messages: list[str] = Field(default_factory=list)


class CampaignBrief(BaseModel):
    raw_text: str
    brand: BrandGuidelines
    campaign_name: str = "campaign"


class CampaignStrategy(BaseModel):
    campaign_name: str
    goals: list[str]
    target_audience: str
    channels: list[str]
    messaging_pillars: list[str]
    tone: str
    key_differentiators: list[str]
    raw: str  # full strategy text from the Strategist


class ContentDraft(BaseModel):
    social_posts: str
    blog_post: str
    ad_copy: str
    email_campaign: str
    revision_number: int = 0


class ReviewResult(BaseModel):
    approved: bool
    feedback: str


class FinalContent(BaseModel):
    social_posts: str
    blog_post: str
    ad_copy: str
    email_campaign: str
    meta_descriptions: dict[str, str] = Field(default_factory=dict)
    seo_notes: str = ""
