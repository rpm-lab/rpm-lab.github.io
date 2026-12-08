/**
 * @OnlyCurrentDoc
 *
 * Adds a "Website" menu to the lab spreadsheet.
 *
 * Website > Publish to website  sends the sheet to GitHub. The site updates
 *                               about two minutes later.
 * Website > Set GitHub token    stores the GitHub token (one-time setup).
 *
 * Only the columns listed in TABS are sent. Other columns stay private.
 * The sheet itself stays private.
 *
 * @OnlyCurrentDoc limits the script to this one spreadsheet. It cannot
 * see your other Google files.
 */

const REPO = 'rpm-lab/rpm-lab.github.io';
const BRANCH = 'gh-pages';
const FOLDER = '_sheet';

const TABS = {
  People: ['group', 'order', 'name', 'role', 'photo', 'website', 'show'],
  Publications: ['year', 'title', 'authors', 'venue', 'image', 'bibtex', 'ieee', 'arxiv',
                 'video', 'project_page', 'code', 'show'],
  News: ['date', 'headline', 'show'],
  Courses: ['term', 'code', 'title', 'url', 'show'],
  Positions: ['title', 'apply_link', 'description', 'open'],
  Carousel: ['image', 'caption', 'show'],
};

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Website')
    .addItem('Publish to website', 'publishToWebsite')
    .addSeparator()
    .addItem('Set GitHub token', 'setGitHubToken')
    .addToUi();
}

function setGitHubToken() {
  const ui = SpreadsheetApp.getUi();
  const r = ui.prompt('GitHub token', 'Paste the GitHub token for the website repo.', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return;
  const token = r.getResponseText().trim();
  if (!token) return;
  PropertiesService.getDocumentProperties().setProperty('GITHUB_TOKEN', token);
  ui.alert('Token saved. You can now use Website > Publish to website.');
}

function publishToWebsite() {
  const ui = SpreadsheetApp.getUi();
  const token = PropertiesService.getDocumentProperties().getProperty('GITHUB_TOKEN');
  if (!token) {
    ui.alert('Set the GitHub token first: Website > Set GitHub token.');
    return;
  }
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const files = [];
  const problems = [];
  Object.keys(TABS).forEach(function (tab) {
    const sheet = ss.getSheetByName(tab);
    if (!sheet) { problems.push('Tab "' + tab + '" is missing.'); return; }
    const values = sheet.getDataRange().getDisplayValues();
    const header = (values[0] || []).map(function (h) { return String(h).trim().toLowerCase(); });
    const cols = TABS[tab];
    const missing = cols.filter(function (c) { return header.indexOf(c) < 0; });
    if (missing.length) { problems.push('Tab "' + tab + '" is missing columns: ' + missing.join(', ')); return; }
    const idx = cols.map(function (c) { return header.indexOf(c); });
    const rows = [cols];
    for (let i = 1; i < values.length; i++) {
      const row = idx.map(function (j) { return String(values[i][j] || '').trim(); });
      if (row.some(function (v) { return v !== ''; })) rows.push(row);
    }
    files.push({ path: FOLDER + '/' + tab.toLowerCase() + '.csv', content: toCsv(rows) });
  });
  if (problems.length) {
    ui.alert('Nothing was sent.\n\n' + problems.join('\n'));
    return;
  }
  try {
    const changed = commitFiles(token, files, 'Update spreadsheet content');
    ui.alert(changed
      ? 'Sent. The website updates in about 2 minutes.\n\nIf it does not, open the repo on GitHub and check the Actions tab for an error.'
      : 'No changes since the last publish.');
  } catch (e) {
    ui.alert('Publishing failed.\n\n' + e.message);
  }
}

function toCsv(rows) {
  return rows.map(function (r) {
    return r.map(function (v) {
      return /[",\n\r]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
    }).join(',');
  }).join('\n') + '\n';
}

function gh(token, method, path, body) {
  const res = UrlFetchApp.fetch('https://api.github.com/repos/' + REPO + path, {
    method: method,
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json' },
    payload: body ? JSON.stringify(body) : undefined,
    muteHttpExceptions: true,
  });
  const code = res.getResponseCode();
  if (code >= 300) {
    let hint = '';
    if (code === 401) hint = ' The token is wrong or expired. Set it again.';
    if (code === 403 || code === 404) hint = ' The token may not have Contents read and write access to ' + REPO + '.';
    throw new Error('GitHub error ' + code + '.' + hint);
  }
  return JSON.parse(res.getContentText());
}

// Writes all files in a single commit. Returns false if nothing changed.
function commitFiles(token, files, message) {
  const ref = gh(token, 'get', '/git/ref/heads/' + BRANCH);
  const parent = gh(token, 'get', '/git/commits/' + ref.object.sha);
  const tree = gh(token, 'post', '/git/trees', {
    base_tree: parent.tree.sha,
    tree: files.map(function (f) { return { path: f.path, mode: '100644', type: 'blob', content: f.content }; }),
  });
  if (tree.sha === parent.tree.sha) return false;
  const commit = gh(token, 'post', '/git/commits', { message: message, tree: tree.sha, parents: [parent.sha] });
  gh(token, 'patch', '/git/refs/heads/' + BRANCH, { sha: commit.sha });
  return true;
}
