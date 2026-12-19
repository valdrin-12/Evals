# Put the website online

The website is the `docs/` folder. It is only HTML, CSS, JavaScript and one JSON file, so any static host can serve it for free. GitHub Pages is the simplest, because the code is already on GitHub.

## Before you start

- [ ] Run `python -m unittest`. It should end with `OK`.
- [ ] Look at the site locally: `python -m http.server -d docs`, then open http://localhost:8000.
- [ ] Commit and push your changes.

## GitHub Pages

**1. Make the repository public.** The free GitHub plan only publishes sites from public repositories. On GitHub: **Settings** → **General** → **Danger Zone** → **Change visibility**.

Everyone can then see the code, the full git history, and the name and email address in your commits.

**2. Turn on Pages.** **Settings** → **Pages**. Under "Build and deployment":
- Source: **Deploy from a branch**
- Branch: **main**, folder: **/docs**
- Click **Save**

**3. Open the site.** After a few minutes it is at https://valdrin-12.github.io/Evals/

From now on, every push to `main` updates the site.

## Use your own domain

Do this in order. Adding the domain on GitHub first stops someone else from claiming it.

**1. On GitHub:** **Settings** → **Pages** → **Custom domain**. Enter your domain and click **Save**. GitHub saves it in a file named `CNAME` in the repository, so run `git pull` afterwards.

**2. At your domain provider**, add DNS records. DNS is the internet's address book: it tells browsers which server belongs to a domain name.

For a subdomain such as `evals.example.com`, add one record:

| Type | Name | Value |
|---|---|---|
| CNAME | `evals` | `valdrin-12.github.io` (without `/Evals`) |

For a main domain such as `example.com`, add four:

| Type | Name | Value |
|---|---|---|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |

If your main domain already shows another website, use a subdomain. Changing the `@` records would take that website offline.

**3. Wait.** DNS changes can take up to 24 hours.

**4. Turn on HTTPS.** In **Settings** → **Pages**, select **Enforce HTTPS**. This option can also take up to 24 hours to appear.

## Other hosts

Both can connect to your GitHub repository and update the site after every push.

| Host | Settings |
|---|---|
| Netlify | Leave the build command empty. Publish directory: `docs` |
| Vercel | Root Directory: `docs`. Framework Preset: **Other**. Turn on **Override** for the build command and leave it empty |

## Update the results later

```bash
python run_evals.py --target gemini --category reasoning   # calls the AI
git add docs/data/results.json
git commit -m "Update results"
git push
```

## If something doesn't work

| Problem | Fix |
|---|---|
| Pages can't be turned on | The repository is still private |
| 404 page | Check that the folder is set to `/docs`, and that the address has a capital E: `/Evals/` |
| "The results could not be loaded" | `docs/data/results.json` wasn't pushed |
| Old results are showing | Wait a few minutes, then reload the page |
