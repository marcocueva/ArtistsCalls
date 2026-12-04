from collections import defaultdict


def generate_markdown(
    events,
    filename="Readme.md",
):

    grouped = defaultdict(list)

    for event in events:
        grouped[
            event.get(
                "call_type",
                "Övrigt",
            )
        ].append(event)

    with open(
        filename,
        "w",
        encoding="utf-8",
    ) as f:
        f.write(
            "## Konstutlysningar\n\n"
            "Ett litet program som sammansätter nya konst utlysningar från flera källor\n\n"
        )
        f.write("### Aktuella utlysningar\n\n")

        for call_type in sorted(grouped):
            f.write(f"#### {call_type}\n\n")

            for event in sorted(
                grouped[call_type],
                key=lambda x: x.get("deadline") or "",
            ):
                f.write(f"{event['title']}\n\n")

                f.write(f"**Källa:** {event['source']}\n\n")

                f.write(f"**Organisation:** {event['organization']}\n\n")

                if event.get("deadline"):
                    f.write(f"**Deadline:** {event['deadline_human']}\n\n")

                if event.get("budget"):
                    f.write(f"**Budget:** {event['budget']:,} kr\n\n")

                if event.get("skissuppdrag"):
                    count, fee = event["skissuppdrag"]

                    f.write(f"**Skissuppdrag:** {count} st à {fee:,} kr\n\n")

                if event.get("description"):
                    f.write(f"{event['description']}\n\n")

                if event.get("application_url"):
                    f.write(f"Ansökan: {event['application_url']}\n\n")

                if event.get("pdf_url"):
                    f.write(f"PDF: {event['pdf_url']}\n\n")

                f.write("---\n\n")


## ============================================================
## Markdown
## ============================================================
