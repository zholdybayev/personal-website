# 02 · Content, privacy and ethical review

## 1. Content inventory (all three languages)

Every text item lives in `public/app/content/{kk,ru,en}.json` under the same key. The key-parity test fails if any language is missing a key.

| Page | Content items | kk | ru | en | Source of the facts |
|---|---|---|---|---|---|
| All pages | Site name, role line, skip link, menu, 7 navigation labels, language switcher, theme button, footer (rights, privacy, login/logout, source code) | ✓ | ✓ | ✓ | Owner's answers (4 Dec 2026) |
| All pages | `<title>` and meta description per page | ✓ | ✓ | ✓ | Written for this site |
| Home | Greeting, lead, short text, photo alt text, 6 section links | ✓ | ✓ | ✓ | Owner's answers |
| Education | KBTU (program, 3rd year, since 2024), School-lyceum No. 119 (Almaty, 2013–2024), UNT 137/140 | ✓ | ✓ | ✓ | Owner's answers |
| Courses | 17 course names + descriptions in 3 groups | ✓ | ✓ | ✓ | Course list from the owner; descriptions written for this site from standard course content — **owner must confirm** |
| Projects | This website; «Ертегілер әлемі»; earlier personal website (2021–2023, linked) | ✓ | ✓ | ✓ | Owner's answers; public pages of both websites |
| Hobbies | Physics/astronomy videos, gym, UNT, first car at 19, websites and video editing since 2021 | ✓ | ✓ | ✓ | Owner's answers; the owner's earlier website |
| Plans | Finish bachelor's; data analyst at an IT company; later move abroad | ✓ | ✓ | ✓ | Owner's answers |
| Contact | Telegram, GitHub, form labels, consent text, success message | ✓ | ✓ | ✓ | Owner's answers |
| Contact form | 10 validation and error messages | ✓ | ✓ | ✓ | Written for this site |
| Privacy | 6 sections | ✓ | ✓ | ✓ | Matches the code behaviour |
| Login, Private | Labels, errors, roles, inbox labels | ✓ | ✓ | ✓ | Written for this site |
| Error pages | 404, 403, 500 title + text + link | ✓ | ✓ | ✓ | Written for this site |

## 2. Assets: source and owner

| Asset | File | Source | Owner / licence | Permission |
|---|---|---|---|---|
| Portrait photo | `assets/img/anuar-320/640.(jpg/webp)` | Provided by the owner on 4 Dec 2026, resized and cropped for the web | © Anuar Zholdybayev | Owner chose to publish it (answer 11) |
| Favicon “AZ” monogram | `assets/img/favicon.svg` | Made for this project | Own work, MIT | — |
| Icons | none | No icon library is used; links are text | — | — |
| Certificates | none | No certificate scans are published | — | — |
| External links | GitHub, Telegram, «Ертегілер әлемі» | Owner's own accounts and project | — | Owner provided the links |

## 3. Classification of personal details

| Detail | Class | Where it appears | Reason |
|---|---|---|---|
| Full name | Public | Everywhere | Needed for a personal website |
| Portrait photo | Public | Home | Owner's choice |
| University, program, year | Public | Education, Home | Core content |
| School name, city, years | Public | Education | Required content |
| UNT score (137/140) | Public | Education, Hobbies | Owner's choice, achievement |
| Courses | Public | Courses | Required content |
| Hobbies, plans | Public | Hobbies, Plans | Required content |
| First car bought at 19 (model) | Public | Hobbies | Owner's choice |
| Telegram handle, GitHub handle | Public | Contact | Chosen contact method |
| Phone number | **Private** on this site | Private area only (stored in `config.php`, not in Git). The separately hosted earlier website still shows it (see below) | Not needed by the public on this site; prevents scraping and spam calls |
| Visitors' names, emails, messages | **Private** | Inbox, owner only | Visitors' personal data |
| Grades / GPA | Omitted | — | Not needed; owner did not ask to publish |
| Date of birth, home address, ID numbers | Omitted | — | Not needed, high risk |
| Car year, engine, plate number | Omitted | — | Unnecessary detail |
| Instagram, VK, WhatsApp from the old website | Omitted | — | Personal social accounts; WhatsApp shows the phone number |
| Prices and service list from the old website | Omitted | — | Out of scope; services are not offered now |
| Statistics from the old website (lines of code, number of projects) | Omitted | — | Cannot be verified (risk of false claims) |
| Link to the earlier website (zholdybayev.github.io/com) | Public | Projects | Owner's choice. That older page shows the owner's phone number; the owner decided to keep it there |

**Other people:** the site names no other person. If the «Ертегілер әлемі» project had other authors, they must be credited and asked before the project is shown as the owner's work.

## 4. Privacy and ethical risk assessment

| Risk | What could go wrong | Control in this project | Remaining risk |
|---|---|---|---|
| Oversharing | Phone number, exact car data, grades or location details make the owner easy to target | Classification table above; on this site the phone is only behind login; no address, birth date or grades | Medium: the linked earlier website shows the phone number by the owner's choice |
| Copyright | Using photos, icons or text that belong to someone else | Only the owner's own photo and text; no icon packs or stock images; MIT licence for code, "all rights reserved" for text and photo | Low |
| False claims | AI writes achievements or skills the owner does not have | Every fact comes from the owner's answers; course descriptions describe course topics, not personal grades; unverified numbers from the old site were removed; the owner reviews all text before launch | Medium until reviewed |
| Bias in generated text | AI text sounds boastful, stereotyped or uneven between languages | Neutral, factual wording; the same facts in all three languages; translation review by the owner (native Kazakh/Russian) | Low |
| Account security | Hosting, GitHub or site accounts are taken over | Unique long passwords and two-factor login for GitHub and InfinityFree; no passwords in the repository or the report; reviewer account is separate from the owner account and cannot read messages | Medium (depends on the owner) |
| Visitors' data | Messages leak or are kept forever | Owner-only inbox, hashed IPs, 180-day automatic deletion, privacy statement | Low |

## 5. Contact method

Public contact uses Telegram (`@anuarzholdybaev`), GitHub (`@zholdybayev`) and the on-site form. The form does not reveal any email address or phone number. The phone number is visible only to logged-in users.
