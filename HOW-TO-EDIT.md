# How to manage the UniqSonics website

## The everyday way (after setup)

Follow SETUP-GUIDE.md once. After that you edit in your browser:

1. Go to pagescms.org and sign in with GitHub.
2. Open your project and choose what to edit: Contact details, Home page, About page,
   Services, Portfolio and projects, or Contact page.
3. Change the text in the boxes, upload photos, then press Save.
4. Wait about a minute. The live website updates by itself.

You never see code. Every save is kept in GitHub history, so any change can be undone.

## Offline way (optional, needs Python)

Your content lives in the content folder, one file per page. Edit the words inside the
quote marks only, then run `python3 tools/build.py` and open public/index.html to preview.

| Part of the site            | File                        |
|-----------------------------|-----------------------------|
| WhatsApp, email, socials    | content/site.json           |
| Home page                   | content/home.json           |
| About page                  | content/about.json          |
| Services                    | content/services.json       |
| Projects and portfolio      | content/portfolio.json      |
| Contact page                | content/contact-page.json   |

Photos: JPG or WebP, about 1600 x 700 pixels, under 300 KB each, saved in assets/images.
Project types: live, studio, broadcast, post, events, consult.

## Safety

- Original backup: the backups folder (kept on your computer, not on GitHub).
- If the build says it could not read a file, a quote mark or comma was removed. Undo it.
- tools/build.py lists anything unfinished (placeholder number, missing photos).

## Costs

All free: GitHub, Cloudflare Pages hosting and Pages CMS. The only usual cost is an optional
domain name, around 10 to 15 US dollars a year. Nothing is signed up for without your OK.
