package com.gyansagar.library.data
import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.text.Html
import org.jsoup.Jsoup
import org.jsoup.parser.Parser
import java.io.File
import java.util.zip.ZipInputStream

data class EpubContent(val title: String, val text: String, val cover: Bitmap?)
object EpubResolver {
    fun load(context: Context, uri: Uri): EpubContent {
        val root = File(context.cacheDir, "epub/\${uri.toString().hashCode()}")
        val marker = File(root, ".complete")
        if (!marker.exists()) {
            root.deleteRecursively()
            root.mkdirs()
            var total = 0L
            context.contentResolver.openInputStream(uri)?.use { raw ->
                ZipInputStream(raw).use { zip ->
                    while (true) {
                        val entry = zip.nextEntry ?: break
                        val out = File(root, entry.name).canonicalFile
                        require(out.toPath().startsWith(root.canonicalFile.toPath())) { "Invalid EPUB archive path." }
                        if (entry.isDirectory) out.mkdirs() else {
                            out.parentFile?.mkdirs()
                            out.outputStream().use { output ->
                                val buffer = ByteArray(8192)
                                while (true) {
                                    val n = zip.read(buffer)
                                    if (n <= 0) break
                                    total += n
                                    require(total <= 256L * 1024L * 1024L) { "EPUB is too large to open." }
                                    output.write(buffer, 0, n)
                                }
                            }
                        }
                        zip.closeEntry()
                    }
                }
            } ?: error("Cannot open EPUB file.")
            marker.writeText("ok")
        }
        val container = File(root, "META-INF/container.xml")
        val packagePath = Jsoup.parse(container, "UTF-8", "", Parser.xmlParser())
            .selectFirst("rootfile")?.attr("full-path")?.takeIf { it.isNotBlank() }
            ?: error("EPUB package information is missing.")
        val opf = File(root, packagePath).canonicalFile
        require(opf.toPath().startsWith(root.canonicalFile.toPath())) { "Invalid EPUB package path." }
        val packageDoc = Jsoup.parse(opf, "UTF-8", "", Parser.xmlParser())
        val metadata = packageDoc.selectFirst("metadata")
        val title = metadata?.getElementsByTag("dc:title")?.firstOrNull()?.text()?.takeIf { it.isNotBlank() }
            ?: metadata?.getElementsByTag("title")?.firstOrNull()?.text()?.takeIf { it.isNotBlank() }
            ?: opf.nameWithoutExtension
        val manifest = packageDoc.select("manifest > item").associateBy { it.attr("id") }
        val coverId = packageDoc.select("metadata > meta[name=cover]").firstOrNull()?.attr("content")
        val coverItem = coverId?.let { manifest[it] } ?:  manifest.values.firstOrNull {
            it.attr("properties").split(Regex("\\\\s+")).contains("cover-image")
        }
        val opfDir = opf.parentFile
        val coverFile = coverItem?.let { File(opfDir, it.attr("href")).canonicalFile }
            ?.takeIf { it.toPath().startsWith(root.canonicalFile.toPath()) && it.isFile }
        val cover = coverFile?.let { BitmapFactory.decodeFile(it.absolutePath) }
        val chapters = packageDoc.select("spine > itemref").mapNotNull { ref ->
            val item = manifest[ref.attr("idref")] ?: return@mapNotNull null
            val file = File(opfDir, item.attr("href")).canonicalFile
            if (!file.toPath().startsWith(root.canonicalFile.toPath()) || !file.isFile) return@mapNotNull null
            val body = Jsoup.parse(file, "UTF-8").body()
            val heading = body.selectFirst("h1, h2, h3")?.text()?.takeIf { it.isNotBlank() }
            val bodyText = Html.fromHtml(body.html(), Html.FROM_HTML_MODE_COMPACT).toString().trim()
            if (bodyText.isBlank()) null else (if (heading != null) "$heading\\n\\n" else "") + bodyText
        }
        require(chapters.isNotEmpty()) { "No readable chapters were found in this EPUB." }
        return EpubContent(title, chapters.joinToString("\\n\\n\\n"), cover)
    }
}