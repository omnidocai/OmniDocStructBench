# WikiStruct generator

Makes the WikiStruct pages described in PROTOCOL_data_v2.md.

- fetch_wiki.py: fetches Wikipedia articles (Parsoid HTML, revision ids) and their freely licensed pictures, with each picture's licence and author.
- render_pages.py and paginate.js: typeset each article in Chrome with a seeded template and read every box from the laid-out page.
- degrade.py: makes the scan and photo copies, moving the boxes with the same geometry.
- overlay.py: draws the boxes on the pages for the hand audit; audit_brief.md is the reviewers' brief.
