import yagmail
import pandas as pd
import datetime
import time

from config import ADMIN_EMAIL_PASSWORD
from config import ADMIN_EMAIL_USER
from config import TARGET_HOUR
from config import TARGET_MINUTE
from news import NewsFeed



while True:
    if True or datetime.datetime.now().hour == TARGET_HOUR and datetime.datetime.now().minute == TARGET_MINUTE:
        df = pd.read_excel("people.xlsx")

        for index, row in df.iterrows():
            # print(row, "\n")
            # print(row["interest"], "\n")

            today = datetime.date.today().isoformat()
            yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
            # print(today)
            # print(yesterday)

            user_interest = row["interest"]
            user_language = row.get("language", "en")
            news_feed = NewsFeed(interests=user_interest, from_date=yesterday, to_date=today, language=user_language)
            try:
                email_body = news_feed.get_news()
            # except (RuntimeError, requests.exceptions.RequestException) as error:
            #     print('Response status code error: ' + repr(error))
            #     continue
            except ValueError as error:
                print('Response content error: ' + repr(error))
                continue
            mail_contents = f"Hi {row['name']}\n\n See what's on about {user_interest} today!\n\n {email_body}"
            email = yagmail.SMTP(user=ADMIN_EMAIL_USER, password=ADMIN_EMAIL_PASSWORD)
            email.send(
                to=row["email"],
                subject=f"Your {user_interest} news are ahead for today!",
                contents=mail_contents,
            )
            print("email sent")
    time.sleep(60)
