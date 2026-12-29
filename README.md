# voicehands-confirm-gate-sprite
VoiceHands Confirm-Gate: a personal agent on a Fly.io Sprite that drafts, reads back, and only executes after explicit confirm.

## How it works
VoiceHands Confirm-Gate is a personal agent on a Sprite for people who cannot use their hands: it drafts every outward action, reads it back, and only executes after an explicit confirm - via the Sprites GitHub connector, so the token never enters the Sprite.

## Run on the Sprite
    git clone https://github.com/Sunburst07/voicehands-confirm-gate-sprite
    cd voicehands-confirm-gate-sprite
    python3 agent.py draft "file a reminder issue about weekly review"
    python3 agent.py confirm   # executes via the connector gateway
    python3 agent.py cancel    # discards the draft, sends nothing

Interactive mode: `python3 agent.py` (instruction -> read-back -> confirm/cancel).
Built for Fly.io Hack-mas 2026 on Sprite `voicehands-confirm-gate` (spend limit $1).
