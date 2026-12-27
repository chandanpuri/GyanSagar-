from pathlib import Path
import shutil
root = Path('GyanSagar')
shutil.copyfile(Path('scripts/EpubResolver.kt'), root/'app/src/main/java/com/gyansagar/library/data/EpubResolver.kt')
def patch(rel, old, new, label):
    p = root/rel
    s = p.read_text()
    if new in s: return
    if old not in s: raise SystemExit(f'EPUB patch could not find expected code: {label}')
    p.write_text(s.replace(old, new, 1))
patch('app/build.gradle.kts','    implementation("androidx.documentfile:documentfile:1.0.1")\n','    implementation("androidx.documentfile:documentfile:1.0.1")\n    implementation("org.jsoup:jsoup:1.18.3")\n','Jsoup dependency')
patch('app/src/main/java/com/gyansagar/library/data/repository/BookRepository.kt','package com.gyansagar.library.data.repository\n','package com.gyansagar.library.data.repository\n\nimport com.gyansagar.library.data.EpubResolver\n','repository import')
patch('app/src/main/java/com/gyansagar/library/data/repository/BookRepository.kt','''                    "PDF" -> "PDF"
                    "TXT" -> "TXT"
                    else -> return@withContext ImportResult.Error(
                        "Unsupported format (.$extension). Currently supported: PDF and TXT."
                    )''','''                    "PDF" -> "PDF"
                    "TXT" -> "TXT"
                    "EPUB" -> "EPUB"
                    else -> return@withContext ImportResult.Error(
                        "Unsupported format (.$extension). Currently supported: PDF, TXT and EPUB."
                    )''','supported formats')
patch('app/src/main/java/com/gyansagar/library/data/repository/BookRepository.kt','''                val cleanTitle = displayName.substringBeforeLast('.').ifBlank { "Untitled Book" }
                val book = BookEntity(''','''                val epubTitle = if (format == "EPUB") runCatching { EpubResolver.load(context, uri).title }.getOrNull() else null
                val cleanTitle = (epubTitle ?: displayName.substringBeforeLast('.')).ifBlank { "Untitled Book" }
                val book = BookEntity(''','EPUB metadata title')
patch('app/src/main/java/com/gyansagar/library/data/repository/BookRepository.kt','if (ext == "pdf" || ext == "txt") {','if (ext == "pdf" || ext == "txt" || ext == "epub") {','folder scan')
patch('app/src/main/java/com/gyansagar/library/ui/screens/BookCoverImage.kt','import com.gyansagar.library.data.OriginalCoverResolver','import com.gyansagar.library.data.EpubResolver\nimport com.gyansagar.library.data.OriginalCoverResolver','cover resolver import')
patch('app/src/main/java/com/gyansagar/library/ui/screens/BookCoverImage.kt','    fileUri: String,\n    modifier: Modifier = Modifier,','    fileUri: String,\n    fileFormat: String,\n    modifier: Modifier = Modifier,','cover format argument')
patch('app/src/main/java/com/gyansagar/library/ui/screens/BookCoverImage.kt','produceState<Bitmap?>(initialValue = null, fileUri)','produceState<Bitmap?>(initialValue = null, fileUri, fileFormat)','cover key')
patch('app/src/main/java/com/gyansagar/library/ui/screens/BookCoverImage.kt','OriginalCoverResolver.fromPdf(context, Uri.parse(fileUri), if (large) 1600 else 480)','if (fileFormat.equals("EPUB", true)) EpubResolver.load(context, Uri.parse(fileUri)).cover\n                else OriginalCoverResolver.fromPdf(context, Uri.parse(fileUri), if (large) 1600 else 480)','EPUB cover')
for rel, old, new, label in [
('app/src/main/java/com/gyansagar/library/ui/screens/BookDetailScreen.kt','fileUri = currentBook.fileUri,','fileUri = currentBook.fileUri,\n                fileFormat = currentBook.fileFormat,','detail cover'),
('app/src/main/java/com/gyansagar/library/ui/screens/HomeScreen.kt','fileUri = book.fileUri,','fileUri = book.fileUri,\n                                fileFormat = book.fileFormat,','home cover'),
('app/src/main/java/com/gyansagar/library/ui/screens/LibraryScreen.kt','fileUri = book.fileUri,','fileUri = book.fileUri,\n        fileFormat = book.fileFormat,','library cover')]: patch(rel,old,new,label)
patch('app/src/main/java/com/gyansagar/library/ui/screens/ReaderScreen.kt','import com.gyansagar.library.ui.theme.NavyDeep','import com.gyansagar.library.data.EpubResolver\nimport com.gyansagar.library.ui.theme.NavyDeep','reader resolver import')
patch('app/src/main/java/com/gyansagar/library/ui/screens/ReaderScreen.kt','import kotlin.math.min','import kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext\nimport kotlin.math.min','reader coroutine imports')
patch('app/src/main/java/com/gyansagar/library/ui/screens/ReaderScreen.kt','    val isPdf = currentBook.fileFormat.equals("PDF", true)','    val isPdf = currentBook.fileFormat.equals("PDF", true)\n    val isEpub = currentBook.fileFormat.equals("EPUB", true)','reader flag')
patch('app/src/main/java/com/gyansagar/library/ui/screens/ReaderScreen.kt','} else if (currentBook.fileFormat == "TXT") {','} else if (currentBook.fileFormat == "TXT" || isEpub) {','font controls')
old='''            } else {
                var txtContent by remember(currentBook.fileUri) { mutableStateOf("") }
                LaunchedEffect(currentBook.fileUri) {
                    runCatching {
                        context.contentResolver.openInputStream(Uri.parse(currentBook.fileUri))?.use {
                            txtContent = it.bufferedReader(Charsets.UTF_8).readText()
                        } ?: error("File not accessible.")
                    }.onFailure { errorMsg = it.localizedMessage ?: "Failed to open TXT file." }
                }
                CompositionLocalProvider(LocalLayoutDirection provides if (isRtl) LayoutDirection.Rtl else LayoutDirection.Ltr) {
                    Text(
                        txtContent, color = textColor, fontSize = fontSizeSp.sp,
                        lineHeight = (fontSizeSp * 1.5f).sp,
                        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)
                    )
                }
            }'''
