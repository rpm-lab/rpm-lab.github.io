# Robotics: Perception and Manipulation (RPM) Lab

This is the website of our academic research group at the University of Minnesota - Twin Cities.

Copyright 2022 RPM Lab. Modified from Allan Lab template.

## Updating the website from the spreadsheet

Most content lives in a private Google Sheet. Each tab fills one part of the site.

| Sheet tab | Site page | Data file |
| --- | --- | --- |
| People | Team (groups: director, phd, student, collaborator, past_collaborator, alumni) | `_data/people.csv` |
| Publications | Publications | `_data/publications.csv` |
| News | Home page news box and All News | `_data/news.csv` |
| Courses | Courses | `_data/courses.csv` |
| Positions | Vacancies | `_data/positions.csv` |
| Carousel | Home page photos | `_data/carousel.csv` |

To update the site, open the Google Sheet and choose **Website > Publish to website**.
The site updates about two minutes later.

The sheet's **Instructions** tab explains the columns. Only the columns the site uses are sent.
Any extra column you add to the sheet stays private, and so does the sheet itself.

If the sheet has a problem, such as a missing column or a bad date, the site is not changed.
The **Sync content from spreadsheet** run on the **Actions** tab turns red and its log names the tab and row.

Photos and images still live in the repo (for example `images/teampic/` and `images/publications/`).
Upload new ones there, or use a full image URL in the sheet.

### Monthly link check

On the 1st of each month, the **Monthly link check** workflow tests every link and image from the sheet.
- A link that is clearly broken (missing file, 404 or 410, or a site that no longer exists) is hidden on the site.
  The sheet is not changed. The link comes back by itself once it works again.
- Sites that block automated checks (for example with 403) are only reported, never hidden.
- Results go to one GitHub issue named "Broken links on the website", which notifies you. It closes when all links work.

You can run it any time from **Actions > Monthly link check > Run workflow**.

### One-time setup (about 5 minutes)

**1. Make a GitHub token.**
Open [new fine-grained token](https://github.com/settings/personal-access-tokens/new) while signed in as `rpm-lab`.
Name it "website sheet". Pick an expiration date.
Under **Repository access** choose **Only select repositories** and pick `rpm-lab.github.io`.
Under **Permissions > Repository permissions** set **Contents** to **Read and write**.
Click **Generate token** and copy it.

**2. Add the script to the sheet.**
In the Google Sheet, choose **Extensions > Apps Script**.
Delete what is there and paste the contents of `scripts/google-apps-script/PublishToWebsite.gs`.
Click the save icon, then close the Apps Script tab.

**3. Save the token.**
Reload the sheet. A **Website** menu appears.
Choose **Website > Set GitHub token**. Google asks you to allow the script the first time. Click through and allow it.
Paste the token and click **OK**.

**4. Test it.** Choose **Website > Publish to website**.

When the token expires, make a new one and use **Website > Set GitHub token** again.

### Optional: automatic sync with a Google service account

Instead of the button, the workflow can read the sheet itself when you click **Run workflow** on the Actions tab.
This needs a Google Cloud service account that has Viewer access to the sheet,
and two repo secrets: `SHEET_ID` and `GOOGLE_SERVICE_ACCOUNT_JSON` (the account's JSON key).

### Running the sync by hand

```
pip install openpyxl google-auth requests
python scripts/sheet_to_data.py --csv-dir _sheet                     # from the last publish
python scripts/sheet_to_data.py --xlsx lab_website_content.xlsx      # from a downloaded copy
python scripts/sheet_to_data.py --sheet-id <ID>                      # from Google, needs GOOGLE_SERVICE_ACCOUNT_JSON
```
