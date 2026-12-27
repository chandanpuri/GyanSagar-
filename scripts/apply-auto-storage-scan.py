from pathlib import Path

root = Path("GyanSagar/app/src/main")
repo = root / "java/com/gyansagar/library/data/repository/BookRepository.kt"

def add_import(source, line):
    if line not in source:
        source = source.replace("\nimport ", "\n" + line + "\nimport ", 1)
    return source

s = repo.read_text()
s = add_import(s, "import android.os.Environment")
s = add_import(s, "import java.io.File")

if "suspend fun scanAllStorage(): Int" not in s:
    anchor = "    suspend fun scanFolderTree(treeUri: Uri): Int = withContext(Dispatchers.IO) {"
    method = """    /** Finds supported books in shared storage without moving or deleting originals. */
    suspend fun scanAllStorage(): Int = withContext(Dispatchers.IO) {
        val roots = linkedSetOf<File>()
        roots.add(Environment.getExternalStorageDirectory())
        context.getExternalFilesDirs(null).filterNotNull().forEach { appDir ->
            var storageRoot: File? = appDir
            repeat(4) { storageRoot = storageRoot?.parentFile }
            storageRoot?.let { roots.add(it) }
        }
        val visited = HashSet<String>()
        var imported = 0
        suspend fun visit(entry: File) {
            val canonical = runCatching { entry.canonicalPath }.getOrNull() ?: return
            if (!visited.add(canonical) || !entry.exists() || !entry.canRead()) return
            if (entry.isDirectory) {
                if (entry.name.startsWith(".")) return
                val children = entry.listFiles() ?: return
                if (entry.name.equals("Android", true)) {
                    children.filterNot { it.name.equals("data", true) || it.name.equals("obb", true) }
                        .forEach { visit(it) }
                } else children.forEach { visit(it) }
            } else if (entry.isFile && entry.extension.lowercase() in setOf("pdf", "epub", "txt")) {
                if (importBookFromUri(Uri.fromFile(entry)) is ImportResult.Success) imported++
            }
        }
        roots.forEach { visit(it) }
        imported
    }

"""
    if anchor not in s:
        raise SystemExit("BookRepository scanFolderTree anchor missing")
    s = s.replace(anchor, method + anchor, 1)

old = """    private fun getFileMetadata(uri: Uri): Pair<String, Long> {
        var name = "Imported Book.pdf"
"""
new = """    private fun getFileMetadata(uri: Uri): Pair<String, Long> {
        if (uri.scheme == "file") {
            val file = File(uri.path ?: return "Imported Book.pdf" to 0L)
            return file.name to file.length()
        }
        var name = "Imported Book.pdf"
"""
if old in s:
    s = s.replace(old, new, 1)
elif 'if (uri.scheme == "file")' not in s:
    raise SystemExit("Could not safely patch file URI metadata")
repo.write_text(s)

vm = root / "java/com/gyansagar/library/ui/viewmodel/LibraryViewModel.kt"
s = vm.read_text()
if "fun scanAllStorage()" not in s:
    anchor = "    fun scanStorageFolder(uri: Uri) = viewModelScope.launch {"
    method = """    fun scanAllStorage() = viewModelScope.launch {
        _statusMessage.emit("Scanning phone storage for PDF, EPUB and TXT books…")
        val count = repo.scanAllStorage()
        _statusMessage.emit("Automatic scan complete: $count new book(s) added.")
    }

"""
    if anchor not in s:
        raise SystemExit("LibraryViewModel scanStorageFolder anchor missing")
    s = s.replace(anchor, method + anchor, 1)
vm.write_text(s)

manifest = root / "AndroidManifest.xml"
s = manifest.read_text()
if "android.permission.MANAGE_EXTERNAL_STORAGE" not in s:
    s = s.replace(
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <uses-permission android:name="android.permission.MANAGE_EXTERNAL_STORAGE" />\n'
        '    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />',
        1
    )
manifest.write_text(s)

main = root / "java/com/gyansagar/library/MainActivity.kt"
s = main.read_text()
for imp in ["import android.os.Build", "import android.os.Environment", "import android.provider.Settings"]:
    if imp not in s:
        s = s.replace("import android.os.Bundle", "import android.os.Bundle\n" + imp, 1)

if "private var autoScanOnResume" not in s:
    s = s.replace(
        "class MainActivity : ComponentActivity() {",
        """class MainActivity : ComponentActivity() {
    private var autoScanOnResume: (() -> Unit)? = null
    override fun onResume() {
        super.onResume()
        autoScanOnResume?.invoke()
    }
""",
        1
    )

if "var showStorageAccessDialog" not in s:
    anchor = "            val snackbarHostState = remember { SnackbarHostState() }"
    block = """            val snackbarHostState = remember { SnackbarHostState() }
            var showStorageAccessDialog by remember { mutableStateOf(false) }
            val scanPrefs = remember { getSharedPreferences("automatic_scan", MODE_PRIVATE) }

            DisposableEffect(vm) {
                autoScanOnResume = {
                    val allowed = Build.VERSION.SDK_INT < Build.VERSION_CODES.R ||
                        Environment.isExternalStorageManager()
                    val lastScan = scanPrefs.getLong("last_scan_ms", 0L)
                    if (allowed && System.currentTimeMillis() - lastScan > 15 * 60 * 1000L) {
                        scanPrefs.edit().putLong("last_scan_ms", System.currentTimeMillis()).apply()
                        vm.scanAllStorage()
                    }
                }
                onDispose { autoScanOnResume = null }
            }

            LaunchedEffect(Unit) {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                    if (Environment.isExternalStorageManager()) {
                        val lastScan = scanPrefs.getLong("last_scan_ms", 0L)
                        if (System.currentTimeMillis() - lastScan > 15 * 60 * 1000L) {
                            scanPrefs.edit().putLong("last_scan_ms", System.currentTimeMillis()).apply()
                            vm.scanAllStorage()
                        }
                    } else showStorageAccessDialog = true
                } else vm.scanAllStorage()
            }

            if (showStorageAccessDialog) {
                AlertDialog(
                    onDismissRequest = { showStorageAccessDialog = false },
                    title = { Text("Enable automatic book scanning") },
                    text = { Text("Allow Gyan Sagar to scan shared phone storage for PDF, EPUB and TXT files. The app only reads and lists books; it will not move or delete your files.") },
                    confirmButton = {
                        TextButton(onClick = {
                            showStorageAccessDialog = false
                            val intent = Intent(
                                Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                                Uri.parse("package:$packageName")
                            )
                            runCatching { startActivity(intent) }.onFailure {
                                startActivity(Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION))
                            }
                        }) { Text("Allow access") }
                    },
                    dismissButton = {
                        TextButton(onClick = { showStorageAccessDialog = false }) { Text("Not now") }
                    }
                )
            }
"""
    if anchor not in s:
        raise SystemExit("MainActivity snackbarHostState anchor missing")
    s = s.replace(anchor, block, 1)
main.write_text(s)
print("Automatic shared-storage scanner integrated.")
