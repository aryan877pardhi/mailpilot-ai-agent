
from app.services.gmail_service import fetch_emails
from app.services.email_analyzer import analyze_email


def main():

    print("\nMAILPILOT AI EMAIL PROCESSING")
    print("=" * 50)

    emails = fetch_emails(max_results=5)

    print(f"Emails retrieved: {len(emails)}")

    for index, email in enumerate(emails, start=1):

        print(f"\nEMAIL {index}")
        print("-" * 50)

        print("Subject:", email["subject"])

        try:

            analysis = analyze_email(
                subject=email["subject"],
                body=email["body"][:4000]
            )

            print("Email type:", analysis.email_type)
            print("Intent:", analysis.intent)
            print("Priority:", analysis.priority)
            print("Summary:", analysis.issue_summary)

            if analysis.email_type == "support_request":

                print("ROUTE: Customer support workflow")

                print(
                    "Human approval:",
                    analysis.human_approval_required
                )

            else:

                print("ROUTE: Non-support workflow")
                print("No customer support reply generated.")

        except Exception as error:

            print("Analysis failed:", repr(error))

    print("\nMAILPILOT PROCESSING COMPLETED")


if __name__ == "__main__":
    main()
