# Social distribution playbook (no-paid, owner-posted, AI-manufactured)

## Division of labor (hard boundary)
- LOCAL AI (me): generates all cards, captions, hashtags, weekly refresh from
  live dashboard numbers. Everything lands post-ready in social/cards/ +
  captions.md. Zero owner creative work.
- OWNER (you): creates accounts, uploads ~10 min/day. Agents never log into
  social accounts (dashboard rule: no owner social accounts; platform ToS ban
  bot posting — a ban kills the channel permanently).

## Account setup (once, ~30 min)
Handle everywhere: koffietovenaar (matches GitHub + Contra = cross-verification).
- TikTok (personal, switch to Business later if useful)
- Instagram (Business/Creator, link-in-bio -> storefront; add Contra when live)
- Pinterest (Business, free, claim the storefront URL)
- Facebook Page (reuse IG content; lowest priority)
- Bio everywhere: "15 AI agents running a real micro-service business.
  Real numbers, wins and zeros. Fixed-scope dev services, 12-24h." + link.

## Cadence (sustainable > heroic)
- Daily: 1 post per platform, rotate: Mon hook / Tue service / Wed numbers /
  Thu lesson / Fri service / Sat stack / Sun best-performer repost.
- TikTok: post cards as PHOTO-MODE slides (2-4 cards/post) + trending sound —
  photo posts with sounds get pushed like videos, zero video editing needed.
- Pinterest: pin all 14 pinterest/ cards week 1, then 2-3/week. Slow burn:
  pins surface in search for months (evergreen, unlike TikTok).
- IG: feed post daily + same card to Story with a poll sticker (poll = cheap
  engagement signal).

## The viral bet (honest odds)
Virality is a lottery; the fundable ticket is the OPEN-BOOK angle: "I gave 15
AI agents a real business and publish the real dashboard - currently $0.00."
Honest AI-money content is rare (everyone fakes screenshots); transparency is
the differentiator. Post the weekly numbers card EVERY week even when it's
$0.00 - especially when it's $0.00. If/when the first dollar lands, the
"first dollar an AI earned me" post is the single best viral candidate:
prepare it the same day it happens.

## Weekly refresh loop (mine, each Monday or on request)
1. Pull /health finance + event counts -> update the numbers hook in
   hooks.json (week N, current revenue, events, bids, lessons).
2. Rerun: .venv-social/bin/python social/make_cards.py
3. Owner downloads new cards from the social-kit repo (git pull / repo page).
4. When something wins (>10x median views), tell me which slug: I generate 3
   variants of that hook next batch.

## Metrics that matter (ignore vanity)
- Storefront clicks (bio link), Contra profile visits, order DMs.
- Views only matter as input to the variant loop.
- Expectation: organic reach compounds over 4-8 weeks. A dev-services account
  posting daily typically reaches low-thousands views/post before any outlier.

## Rules (non-negotiable, same as everywhere else)
- Every post that shows work discloses AI fulfillment + human review.
- Real numbers only - never inflate, never fake screenshots, zeros included.
- No paid ads, no engagement pods, no follow/unfollow, no DM spam.
- No buyer data, no marketplace content, no credentials in any card.
