# Connect

Connect is a personal browser agent built in Python. Give it a link and a task,
and it opens the page, reads the form, fills your saved profile details, shows
you a screenshot, and submits only after you approve.

## Stack
- Python + Playwright (browser automation)
- Gemini API (page understanding, free tier first)
- TinyASR (offline voice input, planned)
- SQLite (task memory: what worked, what failed)

## Safety rules
- Never submits, pays, or deletes without the owner's approval
- Stops at login, CAPTCHA, and OTP steps for the owner
- Profile details stay in a local vault, never shared

## Status
Day 1: project started 1 Jan 2027. First version: form filling with approval.
