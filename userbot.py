#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=========================================================================
 SendDeletedGiftsTelegram — Telegram Star Gift Userbot
 -----------------------------------------------------------------------
 EN: Send any Telegram Star Gift by its numeric ID — including gifts that
     were removed from the store but are still valid on the API side.
 RU: Отправка любого подарка Telegram по числовому ID — включая подарки,
     удалённые из магазина, но всё ещё живые на стороне API.
 -----------------------------------------------------------------------
 Repo:     https://github.com/noddling/SendDeletedGiftsTelegram
 Gift IDs: https://t.me/GiftChangesIDs
 Support:  @noddling
=========================================================================
"""

from __future__ import annotations

import asyncio
import inspect
import logging
import os
import re
import sys
from dataclasses import dataclass
from typing import Any, Optional

try:
    from telethon import TelegramClient, events, functions
    from telethon.errors import FloodWaitError, RPCError
    from telethon.tl.types import (
        InputInvoiceStarGift,
        InputPeerSelf,
        MessageEntityMentionName,
        TextWithEntities,
    )
except ImportError:  # pragma: no cover
    sys.exit("[!] Telethon is not installed.  ->  pip install -U telethon")


# =========================================================================
#  1. CONFIG  /  НАСТРОЙКИ
#  Everything can also come from environment variables — recommended, so
#  your credentials never end up in a public repository.
#  Всё можно задать через переменные окружения — так ключи не попадут
#  в публичный репозиторий.
# =========================================================================

API_ID = int(os.getenv("TG_API_ID") or 0)      # my.telegram.org -> API development tools
API_HASH = os.getenv("TG_API_HASH") or ""      # my.telegram.org
PHONE = os.getenv("TG_PHONE") or ""            # +1234567890 (empty -> asked at startup)

SESSION_NAME = os.getenv("TG_SESSION") or "gift_session"

# "en" | "ru" | "auto"   ("auto" = answers follow the language of the command)
LANGUAGE = (os.getenv("GIFT_LANG") or "auto").lower()

# True  -> nothing is ever written to Telegram, results go to the console only
# False -> your own command message is edited with the result
SILENT = (os.getenv("GIFT_SILENT") or "true").lower() in ("1", "true", "yes", "y")

# Send gifts anonymously by default (your name hidden on the gift)
HIDE_NAME_DEFAULT = (os.getenv("GIFT_ANON") or "false").lower() in ("1", "true", "yes", "y")

PREFIXES = "!/."        # accepted command prefixes:  !gift  /gift  .gift
MAX_COUNT = 50          # hard cap of gifts per one command
DELAY_BETWEEN = 1.5     # seconds between repeated sends

# Short aliases for IDs you use often:  !gift plush
ALIASES: dict[str, int] = {
    # "plush": 6026193266406327981,
}

# IDs from the original script — kept only as a handy reference.
# The bot is NOT limited to this list: any valid ID works.
# Скрипт НЕ ограничен этим списком — можно отправить любой валидный ID.
KNOWN_IDS: list[int] = [
    6026193266406327981,
    5969796561943660080,
    5935895822435615975,
    5893356958802511476,
    5866352046986232958,
    5800655655995968830,
    5801108895304779062,
    5956217000635139069,
    5922558454332916696,
    6046178578163303744,
]


# =========================================================================
#  2. LOGGING  /  ЛОГИ
# =========================================================================

class C:
    GREY = "\033[90m"; RED = "\033[91m"; GREEN = "\033[92m"
    YELLOW = "\033[93m"; CYAN = "\033[96m"; BOLD = "\033[1m"; OFF = "\033[0m"


class _Formatter(logging.Formatter):
    COLORS = {
        logging.DEBUG: C.GREY, logging.INFO: C.CYAN,
        logging.WARNING: C.YELLOW, logging.ERROR: C.RED,
    }

    def format(self, record: logging.LogRecord) -> str:
        color = self.COLORS.get(record.levelno, "")
        stamp = self.formatTime(record, "%H:%M:%S")
        return f"{C.GREY}{stamp}{C.OFF} {color}│{C.OFF} {record.getMessage()}"


_handler = logging.StreamHandler(sys.stdout)
_handler.setFormatter(_Formatter())
log = logging.getLogger("gifts")
log.setLevel(logging.INFO)
log.addHandler(_handler)
log.propagate = False
logging.getLogger("telethon").setLevel(logging.ERROR)


# =========================================================================
#  3. I18N  /  ЛОКАЛИЗАЦИЯ
# =========================================================================

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "usage": "Usage: !gift <gift_id> [@user | user_id | me] [xN] [comment]",
        "bad_id": "Invalid gift ID «{id}» — it must be a number (see t.me/GiftChangesIDs)",
        "no_recipient": "Could not determine the recipient. Reply to a message, add "
                        "@username / user_id, or run the command inside a private chat.",
        "recipient": "Recipient: {who}",
        "checking": "Checking gift {id} …",
        "price": "Gift {id} costs {stars} ⭐  •  your balance: {balance} ⭐",
        "sending": "Sending {id} -> {who}  [{i}/{n}]",
        "sent": "✅ Gift {id} sent to {who}",
        "sent_multi": "✅ Done: {ok}/{n} gifts sent to {who}",
        "failed": "❌ Failed: {err}",
        "flood": "⏳ FloodWait: Telegram asks to wait {sec}s",
        "balance": "⭐ Star balance: {balance}",
        "capped": "Count capped at {max}",
        "cat_header": "Gifts available in the store right now:",
        "cat_line": "  {id}  •  {stars} ⭐  {extra}",
        "cat_empty": "The store returned no gifts.",
        "cat_hint": "Removed / sold-out gift IDs: https://t.me/GiftChangesIDs",
        "e_balance": "not enough Stars on your balance",
        "e_soldout": "this gift is sold out or its limit is reached",
        "e_invalid": "this gift ID does not exist or can no longer be purchased",
        "e_peer": "cannot send to this recipient (blocked / privacy / not resolvable)",
        "help": (
            "🎁 Star Gift Userbot — commands\n"
            "  !gift <id> [@user|id|me] [xN] [comment]  — send a gift\n"
            "  !gifts    — gifts available in the store right now\n"
            "  !balance  — your Star balance\n"
            "  !help     — this message\n"
            "  flags: anon (hide your name) · up (pay for upgrade)\n"
            "  gift IDs: t.me/GiftChangesIDs"
        ),
    },
    "ru": {
        "usage": "Использование: !подарок <id> [@юзер | id | я] [xN] [комментарий]",
        "bad_id": "Неверный ID подарка «{id}» — нужен номер (смотри t.me/GiftChangesIDs)",
        "no_recipient": "Не удалось определить получателя. Ответь на сообщение, укажи "
                        "@username / id, либо пиши команду в личном чате.",
        "recipient": "Получатель: {who}",
        "checking": "Проверяю подарок {id} …",
        "price": "Подарок {id} стоит {stars} ⭐  •  твой баланс: {balance} ⭐",
        "sending": "Отправляю {id} -> {who}  [{i}/{n}]",
        "sent": "✅ Подарок {id} отправлен: {who}",
        "sent_multi": "✅ Готово: {ok}/{n} подарков отправлено -> {who}",
        "failed": "❌ Ошибка: {err}",
        "flood": "⏳ FloodWait: Telegram просит подождать {sec} сек.",
        "balance": "⭐ Баланс звёзд: {balance}",
        "capped": "Количество ограничено до {max}",
        "cat_header": "Подарки, доступные в магазине сейчас:",
        "cat_line": "  {id}  •  {stars} ⭐  {extra}",
        "cat_empty": "Магазин не вернул ни одного подарка.",
        "cat_hint": "ID удалённых / распроданных подарков: https://t.me/GiftChangesIDs",
        "e_balance": "не хватает звёзд на балансе",
        "e_soldout": "подарок распродан или исчерпан его лимит",
        "e_invalid": "такого ID подарка не существует или его больше нельзя купить",
        "e_peer": "нельзя отправить этому получателю (блок / приватность / не найден)",
        "help": (
            "🎁 Юзербот подарков — команды\n"
            "  !подарок <id> [@юзер|id|я] [xN] [текст]  — отправить подарок\n"
            "  !подарки  — подарки, доступные в магазине сейчас\n"
            "  !баланс   — баланс звёзд\n"
            "  !помощь   — это сообщение\n"
            "  флаги: анон (скрыть имя) · ап (оплатить апгрейд)\n"
            "  ID подарков: t.me/GiftChangesIDs"
        ),
    },
}


def t(key: str, lang: str, **kw: Any) -> str:
    """Translate a key, falling back to English."""
    table = STRINGS.get(lang) or STRINGS["en"]
    return table.get(key, STRINGS["en"].get(key, key)).format(**kw)


CONSOLE_LANG = "en" if LANGUAGE == "auto" else LANGUAGE


# =========================================================================
#  4. COMMAND TABLE  /  ТАБЛИЦА КОМАНД
#  alias -> (action, language of that alias)
# =========================================================================

COMMANDS: dict[str, tuple[str, str]] = {
    "gift": ("gift", "en"), "g": ("gift", "en"), "send": ("gift", "en"),
    "подарок": ("gift", "ru"), "подарунок": ("gift", "ru"), "п": ("gift", "ru"),

    "gifts": ("list", "en"), "catalog": ("list", "en"),
    "подарки": ("list", "ru"), "подарунки": ("list", "ru"),

    "balance": ("balance", "en"), "stars": ("balance", "en"),
    "баланс": ("balance", "ru"), "звёзды": ("balance", "ru"), "звезды": ("balance", "ru"),

    "help": ("help", "en"), "start": ("help", "en"),
    "помощь": ("help", "ru"), "старт": ("help", "ru"),
}

COMMAND_RE = re.compile(rf"^[{re.escape(PREFIXES)}](\S+)(?:\s+([\s\S]*))?$", re.UNICODE)

ANON_FLAGS = {"anon", "anonymous", "--anon", "hide", "анон", "аноним"}
UPGRADE_FLAGS = {"up", "upgrade", "--upgrade", "ап", "апгрейд"}
SELF_WORDS = {"me", "self", "myself", "я", "себе", "мне"}


@dataclass
class GiftArgs:
    gift_id: Optional[int] = None
    recipient: Optional[str] = None
    count: int = 1
    comment: str = ""
    hide_name: bool = HIDE_NAME_DEFAULT
    upgrade: bool = False
    capped: bool = False
    error: Optional[str] = None
    raw_id: str = ""


def parse_gift_args(rest: str) -> GiftArgs:
    """
    Parse:  <gift_id | alias> [@user | user_id | me] [xN] [anon] [up] [comment…]
    The optional tokens may come in any order; whatever is left becomes
    the comment attached to the gift.
    """
    args = GiftArgs()
    tokens = (rest or "").split()
    if not tokens:
        args.error = "usage"
        return args

    head = tokens.pop(0)
    args.raw_id = head
    if head.lower() in ALIASES:
        args.gift_id = ALIASES[head.lower()]
    elif head.isdigit():
        args.gift_id = int(head)
    else:
        args.error = "bad_id"
        return args

    comment_parts: list[str] = []
    for tok in tokens:
        low = tok.lower()
        if not comment_parts:                       # options only before the comment
            if low in ANON_FLAGS:
                args.hide_name = True
                continue
            if low in UPGRADE_FLAGS:
                args.upgrade = True
                continue
            if re.fullmatch(r"[x*х]\d+", low):      # x5 / *5 / х5 (cyrillic х too)
                args.count = max(1, int(low[1:]))
                continue
            if args.recipient is None and (
                tok.startswith("@") or low in SELF_WORDS
                or (tok.isdigit() and len(tok) >= 5)
            ):
                args.recipient = tok
                continue
        comment_parts.append(tok)

    args.comment = " ".join(comment_parts).strip()
    if args.count > MAX_COUNT:
        args.count, args.capped = MAX_COUNT, True
    return args


# =========================================================================
#  5. CREDENTIALS + CLIENT  /  ДОСТУПЫ И КЛИЕНТ
# =========================================================================

BANNER = f"""{C.CYAN}{C.BOLD}
  ╔══════════════════════════════════════════════════════╗
  ║   🎁  SendDeletedGiftsTelegram — Star Gift Userbot    ║
  ╚══════════════════════════════════════════════════════╝{C.OFF}
  {C.GREY}repo    {C.OFF} github.com/noddling/SendDeletedGiftsTelegram
  {C.GREY}gift IDs{C.OFF} t.me/GiftChangesIDs
  {C.GREY}support {C.OFF} @noddling
