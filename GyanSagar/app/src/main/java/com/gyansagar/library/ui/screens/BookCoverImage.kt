package com.gyansagar.library.ui.screens

import android.graphics.Bitmap
import android.net.Uri
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.MenuBook
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.gyansagar.library.data.OriginalCoverResolver
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

@Composable
fun BookCoverImage(
    fileUri: String,
    modifier: Modifier = Modifier,
    large: Boolean = false
) {
    val context = LocalContext.current
    val bitmap by produceState<Bitmap?>(initialValue = null, fileUri) {
        value = withContext(Dispatchers.IO) {
            runCatching {
                OriginalCoverResolver.fromPdf(context, Uri.parse(fileUri), if (large) 1600 else 480)
            }.getOrNull()
        }
    }
    Box(
        modifier = modifier
            .background(MaterialTheme.colorScheme.surfaceVariant),
        contentAlignment = Alignment.Center
    ) {
        if (bitmap != null) {
            Image(
                bitmap = bitmap!!.asImageBitmap(),
                contentDescription = "Original book cover",
                modifier = Modifier.fillMaxWidth().then(if (large) Modifier.heightIn(max = 520.dp) else Modifier.fillMaxHeight()),
                contentScale = ContentScale.Fit
            )
        } else {
            Icon(
                imageVector = Icons.Default.MenuBook,
                contentDescription = "Book cover unavailable",
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.size(if (large) 72.dp else 32.dp)
            )
        }
    }
}