new='''            } else {
                var txtContent by remember(currentBook.fileUri) { mutableStateOf("") }
                LaunchedEffect(currentBook.fileUri, currentBook.fileFormat) {
                    errorMsg = null
                    runCatching {
                        if (isEpub) {
                            txtContent = withContext(Dispatchers.IO) { EpubResolver.load(context, Uri.parse(currentBook.fileUri)).text }
                        } else {
                            context.contentResolver.openInputStream(Uri.parse(currentBook.fileUri))?.use {
                                txtContent = it.bufferedReader(Charsets.UTF_8).readText()
                            } ?: error("File not accessible.")
                        }
                    }.onFailure { errorMsg = it.localizedMessage ?: "Failed to open book." }
                }
                CompositionLocalProvider(LocalLayoutDirection provides if (isRtl) LayoutDirection.Rtl else LayoutDirection.Ltr) {
                    Text(txtContent, color = textColor, fontSize = fontSizeSp.sp,
                        lineHeight = (fontSizeSp * 1.5f).sp,
                        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp))
                }
            }'''
patch('app/src/main/java/com/gyansagar/library/ui/screens/ReaderScreen.kt',old,new,'reader body')
patch('app/src/main/java/com/gyansagar/library/data/local/Entities.kt','val fileFormat: String, // "PDF" or "TXT"','val fileFormat: String, // "PDF", "TXT" or "EPUB"','entity format comment')
for rel,old,new in [
('app/src/main/java/com/gyansagar/library/ui/screens/HomeScreen.kt','PDF or TXT','PDF, TXT or EPUB'),
('app/src/main/java/com/gyansagar/library/ui/screens/LibraryScreen.kt','PDF or text','PDF, text or EPUB'),
('app/src/main/java/com/gyansagar/library/ui/viewmodel/LibraryViewModel.kt','PDF and TXT documents','PDF, TXT and EPUB documents')]:
    p=root/rel; p.write_text(p.read_text().replace(old,new))

picker = root/'app/src/main/java/com/gyansagar/library/MainActivity.kt'
picker_text = picker.read_text().replace(
    'arrayOf("application/pdf", "text/plain")',
    'arrayOf("application/pdf", "text/plain", "application/epub+zip")'
)
picker.write_text(picker_text)

print('EPUB support patch applied')
