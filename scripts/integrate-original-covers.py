from pathlib import Path
import re

root = Path("GyanSagar/app/src/main/java/com/gyansagar/library/ui/screens")
library = root / "LibraryScreen.kt"
detail = root / "BookDetailScreen.kt"
home = root / "HomeScreen.kt"

# Replace the decorative title/author artwork with the actual first page of PDFs.
s = library.read_text()
pattern = re.compile(r'@Composable\s+private fun BookCover\(book: BookEntity, modifier: Modifier = Modifier\) \{.*?\n\}\n\n@Composable\nprivate fun BookGridCard', re.S)
replacement = '''@Composable
private fun BookCover(book: BookEntity, modifier: Modifier = Modifier) {
    BookCoverImage(
        fileUri = book.fileUri,
        modifier = modifier.clip(RoundedCornerShape(12.dp))
    )
}

@Composable
private fun BookGridCard'''
s, count = pattern.subn(replacement, s, count=1)
if count != 1:
    raise SystemExit("Could not replace generated library covers; refusing to build with fake covers.")
library.write_text(s)

# Remove the old duplicated PDF-rendering block and show one consistent large cover.
s = detail.read_text()
start = s.find("            var coverBitmap by remember(currentBook.id)")
end = s.find("            if (bookmarks.isNotEmpty()) {", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate the duplicate book-detail cover block.")
cover = '''            Text("Book Cover", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
            BookCoverImage(
                fileUri = currentBook.fileUri,
                modifier = Modifier.fillMaxWidth().heightIn(min = 260.dp, max = 520.dp),
                large = true
            )

'''
s = s[:start] + cover + s[end:]
detail.write_text(s)

# Show real PDF previews on Home cards as well.
s = home.read_text()
old_card = '''                    ElevatedCard(
                        modifier = Modifier.width(148.dp).clickable { onBookClick(book.id) }
                    ) {
                        Column(modifier = Modifier.padding(12.dp)) {
                            Text(book.fileFormat, color = GoldAccent, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
                            Spacer(Modifier.height(4.dp))
                            Text(book.title, maxLines = 2, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
                            Spacer(Modifier.height(2.dp))
                            Text(book.author, maxLines = 1, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.labelSmall)
                        }
                    }'''
new_card = '''                    ElevatedCard(
                        modifier = Modifier.width(148.dp).clickable { onBookClick(book.id) }
                    ) {
                        Column(modifier = Modifier.padding(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            BookCoverImage(
                                fileUri = book.fileUri,
                                modifier = Modifier.fillMaxWidth().height(154.dp)
                            )
                            Text(book.title, maxLines = 2, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
                            Text(book.author, maxLines = 1, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.labelSmall)
                        }
                    }'''
if old_card not in s:
    raise SystemExit("Could not locate HomeScreen book card to add genuine cover previews.")
s = s.replace(old_card, new_card, 1)
home.write_text(s)

print("Integrated genuine PDF first-page covers in Home, Library and Book Details.")
