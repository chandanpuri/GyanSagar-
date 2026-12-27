from pathlib import Path

root = Path("GyanSagar/app/src/main/java/com/gyansagar/library/ui/screens")
library = root / "LibraryScreen.kt"
detail = root / "BookDetailScreen.kt"

s = library.read_text()
if "BookCoverImage(book.fileUri" not in s:
    needle = 'Icon(Icons.Default.MenuBook, contentDescription = null, tint = MaterialTheme.colorScheme.primary)'
    if needle not in s:
        raise SystemExit("LibraryScreen: book thumbnail insertion point not found")
    s = s.replace(needle, 'BookCoverImage(book.fileUri, Modifier.size(width = 58.dp, height = 78.dp))', 1)
    library.write_text(s)

s = detail.read_text()
if "BookCoverImage(currentBook.fileUri" not in s:
    needle = '            if (bookmarks.isNotEmpty()) {'
    insert = '''            BookCoverImage(
                fileUri = currentBook.fileUri,
                modifier = Modifier.fillMaxWidth().heightIn(max = 520.dp),
                large = true
            )

'''
    if needle not in s:
        raise SystemExit("BookDetailScreen: full-size cover insertion point not found")
    s = s.replace(needle, insert + needle, 1)
    detail.write_text(s)
