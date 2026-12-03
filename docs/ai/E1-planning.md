# Exchange E1 · Planning

- Tool: Claude app (claude.ai), agentic workspace
- Model: Claude Opus 5.5 (`claude-opus-5-5`)
- Date: 4 December 2026, 00:28 (Asia/Almaty)
- Sent by: the student

## Exact prompt

The student pasted the full assignment text (objectives, language support, authentication, hosting, the 8 work areas, required content, design references, submission package, checkpoints and definition of done) and ended with:

> Do brief, ask questions to me

(The full assignment text is reproduced in Appendix A of `03_AI_Evidence.pdf`.)

## Complete response

### Part 1: message

## Project brief: Personal website (KBTU)

**Goal:** Build your own personal website in **Kazakh, Russian and English** and put it live on an **InfinityFree HTTPS subdomain**. You also need evidence for every step of how it was built: requirements → design → code → tests → review → launch. A website without that evidence counts as incomplete.

**Required pages**
1. **Home:** short intro and a language selector
2. **Education:** KBTU (Automation & Control, 3rd year) and your high school
3. **Courses / portfolio:** your subjects, described accurately
4. **Hobbies, achievements, activities**
5. **Projects:** evidence of your skills
6. **Future plans**
7. **Contact and privacy statement**

**What you submit**
- `01_Report.pdf`: requirements, backlog, ethics, design, UML diagrams, traceability, tests, launch evidence, reflection
- `02`: GitHub repo link (code, README, AGENTS.md, diagram source, licenses)
- `03_AI_Evidence.pdf`: at least 6 exact prompts with full answers, plus your evaluation
- `04_Demo.txt`: the URL, final commit ID and known limitations

**Minimum numbers**
- 8 functional and 6 non-functional requirements
- 6 user stories (Given/When/Then)
- 2 iterations
- 2 UML diagrams and 2 design decisions
- 12+ tests, including 1 real person testing the site
- 6+ AI exchanges
- Agent code review: 3 suggestions accepted, 1 corrected, 1 rejected
- Reflection of 400–600 words

**My suggested tech plan**
- **Code:** plain HTML, CSS and a little JavaScript. No framework and no database, so it's fast, easy to explain at the defense, and safe on InfinityFree.
- **Languages:** separate folders `/kk/`, `/ru/`, `/en/` built from one template. Each page gets the correct `lang`, works without JavaScript, and the switcher keeps you on the same page.
- **Content:** all text goes in one file per language, so content stays separate from design.
- **Diagrams:** Mermaid (GitHub shows it directly).

**Only you can do these:** create the InfinityFree account and upload the files, own the GitHub repo, check the translations, find one friend to test, and attend the checkpoints.

**Tip:** this chat already counts as AI evidence (tool: Claude, model: Claude Opus 5.5), so keep it.

### Part 2: multiple-choice questions shown in the app

1. Which visual style do you want for your personal website? Minimal, text-first (Recommended) / Engineering theme / Bright and modern
2. Login is optional in this assignment. Should your personal website have one? No login (Recommended) / Yes, real login
3. How should visitors contact you on your personal website? Contact form, no server (Recommended) / Email and profile links only / Form via Formspree
4. What should I make first for the website assignment? Checkpoint 1 documents (Recommended) / Website prototype first / Both together

### Part 3: student's follow-up and final reply

The student answered the first question with "where is the questions brief" and skipped the rest. Claude replied:

Here's the brief with all my questions in one place. You can answer in Kazakh, Russian or English, and short answers are fine.

## Brief

**Goal:** your personal website in Kazakh, Russian and English, live on an InfinityFree HTTPS subdomain. You also need evidence for each step: requirements → design → code → tests → review → launch.

**Pages:** Home (intro and language selector), Education, Courses/Portfolio, Hobbies and Achievements, Projects, Future Plans, Contact and Privacy.

**What you submit:** `01_Report.pdf`, a GitHub repo link, `03_AI_Evidence.pdf` and `04_Demo.txt`.

**Plan:** plain HTML, CSS and JavaScript, with separate `/kk/`, `/ru/` and `/en/` pages built from one template. Diagrams in Mermaid. I'll follow the 5 checkpoints in order.

## Questions

**A. Decisions** (my default is in brackets; reply "ok" to accept them all)
1. Style: minimal and text-first like Karpathy, an engineering theme with dark design and circuit accents, or bright and colorful? *(minimal)*
2. Login: none, or a real login for private photos? *(none)*
3. Contact: a form that opens the visitor's email app, only email and links, or Formspree? *(the form, because the tests need a form)*
4. What first: Checkpoint 1 documents, a prototype, or both? *(Checkpoint 1 documents)*
5. Extra language besides kk/ru/en (Turkish, Japanese or another)? *(none)*

**B. Content**
6. High school: name, city and years?
7. Which KBTU courses should I show? For example TLCS, PLC1, PCS, Foundations of Electrical Engineering, Statistics. Should grades be shown?
8. Projects: can I show the greenhouse automation work (SIS1–SIS3), the PLC pump project and the motor comparison? The kids' websites had other authors, so you'd need their permission to include them.
9. Hobbies, sports, achievements, certificates, clubs or volunteering?
10. Future plans: a master's degree, a job in automation (АСУ ТП, КИПиА), or something else?
11. Your photo on the site: yes or no?
12. Contact details: which email, and do you have LinkedIn, GitHub or Telegram you want to show?

**C. Logistics**
13. Deadlines for each checkpoint? Which checkpoint is next?
14. Do you already have GitHub and InfinityFree accounts?
15. Who will be your manual tester (a friend or groupmate)?

## Student's answers (input to the next stage)

Minimal style · real login · contact form · requirements and prototype together · no extra language · School-lyceum No. 119, Almaty, 2013–2024 · program Computer Technology and Software, 3rd year, 17 courses · projects: earlier personal website and «Ертегілер әлемі» · hobbies: physics and astronomy videos, gym · achievements: first car at 19 bought with own money, UNT 137 · plan: data analyst at an IT company, then move abroad · photo: yes · contacts: Telegram and phone · GitHub: @zholdybayev · tester: a friend.

## Student's evaluation

- **Useful:** the brief turned a long assignment into a checklist of pages, files and minimum numbers that later became the traceability structure.
- **Wrong and corrected:** the brief guessed the wrong program (Automation & Control) and suggested course names that are not mine. I corrected this with my real program and course list. Lesson: AI context can be wrong, so every personal fact must come from me.
- **Changed decision:** the AI recommended "no login" and a static site. I chose a real login, which changed the architecture to PHP + MySQL (see DD-2 and DD-3 in the design document).
