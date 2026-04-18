"""
Email Fetcher Module
Fetches and extracts email content from Gmail
"""

import base64
from bs4 import BeautifulSoup

def get_date_range_query(month_year_str):
    """Convert 'Month YYYY' to Gmail search query (after: and before:)"""
    if not month_year_str:
        return ""
    
    import datetime
    try:
        # Try parsing common formats like 'Dec 2025' or '12/2025'
        for fmt in ('%b %Y', '%B %Y', '%m/%Y', '%m-%Y'):
            try:
                dt = datetime.datetime.strptime(month_year_str, fmt)
                break
            except ValueError:
                continue
        else:
            return ""

        # Calculate start and end of the month
        start_date = dt.strftime('%Y/%m/%d')
        
        # Next month
        if dt.month == 12:
            end_date = datetime.datetime(dt.year + 1, 1, 1).strftime('%Y/%m/%d')
        else:
            end_date = datetime.datetime(dt.year, dt.month + 1, 1).strftime('%Y/%m/%d')
            
        return f" after:{start_date} before:{end_date}"
    except Exception:
        return ""

def get_emails_from_sender(service, sender_email, max_results=10, month_year=None, user_query=None, newer_than=None):
    """
    Fetch emails from a specific sender with optional date and keyword filters
    
    Args:
        service: Gmail API service object
        sender_email: Email address to filter by
        max_results: Maximum number of emails to fetch
        month_year: Optional month/year string (e.g., 'Dec 2025')
        user_query: Optional search keywords
        newer_than: Optional relative date (e.g., '2d', '5d', '2w', '1m')
    
    Returns:
        List of message objects
    """
    # Build search query
    if sender_email:
        print(f"🔍 Searching for emails from: {sender_email}")
        query = f"(from:{sender_email} OR to:{sender_email})"
    else:
        print(f"🔍 Scanning all messages in Inbox...")
        query = "label:INBOX"
    
    if month_year:
        date_query = get_date_range_query(month_year)
        if date_query:
            query += date_query
            print(f"📅 Filtering by date range: {month_year}")
        else:
            print(f"⚠️ Could not parse date '{month_year}'. Searching without date filter.")
    
    if newer_than:
        query += f" newer_than:{newer_than}"
        print(f"🕒 Filtering for past {newer_than}")
    
    try:
        # Call Gmail API
        results = service.users().messages().list(
            userId='me',
            q=query,
            maxResults=max_results
        ).execute()
        
        messages = results.get('messages', [])
        
        if not messages:
            print("❌ No emails found from this sender")
            return []
        
        print(f"✅ Found {len(messages)} emails")
        return messages
    
    except Exception as e:
        print(f"❌ Error fetching emails: {str(e)}")
        return []

def get_email_content(service, msg_id):
    """
    Extract content from a single email
    
    Args:
        service: Gmail API service object
        msg_id: Gmail message ID
    
    Returns:
        Dictionary with email details
    """
    try:
        # Get full message
        message = service.users().messages().get(
            userId='me',
            id=msg_id,
            format='full'
        ).execute()
        
        # Extract headers
        headers = message['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'].lower() == 'subject'), 'No Subject')
        sender = next((h['value'] for h in headers if h['name'].lower() == 'from'), 'Unknown')
        date = next((h['value'] for h in headers if h['name'].lower() == 'date'), 'Unknown')
        
        # Extract body
        body = extract_body(message['payload'])
        
        return {
            'id': msg_id,
            'subject': subject,
            'sender': sender,
            'date': date,
            'body': body
        }
    
    except Exception as e:
        print(f"❌ Error extracting email content: {str(e)}")
        return None

def extract_body(payload):
    """
    Extract text body from email payload
    Handles both plain text and HTML emails
    """
    body = ""
    
    # Check if email has parts (multipart)
    if 'parts' in payload:
        for part in payload['parts']:
            # Look for text/plain first
            if part['mimeType'] == 'text/plain':
                if 'data' in part['body']:
                    body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                    break
            # Fallback to HTML
            elif part['mimeType'] == 'text/html':
                if 'data' in part['body']:
                    html = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                    # Convert HTML to plain text
                    soup = BeautifulSoup(html, 'html.parser')
                    body = soup.get_text()
    
    # Single part email
    elif 'body' in payload and 'data' in payload['body']:
        body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
    
    return body.strip()

def get_all_email_contents(service, sender_email, max_results=10, month_year=None, user_query=None, newer_than=None):
    """
    Convenience function to fetch and extract all emails at once
    
    Returns:
        List of email content dictionaries
    """
    # Get list of messages
    messages = get_emails_from_sender(service, sender_email, max_results, month_year, user_query, newer_than)
    
    if not messages:
        return []
    
    # Extract content from each
    print(f"\n📧 Extracting content from {len(messages)} emails...")
    
    email_contents = []
    for i, msg in enumerate(messages, 1):
        print(f"   [{i}/{len(messages)}] Processing email...", end=' ')
        
        content = get_email_content(service, msg['id'])
        if content:
            email_contents.append(content)
            print(f"✓ {content['subject'][:50]}")
        else:
            print("✗ Failed")
    
    return email_contents

if __name__ == '__main__':
    # Test email fetching
    from gmail_auth import authenticate_gmail
    
    print("Testing Email Fetcher...\n")
    service = authenticate_gmail()
    
    sender = input("\nEnter sender email to test: ")
    emails = get_all_email_contents(service, sender, max_results=3)
    
    print(f"\n{'='*60}")
    print("FETCHED EMAILS:")
    print('='*60)
    
    for email in emails:
        print(f"\nSubject: {email['subject']}")
        print(f"From: {email['sender']}")
        print(f"Date: {email['date']}")
        print(f"Body preview: {email['body'][:200]}...")
        print('-'*60)