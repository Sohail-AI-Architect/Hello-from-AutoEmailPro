# import smtplib
# import pandas as pd
# from email.message import EmailMessage
# import os
# import mimetypes

# -----------------------
# Load environment variables
# -----------------------
# load_dotenv()

# SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
# SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
# SENDER_EMAIL = os.getenv("SENDER_EMAIL")
# SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
# EXCEL_FILE = os.getenv("EXCEL_FILE", "contacts.xlsx")
# TEMPLATE_FILE = os.getenv("TEMPLATE_FILE", "template_v4.html")
# # ================================
# # 🧹 CLEAN FUNCTION
# # ================================
# def clean_field(value):
#     if pd.isna(value):
#         return ""
#     return str(value).strip()

# # ================================
# # 📤 SEND EMAIL FUNCTION
# # ================================
# def send_email(to, subject, body, attachment=None):
#     msg = EmailMessage()
#     msg["From"] = SENDER_EMAIL
#     msg["To"] = clean_field(to)
#     msg["Subject"] = clean_field(subject)
#     msg.set_content(str(body))

#     # ✅ Optional: Add Attachment
#     if attachment and os.path.exists(attachment):
#         mime_type, _ = mimetypes.guess_type(attachment)
#         main_type, sub_type = (mime_type.split('/', 1)
#                                if mime_type else ('application', 'octet-stream'))
#         with open(attachment, 'rb') as f:
#             msg.add_attachment(f.read(),
#                                maintype=main_type,
#                                subtype=sub_type,
#                                filename=os.path.basename(attachment))
#     elif attachment:
#         print(f"⚠️ Attachment not found: {attachment}")

#     # ✅ Send Email
#     try:
#         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:
#             smtp.starttls()
#             smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
#             smtp.send_message(msg)
#             print(f"✅ Email sent successfully to: {to}")
#     except Exception as e:
#         print(f"❌ Failed to send email to {to}: {e}")

# # ================================
# # 🚀 MAIN SCRIPT
# # ================================
# def main():
#     data = pd.read_excel(EXCEL_FILE)
#     for _, row in data.iterrows():
#         send_email(
#             to=row["Email"],
#             subject="Welcome to AutoEmailPro 💌",
#             body=f"Hello {row['Name']},\n\nThis is a test email from AutoEmailPro.\n\nBest Regards,\nSohail Mahum",
#             attachment=None  # 👈 agar image ya file bhejni ho to path yahan likho
#         )

# if __name__ == "__main__":
#     main()

# """
# AutoEmailPro v3
# - Scheduled runs daily between 16:00 and 20:00 (5 runs: 16,17,18,19,20)
# - Allows selecting which weekdays to run
# - Reads contacts.xlsx with per-contact Subject/Body/Attachment
# - Uses default attachment if contact row has none
# - Logs every attempt to email_log.csv
# - Saves failed rows to failed_emails.xlsx
# - Simple retry (1 retry) for transient errors
# """

# import smtplib
# import pandas as pd
# from email.message import EmailMessage
# import os
# import mimetypes
# from datetime import datetime
# import csv
# import time
# import schedule
# import traceback

# -----------------------
# Load environment variables
# -----------------------
# load_dotenv()

# SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
# SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
# SENDER_EMAIL = os.getenv("SENDER_EMAIL")
# SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
# EXCEL_FILE = os.getenv("EXCEL_FILE", "contacts.xlsx")
# TEMPLATE_FILE = os.getenv("TEMPLATE_FILE", "template_v4.html")

# # Default attachment if Attachment column empty or file missing
# DEFAULT_ATTACHMENT = r"C:\Users\sohai\Downloads\pexels-h-ng-xuan-vien-1346154-2869318.jpg"

# # Scheduled times (24-hour strings). These are the 5 runs: 16:00,17:00,18:00,19:00,20:00
# SCHEDULE_TIMES = ["16:00", "17:00", "18:00", "19:00", "20:00"]

# # Which weekdays to run. Use 3-letter abbreviations: Mon, Tue, Wed, Thu, Fri, Sat, Sun
# # Example: run only weekdays:
# ALLOWED_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# # Logging files
# LOG_FILE = "email_log.csv"
# FAILED_FILE = "failed_emails.xlsx"

# # Retry configuration
# RETRY_ON_FAIL = True
# MAX_RETRIES = 1         # number of retries (1 means try once + 1 retry)

# # -----------------------
# # Utilities
# # -----------------------
# def clean_field(value):
#     if pd.isna(value):
#         return ""
#     return str(value).strip()

