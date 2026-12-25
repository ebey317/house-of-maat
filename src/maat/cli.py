"""House of Ma'at command-line interface.

Commands:
    maat file --type <t> --evidence <dir> [--output <dir>] [--court <id>]
              [--submit] [--pay] [--live] [--filer-email <addr>]
        One seamless flow: packet -> GATE 1 approval -> e-file ->
        GATE 2 fee confirmation -> emailed copy + tracking log.
        Default is --dry-run (full pipeline simulated, nothing real).

    maat creds setup --court <court-id>
        Store e-file credentials for a court (secure entry, encrypted).
    maat creds setup-payment --id <method-id>
        Store a payment method REFERENCE (portal token / masked id — never
        a card number).
    maat creds list
        Show configured courts and payment methods (usernames/labels only).

Principles: human signs, human files. The tool never signs, never files
without explicit GATE 1 approval, never charges without GATE 2 confirmation.
"""

from __future__ import annotations

import click

from maat.modes.file import file_mode
from maat.modes.ask import ask_mode
from maat.modes.research import research_mode
from maat.filing.credentials import CredentialStore, CredentialError
from maat.filing.review_gate import file_review
from maat.filing_drive import DriveUploader, ensure_tree, matter_tree


def _matter_drive_ids(matter: str) -> dict:
    tree = ensure_tree()
    return matter_tree(matter, tree["matters"])


@click.group()
def cli():
    """House of Ma'at — legal research and filing assistant."""


@cli.command("file")
@click.option("--type", "case_type", required=True, help="Template/case type, e.g. motion-skeleton.")
@click.option("--evidence", required=True, help="Folder of .txt/.md evidence files.")
@click.option("--output", default="./packet", help="Packet output folder.")
@click.option("--court", "court_id", default=None, help="Court id, e.g. in-odyssey.")
@click.option("--jurisdiction", default="Indiana", help="Fee-table jurisdiction.")
@click.option("--filing-type", default=None, help="Fee-table filing type.")
@click.option("--filer-email", default=None, help="Email the packet copy here.")
@click.option("--submit", is_flag=True, help="Run the e-file flow after packet generation.")
@click.option("--pay", is_flag=True, help="Include the fee-payment step (needs --submit).")
@click.option("--dry-run/--live", default=True, help="Simulate submit/pay (default) vs real.")
@click.option("--no-citation-check", is_flag=True, help="Skip the CourtListener citation check.")
def file_cmd(case_type, evidence, output, court_id, jurisdiction, filing_type,
             filer_email, submit, pay, dry_run, no_citation_check):
    """Generate a filing packet, optionally e-file it and pay the fee."""
    if pay and not submit:
        raise click.UsageError("--pay requires --submit.")
    if dry_run:
        click.echo("DRY RUN — full pipeline simulated: no real submits, no real charges.")
    summary = file_mode(
        case_type,
        evidence,
        output,
        submit=submit,
        pay=pay,
        court_id=court_id,
        jurisdiction=jurisdiction,
        filing_type=filing_type,
        filer_email=filer_email,
        prompt=lambda text: click.prompt(text, default="", show_default=False),
        dry_run=dry_run,
        check_citations=not no_citation_check,
    )
    click.echo(summary)


