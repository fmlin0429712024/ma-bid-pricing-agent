# How we release

A person publishes a GitHub release. CI runs the full scoreboard, builds the plugin from `plugin/` exactly as it is, and attaches
`ma-bid-pricing-<version>.zip`. That is our CD: there is no server to deploy to.

The zip runs on its own: engine, data and use cases are inside it, and pricing needs nothing but Python. A test unzips it into an empty
folder and prices a bid with nothing installed. Publishing into the CMS workbooks needs `openpyxl`, and the user's own copy of the BPT.

**Before every release:** upload the zip under Plugins in the Claude app and ask it to price H9999-001. CI can't check the app.
