# Source and terms — dunnhumby "The Complete Journey"

- **Dataset:** dunnhumby Source Files, *The Complete Journey* — household-level
  transactions over two years (102 weeks) from 2,500 frequent-shopper
  households at one anonymised retailer, plus product, demographic
  (801 households), campaign, coupon and display/mailer tables.
- **Official page:** https://www.dunnhumby.com/source-files/
  (https://www.dunnhumby.com/sourcefiles/ redirects there). The page presents
  the download behind a form ("Download 'The Complete Journey'").
- **File obtained from:** dunnhumby's own CDN asset linked by that page:
  https://downloads.ctfassets.net/psj0p18eh7z1/3e9OAF7F9ONT4pwJc1luEw/d56af8aabad51bdb9888aad0240bd105/dunnhumby_The-Complete-Journey.zip
  (134,716,463 bytes as listed in the page payload).
- **Download date:** 2026-12-30.
- **Kaggle mirror** (frtgnn/dunnhumby-the-complete-journey) was **not** used:
  no Kaggle credentials exist on this machine. No GitHub mirror was used.
- **Contents extracted to `data/raw/`:** transaction_data.csv (2,595,732 rows),
  product.csv (92,353), hh_demographic.csv (801), campaign_desc.csv (30),
  campaign_table.csv (7,208), coupon.csv (124,548), coupon_redempt.csv (2,318),
  causal_data.csv (36,786,524). The bundled User Guide PDF (© 2023 dunnhumby)
  is kept locally at `data/user-guide.pdf` for field definitions.
- **Terms / redistribution:** No redistribution licence was found on the
  Source Files page or in the User Guide ("© 2023 dunnhumby / All rights
  reserved"). **Assume redistribution is NOT allowed.** Therefore:
  - Raw CSVs stay local in `data/raw/`, excluded by `.gitignore`.
  - Raw files must never be committed to GitHub or put in any zip/share.
  - Only aggregate results, code, charts and documentation may be published.
  - Anyone reproducing this must download the data themselves from dunnhumby.
- **Labelling:** Independent case study on real anonymised data. Frequent
  shoppers only — findings do not generalise to all shoppers.