"""


def ask_credentials() -> None:
    """Ask for anything that was left empty in the config / environment."""
    global API_ID, API_HASH, PHONE
    if API_ID and API_HASH:
        return
    if not sys.stdin.isatty():
        sys.exit("[!] API_ID / API_HASH are missing. Set TG_API_ID and TG_API_HASH.")
    print(f"  {C.YELLOW}First run — fill in your credentials from my.telegram.org{C.OFF}")
    while not API_ID:
        raw = input("  API_ID   : ").strip()
        if raw.isdigit():
            API_ID = int(raw)
        else:
            print("  API_ID must be a number.")
    while not API_HASH:
        API_HASH = input("  API_HASH : ").strip()
    if not PHONE:
        PHONE = input("  Phone (+…): ").strip()


print(BANNER)
ask_credentials()
client = TelegramClient(SESSION_NAME, API_ID, API_HASH)


# =========================================================================
#  6. TELEGRAM HELPERS
# =========================================================================

def pretty(entity: Any) -> str:
    """Readable name for a user or channel."""
    name = " ".join(
        p for p in (getattr(entity, "first_name", None),
                    getattr(entity, "last_name", None)) if p
    ) or getattr(entity, "title", None) or "?"
    username = getattr(entity, "username", None)
    return f"{name}" + (f" @{username}" if username else "") + f" [{getattr(entity, 'id', '?')}]"


async def resolve_recipient(event, token: Optional[str]):
    """
    Priority:
      1) explicit token in the command (@user / numeric id / "me")
      2) the message you replied to
      3) a text-mention inside the command itself
      4) the private chat where the command was typed
    """
    if token:
        if token.lower() in SELF_WORDS:
            return await client.get_me()
        try:
            return await client.get_entity(int(token) if token.isdigit() else token)
        except Exception:
            return None

    if event.message.reply_to_msg_id:
        replied = await event.message.get_reply_message()
        if replied and replied.sender_id:
            try:
                return await client.get_entity(replied.sender_id)
            except Exception:
                pass

    for ent in (event.message.entities or []):
        if isinstance(ent, MessageEntityMentionName):
            try:
                return await client.get_entity(ent.user_id)
            except Exception:
                pass

    if event.is_private:
        try:
            return await event.get_chat()
        except Exception:
            pass
    return None


def build_invoice(peer, gift_id: int, message, hide_name: bool, upgrade: bool):
    """
    Build InputInvoiceStarGift in a version-tolerant way: older Telethon
    builds expect `user_id`, newer ones `peer`, and `include_upgrade`
    only exists on recent layers.
    """
    params = inspect.signature(InputInvoiceStarGift.__init__).parameters
    kw: dict[str, Any] = {"gift_id": gift_id}

    if "peer" in params:
        kw["peer"] = peer
    elif "user_id" in params:
        kw["user_id"] = peer
    else:
        raise RuntimeError("Unsupported Telethon version — run: pip install -U telethon")

    if "hide_name" in params:
        kw["hide_name"] = hide_name
    if upgrade and "include_upgrade" in params:
        kw["include_upgrade"] = True
    if message is not None and "message" in params:
        kw["message"] = message
    return InputInvoiceStarGift(**kw)


async def star_balance() -> Optional[int]:
    try:
        res = await client(functions.payments.GetStarsStatusRequest(peer=InputPeerSelf()))
        bal = res.balance
        return int(getattr(bal, "amount", bal))
    except Exception:
        return None


def invoice_price(form: Any) -> Optional[int]:
    try:
        return int(form.invoice.prices[0].amount)
    except Exception:
        return None


def friendly_error(exc: Exception, lang: str) -> str:
    text = str(exc).upper()
    if "BALANCE_TOO_LOW" in text or "PAYMENT_REQUIRED" in text:
        return t("e_balance", lang)
    if "USAGE_LIMITED" in text or "SOLD_OUT" in text or "STARGIFT_LIMIT" in text:
        return t("e_soldout", lang)
    if any(k in text for k in ("STARGIFT_INVALID", "GIFT_INVALID", "INVOICE_INVALID")):
        return t("e_invalid", lang)
    if any(k in text for k in ("PEER_ID_INVALID", "BLOCKED", "USER_PRIVACY")):
        return t("e_peer", lang)
    return str(exc)


async def report(event, text: str) -> None:
    """Console output is always on; Telegram output only when SILENT = False."""
    if SILENT:
        return
    try:
        await event.edit(text)
    except Exception:
        pass


# =========================================================================
#  7. HANDLERS  /  ОБРАБОТЧИКИ
# =========================================================================

@client.on(events.NewMessage(outgoing=True))
async def dispatcher(event):
    match = COMMAND_RE.match((event.raw_text or "").strip())
    if not match:
        return

    entry = COMMANDS.get(match.group(1).lower())
    if not entry:
        return

    action, cmd_lang = entry
    lang = cmd_lang if LANGUAGE == "auto" else LANGUAGE
    rest = match.group(2) or ""

    try:
        if action == "gift":
            await cmd_gift(event, rest, lang)
        elif action == "list":
            await cmd_list(event, lang)
        elif action == "balance":
            await cmd_balance(event, lang)
        elif action == "help":
            log.info("\n" + t("help", lang))
            await report(event, t("help", lang))
    except FloodWaitError as e:
        log.warning(t("flood", lang, sec=e.seconds))
        await report(event, t("flood", lang, sec=e.seconds))
    except Exception as e:                      # never let a handler kill the client
        msg = t("failed", lang, err=friendly_error(e, lang))
        log.error(msg)
        await report(event, msg)


async def cmd_gift(event, rest: str, lang: str) -> None:
    args = parse_gift_args(rest)
    if args.error:
        msg = t(args.error, lang, id=args.raw_id)
        log.warning(msg)
        await report(event, msg)
        return
    if args.capped:
        log.warning(t("capped", lang, max=MAX_COUNT))

    recipient = await resolve_recipient(event, args.recipient)
    if recipient is None:
        log.warning(t("no_recipient", lang))
        await report(event, t("no_recipient", lang))
        return

    who = pretty(recipient)
    log.info(t("recipient", lang, who=who))
    log.info(t("checking", lang, id=args.gift_id))

    peer = await client.get_input_entity(recipient)
    message = TextWithEntities(text=args.comment, entities=[]) if args.comment else None
    invoice = build_invoice(peer, args.gift_id, message, args.hide_name, args.upgrade)

    # Validating an arbitrary ID == asking Telegram for a payment form.
    # If the form comes back, the ID is alive and can be paid for.
    # Проверка любого ID == запрос платёжной формы: пришла — ID рабочий.
    form = await client(functions.payments.GetPaymentFormRequest(invoice=invoice))
    price = invoice_price(form)
    balance = await star_balance()
    if price is not None:
        log.info(t("price", lang, id=args.gift_id, stars=price,
                   balance="?" if balance is None else balance))

    ok = 0
    for i in range(1, args.count + 1):
        if args.count > 1:
            log.info(t("sending", lang, id=args.gift_id, who=who, i=i, n=args.count))
        try:
            if i > 1:   # every purchase needs its own fresh form
                form = await client(functions.payments.GetPaymentFormRequest(invoice=invoice))
            await client(functions.payments.SendStarsFormRequest(
                form_id=form.form_id, invoice=invoice
            ))
            ok += 1
        except FloodWaitError as e:
            log.warning(t("flood", lang, sec=e.seconds))
            await asyncio.sleep(e.seconds + 1)
            continue
        except RPCError as e:
            log.error(t("failed", lang, err=friendly_error(e, lang)))
            break

        if i < args.count:
            await asyncio.sleep(DELAY_BETWEEN)

    if ok == 0:
        return
    msg = (t("sent", lang, id=args.gift_id, who=who) if args.count == 1
           else t("sent_multi", lang, ok=ok, n=args.count, who=who))
    log.info(msg)
    await report(event, msg)


async def cmd_list(event, lang: str) -> None:
    gifts: list[Any] = []
    try:
        res = await client(functions.payments.GetStarGiftsRequest(hash=0))
        gifts = list(getattr(res, "gifts", []) or [])
    except Exception as e:
        log.error(t("failed", lang, err=friendly_error(e, lang)))

    if not gifts:
        log.warning(t("cat_empty", lang))
    else:
        log.info(t("cat_header", lang))
        for g in gifts:
            remains = getattr(g, "availability_remains", None)
            total = getattr(g, "availability_total", None)
            extra = f"({remains}/{total} left)" if remains is not None else ""
            if getattr(g, "sold_out", False):
                extra = "(sold out)"
            log.info(t("cat_line", lang, id=getattr(g, "id", "?"),
                       stars=getattr(g, "stars", "?"), extra=extra))

    log.info(t("cat_hint", lang))
    await report(event, t("cat_hint", lang))


async def cmd_balance(event, lang: str) -> None:
    bal = await star_balance()
    msg = t("balance", lang, balance="?" if bal is None else bal)
    log.info(msg)
    await report(event, msg)


# =========================================================================
#  8. STARTUP  /  ЗАПУСК
# =========================================================================

async def main() -> None:
    me = await client.get_me()
    log.info(f"{C.GREEN}Logged in as{C.OFF} {pretty(me)}")

    bal = await star_balance()
    if bal is not None:
        log.info(t("balance", CONSOLE_LANG, balance=bal))

    log.info(f"language={LANGUAGE} · silent={SILENT} · prefixes={PREFIXES} "
             f"· known IDs in file: {len(KNOWN_IDS)}")
    log.info("\n" + t("help", CONSOLE_LANG))
    log.info(f"{C.GREEN}Listening for your commands…{C.OFF}  (Ctrl+C to stop)")
    await client.run_until_disconnected()


if __name__ == "__main__":
    try:
        client.start(phone=PHONE or None)
        loop = getattr(client, "loop", None) or asyncio.get_event_loop()
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        print(f"\n{C.YELLOW}Stopped.{C.OFF}")
    finally:
        try:
            client.disconnect()
        except Exception:
            pass
