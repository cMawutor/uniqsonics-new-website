# Setup guide: put the site online and edit it in your browser

Do this on a computer (a laptop or desktop), not a phone. It takes about an hour, once.
Everything below is free. Nothing asks for a card. If any screen asks for payment, stop and
message me. The only optional cost is a domain name later.

## Part A. Put the project on GitHub

1. Sign in at github.com. Click the + at the top right, then New repository.
2. Name it `uniqsonics-website`. Choose Public. Click Create repository.
   (Public means anyone could view the files. They are the same words visitors see on the
   site. Your photos and details are public on the website anyway.)
3. Easiest upload: install GitHub Desktop (free, desktop.github.com), sign in, choose
   File > Add local repository, pick the unzipped `uniqsonics` folder, and when asked,
   create the repository and Publish it to the `uniqsonics-website` repository.
   Alternative: on the repository page choose Add file > Upload files and drag the
   contents of the folder in (not the `public` or `backups` folders).
4. Check the repository shows these items: `assets`, `content`, `tools`, `.pages.yml`,
   `.gitignore`.

## Part B. Free hosting with Cloudflare

1. Create a free account at cloudflare.com (no card needed for the free plan).
2. In the dashboard open Workers & Pages, then Create, then choose the Pages option
   and Connect to Git. (Cloudflare changes screen names sometimes. If you only see
   Workers, choose the option that deploys a site from a Git repository. Message me and
   I will adapt the steps.)
3. Allow Cloudflare to read your GitHub account, and pick `uniqsonics-website`.
4. Set exactly:
   - Framework preset: None
   - Build command: `python3 tools/build.py`
   - Build output directory: `public`
5. Click Save and Deploy. After a minute you get an address ending in `.pages.dev`.
   Open it. That is your live website.

## Part C. The no-code editor (Pages CMS)

1. Go to pagescms.org and sign in with GitHub. Allow it to access `uniqsonics-website`.
2. Open that project. You should see: Contact details and social links, Home page,
   About page, Services, Portfolio and projects, Contact page, and a Media area for photos.
3. Open Contact details and social links. Enter your real WhatsApp number (digits only,
   with country code), email and social links. Click Save.
4. Wait about a minute and refresh your live site. The changes appear by themselves.

## Part D. Check it works

- Press the WhatsApp button on your live site from your phone. Your number should open.
- Edit a heading, save, and watch it change on the live site.
- Add a project photo: Portfolio and projects > a project > Photo > upload. Save.

If something looks wrong, open GitHub, find the last change under History and undo it.

## Later (optional)

- A custom domain such as uniqsonics.com costs roughly 10 to 15 US dollars a year.
  Do not buy it until we choose together. Cloudflare Pages connects a domain in a few clicks.
- Business email, visitor statistics and a share image can be added next.
