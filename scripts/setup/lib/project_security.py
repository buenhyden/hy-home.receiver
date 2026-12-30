"""Write a derived project's vulnerability reporting section (Project Initialization Intake)."""

import re

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

PUBLIC_CHANNEL = "github-private-vulnerability-reporting"


def section(intake: dict) -> str:
    project, security = intake["project"], intake["security"]
    owner_repo = (
        f"{project['github_owner']}/{project.get('github_repo', project['slug'])}"
        if project.get("github_owner")
        else "<owner>/<repo>"
    )
    contact = security.get("contact")
    channel = security["channel"]
    if channel == PUBLIC_CHANNEL:
        first = (
            "1. Report privately through GitHub private vulnerability reporting:\n"
            f"   `https://github.com/{owner_repo}/security/advisories/new`. A repository\n"
            "   owner or admin enables it in the repository settings (Advanced Security,\n"
            "   Private vulnerability reporting); until then that page accepts no report."
        )
        if contact:
            first += f"\n   Alternative contact: `{contact}`."
    elif channel == "confidential-issue":
        first = (
            "1. Open an issue labelled `security` in this private repository; only people\n"
            f"   with access to the repository can read it. The security contact `{contact}`\n"
            "   triages it. GitHub private vulnerability reporting is not used here."
        )
    elif channel == "internal-channel":
        first = (
            f"1. Report through the internal channel `{contact}`, whose access is limited\n"
            "   to the people who handle security reports for this project."
        )
    else:
        first = f"1. Email the security contact: `{contact}`."
    return (
        "## Reporting a Vulnerability\n\n"
        "Do not open a public issue for a security vulnerability. / 보안 취약점은 공개 이슈로 생성하지 마십시오.\n\n"
        f"{first}\n"
        "2. Include reproduction steps, impact and the affected files.\n"
        "3. Where possible, include a proof of concept and a proposed mitigation.\n\n"
    )


def rewrite(text: str, intake: dict) -> str:
    start = text.index("## Reporting a Vulnerability")
    end = text.index("### ", start)
    text = text[:start] + section(intake) + text[end:]
    return re.sub(r"\n> \*\*주의\*\*:[^\n]*\n", "\n", text, count=1)
