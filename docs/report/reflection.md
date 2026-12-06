My first prompt was the full assignment text with three words at the end: "do brief, ask questions". The answer was useful, but it also showed the first lesson of this project. The AI guessed my program and courses from earlier chats and got them wrong. It also recommended a static site without a login. I corrected the facts and chose a real login instead. That one decision changed the architecture from static pages to PHP with MySQL, and it is why design decisions DD-2 and DD-3 exist. From then on, every personal fact on the site came from my own answers.

The second change was the order of work. Before any code was generated, I wrote the requirements, the user stories with acceptance criteria and the design, and I put all the text into three JSON files. Because of this, the prompt for the coding agent could be precise. It named the files to build, the hosting limits, the security rules and a definition of done. The first version was more complete than I expected: 31 files, every route working, a login with roles and a contact form.

The most important lesson came next. The agent wrote 28 automated tests, and all of them passed. But a short session of manual testing and code reading found five defects the tests did not cover. For example, anyone could open a link that said "message sent" without sending anything, and deleting a message had no confirmation. Green tests only meant that the site did what the tests asked.

The independent review by a second agent found eight more problems. Ten parallel login requests could check nine passwords although the limit is five; I reproduced this myself before accepting it. My privacy statement also promised automatic deletion that the code did not really do, so documentation is also a claim that has to be tested. I changed one suggested fix to suit free hosting and rejected two after measuring them, because the risk was smaller than the extra complexity.

Deployment taught me that the hosting environment is part of the system. Finder hid the `.htaccess` file, so the language pages did not work at first. The setup link failed until the token matched exactly. Login failed because `app_secret` was empty, and the error log showed the cause in one line. The site never showed these errors to visitors.

What I verified myself: every review finding before deciding on it, the absence of secrets in Git, the content against my own facts, the final suite of 40 tests, and the launch checks on https://zholdybayev.fwh.is.

Some limitations remain. Automated tests ran in Chromium only. The rate limits depend on the visitor IP address that InfinityFree passes to PHP. The Kazakh and Russian texts were drafted with AI help, so small wording errors may remain.

The next improvement is content rather than code. I want to add a small data-analysis project, such as a notebook with real statistics, so the site shows evidence for my goal of becoming a data analyst. Setup.php should also refuse to run when `app_secret` is missing.
