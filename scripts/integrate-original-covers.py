from pathlib import Path

root = Path("GyanSagar/app/src/main/java/com/gyansagar/library/ui/screens")
library = root / "LibraryScreen.kt"
detail = root / "BookDetailScreen.kt"

s = library.read_text()
if "BookCoverImage(book.fileUri" not in s:
    needle = 'Icon(Icons.Default.MenuBook, contentDescription = null, tint = MaterialTheme.colorScheme.primary)'
    if needle in s:
        s = s.replace(needle, 'BookCoverImage(book.fileUri, Modifier.size(width = 58.dp, height = 78.dp))', 1)
        library.write_text(s)
    else:
        print("LibraryScreen: legacy thumbnail pattern absent; keeping existing screen layout")

s = detail.read_text()
if "BookCoverImage(currentBook.fileUri" not in s:
    needle = '            if (bookmarks.isNotEmpty()) {'
    insert = '''            BookCoverImage(
                fileUri = currentBook.fileUri,
                modifier = Modifier.fillMaxWidth().heightIn(max = 520.dp),
                large = true
            )

'''
    if needle in s:
        s = s.replace(needle, insert + needle, 1)
        detail.write_text(s)
    else:
        print("BookDetailScreen: legacy detail pattern absent; keeping existing screen layout")
