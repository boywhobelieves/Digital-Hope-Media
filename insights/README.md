# Editing Insights

The existing site build reads `insights/collection.json` and renders the index from scratch. Edit the collection instead of the generated HTML. The site uses Python 3 and Pandoc. Run `python -B conversion/build.py` at the repository root to regenerate the site. Publication is a separate operation.

- Copy an entry and give it a permanent, unique lower-case ID with hyphens. Inline readers can link to `/insights/#your-id`. Keep these links stable.
- Supply title, summary (plain text, styled automatically), category, tags (a list of search terms), artwork (a WebP filename inside `insights/art/`), featured (boolean), status and body (GitHub-flavoured Markdown). Use blank lines for paragraphs, and avoid headings above level four.
- Set at most one featured entry. Others follow collection order. Insert new notes in the intended reading order. Reuse exact category names. New topics appear as soon as they have a published item.
- Set status to `published` for inclusion. Other statuses are omitted from the generated listing. The repository is static. Keep confidential drafts outside the public source tree.
- For an existing standalone article, set `url` to its verified root-relative directory including trailing slash. The builder checks for a local index.html and links to it without rendering the body. Do not create empty routes.
- Optional fields are `author`, `publishedOn` and `modifiedOn`. Only supply verified information. Dates use YYYY-MM-DD.
- Nine entries fit on a page. Further pages use /insights/page/2/ and so on. Search covers all published entries. When reducing the number of pages, remove obsolete generated page directories from the release output.
- The top-level `published` flag controls the Insights sitemap entry independently from entry status. Keep it false until the hub is approved for release. It does not block hosting of static files.
