from pathlib import Path
root=Path("GyanSagar/app/src/main/java/com/gyansagar/library")
p=root/"ui/screens/HomeScreen.kt"
s=p.read_text()
# Add visual imports
for imp in [
'import androidx.compose.foundation.background',
'import androidx.compose.foundation.shape.RoundedCornerShape',
'import androidx.compose.ui.graphics.Brush',
'import androidx.compose.ui.graphics.Color'
]:
    if imp not in s: s=s.replace('import androidx.compose.foundation.clickable\n','import androidx.compose.foundation.clickable\n'+imp+'\n',1)
# Replace top bar with premium blue/gold header
start=s.index('    Scaffold(\n        topBar = {')
body=s.index('    ) { padding ->',start)
scaffold='''    Scaffold(
        containerColor = Color(0xFFF1F5FF),
        topBar = {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(Brush.verticalGradient(listOf(Color(0xFF061B55), Color(0xFF073A91))))
                    .padding(start = 18.dp, end = 12.dp, top = 18.dp, bottom = 18.dp)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.MenuBook, contentDescription = null, tint = Color(0xFFFFD95A), modifier = Modifier.size(48.dp))
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text("Gyan Sagar", color = Color(0xFFFFD95A), fontWeight = FontWeight.ExtraBold, style = MaterialTheme.typography.headlineMedium)
                        Text("Read  •  Learn  •  Grow", color = Color.White, style = MaterialTheme.typography.labelLarge)
                    }
                    IconButton(onClick = onOpenSettings) {
                        Icon(Icons.Default.Settings, contentDescription = "Settings", tint = Color.White)
                    }
                }
                Spacer(Modifier.height(12.dp))
                Text("Your personal book library", color = Color(0xFFDCE8FF), style = MaterialTheme.typography.bodyMedium)
            }
        },
'''
s=s[:start]+scaffold+s[body:]
# Improve search field styling
s=s.replace('''                    singleLine = true
                )''','''                    singleLine = true,
                    shape = RoundedCornerShape(28.dp),
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedBorderColor = Color(0xFF174A9C),
                        unfocusedBorderColor = Color(0xFFB7C8E8),
                        focusedContainerColor = Color.White,
                        unfocusedContainerColor = Color.White
                    )
                )''',1)
# Format title and cards with individual hues
s=s.replace('Text("Browse by Format", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)',
'''Text("Browse by Format", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold, color = Color(0xFF09265F))''',1)
s=s.replace('FormatFolderCard("PDF", allBooks.count { it.fileFormat.equals("PDF", true) }, Icons.Default.PictureAsPdf, Modifier.weight(1f))',
'''FormatFolderCard("PDF", allBooks.count { it.fileFormat.equals("PDF", true) }, Icons.Default.PictureAsPdf, Color(0xFFD91F32), Modifier.weight(1f))''')
s=s.replace('FormatFolderCard("EPUB", allBooks.count { it.fileFormat.equals("EPUB", true) }, Icons.Default.MenuBook, Modifier.weight(1f))',
'''FormatFolderCard("EPUB", allBooks.count { it.fileFormat.equals("EPUB", true) }, Icons.Default.MenuBook, Color(0xFF075BC4), Modifier.weight(1f))''')
s=s.replace('FormatFolderCard("TXT", allBooks.count { it.fileFormat.equals("TXT", true) }, Icons.Default.Description, Modifier.weight(1f))',
'''FormatFolderCard("TXT", allBooks.count { it.fileFormat.equals("TXT", true) }, Icons.Default.Description, Color(0xFF258A35), Modifier.weight(1f))''')
s=s.replace('''private fun FormatFolderCard(title: String, count: Int, icon: androidx.compose.ui.graphics.vector.ImageVector, modifier: Modifier = Modifier, onClick: () -> Unit) {
    ElevatedCard(onClick = onClick, modifier = modifier) {
        Column(Modifier.fillMaxWidth().padding(vertical = 14.dp, horizontal = 6.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(5.dp)) {
            Icon(icon, contentDescription = null, tint = GoldAccent, modifier = Modifier.size(27.dp))
            Text(title, fontWeight = FontWeight.Bold, style = MaterialTheme.typography.labelLarge)
            Text("$count books", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}''','''private fun FormatFolderCard(title: String, count: Int, icon: androidx.compose.ui.graphics.vector.ImageVector, accent: Color, modifier: Modifier = Modifier, onClick: () -> Unit) {
    ElevatedCard(
        onClick = onClick,
        modifier = modifier.height(142.dp),
        shape = RoundedCornerShape(22.dp),
        colors = CardDefaults.elevatedCardColors(containerColor = accent),
        elevation = CardDefaults.elevatedCardElevation(defaultElevation = 5.dp)
    ) {
        Column(Modifier.fillMaxSize().padding(vertical = 12.dp, horizontal = 5.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
            Icon(icon, contentDescription = null, tint = Color.White, modifier = Modifier.size(34.dp))
            Spacer(Modifier.height(7.dp))
            Text("$title Books", color = Color.White, fontWeight = FontWeight.ExtraBold, style = MaterialTheme.typography.titleSmall)
            Text("$count Books", color = Color.White, style = MaterialTheme.typography.labelMedium)
            Icon(Icons.Default.ArrowForward, contentDescription = null, tint = Color.White, modifier = Modifier.size(19.dp))
        }
    }
}''')
# dark blue unified library card
s=s.replace('containerColor = MaterialTheme.colorScheme.primary)','containerColor = Color(0xFF08265F))',1)
# recently added section heading color via global section title
s=s.replace('Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)',
'''Text(title, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold, color = Color(0xFF09265F))''')
p.write_text(s)
# Palette refresh
t=root/"ui/theme/Theme.kt"
x=t.read_text()
x=x.replace('Color(0xFF153F32)','Color(0xFF08265F)').replace('Color(0xFF203D34)','Color(0xFF0B347B)')
x=x.replace('Color(0xFF1D5945)','Color(0xFF073A91)')
x=x.replace('Color(0xFFC59B45)','Color(0xFFFFD45A)')
t.write_text(x)
# Bottom bar royal navy with gold selection accents
m=root/"MainActivity.kt"
x=m.read_text()
x=x.replace('''                  NavigationBar(
                      modifier = if (isLandscape) Modifier.height(48.dp) else Modifier
                  ) {''','''                  NavigationBar(
                      modifier = if (isLandscape) Modifier.height(48.dp) else Modifier,
                      containerColor = Color(0xFF061B55),
                      contentColor = Color(0xFFFFD95A)
                  ) {''')
if 'import androidx.compose.ui.graphics.Color' not in x:
    x=x.replace('import androidx.compose.ui.Modifier\n','import androidx.compose.ui.Modifier\nimport androidx.compose.ui.graphics.Color\n',1)
x=x.replace('''                          alwaysShowLabel = !isLandscape
                      )''','''                          alwaysShowLabel = !isLandscape,
                          colors = NavigationBarItemDefaults.colors(
                              selectedIconColor = Color(0xFF061B55),
                              selectedTextColor = Color(0xFFFFD95A),
                              indicatorColor = Color(0xFFFFD95A),
                              unselectedIconColor = Color.White,
                              unselectedTextColor = Color.White
                          )
                      )''')
m.write_text(x)
print("Premium blue-gold home and navigation applied.")
