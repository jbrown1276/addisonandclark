import os
from pathlib import Path

from agents import Strategist, Copywriter, CreativeDirector, SEOSpecialist
from models.campaign import CampaignBrief, CampaignStrategy, ContentDraft, FinalContent


MAX_REVISIONS = 2

DIVIDER = "=" * 60
STAGE_FMT = "\n{div}\n  {icon}  {label}\n{div}\n"


def _header(icon: str, label: str) -> None:
    print(STAGE_FMT.format(div=DIVIDER, icon=icon, label=label))


class CampaignPipeline:
    def __init__(self):
        self.strategist = Strategist()
        self.copywriter = Copywriter()
        self.creative_director = CreativeDirector()
        self.seo_specialist = SEOSpecialist()

    def run(self, brief: CampaignBrief, output_dir: str = "output") -> Path:
        """
        Run the full pipeline and return the path to the output directory.
        """

        # ── Stage 1: Strategy ────────────────────────────────────────────
        _header("📊", f"STAGE 1 / 4  —  {self.strategist.name}")
        print("Analyzing brief and building campaign strategy...\n")
        strategy = self.strategist.build_strategy(brief)
        print(f"Campaign: {strategy.campaign_name}")
        print(f"Goals:    {', '.join(strategy.goals)}")
        print(f"Channels: {', '.join(strategy.channels)}")

        # ── Stage 2: Copywriting ─────────────────────────────────────────
        _header("✍️ ", f"STAGE 2 / 4  —  {self.copywriter.name}")
        print("Writing initial content drafts...\n")
        draft = self.copywriter.write_drafts(brief, strategy)
        print("Drafts complete. Sending to Creative Director for review.")

        # ── Stage 3: Creative Direction + Revision Loop ──────────────────
        _header("🎨", f"STAGE 3 / 4  —  {self.creative_director.name}")

        revision_count = 0
        approved = False

        while not approved and revision_count <= MAX_REVISIONS:
            if revision_count == 0:
                print("Reviewing initial drafts...\n")
            else:
                print(f"Reviewing revision #{revision_count}...\n")

            review = self.creative_director.review(brief, strategy, draft)
            approved = review.approved

            if approved:
                print("APPROVED  — Drafts meet the standard. Proceeding to SEO.\n")
                print(f"Director's notes:\n{review.feedback}\n")
            else:
                revision_count += 1
                if revision_count > MAX_REVISIONS:
                    print(
                        f"REVISION LIMIT REACHED ({MAX_REVISIONS} rounds). "
                        "Proceeding with best available draft.\n"
                    )
                    print(f"Final director notes:\n{review.feedback}\n")
                    break

                print(f"REVISIONS REQUESTED (round {revision_count}/{MAX_REVISIONS})\n")
                print(f"Director's feedback:\n{review.feedback}\n")
                print(f"Sending back to {self.copywriter.name} for revisions...\n")
                draft = self.copywriter.revise(brief, strategy, draft, review.feedback)

        # ── Stage 4: SEO Optimization ─────────────────────────────────────
        _header("🔍", f"STAGE 4 / 4  —  {self.seo_specialist.name}")
        print("Optimizing approved content for search...\n")
        final = self.seo_specialist.optimize(brief, strategy, draft)
        print("SEO optimization complete.\n")
        if final.seo_notes:
            print(f"SEO Notes:\n{final.seo_notes}\n")

        # ── Human Review Checkpoint ───────────────────────────────────────
        _header("👤", "HUMAN REVIEW CHECKPOINT")
        _print_summary(final)

        decision = _prompt_review()

        if decision == "r":
            print("\nCampaign output discarded. No files saved.")
            return Path(".")

        # ── Save Outputs ──────────────────────────────────────────────────
        output_path = _save_outputs(strategy, final, output_dir)
        print(f"\nAll content saved to: {output_path}/\n")
        return output_path


def _print_summary(final: FinalContent) -> None:
    print("Here is a preview of the final content:\n")
    print("--- SOCIAL POSTS (preview) ---")
    print(final.social_posts[:300] + ("..." if len(final.social_posts) > 300 else ""))
    print("\n--- BLOG POST (first 200 chars) ---")
    print(final.blog_post[:200] + ("..." if len(final.blog_post) > 200 else ""))
    print("\n--- AD COPY (preview) ---")
    print(final.ad_copy[:200] + ("..." if len(final.ad_copy) > 200 else ""))
    print("\n--- EMAIL (preview) ---")
    print(final.email_campaign[:200] + ("..." if len(final.email_campaign) > 200 else ""))
    if final.meta_descriptions:
        print("\n--- META DESCRIPTIONS ---")
        for k, v in final.meta_descriptions.items():
            print(f"  {k}: {v}")
    print()


def _prompt_review() -> str:
    while True:
        choice = input("[A]pprove and save / [R]eject and discard  (a/r): ").strip().lower()
        if choice in ("a", "r"):
            return choice
        print("Please enter 'a' to approve or 'r' to reject.")


def _save_outputs(strategy, final: FinalContent, output_dir: str) -> Path:
    safe_name = strategy.campaign_name.lower().replace(" ", "_")[:40]
    campaign_dir = Path(output_dir) / safe_name
    campaign_dir.mkdir(parents=True, exist_ok=True)

    files = {
        "strategy.md": strategy.raw,
        "social_posts.md": _wrap_md("Social Media Posts", final.social_posts),
        "blog_post.md": _wrap_md("Blog Post", final.blog_post),
        "ad_copy.md": _wrap_md("Ad Copy", final.ad_copy),
        "email_campaign.md": _wrap_md("Email Campaign", final.email_campaign),
        "seo_notes.md": _build_seo_notes_doc(final),
    }

    for filename, content in files.items():
        (campaign_dir / filename).write_text(content, encoding="utf-8")

    return campaign_dir


def _wrap_md(title: str, content: str) -> str:
    return f"# {title}\n\n{content}\n"


def _build_seo_notes_doc(final: FinalContent) -> str:
    lines = ["# SEO Notes & Meta Descriptions\n"]
    if final.meta_descriptions:
        lines.append("## Meta Descriptions\n")
        for k, v in final.meta_descriptions.items():
            lines.append(f"**{k}:** {v}\n")
    if final.seo_notes:
        lines.append("\n## Recommendations\n")
        lines.append(final.seo_notes)
    return "\n".join(lines)
