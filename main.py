import datetime
import pandas as pd
import time
import yagmail

from config import ADMIN_EMAIL_PASSWORD
from config import ADMIN_EMAIL_USER
from config import TARGET_HOUR
from config import TARGET_MINUTE
from news import NewsFeed

email_sent_today = False

while True:
    now = datetime.datetime.now()
    current_time = now.time()
    target_time = datetime.time(TARGET_HOUR, TARGET_MINUTE)
    
    if current_time >= target_time and not email_sent_today:
        df = pd.read_excel("people.xlsx")

        for index, row in df.iterrows():
            today = datetime.date.today().isoformat()
            yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()

            user_interest = row["interest"]
            user_language = row.get("language", "en")
            news_feed = NewsFeed(interests=user_interest, from_date=yesterday, to_date=today, language=user_language)
            try:
                email_body = news_feed.get_news()
            except RuntimeError as error:
                print('Response status code error: ' + repr(error))
                continue
            except ValueError as error:
                print('Response content error: ' + repr(error))
                continue
            mail_contents = f"<html><body><p>Hi <b>{row['name']}</b>,</p><p>There is news for <i>{user_interest}</i> today:</p><br>{email_body}</body></html>"

            email = yagmail.SMTP(user=ADMIN_EMAIL_USER, password=ADMIN_EMAIL_PASSWORD)
            email.send(
                to=row["email"],
                subject=f"Your {user_interest} news are ahead for today!",
                contents=mail_contents,
            )
            print(f"email sent to {row['email']}")
        
        email_sent_today = True
    
    if current_time < target_time:
        email_sent_today = False
    
    time.sleep(60)
