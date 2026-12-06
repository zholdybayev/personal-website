The log shows the cause: the `app_secret` line in `config.php` is empty or too short. It must be at least 32 characters. The site uses it to hash visitors' IP addresses, which login and the contact form both do, so both fail until you fix it.

**Fix it**
1. In Terminal, run:
   ```
   openssl rand -hex 32
   ```
   Copy the result: 64 letters and numbers.
2. In File Manager, open `htdocs` → `app` → `config.php` → **Edit**.
3. Find this line:
   ```
   'app_secret' => '',
   ```
   Paste the new string between the two `'` marks, so it looks like:
   ```
   'app_secret' => '4f1c9a…(64 characters)…e07b',
   ```
   Leave no spaces inside the quotes, and keep the comma at the end. **Save.**
4. Use a different string from your `setup_token`; don't copy the same one.

Then log in again at `https://zholdybayev.fwh.is/en/login`, once as the owner and once as `reviewer`. You don't need to run setup again; your accounts are already saved.

Also send a test message from the Contact page. It uses the same `app_secret`, so it should work now too. As the owner you should then see it in the private area.