@cli.command("file-drive")
@click.option("--type", "case_type", required=True, help="Template/case type, e.g. motion-skeleton.")
@click.option("--evidence", required=True, help="Folder of .txt/.md evidence files.")
@click.option("--matter", required=True, help="Matter name (Drive folder under 01_Matters).")
@click.option("--output", default="./packet", help="Local packet folder.")
@click.option("--court", "court_id", default=None, help="Court id, e.g. in-odyssey.")
@click.option("--jurisdiction", default="Indiana", help="Fee-table jurisdiction.")
@click.option("--filing-type", default=None, help="Fee-table filing type.")
@click.option("--submit", is_flag=True, help="Submit only after explicit approval (default: prepare + review queue).")
def file_drive_cmd(case_type, evidence, matter, output, court_id, jurisdiction, filing_type, submit):
    """Prepare a filing packet, queue it in Drive for human review, and
    file only after explicit approval.

    Default: build the packet, upload it to the matter's 02_Review folder
    with a REVIEW_MANIFEST (PENDING_REVIEW), and stop. Nothing is filed.

    With --submit: the caller must have approved. Approval is either the
    --submit flag (the human said submit) or an APPROVED marker the human
    placed. It never infers approval.
    """
    ids = _matter_drive_ids(matter)
    drive = DriveUploader()
    result = file_review(
        matter,
        review_dir=ids["review"],
        filed_dir=ids["filed"],
        drive=drive,
        evidence_path=evidence,
        packet_dir=output,
        approve=submit,
        court_id=court_id,
        jurisdiction=jurisdiction,
        filing_type=filing_type,
    )
    click.echo(f"Matter: {matter}")
    click.echo(f"Status: {result.status}")
    if result.approval_source:
        click.echo(f"Approval source: {result.approval_source}")
    for note in result.notes:
        click.echo(f"  - {note}")
    if result.status == "PENDING_REVIEW":
        click.echo(f"Review folder: {ids['review']} — open it, review the packet, "
                   f"then place an APPROVED marker or rerun with --submit.")
    else:
        click.echo(f"Filed folder: {ids['filed']} — packet + approval record uploaded.")


@cli.command("ask")
@click.argument("question")
@click.option("--sources", default="all", help="Sources to query: all, maat, blacks, courtlistener, supreme, indiana, cfr, midwest")
def ask_cmd(question, sources):
    """Answer a legal question with citations."""
    click.echo(ask_mode(question, sources))


@cli.command("research")
@click.argument("topic")
@click.option("--jurisdiction", default="", help="Limit to a jurisdiction, e.g. Indiana")
@click.option("--year-min", type=int, default=None)
@click.option("--year-max", type=int, default=None)
def research_cmd(topic, jurisdiction, year_min, year_max):
    """Find verified cases on a topic."""
    click.echo(research_mode(topic, jurisdiction, year_min, year_max))


@cli.group("creds")
def creds():
    """Manage encrypted e-file credentials and payment references."""


@creds.command("setup")
@click.option("--court", "court_id", required=True, help="Court id, e.g. in-odyssey.")
def creds_setup(court_id):
    """Store e-file credentials for a court (secure entry, encrypted)."""
    store = CredentialStore()
    click.echo(f"Storing e-file credentials for '{court_id}' (backend: {store.backend_name}).")
    click.echo("Values are entered securely (no echo) and never displayed.")
    try:
        store.set_efile(court_id)
    except CredentialError as exc:
        raise click.ClickException(str(exc))
    click.echo(f"Stored. At e-file time the pipeline will load them automatically for '{court_id}'.")


@creds.command("setup-payment")
@click.option("--id", "method_id", required=True, help="Payment method id, e.g. main-card.")
def creds_setup_payment(method_id):
    """Store a payment method REFERENCE (portal token / masked id — never a card number)."""
    store = CredentialStore()
    click.echo(f"Storing payment reference '{method_id}' (backend: {store.backend_name}).")
    click.echo("Enter a portal token or masked identifier. Full card numbers are refused.")
    try:
        store.set_payment(method_id)
    except CredentialError as exc:
        raise click.ClickException(str(exc))
    click.echo("Stored. GATE 2 will always confirm before anything is charged.")


@creds.command("list")
def creds_list():
    """Show configured courts and payment methods (usernames/labels only, no secrets)."""
    store = CredentialStore()
    click.echo(f"Backend: {store.backend_name}")
    click.echo("E-file accounts:")
    for entry in store.list_efile():
        click.echo(f"  - {entry}")
    click.echo("Payment methods:")
    for entry in store.list_payment():
        click.echo(f"  - {entry}")


def main():
    cli()


if __name__ == "__main__":
    main()
