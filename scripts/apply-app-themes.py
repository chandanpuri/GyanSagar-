from pathlib import Path
root=Path("GyanSagar/app/src/main/java/com/gyansagar/library")
(root/"ui/theme/Theme.kt").write_text("""package com.gyansagar.library.ui.theme
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
val NavyDeep=Color(0xFF08265F)
val NavySurface=Color(0xFF0B347B)
val GoldAccent=Color(0xFFFFD45A)
val OffWhite=Color(0xFFF7F5EF)
val SepiaBg=Color(0xFFF4ECD8)
val SepiaText=Color(0xFF3E3024)
object GyanThemes {
 const val ROYAL="royal"
 const val SKY="sky"
 const val MIDNIGHT="midnight"
 fun title(id:String)=when(id){SKY->"Sky Blue & White";MIDNIGHT->"Midnight Dark";else->"Royal Blue & Gold"}
}
private val RoyalColors=lightColorScheme(primary=Color(0xFF061B55),onPrimary=Color.White,secondary=Color(0xFFFFD95A),onSecondary=Color(0xFF172B23),background=Color(0xFFF1F5FF),surface=Color.White,onBackground=Color(0xFF09265F),onSurface=Color(0xFF09265F),surfaceVariant=Color(0xFFE3ECFF),onSurfaceVariant=Color(0xFF405477))
private val SkyColors=lightColorScheme(primary=Color(0xFF0877C9),onPrimary=Color.White,secondary=Color(0xFF64C9F2),onSecondary=Color(0xFF07345A),background=Color(0xFFF2FAFF),surface=Color.White,onBackground=Color(0xFF123B5B),onSurface=Color(0xFF123B5B),surfaceVariant=Color(0xFFDDF2FF),onSurfaceVariant=Color(0xFF42647C))
private val MidnightColors=darkColorScheme(primary=Color(0xFF172B50),onPrimary=Color.White,secondary=Color(0xFFB99AFF),onSecondary=Color(0xFF21143D),background=Color(0xFF101522),surface=Color(0xFF1A2233),onBackground=Color(0xFFEAF0FF),onSurface=Color(0xFFEAF0FF),surfaceVariant=Color(0xFF29344A),onSurfaceVariant=Color(0xFFC0CBE0))
@Composable fun GyanSagarTheme(themeStyle:String=GyanThemes.ROYAL,content:@Composable ()->Unit){
 val colors=when(themeStyle){GyanThemes.SKY->SkyColors;GyanThemes.MIDNIGHT->MidnightColors;else->RoyalColors}
 MaterialTheme(colorScheme=colors,content=content)
}
""")
p=root/"ui/screens/HomeScreen.kt"; s=p.read_text()
s=s.replace("import androidx.compose.ui.graphics.Color\n","import androidx.compose.ui.graphics.Color\nimport android.content.res.Configuration\nimport androidx.compose.ui.platform.LocalConfiguration\n")
s=s.replace("    val query by vm.searchQuery.collectAsState()\n\n    Scaffold(\n        containerColor = Color(0xFFF1F5FF),","    val query by vm.searchQuery.collectAsState()\n    val isLandscape = LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE\n    val scheme = MaterialTheme.colorScheme\n\n    Scaffold(\n        containerColor = scheme.background,")
s=s.replace(".background(Brush.verticalGradient(listOf(Color(0xFF061B55), Color(0xFF073A91))))",".background(Brush.verticalGradient(listOf(scheme.primary, scheme.primary.copy(alpha = 0.88f))))")
s=s.replace('Text("Gyan Sagar", color = Color(0xFFFFD95A)','Text("Gyan Sagar", color = scheme.secondary')
s=s.replace('Text("Read  •  Learn  •  Grow", color = Color.White','Text("Read  •  Learn  •  Grow", color = scheme.onPrimary')
s=s.replace('tint = Color.White)','tint = scheme.onPrimary)')
s=s.replace('.padding(start = 18.dp, end = 12.dp, top = 18.dp, bottom = 18.dp)','.padding(start = 18.dp, end = 12.dp, top = if (isLandscape) 6.dp else 18.dp, bottom = if (isLandscape) 7.dp else 18.dp)')
s=s.replace('Spacer(Modifier.height(12.dp))\n                Text("Your personal book library", color = Color(0xFFDCE8FF)','Spacer(Modifier.height(if (isLandscape) 4.dp else 12.dp))\n                Text("Your personal book library", color = scheme.onPrimary')
s=s.replace('.padding(horizontal = 16.dp),\n            verticalArrangement = Arrangement.spacedBy(16.dp)','.padding(horizontal = if (isLandscape) 22.dp else 16.dp),\n            verticalArrangement = Arrangement.spacedBy(if (isLandscape) 9.dp else 16.dp)')
s=s.replace('placeholder = { Text("Search title, author, subject, ISBN...") }','placeholder = { Text("Search your books...") }')
s=s.replace('focusedBorderColor = Color(0xFF174A9C),\n                        unfocusedBorderColor = Color(0xFFB7C8E8),\n                        focusedContainerColor = Color.White,\n                        unfocusedContainerColor = Color.White','focusedBorderColor = scheme.primary,\n                        unfocusedBorderColor = scheme.outlineVariant,\n                        focusedContainerColor = scheme.surface,\n                        unfocusedContainerColor = scheme.surface')
s=s.replace('Text("Browse by Format", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold, color = Color(0xFF09265F))','Text("Browse by Format", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold, color = scheme.onBackground)')
s=s.replace('modifier = Modifier.height(142.dp)','modifier = Modifier.height(if (isLandscape) 104.dp else 142.dp)')
s=s.replace('containerColor = Color(0xFF08265F)','containerColor = scheme.primary')
s=s.replace('color = Color(0xFF09265F))','color = MaterialTheme.colorScheme.onBackground)')
s=s.replace('color = GoldAccent, style = MaterialTheme.typography.labelLarge','color = MaterialTheme.colorScheme.secondary, style = MaterialTheme.typography.labelLarge')
s=s.replace('tint = GoldAccent)','tint = MaterialTheme.colorScheme.secondary)')
p.write_text(s)
(root/"ui/screens/SettingsScreen.kt").write_text("""package com.gyansagar.library.ui.screens
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.gyansagar.library.ui.theme.GyanThemes
import com.gyansagar.library.ui.viewmodel.LibraryViewModel
@OptIn(ExperimentalMaterial3Api::class)
@Composable fun SettingsScreen(vm:LibraryViewModel,onBack:()->Unit,selectedTheme:String,onThemeSelected:(String)->Unit){
 val totalCount by vm.totalCount.collectAsState()
 val choices=listOf(GyanThemes.ROYAL,GyanThemes.SKY,GyanThemes.MIDNIGHT)
 Scaffold(topBar={TopAppBar(title={Text("Settings")},navigationIcon={IconButton(onClick=onBack){Icon(Icons.Default.ArrowBack,contentDescription="Back")}})}){padding->
  Column(Modifier.fillMaxSize().padding(padding).padding(16.dp),verticalArrangement=Arrangement.spacedBy(14.dp)){
   Text("Choose your theme",style=MaterialTheme.typography.titleLarge)
   Text("Your choice is saved automatically.",color=MaterialTheme.colorScheme.onSurfaceVariant)
   choices.forEach{choice->Card(onClick={onThemeSelected(choice)},colors=CardDefaults.cardColors(containerColor=if(selectedTheme==choice) MaterialTheme.colorScheme.secondaryContainer else MaterialTheme.colorScheme.surface),border=if(selectedTheme==choice) androidx.compose.foundation.BorderStroke(2.dp,MaterialTheme.colorScheme.primary) else null){
    Row(Modifier.fillMaxWidth().padding(16.dp),verticalAlignment=Alignment.CenterVertically){
     RadioButton(selected=selectedTheme==choice,onClick={onThemeSelected(choice)})
     Spacer(Modifier.width(10.dp))
     Column(Modifier.weight(1f)){
      Text(GyanThemes.title(choice),style=MaterialTheme.typography.titleMedium)
      Text(when(choice){GyanThemes.SKY->"Bright, airy blue and white";GyanThemes.MIDNIGHT->"Comfortable dark reading palette";else->"The original royal blue and gold design"},color=MaterialTheme.colorScheme.onSurfaceVariant)
     }
    }
   }}
   HorizontalDivider()
   Text("Library Statistics",style=MaterialTheme.typography.titleMedium)
   Text("Total books indexed: $totalCount")
   Text("Supported languages pre-seeded: 13 (English, Urdu, Hindi, Sindhi, Sanskrit, Arabic, Persian, Chinese, Japanese, French, German, Russian, Spanish)")
   HorizontalDivider()
   Text("About Gyan Sagar",style=MaterialTheme.typography.titleMedium)
   Text("Version 1.0.0 (Core Library, Nested Folders, SAF Import, PDF, EPUB & TXT Readers)")
  }
 }
}
""")
p=root/"MainActivity.kt"; s=p.read_text()
s=s.replace("import com.gyansagar.library.ui.theme.GyanSagarTheme\n","import com.gyansagar.library.ui.theme.GyanSagarTheme\nimport com.gyansagar.library.ui.theme.GyanThemes\n")
s=s.replace("            val darkTheme by vm.darkTheme.collectAsState()\n            val snackbarHostState","            val themePrefs = remember { getSharedPreferences(\\"appearance\\", MODE_PRIVATE) }\n            var selectedTheme by remember { mutableStateOf(themePrefs.getString(\\"theme\\", GyanThemes.ROYAL) ?: GyanThemes.ROYAL) }\n            val snackbarHostState")
s=s.replace("GyanSagarTheme(darkTheme = darkTheme) {","GyanSagarTheme(themeStyle = selectedTheme) {")
s=s.replace("containerColor = Color(0xFF061B55),\n                      contentColor = Color(0xFFFFD95A)","containerColor = MaterialTheme.colorScheme.primary,\n                      contentColor = MaterialTheme.colorScheme.secondary")
s=s.replace("selectedIconColor = Color(0xFF061B55),\n                              selectedTextColor = Color(0xFFFFD95A),\n                              indicatorColor = Color(0xFFFFD95A),\n                              unselectedIconColor = Color.White,\n                              unselectedTextColor = Color.White","selectedIconColor = MaterialTheme.colorScheme.primary,\n                              selectedTextColor = MaterialTheme.colorScheme.secondary,\n                              indicatorColor = MaterialTheme.colorScheme.secondary,\n                              unselectedIconColor = MaterialTheme.colorScheme.onPrimary,\n                              unselectedTextColor = MaterialTheme.colorScheme.onPrimary")
s=s.replace("SettingsScreen(vm = vm, onBack = { navController.popBackStack() })","""SettingsScreen(vm=vm,onBack={navController.popBackStack()},selectedTheme=selectedTheme,onThemeSelected={choice->
                                selectedTheme=choice
                                themePrefs.edit().putString("theme",choice).apply()
                            })""")
p.write_text(s)
print("Applied three persistent themes and responsive home spacing.")
