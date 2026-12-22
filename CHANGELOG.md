# Changelog

## Stage 2 (2026-12-22): no-code editing
- Content split into one file per page (content/*.json) so the editor shows clear sections
- .pages.yml: editor settings for Pages CMS (forms, photo upload, project type dropdown)
- Build now writes the finished site into public/ and runs automatically on Cloudflare Pages
- Headline spacing made robust; service links are created from the service name
- Removed a search tag that was only meant for the preview link
- Added SETUP-GUIDE.md (GitHub, Cloudflare Pages, Pages CMS) and rewrote HOW-TO-EDIT.md
- Verified: the rebuilt pages match Stage 1 content exactly
- Added real contact details: two WhatsApp numbers (second one shown on the Contact page) and email
- Added the Instagram link (chris_audioeng)
- Added your logo: header and footer symbol, browser-tab icon, phone home-screen icon and a 1200x630 share image (assets/images). The logo symbol can be swapped in the editor

## Stage 1 (2026-12-22): foundation, no visual change
- Backup of the original site saved: backups/uniqsonics_backup_2026-12-22_original
- Folders organised: assets/css, assets/js, assets/images, content, tools
- All text, contact details, social links, services and projects moved to content/site.json
- tools/build.py regenerates every page from that file (checked identical to the original pages)
- Added HOW-TO-EDIT.md, project photo support and a "still to do" checker
