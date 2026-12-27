from pathlib import Path
root = Path('GyanSagar/app/src/main')
repo = root/'java/com/gyansagar/library/data/repository/BookRepository.kt'
s = repo.read_text()
if 'suspend fun scanAllStorage()' not in s:
    s = s.replace('import java.security.MessageDigest\\n', 'import java.security.MessageDigest\\nimport java.io.File\\nimport android.os.Environment\\n')
    anchor = '    suspend fun scanFolderTree(treeUri: Uri): Int = withContext(Dispatchers.IO) {'
    method = '''    /** Scans shared storage without moving or modifying original files. */
    suspend fun scanAllStorage(): Int = withContext(Dispatchers.IO) {
        var imported = 0
        val root = Environment.getExternalStorageDirectory()
        if (!root.exists() || !root.canRead()) return@withContext 0
        val visited = HashSet<String>()
        fun visit(folder: File) {
            val canonical = runCatching { folder.canonicalPath }.getOrNull() ?: return
            if (!visited.add(canonical)) return
            val children = folder.listFiles() ?: return
            for (file in children) {
                if (file.isDirectory) {
                    if (file.name.equals("Android", true)) {
                        file.listFiles()?.filter { it.name !in setOf("data", "obb") }?.forEach { visit(it) }
                    } else if (!file.name.startsWith(".")) visit(file)
                } else if (file.isFile && file.extension.lowercase() in setOf("pdf", "epub", "txt")) {
                    if (importBookFromUri(Uri.fromFile(file)) is ImportResult.Success) imported++
                }
            }
        }
        visit(root)
        imported
    }

'''
    if anchor not in s: raise SystemExit('scanFolderTree anchor missing')
    s = s.replace(anchor, method + anchor, 1)
old = '''    private fun getFileMetadata(uri: Uri): Pair<String, Long> {
        var name = "Imported Book.pdf"'''
new = '''    private fun getFileMetadata(uri: Uri): Pair<String, Long> {
        if (uri.scheme == "file") {
            val file = File(uri.path ?: return "Imported Book.pdf" to 0L)
            return file.name to file.length()
        }
        var name = "Imported Book.pdf"'''
if old in s: s = s.replace(old, new, 1)
repo.write_text(s)

vm = root/'java/com/gyansagar/library/ui/viewmodel/LibraryViewModel.kt'
s = vm.read_text()
if 'fun scanAllStorage()' not in s:
    anchor = '    fun scanStorageFolder(uri: Uri) = viewModelScope.launch {'
    method = '''    fun scanAllStorage() = viewModelScope.launch {
        _statusMessage.emit("Searching shared storage for PDF, EPUB and TXT books…")
        val count = repo.scanAllStorage()
        _statusMessage.emit("Automatic scan complete: $count new book(s) added.")
    }

'''
    if anchor not in s: raise SystemExit('ViewModel scan anchor missing')
    s = s.replace(anchor, method + anchor, 1)
vm.write_text(s)

manifest = root/'AndroidManifest.xml'
s = manifest.read_text()
if 'MANAGE_EXTERNAL_STORAGE' not in s:
    s = s.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">', '''<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.MANAGE_EXTERNAL_STORAGE" />
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />''', 1)
manifest.write_text(s)

main = root/'java/com/gyansagar/library/MainActivity.kt'
s = main.read_text()
for imp in ['import android.os.Build', 'import android.os.Environment', 'import android.provider.Settings']:
    if imp not in s: s = s.replace('import android.os.Bundle', 'import android.os.Bundle\\n' + imp, 1)
if 'private var autoScanOnResume' not in s:
    s = s.replace('class MainActivity : ComponentActivity() {', '''class MainActivity : ComponentActivity() {
    private var autoScanOnResume: (() -> Unit)? = null
    override fun onResume() {
        super.onResume()
        autoScanOnResume?.invoke()
    }
''', 1)
if 'var showStorageAccessDialog' not in s:
    anchor = '            val snackbarHostState = remember { SnackbarHostState() }\\n'
    block = '''            val snackbarHostState = remember { SnackbarHostState() }
            var showStorageAccessDialog by remember { mutableStateOf(false) }

            DisposableEffect(vm) {
                autoScanOnResume = {
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R && Environment.isExternalStorageManager()) vm.scanAllStorage()
                }
                onDispose { autoScanOnResume = null }
            }
            LaunchedEffect(Unit) {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                    if (Environment.isExternalStorageManager()) vm.scanAllStorage()
                    else showStorageAccessDialog = true
                } else vm.scanAllStorage()
            }
            if (showStorageAccessDialog) {
                AlertDialog(
                    onDismissRequest = { showStorageAccessDialog = false },
                    title = { Text("Enable automatic book scanning") },
                    text = { Text("Allow Gyan Sagar to scan shared storage for PDF, EPUB and TXT files. It only reads and lists books; it will not move or delete files.") },
                    confirmButton = {
                        TextButton(onClick = {
                            showStorageAccessDialog = false
                            val intent = Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION, Uri.parse("package:$packageName"))
                            runCatching { startActivity(intent) }.onFailure { startActivity(Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)) }
                        }) { Text("Grant access") }
                    },
                    dismissButton = { TextButton(onClick = { showStorageAccessDialog = false }) { Text("Not now") } }
                )
            }
'''
    if anchor not in s: raise SystemExit('MainActivity snackbar anchor missing')
    s = s.replace(anchor, block, 1)
main.write_text(s)
print('Automatic storage scanner patch applied.')