# def log_result(scheduled_time, to, subject, status, error_msg=""):
#     file_exists = os.path.exists(LOG_FILE)
#     with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
#         writer = csv.writer(f)
#         if not file_exists:
#             writer.writerow(["timestamp_local", "scheduled_time", "to", "subject", "status", "error"])
#         writer.writerow([datetime.now().isoformat(), scheduled_time, to, subject, status, error_msg])

# def load_template_if_exists(path):
#     if not path or not os.path.exists(path):
#         return None
#     with open(path, "r", encoding="utf-8") as f:
#         return f.read()

# # -----------------------
# # Email send helper
# # -----------------------
# def attach_file_to_msg(msg, attachment_path):
#     mime_type, _ = mimetypes.guess_type(attachment_path)
#     main_type, sub_type = (mime_type.split('/', 1) if mime_type else ('application', 'octet-stream'))
#     with open(attachment_path, 'rb') as f:
#         msg.add_attachment(f.read(), maintype=main_type, subtype=sub_type, filename=os.path.basename(attachment_path))

# def send_single_email(to, subject, body, attachment_path):
#     """Send a single email. Raises exception on failure."""
#     msg = EmailMessage()
#     msg["From"] = SENDER_EMAIL
#     msg["To"] = clean_field(to)
#     msg["Subject"] = clean_field(subject)
#     msg.set_content(str(body))

#     if attachment_path and os.path.exists(attachment_path):
#         attach_file_to_msg(msg, attachment_path)
#     else:
#         # If attachment missing and non-empty path, we skip adding but caller logs warning
#         pass

#     with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=60) as smtp:
#         smtp.starttls()
#         smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
#         smtp.send_message(msg)

# # -----------------------
# # Main processing for a scheduled run
# # -----------------------
# def process_send_run(scheduled_time_label):
#     """
#     scheduled_time_label: string like "16:00" used for logging to know which run triggered the send.
#     """
#     # Check if today is allowed
#     today_abbrev = datetime.now().strftime("%a")  # e.g. "Mon"
#     if today_abbrev not in ALLOWED_DAYS:
#         print(f"[{datetime.now().isoformat()}] Skipping run at {scheduled_time_label} (today {today_abbrev} not in allowed days).")
#         return

#     print(f"[{datetime.now().isoformat()}] Running scheduled send for {scheduled_time_label} ...")
#     if not os.path.exists(EXCEL_FILE):
#         print(f"ERROR: {EXCEL_FILE} not found.")
#         return

#     df = pd.read_excel(EXCEL_FILE)
#     failed_rows = []
#     template_html = load_template_if_exists("template.html")  # optional html template

#     for idx, row in df.iterrows():
#         to = clean_field(row.get("Email", ""))
#         name = clean_field(row.get("Name", ""))
#         subject = clean_field(row.get("Subject", f"Message from AutoEmailPro"))
#         body = clean_field(row.get("Body", f"Hello {name},\n\nThis is an automated message from AutoEmailPro."))
#         attachment = row.get("Attachment", None)

#         # Resolve attachment: prefer provided, otherwise default
#         resolved_attachment = None
#         if attachment and not pd.isna(attachment) and str(attachment).strip():
#             resolved_attachment = str(attachment).strip()
#             if not os.path.exists(resolved_attachment):
#                 # if provided path is missing, log and fall back to default
#                 print(f"⚠️ Provided attachment not found for {to}: {resolved_attachment} — falling back to default.")
#                 resolved_attachment = DEFAULT_ATTACHMENT if os.path.exists(DEFAULT_ATTACHMENT) else None
#         else:
#             resolved_attachment = DEFAULT_ATTACHMENT if os.path.exists(DEFAULT_ATTACHMENT) else None

#         # If an HTML template exists, replace placeholders
#         if template_html:
#             # basic replacements
#             rendered = template_html.replace("{{Name}}", name).replace("{{Subject}}", subject).replace("{{Body}}", body)
#             send_body = rendered
#             # when using HTML body we still set a plain text fallback
#             plain_fallback = body
#         else:
#             send_body = body
#             plain_fallback = body

#         success = False
#         error_msg = ""
#         attempts = 0
#         while attempts <= MAX_RETRIES:
#             try:
#                 # If using HTML template, create EmailMessage with alternative
#                 if template_html:
#                     msg = EmailMessage()
#                     msg["From"] = SENDER_EMAIL
#                     msg["To"] = to
#                     msg["Subject"] = subject
#                     msg.set_content(plain_fallback)
#                     msg.add_alternative(send_body, subtype="html")
#                     # attach file if exists
#                     if resolved_attachment:
#                         attach_file_to_msg(msg, resolved_attachment)
#                     # send
#                     with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=60) as smtp:
#                         smtp.starttls()
#                         smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
#                         smtp.send_message(msg)
#                 else:
#                     # plain text send using helper
#                     send_single_email(to=to, subject=subject, body=plain_fallback, attachment_path=resolved_attachment)

