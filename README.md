# ojana.app

Ojana's website, served by GitHub Pages at https://ojana.app (the `CNAME` file sets the domain). Built the same way as gladmile.app.

Plain HTML and one stylesheet: no cookies, no analytics, no outside fonts or scripts. Colours are Ojana's own look (`Shared/Models/Brand+Tokens.swift` in the app): the twilight sky, the dawn cream by day, gold for links and the one button, and the emerald gem. Headlines use the system serif (New York on Apple devices, as in the app).

- Pages: `index.html`, `privacy.html`, `terms.html`, `support.html`, `404.html`, all written by `python3 build.py`.
- `legal/` holds copies of `Legal/privacy-policy.md` and `Legal/terms-of-use.md` from the app's repository (amdlearner/Ojana), the words the app shows. The privacy copy here adds one section the app doesn't have yet, "Google API Services User Data Policy and Limited Use", for Google's OAuth verification. When the app's words change, copy them here, keep that section, and run the build.
- The screenshots in `assets/` come from the approved 3.0 review screenshots, with the tester's name taken out of the Today headline. Swap in App Store screenshots once they're made.
- The app's name, domain, email and beta link sit at the top of `build.py`. Set `BETA` to the TestFlight link to turn "Ask to join the beta" into "Join the beta".

For App Store Connect and Google's OAuth consent screen: home https://ojana.app, privacy https://ojana.app/privacy.html, terms https://ojana.app/terms.html, support https://ojana.app/support.html.
