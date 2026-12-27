from pathlib import Path
root=Path("GyanSagar/app/src/main/java/com/gyansagar/library")
vm=root/"ui/viewmodel/LibraryViewModel.kt"
s=vm.read_text()
anchor='    private val _currentFolderId = MutableStateFlow<String?>(null)'
if "private val _fileFormatFilter" not in s:
 s=s.replace(anchor,'    private val _fileFormatFilter = MutableStateFlow<String?>(null)\n    val fileFormatFilter: StateFlow<String?> = _fileFormatFilter.asStateFlow()\n    fun setFileFormatFilter(format: String?) { _fileFormatFilter.value = format }\n\n'+anchor,1)
 vm.write_text(s)
home=root/"ui/screens/HomeScreen.kt"
s=home.read_text()
if "val allBooks by vm.allBooks.collectAsState()" not in s:
 s=s.replace("    val totalCount by vm.totalCount.collectAsState()","    val totalCount by vm.totalCount.collectAsState()\n    val allBooks by vm.allBooks.collectAsState()",1)
needle='''  item {
      Card(
                    modifier = Modifier.fillMaxWidth().clickable { onOpenLibrary() },'''
insert='''            item {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text("Browse by Format", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        FormatFolderCard("PDF", allBooks.count { it.fileFormat.equals("PDF", true) }, Icons.Default.PictureAsPdf, Modifier.weight(1f)) { vm.setFileFormatFilter("PDF"); onOpenLibrary() }
                        FormatFolderCard("EPUB", allBooks.count { it.fileFormat.equals("EPUB", true) }, Icons.Default.MenuBook, Modifier.weight(1f)) { vm.setFileFormatFilter("EPUB"); onOpenLibrary() }
                        FormatFolderCard("TXT", allBooks.count { it.fileFormat.equals("TXT", true) }, Icons.Default.Description, Modifier.weight(1f)) { vm.setFileFormatFilter("TXT"); onOpenLibrary() }
                    }
                }
            }

            item {
      Card(
                    modifier = Modifier.fillMaxWidth().clickable { vm.setFileFormatFilter(null); onOpenLibrary() },'''
if "Browse by Format" not in s:
 if needle not in s: raise SystemExit("Home insertion anchor missing")
 s=s.replace(needle,insert,1)
anchor="@Composable\nprivate fun SectionRow("
component='''@Composable
private fun FormatFolderCard(title: String, count: Int, icon: androidx.compose.ui.graphics.vector.ImageVector, modifier: Modifier = Modifier, onClick: () -> Unit) {
    ElevatedCard(onClick = onClick, modifier = modifier) {
        Column(Modifier.fillMaxWidth().padding(vertical = 14.dp, horizontal = 6.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(5.dp)) {
            Icon(icon, contentDescription = null, tint = GoldAccent, modifier = Modifier.size(27.dp))
            Text(title, fontWeight = FontWeight.Bold, style = MaterialTheme.typography.labelLarge)
            Text("$count books", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

'''
if "private fun FormatFolderCard" not in s: s=s.replace(anchor,component+anchor,1)
home.write_text(s)
lib=root/"ui/screens/LibraryScreen.kt"
s=lib.read_text()
s=s.replace("    val query by vm.searchQuery.collectAsState()","    val query by vm.searchQuery.collectAsState()\n    val formatFilter by vm.fileFormatFilter.collectAsState()",1)
s=s.replace("    val booksToShow = if (query.isNotBlank()) searchResults else folderBooks","    val sourceBooks = if (query.isNotBlank()) searchResults else folderBooks\n    val booksToShow = sourceBooks.filter { formatFilter == null || it.fileFormat.equals(formatFilter, true) }",1)
s=s.replace('Text(currentFolder?.name ?: "My Library", fontWeight = FontWeight.Bold)','Text(currentFolder?.name ?: (formatFilter?.let { "$it Books" } ?: "My Library"), fontWeight = FontWeight.Bold)',1)
s=s.replace("if (query.isBlank() && subfolders.isNotEmpty()) {","if (query.isBlank() && formatFilter == null && subfolders.isNotEmpty()) {",1)
s=s.replace('if (booksToShow.isEmpty() && (query.isNotBlank() || subfolders.isEmpty())) {','if (booksToShow.isEmpty() && (query.isNotBlank() || formatFilter != null || subfolders.isEmpty())) {',1)
s=s.replace('if (query.isNotBlank()) "No matching books" else "Your library is waiting"','if (query.isNotBlank()) "No matching books" else if (formatFilter != null) "No ${formatFilter} books found" else "Your library is waiting"',1)
s=s.replace('if (query.isBlank()) items(subfolders, key = { "folder_${it.id}" }) { folder ->','if (query.isBlank() && formatFilter == null) items(subfolders, key = { "folder_${it.id}" }) { folder ->',1)
lib.write_text(s)
print("Format folders integrated.")
