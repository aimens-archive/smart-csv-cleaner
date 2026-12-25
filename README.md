# Smart CSV Cleaner

I made this tool to clean up CSV files before opening them in Excel. You can review repeated rows, fix dates and see what changed before saving a new file. It runs locally in your browser, so you don’t need to upload your data or install anything.

**[Open Smart CSV Cleaner](https://aimens-archive.github.io/smart-csv-cleaner/)** · [View browser tests](https://github.com/aimens-archive/smart-csv-cleaner/actions/workflows/browser.yml)

![Reviewing sample orders and checking dates before export](screenshots/review.png)

## Work offline

[Download Smart CSV Cleaner](https://raw.githubusercontent.com/aimens-archive/smart-csv-cleaner/main/index.html) and open the HTML file in your browser. If you see the source code, press Ctrl+S and save it as `Smart-CSV-Cleaner.html`.

![Drop a CSV file or try sample data](screenshots/import.png)

## Try it with sample data

1. Click **Try sample data** to load seven sample records, including one blank row and one repeated order.
2. Under **Date column**, select **Order Date**. The cleaner converts `22/01/2025` to `2025-01-22`. It leaves `03/04/2025` alone because it could mean March 4 or April 3.
3. Choose **Changed or removed** to review the edits. Click a green cell to see its original value.
4. If the repeated order was a mistake, select **Remove duplicate rows**. With the blank row and the duplicate removed, you’ll have five rows left.

## What happens to your data?

By default, the cleaner trims spaces and removes empty rows. You can turn either option off. It keeps repeated rows unless you choose to remove them. It compares every column after cleaning and keeps the first matching row.

The cleaner gives blank or repeated headers unique names. If a row has fewer fields than the widest row, it adds empty cells on the right. Check that the values line up before saving. The cleaner blocks exports if it finds broken quotes.

You can convert one date column at a time. Choose **Day first** or **Month first** only if you know which format the file uses. Invalid dates stay as written. You can also clear common missing values like `N/A`, `NULL` and `NaN` if they have no meaning in your data.

## Which file should I save?

| Format | When to use it |
| --- | --- |
| CSV | Use this for another data tool. The file uses commas, UTF-8 with a BOM and CRLF line endings. |
| Excel (.xlsx) | Open a workbook with a frozen header and column filters. Cells are stored as text to preserve IDs like `0001`. Convert numeric columns in Excel before doing calculations. |
| Excel XML | Choose this if your workflow requires the older SpreadsheetML 2003 format. |
| Audit report | Use this JSON file to check the rules, counts, column names and affected record numbers. It counts duplicates and unresolved dates before removing rows. |

Search only filters the preview. All spreadsheet exports include every row you keep. The original file stays untouched.

CSV formula protection adds an apostrophe to values that look like formulas. This changes the exported text and may not catch every formula a spreadsheet can interpret. Review files from unfamiliar sources before opening them. Keep reports private if the column names contain sensitive information.

## File limits

The cleaner accepts up to 8 MiB, 65,000 records including the header, 256 columns and 500,000 cells per file. Large files may slow down your browser. Closing the tab clears your session.

Check the detected separator before you start. You can select a comma, tab, pipe or semicolon manually. The cleaner reads UTF-8 with or without a byte order mark and UTF-16 with one. If UTF-8 decoding fails, it tries Windows-1252.

## Run the browser tests

You only need Python 3.10 or later if you want to run the tests. From this folder, run the following commands.

```sh
python -m pip install playwright openpyxl
python -m playwright install chromium
python test_cleaner.py
```

The test exercises file import, invalid quoting, duplicate detection, date handling, search and all four downloads. It also saves screenshots of the import screen and sample data preview in `screenshots/`.

## Report a bug

[Open an issue](https://github.com/aimens-archive/smart-csv-cleaner/issues/new) with a small fictional example, your expected output and your browser version. Please leave private data out of reports.

## License

[MIT](LICENSE)
