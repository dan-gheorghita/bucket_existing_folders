# bucket_existing_folders.py

This Python script reorganizes company financial folders into digit-named bucket directories. Here's what it does:

**Purpose**  
Given a root folder (default `"Date financiare firma"`), it scans for subfolders named by company CUI (Romanian tax identification number), classifies each into a bucket based on the first or last 2 digits of the CUI, and consolidates the firm folders into those buckets.

**Key Logic**  
- **`--mode`** (`"first"` or `"last"`): Determines whether the bucket name uses `CUI[:2]` or `CUI[-2:]`.
- **Folder filtering**: Only directories with all-digit names are considered. It further distinguishes *firm folders* (which directly contain files matching `<CUI>_<year>.html`) from *bucket folders* (which only contain other folders).
- **Bucket placement**: Each firm folder is moved (or previewed) into a subdirectory of the root named by its bucket prefix.
- **2-digit CUI edge case**: When a firm folder's name is already 2 digits (matching its own bucket), it temporarily renames the source to avoid a name collision during the move.
- **`merge_move`**: If a bucket folder already exists, only files missing there are moved; existing files are left in source and counted as conflicts. Empty source directories are cleaned up.

**CLI Arguments**  
- `--root`: Override the root folder path.  
- `--mode`: Choose `"first"` or `"last"` bucket logic (default `"first"`).  
- `--dry-run`: Show what would be moved without actually moving anything.

**Output**  
A summary reporting how many firm folders were moved/skipped, and how many file conflicts occurred.