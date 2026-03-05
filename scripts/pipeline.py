"""
Main Pipeline Orchestrator for Clara AI Assignment
====================================================
This script runs the full pipeline end-to-end:
  Pipeline A: Demo Transcript → v1 Account Memo → v1 Agent Spec
  Pipeline B: Onboarding Transcript + v1 Memo → v2 Account Memo → v2 Agent Spec + Changelog
"""

import os
import sys
import argparse
from dotenv import load_dotenv
from utils import logger, load_file, load_json, save_json
from extractor import Extractor
from prompt_generator import PromptGenerator
from merger import Merger
from changelog_generator import ChangelogGenerator

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_pipeline_a(account_id: str, demo_transcript_path: str):
    """
    Pipeline A: Demo Call → v1 Agent Configuration
    """
    logger.info("=" * 60)
    logger.info(f"PIPELINE A: Processing demo transcript for '{account_id}'")
    logger.info("=" * 60)

    # Step 1: Extract structured memo from demo transcript
    extractor = Extractor()
    transcript = load_file(demo_transcript_path)
    memo = extractor.extract_memo(transcript, account_id)

    # Step 2: Save v1 memo
    v1_dir = os.path.join(BASE_DIR, "outputs", "accounts", account_id, "v1")
    os.makedirs(v1_dir, exist_ok=True)
    memo_path = os.path.join(v1_dir, "account_memo.json")
    save_json(memo, memo_path)
    logger.info(f"  ✓ v1 Account Memo saved to {memo_path}")

    # Step 3: Generate v1 agent spec
    generator = PromptGenerator()
    spec = generator.generate_agent_spec(memo, "v1")
    spec_path = os.path.join(v1_dir, "agent_spec.json")
    save_json(spec, spec_path)
    logger.info(f"  ✓ v1 Agent Spec saved to {spec_path}")

    logger.info("PIPELINE A COMPLETE ✓")
    return memo


def run_pipeline_b(account_id: str, onboarding_transcript_path: str):
    """
    Pipeline B: Onboarding Call + v1 Memo → v2 Agent Configuration + Changelog
    """
    logger.info("=" * 60)
    logger.info(f"PIPELINE B: Processing onboarding transcript for '{account_id}'")
    logger.info("=" * 60)

    # Step 1: Load v1 memo
    v1_memo_path = os.path.join(BASE_DIR, "outputs", "accounts", account_id, "v1", "account_memo.json")
    if not os.path.exists(v1_memo_path):
        logger.error(f"v1 memo not found at {v1_memo_path}. Run Pipeline A first.")
        sys.exit(1)
    v1_memo = load_json(v1_memo_path)

    # Step 2: Merge with onboarding transcript
    merger = Merger()
    transcript = load_file(onboarding_transcript_path)
    v2_memo = merger.merge(v1_memo, transcript)

    # Step 3: Save v2 memo
    v2_dir = os.path.join(BASE_DIR, "outputs", "accounts", account_id, "v2")
    os.makedirs(v2_dir, exist_ok=True)
    v2_memo_path = os.path.join(v2_dir, "account_memo.json")
    save_json(v2_memo, v2_memo_path)
    logger.info(f"  ✓ v2 Account Memo saved to {v2_memo_path}")

    # Step 4: Generate v2 agent spec
    generator = PromptGenerator()
    spec = generator.generate_agent_spec(v2_memo, "v2")
    spec_path = os.path.join(v2_dir, "agent_spec.json")
    save_json(spec, spec_path)
    logger.info(f"  ✓ v2 Agent Spec saved to {spec_path}")

    # Step 5: Generate changelog
    changelog_dir = os.path.join(BASE_DIR, "changelog")
    os.makedirs(changelog_dir, exist_ok=True)
    changelog_path = os.path.join(changelog_dir, f"{account_id}_v1_to_v2.md")
    changelog_gen = ChangelogGenerator()
    changelog_gen.generate_markdown(v2_memo, account_id, changelog_path)
    logger.info(f"  ✓ Changelog saved to {changelog_path}")

    logger.info("PIPELINE B COMPLETE ✓")
    return v2_memo


def run_full_pipeline(account_id: str, demo_path: str, onboarding_path: str):
    """Run both pipelines in sequence."""
    logger.info("🚀 Starting Clara AI Full Pipeline")
    logger.info(f"   Account: {account_id}")
    logger.info(f"   Demo transcript: {demo_path}")
    logger.info(f"   Onboarding transcript: {onboarding_path}")
    logger.info("")

    run_pipeline_a(account_id, demo_path)
    logger.info("")
    run_pipeline_b(account_id, onboarding_path)

    logger.info("")
    logger.info("🎉 FULL PIPELINE COMPLETE!")
    logger.info(f"   Outputs: outputs/accounts/{account_id}/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clara AI Pipeline Orchestrator")
    parser.add_argument("--account-id", required=True, help="Unique account identifier")
    parser.add_argument("--demo", required=True, help="Path to demo call transcript")
    parser.add_argument("--onboarding", required=True, help="Path to onboarding call transcript")
    parser.add_argument("--pipeline", choices=["a", "b", "full"], default="full",
                        help="Which pipeline to run (a, b, or full)")

    args = parser.parse_args()

    if args.pipeline == "a":
        run_pipeline_a(args.account_id, args.demo)
    elif args.pipeline == "b":
        run_pipeline_b(args.account_id, args.onboarding)
    else:
        run_full_pipeline(args.account_id, args.demo, args.onboarding)
