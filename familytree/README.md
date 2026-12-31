# Family Trees

Encrypted family trees in the v4design style. No build step, no server.

Run locally:

    cd familytree && python3 -m http.server 8000 --bind 127.0.0.1

then open http://localhost:8000/

Data is stored encrypted in the browser, separately for each address: what you enter
on localhost does not appear on the published site. Move it with
"Download backup" and "Restore backup". Never commit a plain-text export.

PDF: "Download PDF" opens the print window; choose "Save as PDF".
The whole tree is one diagram on its own large page; keep the scale at 100%.

Saving to GitHub: the status button in the top bar connects a private repository
using a fine-grained token (Contents: read and write, that repository only). The
encrypted backup is committed as `familytree.json`. See `js/sync.js`.

Tests: `node test/model.test.js`
