# Robotics: Perception and Manipulation (RPM) Lab

This is the website of our academic research group at the University of Minnesota - Twin Cities.

Copyright 2022 RPM Lab. Modified from Allan Lab template.

## Updating the website from the spreadsheet

Most content lives in a private Google Sheet. Each tab fills one part of the site.

| Sheet tab | Site page | Data file |
| --- | --- | --- |
| People | Team | `_data/people.csv` |
| Publications | Publications | `_data/publications.csv` |
| News | Home page news box and All News | `_data/news.csv` |
| Courses | Courses | `_data/courses.csv` |
| Positions | Vacancies | `_data/positions.csv` |
| Carousel | Home page photos | `_data/carousel.csv` |

The **Sync content from spreadsheet** workflow reads the sheet every day at 11:00 UTC.
If anything changed, it commits the new CSV files and GitHub Pages rebuilds the site.
To update right away, open the **Actions** tab, pick **Sync content from spreadsheet** and click **Run workflow**.

The sheet's **Instructions** tab explains the columns. Only the columns the site uses are copied.
Any extra column you add to the sheet stays private.

If the sheet has a problem, such as a missing column or a bad date, the workflow fails and the site is not changed.
The error message in the workflow log names the tab and row.

Photos and images still live in the repo (for example `images/teampic/` and `images/publications/`).
Upload new ones there, or use a full image URL in the sheet.

### One-time setup

The sheet stays private. A Google "service account" is a robot user that gets read-only access to it.

1. **Make the Google Sheet.** Upload `lab_website_content.xlsx` to Google Drive. Open it and choose **File > Save as Google Sheets**.
   Copy the sheet ID from its URL. It is the long code between `/d/` and `/edit`.
2. **Create a service account.** In the [Google Cloud console](https://console.cloud.google.com/), create a project (any name).
   Open **APIs & Services > Library** and enable the **Google Sheets API**.
   Open **IAM & Admin > Service Accounts** and create a service account. It needs no roles.
3. **Make a key.** Open the service account, go to **Keys > Add key > Create new key**, and pick **JSON**. A file downloads.
4. **Share the sheet.** Copy the service account email (it ends in `iam.gserviceaccount.com`).
   In the Google Sheet, click **Share**, paste that email, and give it **Viewer** access.
5. **Add two GitHub secrets.** In this repo, open **Settings > Secrets and variables > Actions > New repository secret**.
   - `SHEET_ID`: the sheet ID from step 1.
   - `GOOGLE_SERVICE_ACCOUNT_JSON`: the full contents of the JSON key file from step 3.
6. **Test it.** Open **Actions > Sync content from spreadsheet > Run workflow**.

Keep the JSON key file private. Delete your local copy once it is saved as a secret.

If your university account blocks service account keys, create the Cloud project with a personal Google account instead.
You can still share the university-owned sheet with the service account email.

### Running the sync by hand

```
pip install openpyxl google-auth requests
python scripts/sheet_to_data.py --xlsx lab_website_content.xlsx      # from a downloaded copy
python scripts/sheet_to_data.py --sheet-id <ID>                      # from Google, needs GOOGLE_SERVICE_ACCOUNT_JSON
```
