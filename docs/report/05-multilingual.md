# 5 · Multilingual and accessible experience

## 5.1 Three complete language versions

| Item | kk | ru | en | Where |
|---|---|---|---|---|
| All page text (8 public pages) | ✓ | ✓ | ✓ | `content/*.json → pages.*` |
| Navigation labels, buttons, footer, skip link | ✓ | ✓ | ✓ | `site.*`, `nav.*` |
| Form labels and 10 validation/error messages | ✓ | ✓ | ✓ | `form.*` |
| Login, private area, inbox labels, delete confirmation | ✓ | ✓ | ✓ | `pages.login.*`, `pages.private.*` |
| 404 / 403 / 500 pages | ✓ | ✓ | ✓ | `errors.*` |
| Page metadata: `<title>`, meta description, photo alt text | ✓ | ✓ | ✓ | `pages.*.title`, `.description`, `photo_alt` |

The three files have the same 230 key paths and the same `{placeholders}`; test T-22 fails if one language is missing a key.

## 5.2 Switching languages without getting lost

- The language is in the address: `/kk/courses`, `/ru/courses`, `/en/courses`.
- The switcher (Қазақша · Русский · English) is in the header of **every** page, including error pages and the login and private pages, and always links to the **same page** in the other language (tests T-02, T-16).
- The page structure, menu order and URLs are identical in all languages; only the text changes.
- The first visit to `/` uses the `lang` cookie, then the browser language, then Kazakh (T-03). Capitalised codes such as `/EN/` are redirected to `/en/` (T-31).

## 5.3 Consistent terminology

| Concept | Kazakh | Russian | English |
|---|---|---|---|
| University | Қазақстан-Британ техникалық университеті (ҚБТУ) | Казахстанско-Британский технический университет (КБТУ) | Kazakh-British Technical University (KBTU) |
| Program | Есептеуіш техника және бағдарламалық қамтамасыз ету | Вычислительная техника и программное обеспечение | Computer Technology and Software |
| School | № 119 мектеп-лицей | Школа-лицей № 119 | School-lyceum No. 119 |
| National test | Ұлттық бірыңғай тестілеу (ҰБТ) | Единое национальное тестирование (ЕНТ) | Unified National Testing (UNT) |
| Courses page | Пәндер | Курсы | Courses |
| Private area | Жеке бөлім | Закрытый раздел | Private area |
| Contact form | Кері байланыс формасы | Форма обратной связи | Contact form |
| Data analyst | Деректер талдаушысы | Аналитик данных | Data analyst |

## 5.4 Encoding and language declaration

- Every response is UTF-8 (`Content-Type: text/html; charset=utf-8`, `<meta charset="utf-8">`, `AddDefaultCharset UTF-8`); the MySQL connection uses `utf8mb4`.
- Every page declares `<html lang="kk|ru|en">` and has `hreflang` alternate links (T-24).
- Kazakh letters ә ғ қ ң ө ұ ү һ і are shown with the system font stack, which supports them on Windows, macOS, Android and iOS (no web font download). **Check on the deployed site:** launch check D-02.

## 5.5 Translation review

The Kazakh and Russian versions were drafted with AI assistance and must be reviewed by the owner (native Kazakh and Russian speaker) before launch. Review checklist:

- [ ] Every page read fully in Kazakh
- [ ] Every page read fully in Russian
- [ ] Course names match the official KBTU names in each language
- [ ] Error messages tried in each language (submit an empty form)
- [ ] Names and terms match the table in 5.3

## 5.6 Accessibility

| Feature | How | Test |
|---|---|---|
| Skip link | First element; Tab focuses it first, Enter moves to `<main>` | T-18 |
| Landmarks and headings | `header`, `nav`, `main`, `footer`; exactly one `h1` per page | T-18 |
| Alternative text | Photo alt text in each language | T-01, T-18 |
| Form labels and errors | Every field has a `<label>`; errors listed in a summary with links and connected to fields with `aria-describedby` | T-07, T-18 |
| Keyboard | All controls are links, buttons or form fields; visible focus outline | T-18 |
| Contrast | ≥ 4.5:1 for all text in light and dark themes (measured from computed styles) | T-18 |
| Motion | Fade-in disabled for `prefers-reduced-motion: reduce` | T-27 |
| Touch targets | Menu and theme buttons ≥ 44 × 44 px on phones | T-33 |
| Current page | `aria-current="page"` in the menu and `aria-current="true"` on the current language | T-16, T-02 |