#                 success = True
#                 log_result(scheduled_time_label, to, subject, "success", "")
#                 print(f"[{scheduled_time_label}] ✅ Sent to: {to}")
#                 break
#             except Exception as e:
#                 attempts += 1
#                 error_msg = f"Attempt {attempts}: {str(e)}"
#                 print(f"[{scheduled_time_label}] ❌ Failed to send to {to}: {error_msg}")
#                 # log immediate attempt as failed (we'll also save failed_rows at end)
#                 log_result(scheduled_time_label, to, subject, "failed", error_msg + "\n" + traceback.format_exc())
#                 if RETRY_ON_FAIL and attempts <= MAX_RETRIES:
#                     print(f"Retrying ({attempts}/{MAX_RETRIES})...")
#                     time.sleep(3)  # small backoff
#                 else:
#                     break

#         if not success:
#             # collect failed row data (as dict) for export later
#             row_dict = row.to_dict()
#             row_dict["_error"] = error_msg
#             failed_rows.append(row_dict)

#     # Save failed rows (if any)
#     if failed_rows:
#         try:
#             pd.DataFrame(failed_rows).to_excel(FAILED_FILE, index=False)
#             print(f"Saved {len(failed_rows)} failed rows to {FAILED_FILE}")
#         except Exception as e:
#             print(f"Could not save failed rows: {e}")

#     print(f"[{datetime.now().isoformat()}] Scheduled run {scheduled_time_label} completed.")

# # -----------------------
# # Scheduler wiring
# # -----------------------
# def start_scheduler():
#     # register a job for each scheduled time
#     for t in SCHEDULE_TIMES:
#         # closure to capture t
#         schedule.every().day.at(t).do(lambda t=t: process_send_run(t))
#         print(f"Scheduled daily run at {t}")

#     print("Scheduler started. Press Ctrl+C to stop.")
#     try:
#         while True:
#             schedule.run_pending()
#             time.sleep(1)
#     except KeyboardInterrupt:
#         print("Scheduler stopped by user.")

# # -----------------------
# # Entry point
# # -----------------------
# if __name__ == "__main__":
#     # run once immediately if you want to test; comment it out if not needed
#     # process_send_run("manual-run")
#     start_scheduler()

import pandas as pd
import smtplib
from email.message import EmailMessage
import os
import schedule
import time
from datetime import datetime

# -----------------------
# Load environment variables
# -----------------------
load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
EXCEL_FILE = os.getenv("EXCEL_FILE", "contacts.xlsx")
TEMPLATE_FILE = os.getenv("TEMPLATE_FILE", "template_v4.html")

# -------------------------------
# ✅ Send Email Function
# -------------------------------
def send_email(to_name, to_email):
    msg = EmailMessage()
    now = datetime.now()
    formatted_date = now.strftime("%A, %B %d, %Y")
    formatted_time = now.strftime("%I:%M %p")

    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email
    msg["Subject"] = f"🌟 Daily Update — {formatted_date}, {formatted_time}"

    # 💌 Dynamic body
    body = f"""
Hello {to_name},

This is your automated email for {formatted_date} sent at {formatted_time}.

Have a productive and successful day ahead! 🚀

— AutoEmailPro System 🤖
"""
    msg.set_content(body)

    # 📎 Attach image if available
    if os.path.exists(ATTACHMENT):
        with open(ATTACHMENT, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="image",
                subtype="jpeg",
                filename=os.path.basename(ATTACHMENT),
            )
    else:
        print(f"⚠️ Attachment not found: {ATTACHMENT}")

    # 📧 Send email
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        smtp.send_message(msg)
        print(f"✅ Email sent to {to_name} ({to_email}) at {formatted_time}")

# -------------------------------
# ✅ Read Contacts
# -------------------------------
def send_all_emails():
    df = pd.read_excel(CONTACTS_FILE)
    for index, row in df.iterrows():
        send_email(row["Name"], row["Email"])

# -------------------------------
# ✅ Schedule Emails
# -------------------------------
schedule.every().day.at("16:00").do(send_all_emails)
schedule.every().day.at("17:00").do(send_all_emails)
schedule.every().day.at("18:00").do(send_all_emails)
schedule.every().day.at("19:00").do(send_all_emails)
schedule.every().day.at("20:00").do(send_all_emails)

print("📅 Scheduled daily emails at 4PM, 5PM, 6PM, 7PM, and 8PM.")
print("⏳ Scheduler running... Press Ctrl+C to stop.")

while True:
    schedule.run_pending()
    time.sleep(60)
