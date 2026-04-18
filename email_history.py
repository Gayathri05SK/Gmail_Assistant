def get_sender_history(service, sender_email):
    query = f"from:{sender_email}"
    results = service.users().messages().list(userId='me', q=query).execute()
    messages = results.get('messages', [])

    sent_query = f"to:{sender_email}"
    sent_results = service.users().messages().list(userId='me', q=sent_query).execute()
    sent_messages = sent_results.get('messages', [])

    return {
        "past_emails": len(messages),
        "sent_replies": len(sent_messages)
    }
