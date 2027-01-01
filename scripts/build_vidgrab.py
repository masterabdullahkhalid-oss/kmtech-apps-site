"""Builds the VidGrab page in English (detail/vidgrab.html) and six other languages (vidgrab/<lang>.html).

Run from anywhere: python scripts/build_vidgrab.py
Keep the claims in step with the app: public videos only, no promise of a fixed resolution.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://masterabdullahkhalid-oss.github.io/kmtech-apps-site/'
PLAY = 'https://play.google.com/store/apps/details?id=com.kmtech.vidgrab'
WEB = 'https://masterabdullahkhalid-oss.github.io/vidgrab/'
WEB_LABEL = {'en': 'Use in browser', 'id': 'Pakai di browser', 'pt': 'Usar no navegador', 'es': 'Usar en el navegador', 'ar': 'استخدمه في المتصفح', 'hi': 'ब्राउज़र में इस्तेमाल करें', 'fil': 'Gamitin sa browser'}
DEV = 'https://play.google.com/store/apps/developer?id=Khalid+Mustafa+Tech'
MAIL = 'masterabdullahkhalid@gmail.com'
NAME = 'VidGrab – Video Downloader'

# Each language: name (its own), title, description, h1, tagline, intro, install, privacy, shots, how, steps,
# features_h, features, know_h, know, faq_h, faq, suggest (banner shown to visitors who use this language)
L = {
 'en': dict(
  name='English', title='VidGrab: save public TikTok videos on Android',
  desc='Paste or share a public TikTok link and save the video or its sound to your Android phone. Free, no account, up to 100 links in the queue.',
  h1='VidGrab – Video Downloader', tagline='Save public TikTok videos from a link',
  intro='Copy a link in TikTok, paste it in VidGrab and keep the video on your phone to watch offline. It works for public videos, such as a copy of your own posts.',
  install='Install Now', privacy='Privacy Policy', shots='Screenshots',
  how='How to save a video',
  steps=['Open the video in TikTok, tap Share, then Copy link.', 'Open VidGrab and tap Paste Link. You can also share the link straight to VidGrab.', 'Tap Download Video and choose video or audio.', 'Find the file in My Files or in your gallery.'],
  features_h='What it does',
  features=['Saves a video, or only its sound as an M4A file', 'Queue of up to 100 links', 'Saves without the watermark when the source offers that file', 'No account and no TikTok password needed', 'Files stay on your phone, in your gallery'],
  know_h='Good to know',
  know=['Private videos and videos removed by their owner cannot be saved.', 'Save only your own videos or ones you have permission to keep.', 'The quality depends on the file the source offers.', 'To find the file, the app sends the link to TikTok and to outside download services. The privacy policy explains this.', 'VidGrab is free and shows ads.', 'VidGrab is an independent app, not made or approved by TikTok.'],
  faq_h='Questions',
  faq=[('Is VidGrab free?', 'Yes. It is free to install from Google Play and shows ads.'), ('Do I need to log in to TikTok?', 'No. VidGrab only needs the link of a public video.'), ('Can I save only the sound?', 'Yes. Choose audio and VidGrab saves an M4A file.'), ('Why does a video not download?', 'It may be private, deleted or blocked in your region, or the download service may be busy. Check the link in TikTok and try again later.'), ('Which phones does it work on?', 'Android phones and tablets with Android 7.0 or newer.')],
  suggest='This page is also in English'),
 'id': dict(
  name='Bahasa Indonesia', title='VidGrab: simpan video TikTok publik di Android',
  desc='Tempel atau bagikan tautan TikTok publik, lalu simpan video atau suaranya di ponsel Android. Gratis, tanpa akun, antrean hingga 100 tautan.',
  h1='VidGrab – Video Downloader', tagline='Simpan video TikTok publik dari tautan',
  intro='Salin tautan di TikTok, tempel di VidGrab, dan simpan videonya di ponsel untuk ditonton tanpa internet. Berfungsi untuk video publik, misalnya salinan unggahan Anda sendiri.',
  install='Instal Sekarang', privacy='Kebijakan Privasi', shots='Tangkapan layar',
  how='Cara menyimpan video',
  steps=['Buka video di TikTok, ketuk Bagikan, lalu Salin tautan.', 'Buka VidGrab dan ketuk Paste Link. Anda juga bisa membagikan tautan langsung ke VidGrab.', 'Ketuk Download Video, lalu pilih video atau audio.', 'Temukan filenya di My Files atau di galeri.'],
  features_h='Yang bisa dilakukan',
  features=['Menyimpan video, atau hanya suaranya sebagai file M4A', 'Antrean hingga 100 tautan', 'Menyimpan tanpa watermark jika sumbernya menyediakan file itu', 'Tanpa akun dan tanpa kata sandi TikTok', 'File tersimpan di ponsel, di galeri Anda'],
  know_h='Perlu diketahui',
  know=['Video privat dan video yang sudah dihapus pemiliknya tidak bisa disimpan.', 'Simpan hanya video milik sendiri atau yang sudah Anda dapatkan izinnya.', 'Kualitas bergantung pada file yang disediakan sumbernya.', 'Untuk menemukan file, aplikasi mengirim tautan ke TikTok dan layanan unduhan pihak luar. Penjelasannya ada di kebijakan privasi.', 'VidGrab gratis dan menampilkan iklan.', 'Menu aplikasi saat ini berbahasa Inggris.', 'VidGrab adalah aplikasi independen, tidak dibuat atau disetujui oleh TikTok.'],
  faq_h='Pertanyaan',
  faq=[('Apakah VidGrab gratis?', 'Ya. Aplikasi ini gratis di Google Play dan menampilkan iklan.'), ('Apakah harus masuk ke TikTok?', 'Tidak. VidGrab hanya memerlukan tautan video publik.'), ('Bisakah menyimpan suaranya saja?', 'Bisa. Pilih audio dan VidGrab menyimpan file M4A.'), ('Mengapa video tidak terunduh?', 'Video mungkin privat, dihapus, atau diblokir di wilayah Anda, atau layanan unduhan sedang sibuk. Periksa tautannya di TikTok dan coba lagi nanti.'), ('Ponsel apa yang didukung?', 'Ponsel dan tablet dengan Android 7.0 atau lebih baru.')],
  suggest='Halaman ini tersedia dalam Bahasa Indonesia'),
 'pt': dict(
  name='Português', title='VidGrab: salve vídeos públicos do TikTok no Android',
  desc='Cole ou compartilhe um link público do TikTok e salve o vídeo ou o som no seu celular Android. Grátis, sem conta, fila de até 100 links.',
  h1='VidGrab – Video Downloader', tagline='Salve vídeos públicos do TikTok pelo link',
  intro='Copie o link no TikTok, cole no VidGrab e guarde o vídeo no celular para assistir sem internet. Funciona com vídeos públicos, como uma cópia das suas próprias publicações.',
  install='Instalar agora', privacy='Política de Privacidade', shots='Capturas de tela',
  how='Como salvar um vídeo',
  steps=['Abra o vídeo no TikTok, toque em Compartilhar e depois em Copiar link.', 'Abra o VidGrab e toque em Paste Link. Você também pode compartilhar o link direto com o VidGrab.', 'Toque em Download Video e escolha vídeo ou áudio.', 'Encontre o arquivo em My Files ou na galeria.'],
  features_h='O que o app faz',
  features=['Salva o vídeo, ou só o som em um arquivo M4A', 'Fila de até 100 links', "Salva sem marca d'água quando a fonte oferece esse arquivo", 'Sem conta e sem senha do TikTok', 'Os arquivos ficam no seu celular, na galeria'],
  know_h='Bom saber',
  know=['Vídeos privados ou removidos pelo dono não podem ser salvos.', 'Salve apenas vídeos seus ou que você tem permissão para guardar.', 'A qualidade depende do arquivo que a fonte oferece.', 'Para encontrar o arquivo, o app envia o link ao TikTok e a serviços de download externos. A política de privacidade explica isso.', 'O VidGrab é grátis e exibe anúncios.', 'Por enquanto, os menus do app estão em inglês.', 'O VidGrab é um app independente, não criado nem aprovado pelo TikTok.'],
  faq_h='Perguntas',
  faq=[('O VidGrab é grátis?', 'Sim. A instalação pelo Google Play é grátis e o app exibe anúncios.'), ('Preciso entrar no TikTok?', 'Não. O VidGrab só precisa do link de um vídeo público.'), ('Posso salvar só o som?', 'Sim. Escolha áudio e o VidGrab salva um arquivo M4A.'), ('Por que um vídeo não baixa?', 'Ele pode ser privado, ter sido excluído ou estar bloqueado na sua região, ou o serviço de download pode estar ocupado. Confira o link no TikTok e tente mais tarde.'), ('Em quais celulares funciona?', 'Celulares e tablets com Android 7.0 ou mais recente.')],
  suggest='Esta página está disponível em português'),
 'es': dict(
  name='Español', title='VidGrab: guarda videos públicos de TikTok en Android',
  desc='Pega o comparte un enlace público de TikTok y guarda el video o su sonido en tu teléfono Android. Gratis, sin cuenta, cola de hasta 100 enlaces.',
  h1='VidGrab – Video Downloader', tagline='Guarda videos públicos de TikTok desde un enlace',
  intro='Copia el enlace en TikTok, pégalo en VidGrab y guarda el video en tu teléfono para verlo sin conexión. Funciona con videos públicos, por ejemplo una copia de tus propias publicaciones.',
  install='Instalar ahora', privacy='Política de privacidad', shots='Capturas de pantalla',
  how='Cómo guardar un video',
  steps=['Abre el video en TikTok, toca Compartir y luego Copiar enlace.', 'Abre VidGrab y toca Paste Link. También puedes compartir el enlace directamente con VidGrab.', 'Toca Download Video y elige video o audio.', 'Encuentra el archivo en My Files o en tu galería.'],
  features_h='Qué hace',
  features=['Guarda el video, o solo su sonido como archivo M4A', 'Cola de hasta 100 enlaces', 'Guarda sin marca de agua cuando la fuente ofrece ese archivo', 'Sin cuenta y sin contraseña de TikTok', 'Los archivos quedan en tu teléfono, en la galería'],
  know_h='Conviene saber',
  know=['Los videos privados o eliminados por su dueño no se pueden guardar.', 'Guarda solo tus videos o los que tengas permiso para conservar.', 'La calidad depende del archivo que ofrece la fuente.', 'Para encontrar el archivo, la app envía el enlace a TikTok y a servicios de descarga externos. La política de privacidad lo explica.', 'VidGrab es gratis y muestra anuncios.', 'Por ahora, los menús de la app están en inglés.', 'VidGrab es una app independiente, no creada ni aprobada por TikTok.'],
  faq_h='Preguntas',
  faq=[('¿VidGrab es gratis?', 'Sí. Se instala gratis desde Google Play y muestra anuncios.'), ('¿Tengo que iniciar sesión en TikTok?', 'No. VidGrab solo necesita el enlace de un video público.'), ('¿Puedo guardar solo el sonido?', 'Sí. Elige audio y VidGrab guarda un archivo M4A.'), ('¿Por qué no se descarga un video?', 'Puede ser privado, estar eliminado o bloqueado en tu región, o el servicio de descarga puede estar ocupado. Revisa el enlace en TikTok e inténtalo más tarde.'), ('¿En qué teléfonos funciona?', 'En teléfonos y tabletas con Android 7.0 o posterior.')],
  suggest='Esta página está disponible en español'),
 'ar': dict(
  name='العربية', title='VidGrab: حفظ فيديوهات تيك توك العامة على أندرويد',
  desc='الصق رابط فيديو عام من تيك توك أو شاركه، واحفظ الفيديو أو صوته على هاتف أندرويد. مجاني، دون حساب، وقائمة انتظار حتى 100 رابط.',
  h1='VidGrab – Video Downloader', tagline='احفظ فيديوهات تيك توك العامة من الرابط',
  intro='انسخ الرابط من تيك توك، والصقه في VidGrab، واحفظ الفيديو على هاتفك لمشاهدته دون إنترنت. يعمل مع الفيديوهات العامة، مثل نسخة من منشوراتك.',
  install='التثبيت الآن', privacy='سياسة الخصوصية', shots='لقطات الشاشة',
  how='طريقة حفظ الفيديو',
  steps=['افتح الفيديو في تيك توك، واضغط مشاركة ثم نسخ الرابط.', 'افتح VidGrab واضغط Paste Link. يمكنك أيضًا مشاركة الرابط مباشرة إلى VidGrab.', 'اضغط Download Video واختر الفيديو أو الصوت.', 'ستجد الملف في My Files أو في معرض الصور.'],
  features_h='ماذا يفعل التطبيق',
  features=['يحفظ الفيديو، أو صوته فقط كملف M4A', 'قائمة انتظار حتى 100 رابط', 'يحفظ دون علامة مائية عندما يوفر المصدر هذا الملف', 'لا يحتاج إلى حساب ولا إلى كلمة مرور تيك توك', 'تبقى الملفات على هاتفك في معرض الصور'],
  know_h='معلومات مهمة',
  know=['لا يمكن حفظ الفيديوهات الخاصة أو التي حذفها صاحبها.', 'احفظ فقط فيديوهاتك أو ما لديك إذن بحفظه.', 'تعتمد الجودة على الملف الذي يوفره المصدر.', 'للعثور على الملف، يرسل التطبيق الرابط إلى تيك توك وإلى خدمات تنزيل خارجية. توضح سياسة الخصوصية ذلك.', 'VidGrab مجاني ويعرض إعلانات.', 'قوائم التطبيق بالإنجليزية حاليًا.', 'VidGrab تطبيق مستقل، لم تصنعه تيك توك ولم تعتمده.'],
  faq_h='أسئلة شائعة',
  faq=[('هل VidGrab مجاني؟', 'نعم. التثبيت من Google Play مجاني، والتطبيق يعرض إعلانات.'), ('هل يجب تسجيل الدخول إلى تيك توك؟', 'لا. يحتاج VidGrab إلى رابط فيديو عام فقط.'), ('هل يمكن حفظ الصوت فقط؟', 'نعم. اختر الصوت وسيحفظ VidGrab ملف M4A.'), ('لماذا لا يتم تنزيل فيديو ما؟', 'قد يكون خاصًا أو محذوفًا أو محجوبًا في منطقتك، أو قد تكون خدمة التنزيل مشغولة. تحقق من الرابط في تيك توك وحاول لاحقًا.'), ('ما الهواتف المدعومة؟', 'الهواتف والأجهزة اللوحية بنظام أندرويد 7.0 أو أحدث.')],
  suggest='هذه الصفحة متاحة بالعربية'),
 'hi': dict(
  name='हिन्दी', title='VidGrab: Android पर सार्वजनिक TikTok वीडियो सेव करें',
  desc='सार्वजनिक TikTok लिंक पेस्ट या शेयर करें और वीडियो या उसकी आवाज़ अपने Android फ़ोन में सेव करें। मुफ़्त, बिना अकाउंट, 100 लिंक तक की कतार।',
  h1='VidGrab – Video Downloader', tagline='लिंक से सार्वजनिक TikTok वीडियो सेव करें',
  intro='TikTok में लिंक कॉपी करें, VidGrab में पेस्ट करें और वीडियो को बिना इंटरनेट देखने के लिए फ़ोन में रखें। यह सार्वजनिक वीडियो के लिए है, जैसे आपकी अपनी पोस्ट की कॉपी।',
  install='अभी इंस्टॉल करें', privacy='गोपनीयता नीति', shots='स्क्रीनशॉट',
  how='वीडियो कैसे सेव करें',
  steps=['TikTok में वीडियो खोलें, शेयर पर टैप करें, फिर लिंक कॉपी करें।', 'VidGrab खोलें और Paste Link पर टैप करें। आप लिंक सीधे VidGrab को शेयर भी कर सकते हैं।', 'Download Video पर टैप करें और वीडियो या ऑडियो चुनें।', 'फ़ाइल My Files या गैलरी में देखें।'],
  features_h='यह क्या करता है',
  features=['वीडियो, या केवल उसकी आवाज़ M4A फ़ाइल के रूप में सेव करता है', '100 लिंक तक की कतार', 'स्रोत पर उपलब्ध होने पर बिना वॉटरमार्क की फ़ाइल सेव करता है', 'न अकाउंट चाहिए, न TikTok पासवर्ड', 'फ़ाइलें आपके फ़ोन की गैलरी में रहती हैं'],
  know_h='ध्यान दें',
  know=['निजी वीडियो और मालिक द्वारा हटाए गए वीडियो सेव नहीं हो सकते।', 'केवल अपने वीडियो या वे वीडियो सेव करें जिनकी आपके पास अनुमति है।', 'क्वालिटी स्रोत पर उपलब्ध फ़ाइल पर निर्भर करती है।', 'फ़ाइल ढूँढने के लिए ऐप लिंक को TikTok और बाहरी डाउनलोड सेवाओं को भेजता है। गोपनीयता नीति में इसकी जानकारी है।', 'VidGrab मुफ़्त है और विज्ञापन दिखाता है।', 'ऐप के मेनू अभी अंग्रेज़ी में हैं।', 'VidGrab एक स्वतंत्र ऐप है, इसे TikTok ने न बनाया है और न मंज़ूरी दी है।'],
  faq_h='सवाल',
  faq=[('क्या VidGrab मुफ़्त है?', 'हाँ। यह Google Play से मुफ़्त इंस्टॉल होता है और विज्ञापन दिखाता है।'), ('क्या TikTok में लॉग इन करना होगा?', 'नहीं। VidGrab को केवल सार्वजनिक वीडियो का लिंक चाहिए।'), ('क्या केवल आवाज़ सेव हो सकती है?', 'हाँ। ऑडियो चुनें और VidGrab M4A फ़ाइल सेव करेगा।'), ('वीडियो डाउनलोड क्यों नहीं होता?', 'वीडियो निजी, हटाया गया या आपके क्षेत्र में बंद हो सकता है, या डाउनलोड सेवा व्यस्त हो सकती है। TikTok में लिंक जाँचें और बाद में कोशिश करें।'), ('यह किन फ़ोन पर चलता है?', 'Android 7.0 या उससे नए फ़ोन और टैबलेट पर।')],
  suggest='यह पेज हिन्दी में भी उपलब्ध है'),
 'fil': dict(
  name='Filipino', title='VidGrab: i-save ang pampublikong TikTok video sa Android',
  desc='I-paste o i-share ang pampublikong TikTok link at i-save ang video o tunog nito sa Android phone. Libre, walang account, hanggang 100 link sa pila.',
  h1='VidGrab – Video Downloader', tagline='I-save ang pampublikong TikTok video gamit ang link',
  intro='Kopyahin ang link sa TikTok, i-paste sa VidGrab, at itago ang video sa phone para mapanood kahit walang internet. Para ito sa mga pampublikong video, gaya ng kopya ng sarili mong mga post.',
  install='I-install Ngayon', privacy='Patakaran sa Privacy', shots='Mga screenshot',
  how='Paano mag-save ng video',
  steps=['Buksan ang video sa TikTok, i-tap ang Share, tapos ang Copy link.', 'Buksan ang VidGrab at i-tap ang Paste Link. Puwede mo ring i-share ang link diretso sa VidGrab.', 'I-tap ang Download Video at piliin ang video o audio.', 'Makikita ang file sa My Files o sa gallery.'],
  features_h='Ano ang nagagawa nito',
  features=['Sine-save ang video, o tunog lang bilang M4A file', 'Pila na hanggang 100 link', 'Nagse-save nang walang watermark kapag may ganoong file ang pinagmulan', 'Hindi kailangan ng account o TikTok password', 'Nasa phone mo ang mga file, sa gallery'],
  know_h='Dapat malaman',
  know=['Hindi mase-save ang mga pribadong video at mga video na binura ng may-ari.', 'I-save lang ang sarili mong video o ang may pahintulot kang itago.', 'Nakadepende ang kalidad sa file na ibinibigay ng pinagmulan.', 'Para mahanap ang file, ipinapadala ng app ang link sa TikTok at sa mga panlabas na download service. Nakapaliwanag ito sa patakaran sa privacy.', 'Libre ang VidGrab at may mga ad.', 'Nasa Ingles pa ang mga menu ng app.', 'Independiyenteng app ang VidGrab, hindi gawa o aprubado ng TikTok.'],
  faq_h='Mga tanong',
  faq=[('Libre ba ang VidGrab?', 'Oo. Libre itong i-install mula sa Google Play at may mga ad.'), ('Kailangan bang mag-log in sa TikTok?', 'Hindi. Link lang ng pampublikong video ang kailangan ng VidGrab.'), ('Puwede bang tunog lang ang i-save?', 'Oo. Piliin ang audio at magse-save ang VidGrab ng M4A file.'), ('Bakit hindi nada-download ang isang video?', 'Baka pribado ito, binura, o naka-block sa lugar mo, o abala ang download service. Tingnan ang link sa TikTok at subukan ulit mamaya.'), ('Saang phone ito gumagana?', 'Sa mga phone at tablet na may Android 7.0 o mas bago.')],
  suggest='May bersiyong Filipino ang pahinang ito'),
}
SHOTS = [('vidgrab-1', 'VidGrab start screen'), ('vidgrab-2', 'Paste Link and Download Video buttons in VidGrab'), ('vidgrab-3', 'Download settings in VidGrab')]

e = html.escape
path = lambda c: 'detail/vidgrab.html' if c == 'en' else f'vidgrab/{c}.html'
href = lambda c, here: ('' if (c == 'en') == (here == 'en') else ('../detail/' if c == 'en' else '../vidgrab/')) + path(c).split('/')[1]
ld = lambda d: f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>'

PLAY_SVG = '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" style="flex:0 0 auto"><path d="M3.6 2.3 13.2 12 3.6 21.7a1 1 0 0 1-.6-.9V3.2a1 1 0 0 1 .6-.9Z" fill="#00d2ff"/><path d="M16.9 8.5 13.2 12l3.7 3.5 3.4-1.9c1-.6 1-2 0-2.6l-3.4-1.5Z" fill="#ffc400"/><path d="M3.6 2.3 13.2 12l3.7-3.5L6.2 2.2a1.2 1.2 0 0 0-2.6.1Z" fill="#00e07a"/><path d="M3.6 21.7 13.2 12l3.7 3.5L6.2 21.8a1.2 1.2 0 0 1-2.6-.1Z" fill="#ff4b63"/></svg>'

CSS = '''<style>
.vg .tagline{line-height:1.7;padding-top:.15em}
.vg ol{margin:0;padding-inline-start:22px;display:grid;gap:10px;color:#dde6f3}
.vg ul.note{margin:0;padding-inline-start:20px;display:grid;gap:8px;color:var(--muted)}
.vg .langs{display:flex;flex-wrap:wrap;gap:6px 16px;margin:0 0 18px;font-size:14px}
.vg .langs a{padding:6px 0;color:var(--cyan)}.vg .langs [aria-current]{padding:6px 0;color:var(--text);font-weight:600}
.vg details{border-bottom:1px solid var(--border)}.vg summary{cursor:pointer;padding:14px 0;font-weight:600}
.vg details p{margin:0 0 16px;color:var(--muted)}
.lang-tip{margin:14px 0 0;padding:12px 16px;border:1px solid var(--border);border-radius:12px;background:var(--surface)}
.lang-tip a{color:var(--cyan)}
[dir=rtl] ul.feat li{padding-left:0;padding-right:30px}[dir=rtl] ul.feat li::before{left:auto;right:0}
</style>'''


def build(c, more):
    t = L[c]
    url = BASE + path(c)
    alts = ''.join(f'<link rel="alternate" hreflang="{k}" href="{BASE}{path(k)}">' for k in L) + f'<link rel="alternate" hreflang="x-default" href="{BASE}{path("en")}">'
    langs = ''.join(f'<span aria-current="page">{v["name"]}</span>' if k == c else f'<a href="{href(k, c)}" hreflang="{k}" lang="{k}">{v["name"]}</a>' for k, v in L.items())
    li = lambda xs: ''.join(f'<li>{e(x)}</li>' for x in xs)
    install = f'<a class="btn install" href="{PLAY}">{PLAY_SVG}<span>{e(t["install"])}</span></a>'
    shots = ''.join(f'<img src="../assets/shots/{f}.webp" alt="{a}" width="540" height="{shot_height(f)}" loading="lazy">' for f, a in SHOTS)
    faq = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in t['faq'])
    tips = json.dumps({k: [href(k, c), v['suggest'], k] for k, v in L.items() if k != c}, ensure_ascii=False)
    schema = ld({'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': NAME, 'description': t['desc'], 'inLanguage': c, 'url': url, 'operatingSystem': 'Android 7.0 or newer', 'applicationCategory': 'MultimediaApplication', 'image': BASE + 'assets/icons/vidgrab.png', 'installUrl': PLAY, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'publisher': {'@type': 'Organization', 'name': 'Khalid Mustafa Tech'}}) \
        + ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': c, 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]}) \
        + ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE}, {'@type': 'ListItem', 'position': 2, 'name': NAME, 'item': url}]})
    rtl = ' dir="rtl"' if c == 'ar' else ''
    return f'''<!doctype html>
<html lang="{c}"{rtl}><head><script>document.documentElement.classList.add('js')</script>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title><meta name="description" content="{e(t['desc'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet"><link rel="stylesheet" href="../style.css?v=10">
<link rel="canonical" href="{url}">
{alts}
<meta name="theme-color" content="#060910">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="Khalid Mustafa Tech">
<meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}assets/og.png">
<meta name="twitter:card" content="summary_large_image">
{schema}
{CSS}
</head><body>
<header class="site-head"><div class="wrap">
  <a class="brand" href="../index.html"><span class="logo-mark">KM</span><span><b>Khalid Mustafa Tech</b></span></a>
  <nav lang="en"><a href="https://vidgrabweb.com/apps/">Apps</a><a href="{DEV}">Google Play</a></nav>
</div></header>
<main class="wrap vg">
<div class="lang-tip" id="lang-tip" hidden></div>
<article class="detail">
  <nav class="langs" aria-label="Language">{langs}</nav>
  <div class="detail-head">
    <img class="icon-xl" src="../assets/icons/vidgrab.png" alt="" width="110" height="110">
    <div>
      <h1>{e(t['h1'])}</h1>
      <p class="tagline">{e(t['tagline'])}</p>
      <div class="card-actions">{install}<a class="btn ghost" href="{WEB}{'' if c == 'en' else c + '/'}">{e(WEB_LABEL[c])}</a><a class="btn ghost" href="../privacy/vidgrab.html" hreflang="en">{e(t['privacy'])}</a></div>
    </div>
  </div>
  <p class="pitch">{e(t['intro'])}</p>
  <h2>{e(t['how'])}</h2>
  <ol>{li(t['steps'])}</ol>
  <h2>{e(t['shots'])}</h2>
  <div class="app-shots" tabindex="0" role="region" aria-label="{e(t['shots'])}">{shots}</div>
  <h2>{e(t['features_h'])}</h2>
  <ul class="feat">{li(t['features'])}</ul>
  <h2>{e(t['know_h'])}</h2>
  <ul class="note">{li(t['know'])}</ul>
  <h2>{e(t['faq_h'])}</h2>
  {faq}
  <p style="margin:26px 0 0">{install}</p>
</article>
{more if c == 'en' else ''}
</main>
<footer class="site-foot" lang="en" dir="ltr"><div class="wrap">
  <p><a href="../apps/index.html">Web apps</a> &middot; <a href="../guides/index.html">How-to guides</a> &middot; <a href="../privacy/index.html">Privacy</a> &middot; <a href="../terms.html">Terms</a> &middot; <a href="{DEV}">Google Play</a> &middot; <a href="mailto:{MAIL}">{MAIL}</a></p>
  <p class="social"><a class="so-yt" href="https://www.youtube.com/@KhalidMustafaTech" target="_blank" rel="me noopener">YouTube</a><a class="so-tt" href="https://www.tiktok.com/@khalidmustafatech" target="_blank" rel="me noopener">TikTok</a><a class="so-ig" href="https://www.instagram.com/khalidmustafatech/" target="_blank" rel="me noopener">Instagram</a><a class="so-fb" href="https://www.facebook.com/profile.php?id=61598402515198" target="_blank" rel="me noopener">Facebook</a><a class="so-pin" href="https://www.pinterest.com/masterabdullahkhalid/" target="_blank" rel="me noopener">Pinterest</a><a class="so-th" href="https://www.threads.com/@khalidmustafatech" target="_blank" rel="me noopener">Threads</a><a class="so-gh" href="https://github.com/masterabdullahkhalid-oss" target="_blank" rel="me noopener">GitHub</a></p>
  <p>&copy; 2026 Khalid Mustafa Tech. All trademarks belong to their respective owners.</p>
</div></footer>
<script>
// Offers the visitor's own browser language; never redirects, so every language stays reachable.
(function(){{var t={tips},c="{c}",ls=navigator.languages||[navigator.language||""];
for(var i=0;i<ls.length;i++){{var k=ls[i].toLowerCase().split("-")[0];if(k==="tl")k="fil";if(k==="in")k="id";if(k===c)return;
if(t[k]){{var b=document.getElementById("lang-tip"),a=document.createElement("a");a.href=t[k][0];a.lang=t[k][2];a.hreflang=t[k][2];a.textContent=t[k][1];b.appendChild(a);b.hidden=false;return;}}}}}})();
document.querySelectorAll(".reveal").forEach(function(x){{x.classList.add("in")}});
</script>
</body></html>
'''


def shot_height(name):
    from PIL import Image
    w, h = Image.open(ROOT / f'assets/shots/{name}.webp').size
    return round(h * 540 / w)


if __name__ == '__main__':
    old = (ROOT / 'detail/vidgrab.html').read_text(encoding='utf-8')
    more = re.search(r'<section class="sec">.*?</section>', old, re.S)[0]
    (ROOT / 'vidgrab').mkdir(exist_ok=True)
    for code in L:
        n = {k: len(L[code][k]) for k in ('steps', 'features', 'faq')}
        assert n == {k: len(L['en'][k]) for k in n}, (code, n)
        (ROOT / path(code)).write_text(build(code, more), encoding='utf-8', newline='\n')
        print('wrote', path(code))
