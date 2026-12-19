"""Preview one host-provided opportunity. No state, scheduling or delivery."""

import argparse
from datetime import datetime, timedelta
import json
import sys


def timestamp(value):
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if moment.utcoffset() is None:
        raise ValueError("missing UTC offset")
    return moment


def eligible(event, policy):
    if (event["channel"] != "private" or event["opted_in"] is not True
            or event["paused"] is not False):
        return False
    recipient = event["recipient"]
    candidate = event["candidate"]
    if (not isinstance(recipient, str) or not recipient.strip() or candidate["for"] != recipient
            or candidate["kind"] not in ("follow_up", "share")
            or not isinstance(candidate["detail"], str) or not candidate["detail"].strip()):
        return False

    now = timestamp(event["now_local"])
    if not policy.start <= now.hour < policy.end:
        return False
    chat = timestamp(event["last_chat"])
    if now - chat < timedelta(hours=policy.chat_gap):
        return False
    if event["last_outreach"] is None:
        return True
    previous = timestamp(event["last_outreach"])
    return (event["answered"] is True and previous <= chat
            and now - previous >= timedelta(hours=policy.outreach_gap))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=int, default=9)
    parser.add_argument("--end", type=int, default=21)
    parser.add_argument("--chat-gap", type=int, default=2)
    parser.add_argument("--outreach-gap", type=int, default=24)
    policy = parser.parse_args()
    if not 0 <= policy.start < policy.end <= 24 or min(policy.chat_gap, policy.outreach_gap) < 0:
        parser.error("expected 0 <= start < end <= 24 and nonnegative gaps in hours")
    try:
        consider = eligible(json.load(sys.stdin), policy)
    except (KeyError, TypeError, AttributeError, ValueError, OverflowError):
        consider = False
    print(json.dumps({"decision": "consider" if consider else "skip"}))


if __name__ == "__main__":
    main()
