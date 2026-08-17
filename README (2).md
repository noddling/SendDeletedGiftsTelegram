# 🎁 SendDeletedGiftsTelegram

**Telegram userbot that sends any Star Gift by its numeric ID — including gifts that disappeared from the store but are still alive on the API.**

*Юзербот для Telegram, который отправляет любой подарок по числовому ID — включая подарки, пропавшие из магазина, но всё ещё живые на стороне API.*

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-blue">
  <img alt="Telethon" src="https://img.shields.io/badge/telethon-1.38%2B-blueviolet">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
</p>

<p align="center">
  <a href="https://t.me/GiftChangesIDs">Gift IDs</a> ·
  <a href="https://t.me/noddling">Support @noddling</a>
</p>

---

## 🇬🇧 English

### Features

- **Any gift ID works.** No hardcoded whitelist — you type an ID, the script asks Telegram for a payment form, and if the form comes back the gift is sent.
- **Bilingual.** English and Russian commands and messages. `auto` mode replies in the language of the command you typed.
- **Flexible recipient.** Reply to a message, mention `@username`, pass a numeric ID, write `me`, or just type the command in a private chat.
- **Silent mode.** By default nothing is ever written into Telegram — all output goes to your console.
- **Comments, anonymity, upgrades.** Attach a text message to the gift, hide your name, or pay for the upgrade to a unique gift.
- **Bulk sending.** `x5` sends the same gift five times, with a delay and automatic FloodWait handling.
- **Live catalog + balance.** See what the store sells right now and how many Stars you have left.

### Requirements

