"""
Telegram Bot notifier.

Setup:
  1. Message @BotFather on Telegram → /newbot → copy the token
  2. Start a chat with your bot or add it to a group
  3. Get your chat_id: https://api.telegram.org/bot<TOKEN>/getUpdates
  4. Set TELEGRAM_TOKEN and TELEGRAM_CHAT_ID in your .env
"""

import requests
from typing import List, Dict
from utils.logger import setup_logger

logger = setup_logger(__name__)

MAX_MSG_LEN = 4096   # Telegram hard limit


class TelegramNotifier:

    def __init__(self, token: str, chat_id: str):
        self.token   = token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{token}/sendMessage"

    def _send_text(self, text: str):
        payload = {
            "chat_id":    self.chat_id,
            "text":       text,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True,
        }
        resp = requests.post(self.api_url, json=payload, timeout=15)
        resp.raise_for_status()

    def _chunk(self, text: str) -> List[str]:
        """Split long messages to respect Telegram's 4096-char limit."""
        lines, chunks, current = text.splitlines(keepends=True), [], ""
        for line in lines:
            if len(current) + len(line) > MAX_MSG_LEN:
                chunks.append(current)
                current = ""
            current += line
        if current:
            chunks.append(current)
        return chunks

    def send(self, jobs: List[Dict]):
        if not jobs:
            return

        header = f"🎯 *Job Hunt Agent* — {len(jobs)} new job(s) found!\n\n"
        body   = ""

        for i, job in enumerate(jobs, 1):
            entry = (
                f"*{i}. {job['title']}*\n"
                f"🏢 {job['company']}\n"
                f"📍 {job['location']} | 📅 {job['date_posted']}\n"
                f"🔗 [View Job]({job['link']})\n\n"
            )
            body += entry

        full_message = header + body

        try:
            for chunk in self._chunk(full_message):
                self._send_text(chunk)
            logger.info(f"Telegram: sent {len(jobs)} jobs to chat {self.chat_id}")
        except Exception as e:
            logger.error(f"Telegram send failed: {e}")
