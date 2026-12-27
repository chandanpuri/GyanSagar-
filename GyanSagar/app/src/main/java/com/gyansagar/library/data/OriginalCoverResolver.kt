package com.gyansagar.library.data

import android.content.Context
import android.graphics.Bitmap
import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.os.ParcelFileDescriptor
import android.util.Size
import java.io.File
import java.io.FileOutputStream

/**
 * Creates a genuine cover preview from a PDF's first page.
 * Returns null when the document cannot be rendered; callers should then
 * try embedded image metadata or their normal fallback-cover mechanism.
 */
object OriginalCoverResolver {
    fun fromPdf(context: Context, uri: Uri, maxSize: Int = 1200): Bitmap? {
        var descriptor: ParcelFileDescriptor? = null
        var renderer: PdfRenderer? = null
        return try {
            descriptor = context.contentResolver.openFileDescriptor(uri, "r") ?: return null
            renderer = PdfRenderer(descriptor)
            if (renderer.pageCount < 1) return null
            renderer.openPage(0).use { page ->
                val scale = minOf(
                    maxSize.toFloat() / page.width,
                    maxSize.toFloat() / page.height,
                    1f
                )
                val width = (page.width * scale).toInt().coerceAtLeast(1)
                val height = (page.height * scale).toInt().coerceAtLeast(1)
                Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888).also { bitmap ->
                    bitmap.eraseColor(android.graphics.Color.WHITE)
                    page.render(bitmap, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                }
            }
        } catch (_: Exception) {
            null
        } finally {
            try { renderer?.close() } catch (_: Exception) {}
            try { descriptor?.close() } catch (_: Exception) {}
        }
    }

    fun cacheCover(context: Context, bitmap: Bitmap, cacheKey: String): Uri? {
        return try {
            val safeName = cacheKey.hashCode().toString() + ".jpg"
            val file = File(context.cacheDir, "book-covers").apply { mkdirs() }
            val output = File(file, safeName)
            FileOutputStream(output).use {
                bitmap.compress(Bitmap.CompressFormat.JPEG, 88, it)
            }
            Uri.fromFile(output)
        } catch (_: Exception) {
            null
        }
    }
}
