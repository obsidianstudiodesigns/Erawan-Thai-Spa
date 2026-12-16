# Erawan Thai Spa

Website for Erawan Thai Spa, 90 Linvelt Avenue, Annlin, Pretoria. Designed by [Obsidian Studio Designs](https://obsidianstudiodesigns.co.za/).

Live: https://obsidianstudiodesigns.github.io/Erawan-Thai-Spa/

## Changing prices, hours or numbers
Edit the top of `tools/build.py`, run `python tools/build.py`, then commit and push. Do not edit the `.html` files by hand; the build overwrites them.

## Email bookings
The form sends through FormSubmit to bookings@erawanthaispa.co.za. The first booking sent from the live site triggers an activation email to that inbox. Click the link in it once. Until then, the form opens the visitor's own email app instead.

## Moving to erawanthaispa.co.za
1. Change `SITE` in `tools/build.py` to `https://www.erawanthaispa.co.za/` and rebuild.
2. Add a `CNAME` file containing `www.erawanthaispa.co.za`.
3. At the DNS host, point `www` (CNAME) to `obsidianstudiodesigns.github.io` and the root A records to GitHub Pages. Leave the MX records alone so email keeps working, and check them first: the mail server is currently `erawanthaispa.co.za` itself, so it needs its own record before the root A records change.
