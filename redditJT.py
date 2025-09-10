import time
import requests
from bs4 import BeautifulSoup

REDDIT_URL = 'https://www.reddit.com/r/forhire/new/'
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
KEYWORDS = ['developer', 'web', 'dev', 'wordpress', 'react', 'javascript', 'automation', 'python', 'bot', 'code']


def send_pushover_notification(message):
    import http.client, urllib
    conn = http.client.HTTPSConnection("api.pushover.net:443")
    conn.request("POST", "/1/messages.json",
      urllib.parse.urlencode({
        "token": "austqyign7e4h15vt13nscgpj3ih65",
        "user": "uixeozakhyofd8qcaxwbgudgqa3e2j",
        "message": message,
      }), { "Content-type": "application/x-www-form-urlencoded" })
    conn.getresponse()


def check_first_post():
    response = requests.get(REDDIT_URL, headers=HEADERS)
    if response.status_code != 200:
        print(f"Failed to fetch page: {response.status_code}")
        return
    soup = BeautifulSoup(response.text, 'html.parser')
    # Find the first post using the <shreddit-post> tag and get its 'post-title' attribute
    post_tag = soup.find('shreddit-post')
    if not post_tag or not post_tag.has_attr('post-title'):
        print("Could not find any post titles.")
        return
    title = post_tag['post-title'].strip()
    print(f"First post title: {title}")  # Always print the title
    if '[Hiring]' in title or '[HIRING]' in title:
        for keyword in KEYWORDS:
            if keyword.lower() in title.lower():
                print(f"Match found: '{title}' contains '[Hiring]' and '{keyword}'")
                send_pushover_notification(title)
                return
        print("[Hiring] found, but no relevant keyword present.")
    else:
        print("[Hiring] not found in the first post title.")


def main():
    previous_title = None
    while True:
        print("Checking the first post on r/forhire/new...")
        response = requests.get(REDDIT_URL, headers=HEADERS)
        if response.status_code != 200:
            print(f"Failed to fetch page: {response.status_code}")
            print("Waiting 5 minutes before checking again...\n")
            time.sleep(300)
            continue
        soup = BeautifulSoup(response.text, 'html.parser')
        post_tag = soup.find('shreddit-post')
        if not post_tag or not post_tag.has_attr('post-title'):
            print("Could not find any post titles.")
            print("Waiting 5 minutes before checking again...\n")
            time.sleep(180)
            continue
        title = post_tag['post-title'].strip()
        print(f"First post title: {title}")
        if previous_title is not None and title == previous_title:
            print("Title is the same as previous. No notification sent.")
        else:
            if '[Hiring]' in title or '[HIRING]' in title:
                for keyword in KEYWORDS:
                    if keyword.lower() in title.lower():
                        print(f"(r/forhire) Match found: '{title}' contains '[Hiring]' and '{keyword}' and is different from previous title.")
                        send_pushover_notification(f"r/forhire: {title}")
                        break
                else:
                    print("[Hiring] found, but no relevant keyword present.")
            else:
                print("[Hiring] not found in the first post title.")
        previous_title = title
        print("Waiting 3 minutes before checking again...\n")
        time.sleep(300)


if __name__ == "__main__":
    main()
