"""Writes a made-up Slack incoming webhook address to slack-webhook.txt.

It has the shape of a real one, so GitHub's push protection recognizes it, but it
is random and belongs to nobody. Use it only to see a push refused.
"""
import secrets
import string

UPPER = string.ascii_uppercase + string.digits
MIXED = string.ascii_letters + string.digits


def random_text(alphabet, length):
    return "".join(secrets.choice(alphabet) for _ in range(length))


def made_up_webhook():
    team = "T" + random_text(UPPER, 8)
    bot = "B" + random_text(UPPER, 10)
    return f"https://hooks.slack.com/services/{team}/{bot}/{random_text(MIXED, 24)}"


if __name__ == "__main__":
    with open("slack-webhook.txt", "w") as f:
        f.write(made_up_webhook() + "\n")
    print("Wrote a made-up Slack webhook address to slack-webhook.txt")
