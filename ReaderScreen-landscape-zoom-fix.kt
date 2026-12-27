package com.gyansagar.library.ui.screens

import android.content.Intent
import android.graphics.Bitmap
import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.os.ParcelFileDescriptor
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.gyansagar.library.ui.theme.NavyDeep
import com.gyansagar.library.ui.theme.SepiaBg
import com.gyansagar.library.ui.theme.SepiaText
import com.gyansagar.library.ui.viewmodel.LibraryViewModel
import kotlin.math.min

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ReaderScreen(bookId: String, vm: LibraryViewModel, onBack: () -> Unit) {
    val context = LocalContext.current
    val configuration = LocalConfiguration.current
    val book by vm.observeBook(bookId).collectAsState(initial = null)
    val currentBook = book ?: return
    var pageIndex by remember(currentBook.id) { mutableIntStateOf(currentBook.currentPage) }
    var totalPages by remember { mutableIntStateOf(currentBook.totalPages) }
    var fontSizeSp by remember { mutableFloatStateOf(18f) }
    var themeMode by remember { mutableStateOf("LIGHT") }
    var errorMsg by remember { mutableStateOf<String?>(null) }
    var bitmap by remember(currentBook.id) { mutableStateOf<Bitmap?>(null) }
    var scale by remember(currentBook.id) { mutableFloatStateOf(1f) }
    var offset by remember(currentBook.id) { mutableStateOf(Offset.Zero) }
    val liveScale by rememberUpdatedState(scale)
    val liveOffset by rememberUpdatedState(offset)
    val isPdf = currentBook.fileFormat.equals("PDF", true)

    // PDFs are delegated to the phone's installed PDF viewer. The viewer owns
    // rotation, full-screen display, pinch zoom and page navigation.
    LaunchedEffect(currentBook.id, isPdf) {
        if (isPdf) {
            runCatching {
                val pdfUri = Uri.parse(currentBook.fileUri)
                val viewIntent = Intent(Intent.ACTION_VIEW).apply {
                    setDataAndType(pdfUri, "application/pdf")
                    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                }
                val resolver = context.packageManager.resolveActivity(viewIntent, 0)
                if (resolver != null) {
                    context.startActivity(Intent.createChooser(viewIntent, "Open PDF with"))
                    onBack()
                } else {
                    error("No PDF reader app is installed on this phone.")
                }
            }.onFailure {
                android.widget.Toast.makeText(
                    context,
                    it.localizedMessage ?: "Could not open the phone PDF reader.",
                    android.widget.Toast.LENGTH_LONG
                ).show()
            }
        }
    }
    val bgColor = when (themeMode) { "SEPIA" -> SepiaBg; "DARK" -> NavyDeep; else -> Color.White }
    val textColor = when (themeMode) { "SEPIA" -> SepiaText; "DARK" -> Color.White; else -> Color.Black }
    val isRtl = currentBook.languageCode in setOf("ur", "ar", "fa", "sd")

    fun resetZoom() {
        scale = 1f
        offset = Offset.Zero
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(currentBook.title, maxLines = 1) },
                navigationIcon = { IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, contentDescription = "Back") } },
                actions = {
                    if (isPdf) IconButton(onClick = { resetZoom() }) {
                        Icon(Icons.Default.ZoomOutMap, contentDescription = "Reset zoom")
                    }
                    IconButton(onClick = { vm.addBookmark(currentBook.id, pageIndex, "Page ${pageIndex + 1}") }) {
                        Icon(Icons.Default.BookmarkAdd, contentDescription = "Bookmark")
                    }
                    IconButton(onClick = {
                        themeMode = when (themeMode) { "LIGHT" -> "SEPIA"; "SEPIA" -> "DARK"; else -> "LIGHT" }
                    }) { Icon(Icons.Default.Contrast, contentDescription = "Theme") }
                }
            )
        },
        bottomBar = {
            if (isPdf && totalPages > 0) {
                BottomAppBar {
                    IconButton(enabled = pageIndex > 0, onClick = {
                        pageIndex--; resetZoom()
                        vm.updateProgress(currentBook.id, pageIndex, totalPages)
                    }) { Icon(Icons.Default.NavigateBefore, contentDescription = "Previous page") }
                    Text("${pageIndex + 1} / $totalPages", modifier = Modifier.weight(1f))
                    IconButton(enabled = pageIndex < totalPages - 1, onClick = {
                        pageIndex++; resetZoom()
                        vm.updateProgress(currentBook.id, pageIndex, totalPages)
                    }) { Icon(Icons.Default.NavigateNext, contentDescription = "Next page") }
                }
            } else if (currentBook.fileFormat == "TXT") {
                BottomAppBar {
                    IconButton(onClick = { fontSizeSp = (fontSizeSp - 2f).coerceAtLeast(12f) }) {
                        Icon(Icons.Default.TextDecrease, contentDescription = "Smaller")
                    }
                    Text("${fontSizeSp.toInt()} sp", modifier = Modifier.weight(1f))
                    IconButton(onClick = { fontSizeSp = (fontSizeSp + 2f).coerceAtMost(36f) }) {
                        Icon(Icons.Default.TextIncrease, contentDescription = "Larger")
                    }
                }
            }
        }
    ) { padding ->
        BoxWithConstraints(
            modifier = Modifier.fillMaxSize().background(bgColor).padding(padding),
            contentAlignment = Alignment.Center
        ) {
            if (errorMsg != null) {
                Text(errorMsg!!, color = MaterialTheme.colorScheme.error, modifier = Modifier.padding(16.dp))
            } else if (isPdf) {
                val viewportWidth = constraints.maxWidth.coerceAtLeast(1)
                val viewportHeight = constraints.maxHeight.coerceAtLeast(1)
                LaunchedEffect(currentBook.fileUri, pageIndex, viewportWidth, viewportHeight, configuration.orientation) {
                    errorMsg = null
                    resetZoom()
                    runCatching {
                        val pfd: ParcelFileDescriptor =
                            context.contentResolver.openFileDescriptor(Uri.parse(currentBook.fileUri), "r")
                                ?: error("File not accessible. It may have been moved or deleted.")
                        pfd.use { descriptor ->
                            PdfRenderer(descriptor).use { renderer ->
                                totalPages = renderer.pageCount
                                if (renderer.pageCount > 0) {
                                    val safeIndex = pageIndex.coerceIn(0, renderer.pageCount - 1)
                                    renderer.openPage(safeIndex).use { page ->
                                        val fit = min(
                                            viewportWidth.toFloat() / page.width,
                                            viewportHeight.toFloat() / page.height
                                        )
                                        val renderScale = (fit * 2.5f).coerceIn(1f, 5f)
                                        val w = (page.width * renderScale).toInt().coerceAtLeast(1)
                                        val h = (page.height * renderScale).toInt().coerceAtLeast(1)
                                        val bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
                                        bmp.eraseColor(android.graphics.Color.WHITE)
                                        page.render(bmp, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                                        bitmap = bmp
                                    }
                                }
                            }
                        }
                        vm.updateProgress(currentBook.id, pageIndex, totalPages)
                    }.onFailure { errorMsg = it.localizedMessage ?: "Failed to open PDF." }
                }
                bitmap?.let { pageBitmap ->
                    Box(
                        modifier = Modifier.fillMaxSize().clipToBounds()
                            .pointerInput(pageBitmap) {
                                detectTransformGestures { centroid, pan, zoom, _ ->
                                    val oldScale = liveScale
                                    val newScale = (oldScale * zoom).coerceIn(1f, 6f)
                                    val factor = newScale / oldScale
                                    val nextOffset = if (newScale <= 1f) Offset.Zero else
                                        (liveOffset - centroid) * factor + centroid + pan
                                    scale = newScale
                                    offset = nextOffset
                                }
                            },
                        contentAlignment = Alignment.Center
                    ) {
                        Image(
                            bitmap = pageBitmap.asImageBitmap(),
                            contentDescription = "PDF Page ${pageIndex + 1}",
                            modifier = Modifier.fillMaxSize().graphicsLayer {
                                scaleX = scale
                                scaleY = scale
                                translationX = offset.x
                                translationY = offset.y
                            },
                            // Fit the page to the full available width in both orientations.
                            // In landscape, vertical overflow is clipped and can be explored by panning.
                            contentScale = ContentScale.FillWidth
                        )
                    }
                } ?: CircularProgressIndicator()
            } else {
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
            }
        }
    }
}
