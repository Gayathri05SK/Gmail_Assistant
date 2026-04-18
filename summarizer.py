"""
Email Summarizer Module
Uses Groq API (LLaMA 3.3 - Free tier available)
"""

import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Configure Groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Model name
# Using High-Availability 8B model to avoid TPD exhaustion
MODEL = "llama-3.1-8b-instant"


def summarize_emails(email_contents, user_query=None):
    """
    Summarize multiple emails using Groq
    """
    if not email_contents:
        return "No emails to summarize."

    combined_content = build_content_string(email_contents)

    if user_query:
        prompt = f"""Based on the following emails, please answer this question: {user_query}

{combined_content}

Provide a clear, specific answer based on the email content."""
    else:
        prompt = f"""Please provide a comprehensive summary of the following emails:

{combined_content}

Your summary should include:
1. A brief overview (2-3 sentences)
2. Key points from each email
3. Any action items or deadlines mentioned
4. Important dates or numbers

Keep it clear and organized."""

    print("\n🤖 Generating AI summary with Groq...")

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=800
        )

        summary = response.choices[0].message.content
        print("✅ Summary generated (Groq - LLaMA 3.3)")
        return summary

    except Exception as e:
        return f"❌ Error generating summary: {str(e)}"


def build_content_string(email_contents):
    """
    Build a formatted string of all email contents
    """
    content_parts = []

    for i, email in enumerate(email_contents, 1):
        email_text = f"""
EMAIL {i}:
Subject: {email['subject']}
From: {email['sender']}
Date: {email['date']}

Content:
{email['body'][:3000]}
"""
        content_parts.append(email_text)

    combined = "\n" + "=" * 60 + "\n".join(content_parts)

    if len(combined) > 10000:
        combined = combined[:10000] + "\n\n[Content truncated due to length...]"

    return combined


def quick_summary(email_contents):
    """
    Generate a quick bullet-point summary
    """
    combined = build_content_string(email_contents)

    prompt = f"""Provide a brief bullet-point summary of these emails:

{combined}

Format:
- Main point 1
- Main point 2
- Main point 3
etc.

Keep it under 10 bullet points."""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=400
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"❌ Error: {str(e)}"


if __name__ == '__main__':
    print("Testing Groq Email Summarizer...\n")

    test_emails = [
        {
            'subject': 'Project Update',
            'sender': 'manager@company.com',
            'date': '2024-02-01',
            'body': 'The project is progressing well. We completed phase 1 and are starting phase 2 next week. Please review the attached documents by Friday.'
        },
        {
            'subject': 'Meeting Tomorrow',
            'sender': 'colleague@company.com',
            'date': '2024-02-02',
            'body': 'Quick reminder about our meeting tomorrow at 10 AM. We will discuss the Q1 budget and staffing plans.'
        }
    ]

    summary = summarize_emails(test_emails)
    print("\n" + "=" * 60)
    print("SUMMARY:")
    print("=" * 60)
    print(summary)