- Python 3.9+
- [Telethon](https://github.com/LonamiWebs/Telethon) 1.38 or newer
- `api_id` and `api_hash` from [my.telegram.org](https://my.telegram.org) → *API development tools*
- Telegram Stars on your balance ⭐

### Install

```bash
git clone https://github.com/noddling/SendDeletedGiftsTelegram.git
cd SendDeletedGiftsTelegram
pip install -U telethon
python userbot.py
```

On the first run the script asks for your `API_ID`, `API_HASH`, phone number and the login code, then creates a `gift_session.session` file so you never log in again.

### Configuration

Either edit the `CONFIG` block at the top of `userbot.py`, or set environment variables (recommended — your keys stay out of the repo):

| Variable | Default | What it does |
|---|---|---|
| `TG_API_ID` | — | api_id from my.telegram.org |
| `TG_API_HASH` | — | api_hash from my.telegram.org |
| `TG_PHONE` | — | your phone, e.g. `+15551234567` |
| `TG_SESSION` | `gift_session` | session file name |
| `GIFT_LANG` | `auto` | `en`, `ru` or `auto` |
| `GIFT_SILENT` | `true` | `true` = console only, `false` = edit your command message with the result |
| `GIFT_ANON` | `false` | send gifts anonymously by default |

```bash
export TG_API_ID=1234567
export TG_API_HASH=your_hash_here
export GIFT_LANG=en
python userbot.py
```

### Commands

Prefixes `!`, `/` and `.` all work. Commands only fire on **your own** outgoing messages.

| Command | Description |
|---|---|
| `!gift <id> [@user\|id\|me] [xN] [comment]` | send a gift |
| `!gifts` | gifts available in the store right now |
| `!balance` | your Star balance |
| `!help` | command list |

Russian aliases: `!подарок` · `!подарки` · `!баланс` · `!помощь`

**Flags** (any order, before the comment):

| Flag | Effect |
|---|---|
| `anon` | hide your name on the gift |
| `up` | also pay for the upgrade to a unique gift |
| `xN` | send it N times (max 50) |

### Examples

```
!gift 6046178578163303744                       → reply to someone, or send in their DM
!gift 6046178578163303744 @noddling Happy birthday!
!gift 6046178578163303744 123456789 x3 anon
!gift 6046178578163303744 me up                 → test on yourself, with upgrade
!подарок 6046178578163303744 @noddling з днем народження!
```

### Where do I get gift IDs?

From **[t.me/GiftChangesIDs](https://t.me/GiftChangesIDs)** — the channel tracks every gift Telegram adds or removes, together with its numeric ID. Removed gifts often stay purchasable through the API for a while, and that is exactly what this script is for.

`!gifts` shows the IDs that are officially on sale at this moment.

You can also give an ID a short alias in `userbot.py`:

```python
ALIASES = {
    "plush": 6026193266406327981,
}
```
…and then just type `!gift plush`.

### Troubleshooting

| Message | Meaning |
|---|---|
| `not enough Stars on your balance` | top up Stars in Telegram Settings |
| `this gift is sold out or its limit is reached` | the ID is real but Telegram refuses to sell it |
| `this gift ID does not exist or can no longer be purchased` | wrong or dead ID |
| `cannot send to this recipient` | you're blocked, or privacy settings prevent it |
| `FloodWait: … s` | too many requests — the script waits it out on its own |
| `Unsupported Telethon version` | `pip install -U telethon` |

### Security

- **Never commit `*.session` files.** A session file gives full access to your account. The included `.gitignore` already excludes them.
- Don't publish your `api_hash`. If it has ever been pushed to a public repo, revoke it at my.telegram.org.
- This is a userbot — it runs on your personal account. Automating a personal account carries a risk of limits or a ban, so use it sensibly and don't spam.

---

## 🇷🇺 Русский

### Возможности

- **Любой ID подарка.** Никакого белого списка — ты вводишь ID, скрипт запрашивает платёжную форму у Telegram, и если форма пришла, подарок отправляется.
- **Два языка.** Английские и русские команды. Режим `auto` отвечает на языке той команды, которую ты написал.
- **Гибкий выбор получателя.** Ответ на сообщение, `@username`, числовой ID, слово `я`, либо просто команда в личке.
- **Тихий режим.** По умолчанию в Telegram не пишется ничего — весь вывод идёт в консоль.
- **Комментарий, анонимность, апгрейд.** Можно приложить текст к подарку, скрыть своё имя или доплатить за улучшение до уникального.
- **Массовая отправка.** `x5` отправит подарок пять раз с задержкой и автоматической обработкой FloodWait.
- **Каталог и баланс.** Видно, что продаётся прямо сейчас и сколько осталось звёзд.

### Что нужно

- Python 3.9+
- [Telethon](https://github.com/LonamiWebs/Telethon) 1.38 или новее
- `api_id` и `api_hash` с [my.telegram.org](https://my.telegram.org) → *API development tools*
- Звёзды на балансе ⭐

### Установка

```bash
git clone https://github.com/noddling/SendDeletedGiftsTelegram.git
cd SendDeletedGiftsTelegram
pip install -U telethon
python userbot.py
```

При первом запуске скрипт спросит `API_ID`, `API_HASH`, номер телефона и код из Telegram, после чего создаст файл `gift_session.session` — повторно логиниться не придётся.

### Настройка

Можно править блок `CONFIG` в начале `userbot.py`, а можно задать переменные окружения (так безопаснее — ключи не попадут в репозиторий):

| Переменная | По умолчанию | Значение |
|---|---|---|
| `TG_API_ID` | — | api_id с my.telegram.org |
| `TG_API_HASH` | — | api_hash с my.telegram.org |
| `TG_PHONE` | — | номер телефона, например `+79001234567` |
| `TG_SESSION` | `gift_session` | имя файла сессии |
| `GIFT_LANG` | `auto` | `en`, `ru` или `auto` |
| `GIFT_SILENT` | `true` | `true` = только консоль, `false` = результат подставится в твоё же сообщение |
| `GIFT_ANON` | `false` | отправлять анонимно по умолчанию |

### Команды

Работают префиксы `!`, `/` и `.`. Команды срабатывают только на **твоих собственных** сообщениях.

| Команда | Описание |
|---|---|
| `!подарок <id> [@юзер\|id\|я] [xN] [текст]` | отправить подарок |
| `!подарки` | подарки, доступные в магазине сейчас |
| `!баланс` | баланс звёзд |
| `!помощь` | список команд |

Английские варианты: `!gift` · `!gifts` · `!balance` · `!help`

**Флаги** (в любом порядке, до текста комментария):

| Флаг | Что делает |
|---|---|
| `анон` / `anon` | скрыть твоё имя на подарке |
| `ап` / `up` | доплатить за апгрейд до уникального подарка |
| `xN` | отправить N раз (максимум 50) |

### Примеры

```
!подарок 6046178578163303744                    → ответом на сообщение или в личке
!подарок 6046178578163303744 @noddling С днём рождения!
!подарок 6046178578163303744 123456789 x3 анон
!подарок 6046178578163303744 я ап               → проверить на себе, с апгрейдом
!gift 6046178578163303744 @noddling have fun
```

### Где брать ID подарков

В канале **[t.me/GiftChangesIDs](https://t.me/GiftChangesIDs)** — там отслеживаются все подарки, которые Telegram добавляет и убирает, вместе с числовыми ID. Удалённые подарки нередко ещё какое-то время можно купить через API — ради этого скрипт и написан.

Команда `!подарки` показывает ID, официально доступные в данный момент.

Часто используемым ID можно дать короткий алиас в `userbot.py`:

```python
ALIASES = {
    "плюш": 6026193266406327981,
}
```
…и потом писать просто `!подарок плюш`.

### Частые ошибки

| Сообщение | Что значит |
|---|---|
| `не хватает звёзд на балансе` | пополни звёзды в настройках Telegram |
| `подарок распродан или исчерпан его лимит` | ID настоящий, но Telegram отказывается продавать |
| `такого ID подарка не существует` | неверный или уже мёртвый ID |
| `нельзя отправить этому получателю` | блок или настройки приватности |
| `FloodWait: … сек.` | слишком много запросов — скрипт подождёт сам |
| `Unsupported Telethon version` | `pip install -U telethon` |

### Безопасность

- **Не коммить файлы `*.session`** — это полный доступ к аккаунту. В `.gitignore` они уже исключены.
- Не публикуй `api_hash`. Если он попадал в публичный репозиторий, перевыпусти его на my.telegram.org.
- Это юзербот, он работает от твоего личного аккаунта. Автоматизация личного аккаунта — всегда риск ограничений или бана, поэтому без спама и по-человечески.

---

## Support / Поддержка

Вопросы, баги, идеи → **[@noddling](https://t.me/noddling)**

## License

MIT © [noddling](https://github.com/noddling)
