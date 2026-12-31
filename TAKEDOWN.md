# How to ask for a copy of Sidekick by Amue to be removed

Use these steps if someone posts your app, your installer or your website
somewhere else. These are takedown requests: a formal request to the host to
delete the copy.

## 1. Collect proof first

Do this before you send anything. Do not contact the person who posted it.

1. Take a screenshot of the copy. Include the page address (URL) and the date.
2. Save a copy of the page. You can use `https://web.archive.org/save/<URL>` to
   keep a public record. A copy may be deleted later.
3. Write down what was copied:
   - the installer with your name (same file size or same SHA-256 code),
   - the source code,
   - the website text or pictures,
   - the icon or the logo,
   - or a renamed version ("rebrand").
4. Find the host. For a website, run `whois <domain>` or look for the "abuse
   contact" on the site. For GitHub, the GitHub form is enough (step 2).

### Proof to include

Put these in your request. They show that the work is yours and when you
published it.

| Proof | Where to get it |
| --- | --- |
| Your license: "All rights reserved" | `LICENSE` file in your repo: https://github.com/amuejunankar/AmueKeyFlow/blob/main/LICENSE |
| Your official website | https://amuejunankar.github.io/AmueKeyFlow/ |
| Your official download page | https://github.com/amuejunankar/AmueKeyFlow/releases |
| First publication date | Your git history, or the release page date |
| Owned GitHub account | `github.com/amuejunankar` |
| SHA-256 of the 1.9.2 installer (46,223,839 bytes) | `2472e1f5495a1d2397457d33f1e622d5d8e7e12b676740842f0d439aa7396614` |
| SHA-256 of the 1.9.2 Ubuntu package (70,089,932 bytes) | `b8d16c4cd70739bfe277a5cf48a34dd94867b7d4e7421d0b9606a528d49cdbc5` |
| SHA-256 of the 1.9.2 Linux portable bundle (91,569,343 bytes) | `c37b64e2bababe84ff42fe71edab9064098cea261656dd8c81859fa269bdcac0` |
| Screenshot of your site, with date | Your browser |
| Screenshot of the copy, with URL and date | Your browser |

If the copy has the same SHA-256, the file is your installer, byte for byte.
If the copy is a repack, the files inside it and its size will differ; then
show your source history and the license instead.

## 2. Report a copy on GitHub

Open https://github.com/contact/dmca and fill in the form. Choose the
"copyright" report. GitHub also has "Report repository" on the repo page for
fake accounts or impersonation.

GitHub asks for these parts. Paste this text and fill in the `<...>` parts:

```
Copyright owner: Amue
Contact email: <your email>
GitHub account of the owner: amuejunankar

Original work: Sidekick by Amue, a Windows keyboard mapper and Voice FX app.
Official site: https://amuejunankar.github.io/AmueKeyFlow/
Official releases: https://github.com/amuejunankar/AmueKeyFlow/releases
License: All rights reserved.
https://github.com/amuejunankar/AmueKeyFlow/blob/main/LICENSE

Infringing material:
<URL of the repository, file or release>
<URL of the second file, if any>

Description of the infringement:
This account copied my software Sidekick by Amue without my permission.
<Choose one or more and add details:>
- The repository contains my source code / installer / website / icon.
- The files are named <...>.
- The release file has the same SHA-256 as my installer:
  cab02e3724fc5bf53376c639a22c50887bf411d57095d007bbf457cf6210826f.
- The account renamed the app to <name> but the files and text are mine.
- The account says it is me, but it is not my account.

I did not give this account permission to copy, publish or sell my work.

I have a good faith belief that the reported use is not authorized by the
copyright owner, its agent or the law.

I declare, under penalty of perjury, that the information in this notice is
accurate and that I am the copyright owner or am authorized to act for the
owner.

Signature: Amue
Address: <your postal address>
Phone: <your phone number>
```

Notes:
- Use the URL of the exact page or file. A link to the repo is not enough if
  the file is in a subfolder or a release.
- GitHub sends the request to the other account. Your address and phone number
  go into the notice. Use an address and phone number you can check.
- A false claim has legal risk. Report only copies you are sure of.
- GitHub usually answers in a few days. The repo or file is often removed
  before the answer arrives.

## 3. Report a copy on a website host

Send this email to the host's abuse contact (for example `abuse@<host>.com`)
or use the host's abuse form. Put "Copyright takedown: Sidekick by Amue" in the
subject line.

```
Subject: Copyright takedown: Sidekick by Amue

Hello,

I am Amue, the owner of the software Sidekick by Amue. All rights are reserved.
My official site: https://amuejunankar.github.io/AmueKeyFlow/
My license: https://github.com/amuejunankar/AmueKeyFlow/blob/main/LICENSE

The page below copies my work without my permission:
<URL of the page>
<URL of the download file, if any>

The page copies <my installer / my source code / my website / my icon>.
The file has the same SHA-256 as my official 1.9.2 installer:
2472e1f5495a1d2397457d33f1e622d5d8e7e12b676740842f0d439aa7396614
My official installer: https://github.com/amuejunankar/AmueKeyFlow/releases/download/v1.9.2/AmueKeyFlow-1.9.2-Setup.exe

Proof is attached: <screenshots, license, date of first publication>.

I did not give permission to publish or sell my work.
Please remove the page or the file.

I have a good faith belief that the use is not authorized by the owner, its
agent or the law.
I declare, under penalty of perjury, that the information in this notice is
accurate and that I am the copyright owner.

Amue
<your email>
<your postal address>
<your phone number>
```

Notes:
- If the host does not answer in about one week, send the same text again
  and ask for the name of the person who handles it.
- If the copy also shows in Google search, report it to Google with the same
  text: https://support.google.com/legal/troubleshooter/1114905 (choose
  "Copyright").
- If the copy sells your app for money, add this line: "The page sells my
  work without my permission." The payment provider of the page can also be
  told.

## 4. Keep a record

Keep a folder with the sent emails, the screenshots, the dates and the answer
from each host. Do not delete it. You can use it again if the same person
posts the copy again.

## 5. Make the next copy harder

Takedowns work, but they take time. These steps make a copy easier to spot:

- Sign the installer with a code certificate. A repack then shows another
  name as the publisher. The build already supports this:
  `signing/README.md`.
- Keep the source in the private repo only. Never publish it again.
- Check your repo and your site's name in GitHub and Google now and then.
