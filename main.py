#!/usr/bin/env python3
"""
Addison & Clark — Agentic Marketing Team
=========================================
Run a full marketing campaign pipeline from a brief file.

Usage:
    python main.py --brief path/to/brief.txt --brand config/brand_guidelines.yaml

Options:
    --brief     Path to a .txt or .docx campaign brief file (required)
    --brand     Path to brand guidelines YAML file (default: config/brand_guidelines.yaml)
    --output    Output directory for generated markdown files (default: output)
    --name      Campaign name override (optional; inferred from brief if not set)
"""

import argparse
import os
import sys

from dotenv import load_dotenv
import yaml

from models.campaign import BrandGuidelines, CampaignBrief
from pipeline.campaign_pipeline import CampaignPipeline
from utils.file_loader import load_brief


BANNER = r"""
  ___       _     _ _                ___     ___ _           _
 / _ \   __| | __| (_)___  ___  _ _( _ )   / __| |__ _ _ __| |__
| (_) | / _` |/ _` | / __|/ _ \| '_ \ _ \  | (__| / _` | '_ \ / /
 \__,_| \__,_|\__,_|_\___|\___/|_| |_.__/   \___|_\__,_|_| |_\_\

         Agentic Marketing Team  |  Powered by Claude
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the Addison & Clark agentic marketing pipeline.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--brief",
        required=True,
        help="Path to the campaign brief (.txt or .docx)",
    )
    parser.add_argument(
        "--brand",
        default="config/brand_guidelines.yaml",
        help="Path to brand guidelines YAML (default: config/brand_guidelines.yaml)",
    )
    parser.add_argument(
        "--output",
        default="output",
        help="Output directory for generated files (default: output)",
    )
    parser.add_argument(
        "--name",
        default=None,
        help="Campaign name override (optional)",
    )
    return parser.parse_args()


def load_brand_guidelines(path: str) -> BrandGuidelines:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        return BrandGuidelines(**data)
    except FileNotFoundError:
        print(f"[warn] Brand guidelines file not found: {path}")
        print("[warn] Proceeding with empty brand guidelines.\n")
        return BrandGuidelines()


def check_api_key() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable is not set.")
        print("  1. Copy .env.example to .env")
        print("  2. Add your Anthropic API key to .env")
        print("  3. Re-run the command")
        sys.exit(1)


def main() -> None:
    load_dotenv()
    check_api_key()

    args = parse_args()

    print(BANNER)

    # Load inputs
    print(f"Loading brief from:          {args.brief}")
    print(f"Loading brand guidelines from: {args.brand}")
    print(f"Output directory:            {args.output}\n")

    try:
        brief_text = load_brief(args.brief)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}")
        sys.exit(1)

    brand = load_brand_guidelines(args.brand)

    campaign_name = args.name or (brand.brand_name + " Campaign" if brand.brand_name else "Campaign")

    brief = CampaignBrief(
        raw_text=brief_text,
        brand=brand,
        campaign_name=campaign_name,
    )

    # Run pipeline
    pipeline = CampaignPipeline()
    pipeline.run(brief, output_dir=args.output)


if __name__ == "__main__":
    main()
