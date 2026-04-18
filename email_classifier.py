import os
import json
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
# Using High-Availability 8B model to avoid TPD exhaustion
MODEL = "llama-3.1-8b-instant"

def classify_email(email, sender_history=0, reply_history=0):
    """
    Classify an email using Groq LLaMA model with sender history context.
    """

    prompt = f"""
    TASK: Classify this email into ONE of these categories: To Respond, FYI, Notification, Marketing, Meeting, Comment.
    
    EMAIL DETAILS:
    Subject: {email['subject']}
    Sender: {email['sender']}
    Body: {email['body'][:500]}
    
    CONTEXT:
    - User has received {sender_history} emails from this sender before.
    - User has replied {reply_history} times to this sender.
    
    OUTPUT FORMAT:
    You must output ONLY a valid JSON object. No other text.
    {{
      "category": "category_name",
      "urgency": "High/Medium/Low",
      "action_required": true/false,
      "deadline": "YYYY-MM-DD or None",
      "topics": ["topic1", "topic2"]
    }}
    """

    system_prompt = "You are a professional email metadata extractor. You only output valid JSON. You prioritize accuracy over speed."
    
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0,
            max_tokens=250
        )

        content = response.choices[0].message.content.strip()
        
        # Enhanced Extraction Logic
        result = {}
        try:
            # Try to find JSON block
            match = re.search(r'\{.*\}', content, re.DOTALL)
            if match:
                result = json.loads(match.group())
            else:
                result = json.loads(content)
        except Exception:
            pass

        # Validation & Normalization
        valid_cats = ["To Respond", "FYI", "Notification", "Marketing", "Meeting", "Comment"]
        raw_cat = str(result.get("category", "Notification")).lower()
        
        final_cat = "Notification"
        for vc in valid_cats:
            if vc.lower() in raw_cat:
                final_cat = vc
                break
        
        urgency = str(result.get("urgency", "Low")).capitalize()
        if urgency not in ["High", "Medium", "Low"]:
            urgency = "Low"
            
        return {
            "category": final_cat,
            "urgency": urgency,
            "action_required": result.get("action_required", False),
            "deadline": result.get("deadline", "None"),
            "topics": result.get("topics", ["Inbox"])
        }

    except Exception as e:
        print(f"❌ Critical Classification Error: {e}")
        return {
            "category": "Notification",
            "urgency": "Low",
            "action_required": False,
            "deadline": "None",
            "topics": ["Error during classification"]
        }
