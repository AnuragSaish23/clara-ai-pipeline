import os
from utils import logger, load_json
from datetime import datetime

class ChangelogGenerator:
    def generate_markdown(self, v2_memo: dict, account_id: str, output_path: str):
        """
        Reads the changelog array from the v2 memo and writes a markdown changelog.
        """
        changelog_entries = v2_memo.get("changelog", [])
        
        if not changelog_entries:
            logger.warning(f"No changelog entries found for {account_id}")
            return
        
        lines = []
        lines.append(f"# Changelog: {v2_memo.get('company_name', account_id)}")
        lines.append(f"**Account ID:** `{account_id}`")
        lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Transition:** v1 (Demo Call) → v2 (Onboarding Call)")
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(f"## Summary of Changes ({len(changelog_entries)} fields updated)")
        lines.append("")
        
        for i, entry in enumerate(changelog_entries, 1):
            field = entry.get("field_name", "unknown")
            old_val = entry.get("old_value", "N/A")
            new_val = entry.get("new_value", "N/A")
            reason = entry.get("reason", "No reason provided")
            
            lines.append(f"### {i}. `{field}`")
            lines.append(f"**Reason:** {reason}")
            lines.append("")
            lines.append("| | Value |")
            lines.append("|---|---|")
            
            # Truncate long values for readability in the table
            old_display = old_val[:150] + "..." if len(str(old_val)) > 150 else old_val
            new_display = new_val[:150] + "..." if len(str(new_val)) > 150 else new_val
            
            lines.append(f"| **Before (v1)** | {old_display} |")
            lines.append(f"| **After (v2)** | {new_display} |")
            lines.append("")
        
        lines.append("---")
        lines.append("*Generated automatically by the Clara AI Pipeline*")
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines))
        
        logger.info(f"Changelog saved to {output_path}")

if __name__ == "__main__":
    v2_path = r"C:\Users\druma\Desktop\Clara AI Submission\outputs\accounts\bens_electric\v2\account_memo.json"
    changelog_path = r"C:\Users\druma\Desktop\Clara AI Submission\changelog\bens_electric_v1_to_v2.md"
    
    v2_data = load_json(v2_path)
    gen = ChangelogGenerator()
    gen.generate_markdown(v2_data, "bens_electric", changelog_path)
