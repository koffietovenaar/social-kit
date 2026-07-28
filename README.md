# Koffietovenaar social kit

Post-ready, deterministic social cards for the Koffietovenaar agent business.
The repository contains 14 designs in Instagram, TikTok/Story, and Pinterest
formats, plus matching captions.

## Regenerate all cards

```bash
python -m pip install -r requirements.txt
python make_cards.py
```

The generator reads the public service catalog and applies the current Contra
USD prices from `social.config.json`. It works on Windows and Linux.

## Refresh the weekly real-numbers card

```bash
python refresh_weekly.py \
  --stats http://127.0.0.1:8787/health \
  --database /opt/agent-business/business.db \
  --push
```

`--stats` accepts a JSON endpoint or file. `--database` reads aggregate activity
counts without including task or buyer content. The refresh regenerates all 42
cards, commits changed images, and pushes to `main`. Omit `--push` for a local
preview.

## Safety

- AI fulfillment and human review are disclosed.
- No customer data or credentials are included.
- Prices are sourced from the explicit USD mapping in `social.config.json`.
- Social publishing must use official platform scheduling or APIs authorized by
  the account owner. Browser-bot posting is intentionally unsupported.
