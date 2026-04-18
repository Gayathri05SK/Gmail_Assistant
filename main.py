"""
AI Gmail Assistant - Manual Mode
Connects Gmail API with AI classification + summarization via Application Controller
"""

import sys
import os
from application_controller import ApplicationController

def print_header():
    print("\n" + "=" * 80)
    print(" " * 20 + "📧 AI GMAIL ASSISTANT (MANUAL MODE)")
    print("=" * 80 + "\n")

def print_separator():
    print("\n" + "-" * 80 + "\n")

def main():
    print_header()

    # STEP 1: Initialize Controller (Authenticates automatically)
    print("STEP 1: Initializing Controller & Database")
    print_separator()

    try:
        controller = ApplicationController()
    except Exception as e:
        print(f"❌ Failed to initialize: {str(e)}")
        sys.exit(1)

    print("✅ Authentication and resources ready.")
    print_separator()

    # STEP 2: User input
    print("STEP 2: Email Selection")
    print_separator()

    sender = input("Enter sender email address: ").strip()
    if not sender:
        print("❌ No sender provided. Exiting.")
        sys.exit(1)

    month_to_check = input("Month to check? (e.g., Dec 2025) or press Enter to skip: ").strip()

    try:
        num_emails = int(input("How many recent emails to fetch? (default 10): ") or "10")
        num_emails = min(num_emails, 50)
    except ValueError:
        num_emails = 10

    user_query = input("Specific question for summary? (press Enter to skip): ").strip()

    print_separator()

    # STEP 3: Process via Orchestration Logic
    print("STEP 3: Processing (Auth -> Fetch -> Attachments -> Classify)")
    print_separator()

    result = controller.process_emails_from_sender(
        sender, 
        max_results=num_emails,
        month_year=month_to_check if month_to_check else None,
        user_query=user_query if user_query else None
    )

    if not result or not result.get('emails'):
        print(f"\n❌ No emails found or processing failed for: {sender}")
        sys.exit(1)

    emails = result['emails']
    summary = result['summary']
    history = result['sender_history']

    print(f"\n✅ Successfully processed {len(emails)} emails")
    print(f"📊 Sender history: {history['past_emails']} past emails, {history['sent_replies']} replies")

    # Show classification preview
    print("\nClassification Results:")
    for email in emails:
        c = email["classification"]
        print("-" * 80)
        print(f"Subject: {email['subject']}")
        print(f"Category: {c['category']}")
        print(f"Urgency: {c['urgency']}")
        print(f"Action Required: {c['action_required']}")
        print(f"Deadline: {c['deadline']}")
        print(f"Topics: {', '.join(c['topics'])}")

    print_separator()

    # STEP 4: Display/Save Final Summary
    print("STEP 4: Final Results")
    print_separator()

    print("\n" + "🔍 FINAL SUMMARY ".center(80, "="))
    print(summary)
    print("\n" + "=" * 80 + "\n")

    # Save to file
    save = input("Save summary & classification to file? (y/n): ").strip().lower()

    if save == 'y':
        filename = f"report_{sender.replace('@', '_at_')}.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("AI Gmail Assistant Report\n")
            f.write(f"Sender: {sender}\n")
            f.write(f"Total emails: {len(emails)}\n")
            f.write("=" * 80 + "\n\n")

            f.write("CLASSIFICATION RESULTS:\n\n")
            for email in emails:
                c = email["classification"]
                f.write(f"Subject: {email['subject']}\n")
                f.write(f"Category: {c['category']}\n")
                f.write(f"Urgency: {c['urgency']}\n")
                f.write(f"Action Required: {c['action_required']}\n")
                f.write(f"Deadline: {c['deadline']}\n")
                f.write(f"Topics: {', '.join(c['topics'])}\n")
                f.write("-" * 80 + "\n")

            f.write("\nSUMMARY:\n")
            f.write("=" * 80 + "\n")
            f.write(summary)
            f.write("\n")

        print(f"✅ Saved report to: {filename}")

    # STEP 5: AI Draft Generation
    print_separator()
    wants_draft = input("📝 Would you like to draft a reply to any of these emails? (y/n): ").strip().lower()
    
    if wants_draft == 'y':
        print("\nChoose an email to reply to:")
        for idx, email in enumerate(emails, 1):
            print(f"[{idx}] {email['subject']} (from {email['sender']})")
        
        try:
            choice = int(input("\nEnter email number: ")) - 1
            if 0 <= choice < len(emails):
                target_email = emails[choice]
                
                # Build context for the AI
                context = f"Subject: {target_email['subject']}\nFrom: {target_email['sender']}\nBody: {target_email['body']}"
                
                instructions = input("\nWhat would you like to say in your reply? (e.g., 'Accept the meeting', 'Politely decline'): ").strip()
                
                draft = controller.create_draft(context, instructions)
                
                print("\n" + "📧 AI GENERATED DRAFT ".center(80, "="))
                print(draft)
                print("=" * 80)
            else:
                print("⚠️ Invalid choice.")
        except ValueError:
            print("⚠️ Please enter a valid number.")

    print("\n✨ Done! AI Gmail Assistant finished successfully.\n")

    # STEP 5: Storage Cleanup
    if os.path.exists("attachments") and os.listdir("attachments"):
        cleanup = input("🧹 Cleanup: Delete all files in 'attachments/' folder to free space? (y/n): ").strip().lower()
        if cleanup == 'y':
            import shutil
            for filename in os.listdir("attachments"):
                file_path = os.path.join("attachments", filename)
                try:
                    if os.path.isfile(file_path):
                        os.unlink(file_path)
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                except Exception as e:
                    print(f"⚠️ Failed to delete {filename}: {e}")
            print("✅ Storage cleared!")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Interrupted by user. Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
