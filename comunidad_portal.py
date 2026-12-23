"""Secciones de comunidad: Muchamiel, Noticias (vídeos de YouTube), Sorteos, torneo, directo automático y SEO.
Orden: crear_portal → completar_portal → embellecer_portal → comunidad_portal.py (este llama a oficializar_portal.run()).
Datos consultados el 09-10-2026 en sus perfiles públicos; actualiza STATS y VIDEOS a mano cuando cambien."""
from pathlib import Path
import re, html, json, shutil
import actualizar_talentos  # Van 16-10: talentos al día con talentsforever.com, antes de que datos_clases lea research/talents.json
_AQUI = Path(__file__).parent
try:
    actualizar_talentos.main(['--research', str(_AQUI / 'research' / 'talents.json')])
except Exception as e:
    print('AVISO: no se pudieron bajar los talentos de talentsforever.com; sigo con los de research/talents.json:', e)
from crear_portal import dist, classes
from completar_portal import package
import oficializar_portal as of

E = html.escape
SITE = 'https://muchamielwow.github.io/'  # desde el 14-10; antes wow-forever-guia.pages.dev (bloqueos de LaLiga a Cloudflare)
TWITCH, KICK, YT = 'https://www.twitch.tv/muchamiel', 'https://kick.com/muchamiel', 'https://www.youtube.com/@muchamiel'
YT_SUB = YT + '?sub_confirmation=1'
DISCORD = 'https://discord.gg/U8VkN5yXJ8'
AVATAR = 'https://static-cdn.jtvnw.net/jtv_user_pictures/193d41e2-6ed4-4f43-b1a7-ba2b0f8f297c-profile_image-300x300.png'
TFO_RULES = 'https://raider.io/events/the-forever-open/rules-regulations-code-of-conduct'
FECHA_DATOS = '9 de octubre de 2026'

EMAIL = 'muchamielcc@gmail.com'  # contacto público de su canal de YouTube
# Van 16-10: el correo no se escribe entero en la web (los bots lo recogen); un botón con sobre lo enseña al pulsarlo.
CORREO_DATA = 'data-correo="' + EMAIL.replace('@', '|') + '"'
MAIL_SVG = '<svg class="rrss-icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/></svg>'
PATREON = 'https://www.patreon.com/Muchamiel'
DONAR = 'https://streamelements.com/muchamiel-f842c/tip'  # el mismo enlace de donaciones que usa en Twitch
DISCORD_CREADORES = 'https://discord.gg/U8VkN5yXJ8'
# (marca, sector, año, tipo, enlace, código, descuento, ¿código vigente en sus últimos vídeos?) — sacado de sus descripciones y paneles.
OVERGEAR = 'https://overgear.com/games/wow/coaching?utm_source=youtube&utm_medium=influence&utm_content=muchamiel10&utm_campaign=091026'  # enlace de su vídeo de addons (09-10-2026)
BRANDS = [
    ('Overgear', 'Coaching de WoW: Classic, Forever y Retail', '2026', 'Código y enlace', OVERGEAR, 'MUCHAMIEL10', '10 %', True),
    ('LagZapper', 'Gaming · juega sin lag', '2026', 'Código y enlace', 'https://www.lagzapper.com/?cid=307', 'muchamiel', '35 %', True),
    ('Instant Gaming', 'Videojuegos y tiempo de juego de WoW', '2026', 'Enlace de afiliado', 'https://www.instant-gaming.com/es/?igr=muchamiel', None, None, True),
    ('Eldorado.gg', 'Marketplace gaming', '2026', 'Código', 'https://www.eldorado.gg/', 'MUCHAMIEL', '5 %', True),
    ('Pitido Final', 'Camisetas', '2026', 'Código', 'https://pitidofinal.com/', 'MUCHAMIEL', '15 %', True),
    ('Knoweats', 'Comida saludable a domicilio', '2025–2026', 'Código y enlace', 'https://knoweats.com/?sca_ref=9715047.Q28PkIIwKGDev&utm_source=afiliacion&utm_medium=web&utm_campaign=afiliado-9715047', 'MUCHAMIEL', '20 €', True),
    ('Planeta DeAgostini', 'Coleccionables · Rey Exánime', '2025', 'Vídeo patrocinado', None, None, None, False),
    ('Prozis', 'Nutrición deportiva', '2025', 'Código', None, None, None, False),
    ('Wetaca', 'Comida a domicilio', '2024', 'Código', None, None, None, False),
]
MEDIA = [('79,1 K', 'suscriptores en YouTube'), ('73 M', 'visualizaciones en YouTube'), ('35,6 K', 'seguidores en Twitch'), ('8,4 K', 'seguidores en Kick'),
         ('460 K', 'me gusta en TikTok'), ('14,2 K', 'seguidores en TikTok'), ('20–110 K', 'visitas por vídeo de WoW Forever'), ('A diario', 'directos en Twitch y Kick')]

STATS = dict(yt_subs=89500, yt_goal=100000, tw_subs=1837, tw_goal=2000, tw_followers=35663, kick_followers=8470)  # Kick: API de Kick, 16-10

# Bios copiadas de sus perfiles (09-10-2026).
BIOS = [
    ('Twitch', TWITCH, '35.663 seguidores', 'Hago streams y vídeos de WOW Hardcore, Classic y algo de Retail. Mil gracias por verme y estar aquí apoyando.'),
    ('YouTube', YT, '79,1 K suscriptores · 73 M de visualizaciones', 'World of Warcraft Hardcore, Classic y Retail. Stream todos los días en Kick y Twitch. Mil gracias por verme.'),
    ('Kick', KICK, '8,4 mil seguidores', 'Hago stream de World of Warcraft Classic y de otras cosas que me apetecen. Puedes seguir mis vídeos en YouTube.'),
    ('TikTok', 'https://www.tiktok.com/@muchamielwow', '14,2 K seguidores · 460 K me gusta', 'Creador de contenido de WOW CLASSIC. Hago vídeos y streams en YouTube y Twitch.'),
    ('X / Twitter', 'https://twitter.com/Muchamiel_', '3.588 seguidores · «la red social que más uso»', 'Que la suerte me pille trabajando. El clavo no va a entrar dándole flojo. OSS'),
    ('Instagram', 'https://www.instagram.com/muchamiel_/', '4.099 seguidores', 'World of Warcraft Classic MUCHAMIEL'),
]

# (id, fecha ISO, duración, título original). Tipo: live, video o short.
VIDEOS = {
'live': [
    ('brARJ3NZ9Hw', '2026-10-08', '9:11:52', 'WOW FOREVER BRUJO FULL BIS HOY DUELOS A CD POV WINNER💥TORNEO PVP días 17/18 oct'),
    ('4iE8eD-zY5g', '2026-10-07', '9:41:31', 'WOW FOREVER MEGABASTÓN BRUJO CASI FULL POV WINNER💥TORNEO PVP días 17/18 octubre'),
    ('Kn5kOqsqGIM', '2026-10-06', '', 'WOW FOREVER PONGO AL BRUJO BIS FULL TRYHARD BRUJO WINNER💥TORNEO PVP 17/18 octubre'),
    ('LhlecG7F-64', '2026-10-05', '', 'WOW FOREVER PONGO AL BRUJO BIS FULL TRYHARD BRUJO WINNER💥TORNEO PVP 17/18 octubre'),
    ('pG-gHoh9BSs', '2026-10-04', '', 'WOW FOREVER HOY LVL 30 FULL TRYHARD BRUJO WINNER💥TORNEO PVP'),
    ('AmCPKSYD244', '2026-10-02', '11:00:16', 'SORTEO EPIC EDITION GRATIS💥WOW FOREVER SUBIMOS LVL 30 FULL TRYHARD BRUJO WINNER'),
    ('5IbRn0_oDs0', '2026-09-30', '', 'WOW FOREVER BRUJO WINNER POV TORNEO PVP💥HORDA EN LA BETA💥 17/18 TORNEO PVP'),
    ('tmxvlKgoClk', '2026-09-29', '6:31:36', 'REGALO HOY 2 EPIC EDITION💥WOW FOREVER BRUJO WINNER POV TORNEO PVP'),
    ('ibcEe_3NxIQ', '2026-09-27', '', 'WOW FOREVER BETA PREPARAMOS TORNEO PVP💥HORDA EN LA BETA ¿PERO EL 5 DE NOVIEMBRE?'),
],
'video': [
    ('itFMC7f5rt4', '2026-10-09', '12:53', 'TOP 10 ADDONS que NECESITAS en WOW FOREVER💥'),
    ('BcFuAID0iRQ', '2026-10-08', '9:49', '¿TANKS Y HEALS? EL MAYOR PROBLEMA DE WOW FOREVER💥NERFEO A LAS MAZMORRAS'),
    ('pP8WmdG9Ans', '2026-10-07', '15:35', 'WOW FOREVER: LA MAZMORRA DE DALARAN YA ESTÁ DISPONIBLE💥 VUELVEN LOS ATTUNEMENTS AL WOW'),
    ('HYtu5WQ0I4E', '2026-10-06', '21:53', 'NO TODO VALE!! LA RAZA PERFECTA PARA TU CLASE EN WOW FOREVER💥LO MEJOR PARA PVE Y PVP'),
    ('h6mv-cvZYb8', '2026-10-05', '10:01', 'ASÍ SON LAS PROFESIONES EN WOW FOREVER💥EL NUEVO SISTEMA CAMBIA EL JUEGO POR COMPLETO'),
    ('FMdg_Wu4mTE', '2026-10-04', '33:07', 'BLIZZARD MUESTRA EL FUTURO DE WOW FOREVER💥ESTÁN ESCUCHANDO A LA COMUNIDAD'),
    ('e0AkQGEiQec', '2026-10-03', '29:41', '¿QUÉ CLASE DEBERÍAS JUGAR EN WOW FOREVER?💥GUÍA DEFINITIVA TIER LIST COMPLETA PVE y PVP'),
    ('HGkKjofOtMw', '2026-10-01', '15:05', 'CAMBIOS AL DRUIDA EN WOW FOREVER💥SE CONVIERTE EN UNA DE LAS MEJORES CLASES DEL WOW'),
    ('a4deLbzfgZ8', '2026-10-01', '17:04', 'CAMBIOS AL CAZADOR EN WOW FOREVER💥LA CLASE MÁS FUERTE DE LA BETA, DA MIEDO'),
    ('UxwU5JrtiZM', '2026-09-28', '8:03', 'BLIZZARD SE DESTRUYE A SI MISMA (OTRA VEZ)💥EL PRODUCTOR DEL WOW ACABA ÉL CON SU CARRERA'),
    ('TOzi1RNyxzQ', '2026-09-26', '36:38', 'ME CAMBIO A LA HORDA EN WOW FOREVER BETA POR ESTO'),
    ('iaWFM_seM0E', '2026-09-24', '10:21', 'TU WOW FOREVER ESTÁ MAL CONFIGURADO💥HAZ ESTO Y CAMBIARÁ TU JUEGO ¡SIN ADDONS!'),
    ('7Zql7gj87H0', '2026-09-23', '12:01', 'SE HA DESCUBIERTO UNA NUEVA CLASE EN WOW FOREVER'),
    ('CbUH__IP5us', '2026-09-22', '15:25', 'WOW FOREVER SERÁ HORDA O ALIANZA?💥SIGUE LA GUERRA ENTRE XOKAS Y RUBIUS'),
    ('hsioBUV0IrQ', '2026-09-19', '14:55', 'WOW FOREVER ES MUCHO MÁS CLASSIC DE LO QUE PENSABA💥5 COSAS QUE DEBES VER YA'),
    ('OnOk6zr7UYc', '2026-09-17', '17:28', 'ALEXELCAPO HABLA DE WOW FOREVER💥ASÍ VE EL WOW ALGUIEN QUE NUNCA HA JUGADO'),
    ('J38sFTXV3jo', '2026-09-16', '17:50', 'XOKAS VA A CREAR EL MAYOR EVENTO DE WOW FOREVER IRL💥¿REALITY SHOW DEL WOW?'),
    ('YDL-INZBAi0', '2026-09-16', '29:08', 'WOW FOREVER: QUÉ RAZA ELEGIR PARA PVE y PVP💥LAS RACIALES IMPORTAN MUCHO MÁS AHORA'),
    ('E7ig3exT98c', '2026-09-15', '12:22', 'WOW FOREVER VA A ELIMINAR LOS REINOS💥ASÍ VA A CAMBIAR WORLD OF WARCRAFT PARA SIEMPRE'),
    ('GfDl0W5HLc4', '2026-09-15', '17:42', '¿QUÉ ES WOW FOREVER?💥TODO LO QUE NECESITAS SABER SOBRE ESTE WOW CLASSIC+'),
    ('BZUyHOLiux0', '2026-09-14', '40:06', 'ASÍ SON LOS NUEVOS TALENTOS DE WOW FOREVER💥HAN ELIMINADO LOS HORRIBLES TALENTOS VIEJOS'),
],
'short': [
    ('_VVmKh9mN84', '2026-10-07', '0:24', 'BUG EN WOW FOREVER, LA NUEVA PIEDRA DE HOGAR'),
    ('0eNpCYLXTfE', '2026-10-06', '0:38', 'LA MAYOR CAZADA DE WOW FOREVER'),
    ('PoCbU9G5wC8', '2026-10-06', '', 'SKATE EN BLACKROCK EN WOW FOREVER'),
    ('DqZr5eUVuqg', '2026-10-04', '', 'TIER LIST DE HEALS EN WOW FOREVER (FASE BETA CÁBALA)'),
    ('g9nPQSRMlaI', '2026-10-04', '', 'TIER LIST DE TANKS EN WOW FOREVER (FASE BETA CÁBALA)'),
    ('_pBWomRHSOc', '2026-09-29', '', 'LE TRADEAN A STREAMER 400 OROS EN WOW FOREVER BETA'),
    ('OXiv68a0e88', '2026-09-23', '0:31', 'LA MEJOR ESCENA DE WOW FOREVER, ESTO SI ES MMO'),
    ('1Bv08WuJorE', '2026-09-19', '0:37', 'NO ME LO PUEDO CREER!! COMPRAN ORO EN LA BETA WOW FOREVER'),
    ('MTiyfUS2ldM', '2026-09-18', '0:43', 'RUBIUS ME DICE ESTO, WOW FOREVER VA A SER INCREIBLE'),
]}
# Top 10 de su vídeo «TOP 10 ADDONS que NECESITAS en WOW FOREVER» (09-10-2026), en su orden. Nombres y enlaces comprobados en CurseForge ese día.
# (nombre, slug de CurseForge, icono, para qué, lo que dice Muchamiel)
ADDONS = [
    ('MinimapButtonButton', 'minimapbuttonbutton', 'inv_misc_spyglass_03', 'Interfaz',
     'Recoge todos los botones de addons que rodean el minimapa en un solo botón.', '“¿Estáis cansados de que esto parezca la oreja de un metalero?” Muy necesario para no tenerlo todo petado.'),
    ('Talents Forever', 'talents-forever', 'inv_misc_book_11', 'Talentos',
     'La web talentsforever.com dentro del juego (/tf): planifica tu build sin gastar puntos, prueba las populares y ve qué habilidades aprendes en cada nivel.', 'Un addon superinteresante y superbonito: pruebas tus cositas y le pasas una captura a tu colega.'),
    ('GearQuest Forever', 'gearquest-forever', 'inv_helmet_03', 'Equipo',
     'Clic derecho en cualquier hueco del personaje: las mejores mejoras para tu clase, especialización y nivel (1–60) y de dónde salen.', 'Saber los posibles BiS mientras subes, ranura a ranura. Le falta algo de PvP, pero está en beta.'),
    ('Attune', 'attune', 'inv_misc_key_03', 'Mazmorras y bandas',
     'Las cadenas de misiones y requisitos de cada mazmorra y banda, en verde lo que ya tienes. Renovado para Forever.', 'Uno de mis favoritos de toda la historia. Vuelven los attunements al WoW.'),
    ('DungeonJournal', 'dungeonjournal', 'inv_misc_book_09', 'Mazmorras y misiones',
     'Cada mazmorra con sus jefes, su botín y todas sus misiones: dónde empiezan, dónde se entregan, de qué facción son y su cadena.', 'El mejor addon para esto, de largo. Hazme caso y descárgalo, porque esto es BiS.'),
    ('EllesmereUI', 'ellesmereui', 'inv_misc_gear_08', 'Interfaz completa',
     'Una interfaz entera por módulos: barras, placas de nombre, marcos, misiones, bolsas y más, con un editor visual para moverlo todo. Puedes importar perfiles.', 'El addon definitivo. Parece que estás jugando en 2050. Busca un perfil ya hecho y a partir de ahí lo vas ajustando.'),
    ('Whisper Messenger', 'whisper-messenger', 'inv_letter_15', 'Chat',
     'Los susurros como un chat de mensajería: lista de contactos, conversaciones e historial.', '“¿Queréis un WhatsApp en el WoW?” Para tener a mano al joyero o al encantador que te interesa.'),
    ('SkillUp Forever', 'skillup-forever', 'trade_blacksmithing', 'Profesiones',
     'Probabilidad de subir con cada receta, su coste, rutas para subir la profesión y lista de la compra.', 'Ves los porcentajes y sabes qué te sale más barato para subir tu profesión.'),
    ('Books on Map Forever', 'books-on-map-forever', 'inv_misc_book_07', 'Coleccionables',
     'Los libros de biblioteca de WoW Forever en el mapa y el minimapa; cada uno desaparece al recogerlo. Se canjean en Ventormenta o Entrañas por recompensas.', 'Ves los que te faltan por todo el mapa. Rápido y sencillo.'),
    ('Best in Deck', 'best-in-deck', 'inv_misc_ticket_tarot_furies', 'Para los ratos muertos',
     'Un roguelike de cartas al estilo Slay the Spire en una ventana del juego: mazo, reliquias y pociones por Azeroth.', 'Para los vuelos largos o mientras esperas a la gente en la mazmorra. Muy complicado y muy divertido.'),
]
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sept', 'oct', 'nov', 'dic']

CSS = '''
/* Van 16-10: un solo botón de directo; apagado en gris, en directo verde y con «VER ▸» */header.site nav a.live{border-color:#4b5363;background:linear-gradient(#232b38,#151a23);color:#aab4c4;font-weight:800;letter-spacing:.08em}
header.site nav a.live:before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:#6b7587;margin-right:7px;vertical-align:1px}header.site nav a.live:after{content:"";display:inline-block;margin-left:7px;border:4px solid transparent;border-top-color:currentColor;border-bottom:0;vertical-align:2px}.menu-live{align-items:center}.drop-live{left:auto;right:0;min-width:240px;padding:8px 0}.drop-live .live-tit{margin:0;padding:6px 14px 8px;font-size:12.5px;line-height:1.4;color:#aab4c4;border-bottom:1px solid #222a37;max-width:300px}.drop-live .lp-item{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:4px 8px;padding:8px 10px;border-radius:6px;font-weight:700;font-size:13.5px;text-decoration:none;color:#fff;border:1px solid #ffffff33}.drop-live a.lp-item{display:flex!important;align-items:center;justify-content:flex-start!important;gap:10px;min-width:170px;padding:9px 12px!important;margin:4px 8px!important;border-radius:6px!important;font-size:14px}.drop-live a.lp-item.tw,.drop-live a.lp-item.tw:hover{background:#9146ff!important;color:#fff!important}.drop-live a.lp-item.kick,.drop-live a.lp-item.kick:hover{background:#53fc18!important;color:#0b0b0b!important}.drop-live a.lp-item.yt,.drop-live a.lp-item.yt:hover{background:#e62117!important;color:#fff!important}.drop-live a.lp-item:hover{filter:brightness(1.12)}.drop-live .est{order:-1;flex:none;width:12px;height:12px;border-radius:50%;background:#3ddc84;box-shadow:0 0 0 2px #0b1410,0 0 8px #3ddc84}.drop-live a.lp-item.tw{background:#9146ff}.drop-live a.lp-item.kick{background:#53fc18;color:#0b0b0b}.drop-live a.lp-item.yt{background:#e62117}.drop-live a.lp-item:hover{filter:brightness(1.12)}.drop-live .lp-item{background:#2a313d}.drop-live .lp-item.tw{background:#9146ff}.drop-live .lp-item.kick{background:#53fc18;color:#0b0b0b}.drop-live .lp-item.yt{background:#e62117}.drop-live .lp-item.off .est{background:#ff4d4d;box-shadow:0 0 0 2px #0b1410}/* Van 16-10: los de Twitch, Kick y YouTube, como mucho del tamaño del botón OFFLINE y centrados */.menu-live{position:relative}.menu-live>.drop-live{left:0!important;right:0!important;min-width:0!important;width:auto!important;padding:4px 6px!important;box-sizing:border-box}.drop-live a.lp-item{min-width:0!important;justify-content:center!important;gap:7px;margin:4px 0!important;padding:5px 8px!important;font-size:13px;line-height:1.5;border-radius:4px!important}.drop-live .est{width:9px;height:9px}
.is-live header.site nav a.live{border-color:#4dff9a;background:linear-gradient(#1fa855,#0d6b32);color:#fff;animation:livepulse 1.6s infinite}
.is-live header.site nav a.live:before{background:#fff}
@keyframes livepulse{0%,100%{box-shadow:0 0 0 0 #3ddc8488}50%{box-shadow:0 0 0 7px #3ddc8400}}
.live-on{display:inline-flex;align-items:center;gap:5px;margin-left:6px}
.live-on:empty{display:none}
.live-on a.lp,.live-banner a.lp{display:inline-flex;align-items:center;padding:4px 9px!important;margin:0!important;border:0!important;border-radius:4px;font-size:12px!important;font-weight:800;text-decoration:none;letter-spacing:.04em}
.lp.tw{background:#9146ff;color:#fff!important}.lp.off{background:#2a313d!important;color:#8a93a3!important;opacity:.75}.lp.yt{background:#e62117;color:#fff!important}.lp.kick{background:#53fc18;color:#0b0b0b!important}
.live-banner{display:none;align-items:center;gap:14px;flex-wrap:wrap;margin:0 0 22px;padding:14px 18px;border:1px solid #3ddc84;border-radius:8px;background:linear-gradient(90deg,#0d3b22,#0b1410);text-decoration:none}
.is-live .live-banner{display:flex}
.live-banner b{color:#fff;font:700 15px "Cinzel",Georgia,serif;letter-spacing:.06em}
.live-banner b:before{content:"● ";color:#3ddc84}
.live-banner .t{color:#d7f3e2;flex:1;min-width:200px}
.live-banner .go{display:inline-flex;gap:6px}
.tfo{position:relative;margin:34px 0 0;padding:34px 26px;border:1px solid #8a2b2b;border-radius:10px;overflow:hidden;background:linear-gradient(120deg,#3b0d10f2,#120a0d 60%)}
.tfo:before{content:"";position:absolute;inset:0;background:url("{base}assets/horde.png") center/cover;opacity:.16}
.tfo>*{position:relative}
.tfo h2{font-size:clamp(28px,4.6vw,44px);margin:4px 0 8px}
.tfo-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:20px 0}
.tfo-stats div{padding:14px;border:1px solid #ffffff1f;border-radius:8px;background:#0007;text-align:center}
.tfo-stats b{display:block;font:700 24px "Cinzel",Georgia,serif;color:var(--gold)}
.tfo-stats span{font-size:13px;color:#c9b9b9}
.actions{display:flex;gap:10px;flex-wrap:wrap}
.roads{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.road{padding:22px;border:1px solid #3b3222;border-radius:10px;background:linear-gradient(160deg,#171d29,#0d1119)}
.road.tw{border-color:#6441a5aa}.road.yt{border-color:#c4302baa}
.road-top{display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap}
.road-top strong{font:700 21px "Cinzel",Georgia,serif;color:var(--gold)}
.road-top span{font-weight:700;color:#fff}
.bar{height:14px;border-radius:7px;background:#ffffff14;overflow:hidden;margin:12px 0;border:1px solid #ffffff1a}
.bar i{display:block;height:100%;border-radius:7px;background:linear-gradient(90deg,#b8842c,#ffd97a)}
.road.tw .bar i{background:linear-gradient(90deg,#6441a5,#b18cff)}
.road.yt .bar i{background:linear-gradient(90deg,#a3201a,#ff5a4e)}
.road p{color:#c3cbd8;margin:6px 0 14px}
.btn.tw{color:#fff;background:#9146ff;border:1px solid #b18cff}.btn.yt{color:#fff;background:#e62117;border:1px solid #ff6b63}.btn.kick{color:#0b0b0b;background:#53fc18;border:1px solid #9dff73}
.btn.donar{color:#1b1204;background:linear-gradient(#7ee0a0,#2fae62);border:1px solid #b6f5cb}
.btn.tw:hover,.btn.yt:hover,.btn.kick:hover,.btn.donar:hover{filter:brightness(1.1)}
.donate-box{display:flex;align-items:center;justify-content:space-between;gap:18px;flex-wrap:wrap;padding:20px 22px;border:1px solid #2fae6288;border-radius:10px;background:linear-gradient(120deg,#0f2a1c,#0d1119)}
.donate-box h3{margin:0 0 6px;color:#b6f5cb}.donate-box p{margin:0;color:#c3cbd8;max-width:640px}
.vgrid{display:flex;flex-wrap:wrap;justify-content:center;gap:16px}
.vgrid>.vcard{flex:1 1 260px;max-width:340px}
.vgrid.shorts>.vcard{flex:1 1 160px;max-width:210px}
.tfo{text-align:center}.tfo p{max-width:780px;margin-left:auto;margin-right:auto}
.tfo .soc-row,.tfo .actions{justify-content:center}
.centrado>.eyebrow,.centrado>h1,.centrado>.lead,.centrado>.sub,.centrado>.fine{text-align:center}
.centrado>.lead{max-width:780px;margin-left:auto;margin-right:auto}
.centrado .actions,.centrado .class-chips{justify-content:center}
.centrado .prepare{max-width:720px;margin:0 auto}
main:has(>.centrado)>.crumbs{text-align:center}
.centrado .tiles,.centrado .brands,.centrado .codes,.centrado .featured,.centrado .prepare{text-align:left}
.vcard{display:block;text-decoration:none;border:1px solid #2c3444;border-radius:8px;overflow:hidden;background:#0f141d;transition:transform .15s,border-color .15s}
.vcard:hover{transform:translateY(-3px);border-color:var(--gold)}
.thumb{position:relative;display:block;aspect-ratio:16/9;background:#000}
.shorts .thumb{aspect-ratio:9/12}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.thumb em{position:absolute;right:6px;bottom:6px;padding:1px 6px;border-radius:3px;background:#000c;color:#fff;font:600 12px "Segoe UI",sans-serif;font-style:normal}
.thumb .badge{position:absolute;left:6px;top:6px;padding:2px 7px;border-radius:3px;background:#c81e1e;color:#fff;font:700 11px "Segoe UI",sans-serif;letter-spacing:.06em}
.thumb:after{content:"";position:absolute;left:50%;top:50%;width:52px;height:36px;margin:-18px 0 0 -26px;border-radius:9px;background:#e62117e6 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M9 7l8 5-8 5z' fill='white'/%3E%3C/svg%3E") center/22px no-repeat;opacity:0;transition:opacity .15s}
.vcard:hover .thumb:after{opacity:1}
.vcard strong{display:block;padding:10px 12px 2px;font-size:14px;line-height:1.35;color:#eef2f8}
.vcard small{display:block;padding:0 12px 12px;color:#8f9bb0;font-size:12px}
.featured{display:grid;grid-template-columns:1.4fr 1fr;gap:18px;align-items:center;padding:18px;border:1px solid #3b3222;border-radius:10px;background:#0f141d;text-decoration:none;margin-bottom:18px}
.featured .thumb{border-radius:6px;overflow:hidden}
.featured h3{font-size:22px;margin:6px 0}
.about{display:grid;grid-template-columns:220px 1fr;gap:28px;align-items:center}/* Van 16-10: los tres botones de redes parejos y centrados; en una columna, todo centrado */.about .actions{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.about .actions .btn{display:block;text-align:center;white-space:nowrap;padding-left:8px;padding-right:8px;font-size:14px}@media(max-width:820px){.about{justify-items:center;text-align:center}.about .actions{grid-template-columns:1fr;width:100%;max-width:340px;margin-left:auto;margin-right:auto}}
.avatar{width:220px;height:220px;border-radius:50%;border:4px solid #c99a3c;box-shadow:0 0 0 6px #1a1408,0 0 40px #c99a3c55;object-fit:cover}
.bios{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.bio{display:block;padding:18px;border:1px solid #2c3444;border-radius:8px;background:#0f141d;text-decoration:none}
.bio:hover{border-color:var(--gold)}
.bio strong{display:flex;align-items:center;gap:8px;color:var(--gold);font:700 16px "Cinzel",Georgia,serif}
.bio small{display:block;color:#8f9bb0;margin:2px 0 8px}
.bio q{display:block;color:#dfe5ee;font-style:italic}
.cards3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.prize{padding:22px;border:1px solid #3b3222;border-radius:10px;background:linear-gradient(160deg,#1b1810,#0d1119)}
.prize h3{margin:4px 0 8px;color:var(--gold)}
.prize .tag{display:inline-block;padding:2px 8px;border-radius:3px;font:700 11px "Segoe UI",sans-serif;letter-spacing:.08em;background:#2a6b2a;color:#d9ffd9}
.prize .tag.wait{background:#6b4a12;color:#ffe7a6}
.fine{font-size:13px;color:#8f9bb0}
.hero:after{content:"";position:absolute;inset:0;background:radial-gradient(ellipse 60% 70% at center,#07090ef0 35%,#07090e80 70%,transparent)}
.hero>*{z-index:1}
.hero .greet{font:700 clamp(24px,3.6vw,34px) "Cinzel",Georgia,serif;color:#ffe7a6;margin:14px 0 10px;text-shadow:0 2px 12px #000}
.hero .lead{font-size:clamp(17px,2.1vw,20px);line-height:1.6;color:#f3f5f9;max-width:700px;text-shadow:0 1px 8px #000}
.firma{display:inline-flex;align-items:center;gap:10px;margin:6px 0 0;font:700 16px "Cinzel",Georgia,serif;color:#ffe7a6}
.firma img{width:40px;height:40px;border-radius:50%;border:2px solid #c99a3c}
.scroll-cue{display:inline-block;margin-top:8px;font-size:34px;line-height:1;color:var(--gold);text-decoration:none;animation:cue 1.8s infinite}
@keyframes cue{0%,100%{transform:translateY(0)}50%{transform:translateY(6px)}}
.soc-row{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:14px 0 18px}
.soc{display:inline-flex;align-items:center;padding:8px 12px;border-radius:6px;text-decoration:none;font-weight:600;font-size:14px;border:1px solid #ffffff26;background:#0009}
.soc:hover{filter:brightness(1.15)}.soc.tw{background:#9146ff;color:#fff}.soc.yt{background:#e62117;color:#fff}.soc.kick{background:#53fc18;color:#0b0b0b}
.soc.tt{background:#111;color:#fff}.soc.x{background:#000;color:#fff}.soc.ig{background:linear-gradient(45deg,#f58529,#dd2a7b,#8134af);color:#fff}.soc.dc{background:#5865f2;color:#fff}
.soc.mail{background:linear-gradient(#e8bf55,#a87a24);color:#1a1205;border-color:#f3d27a;font-family:inherit;cursor:pointer}.soc.mail svg{width:16px;height:16px;margin-right:6px}
small.en{font:500 .42em "Segoe UI",sans-serif;letter-spacing:0;color:#9aa5b8;-webkit-text-fill-color:#9aa5b8;vertical-align:middle;margin-left:6px}
summary small.en{font-size:.8em}
.mtags{display:flex;flex-wrap:wrap;gap:5px;margin:4px 0 8px}
.mtags span{padding:2px 8px;border-radius:3px;font-size:12px;font-weight:600;background:#1e2738;border:1px solid #3a4760;color:#c9d6ee}
.legend{padding:10px 14px;border-left:3px solid var(--gold);background:#141a25;border-radius:4px}
.spells{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:6px;margin:8px 0 18px}
.spell{display:flex;align-items:center;gap:8px;padding:5px 8px;border:1px solid #2c3444;border-radius:5px;background:#0f141d}
.spell img{width:28px;height:28px;border-radius:4px}.spell b{font-size:13px;font-weight:600}.spell small{margin-left:auto;color:#8f9bb0;font-size:11px;white-space:nowrap}
.spells.later .spell{opacity:.7}
.mm-box{margin:0 0 22px;padding:20px 22px;border:1px solid #b597eb88;border-radius:10px;background:linear-gradient(120deg,#2a1d40,#111622)}
.mm-box h2{margin:0 0 8px;color:#d9c6ff}.mm-box .eyebrow{color:#b597eb;margin:0}
table.keys{border-collapse:collapse;width:100%;margin:10px 0}.keys th,.keys td{padding:9px 12px;border-bottom:1px solid #2c3444;text-align:left;vertical-align:top}.keys th{color:var(--gold);white-space:nowrap;width:1%}
.prepare ol{margin:0;padding-left:22px}.prepare li{margin:6px 0}
.class-chips{position:static!important;border:0!important;background:none!important}
.media-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.media-stats div{padding:16px;border:1px solid #3b3222;border-radius:8px;background:#0f141d;text-align:center}
.media-stats b{display:block;font:700 24px "Cinzel",Georgia,serif;color:var(--gold)}.media-stats span{font-size:13px;color:#aab4c4}
.brands,.codes{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
.brand,.code{display:block;padding:16px;border:1px solid #2c3444;border-radius:8px;background:#0f141d;text-decoration:none}
.brand strong,.code strong{display:block;font:700 18px "Cinzel",Georgia,serif;color:var(--gold)}
.brand small,.code small{display:block;color:#aab4c4;margin:2px 0 8px}.brand span,.code span{font-size:13px;color:#dfe5ee}
.code{border-color:#6b5426}.code:hover{border-color:var(--gold)}.code b{color:#ffe7a6;letter-spacing:.04em}
.quick{display:flex;flex-wrap:wrap}.quick a{display:inline-block;border:1px solid #4b4330;border-radius:3px;text-decoration:none;padding:8px 13px;background:#141a25;color:#eef2f8}
.apartados{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:0 0 10px}
.apartado{display:flex;align-items:center;gap:14px;padding:16px;border:1px solid #3b3222;border-radius:10px;background:linear-gradient(160deg,#171d29,#0d1119);text-decoration:none;transition:border-color .15s,transform .15s}
.apartado:hover{border-color:var(--gold);transform:translateY(-2px)}
.apartado img{width:52px;height:52px;border-radius:9px;border:2px solid #c99a3c;flex:none;object-fit:cover}
.apartado strong{display:block;font:700 18px "Cinzel",Georgia,serif;color:var(--gold)}.apartado small{display:block;color:#b6c0d0;font-size:13px;line-height:1.4;margin-top:2px}
.addons{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;text-align:left}
.addon{position:relative;display:flex;gap:16px;align-items:flex-start;padding:18px;border:1px solid #2c3444;border-radius:10px;background:linear-gradient(160deg,#171d29,#0d1119)}
.addon:hover{border-color:var(--gold)}.addon img{width:56px;height:56px;border-radius:9px;border:2px solid #c99a3c;flex:none}
.addon .rank{position:absolute;top:-10px;left:-10px;width:30px;height:30px;border-radius:50%;background:linear-gradient(#ffd97a,#b8842c);color:#1b1204;font:700 15px "Cinzel",Georgia,serif;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 8px #000a}
.addon h3{margin:2px 0 6px;color:var(--gold)}.addon .eyebrow{margin:0}.addon p{margin:0 0 8px;color:#dfe5ee}.addon q{display:block;margin:0 0 12px;color:#c9b58a;font-style:italic}
.sponsor-box{display:flex;align-items:center;justify-content:space-between;gap:18px;flex-wrap:wrap;margin:0 0 10px;padding:20px 22px;border:1px solid #c99a3c88;border-radius:10px;background:linear-gradient(120deg,#2a2210,#0d1119);text-align:left}
.sponsor-box h3{margin:0 0 6px;color:var(--gold)}.sponsor-box p{margin:0;color:#dfe5ee;max-width:680px}.sponsor-box .eyebrow{margin:0}.sponsor-box b{color:#ffe7a6}
@media(max-width:820px){.addons{grid-template-columns:1fr}}
.beta-cta{display:flex;gap:22px;align-items:center;flex-wrap:wrap;margin:26px 0;padding:24px 26px;border:2px solid #3ddc84;border-radius:12px;background:linear-gradient(120deg,#0d3b22,#0b1410 70%);box-shadow:0 0 30px #3ddc8433;text-align:left}
.beta-cta>div{flex:1;min-width:240px}.beta-cta h2,.beta-cta h3{margin:4px 0 8px;color:#b6f5cb}.beta-cta h2{font-size:clamp(24px,3.6vw,34px)}.beta-cta .eyebrow{color:#7ee0a0;margin:0}
.beta-cta p{color:#e6f5ec}.beta-cta.home{text-align:center;justify-content:center}.beta-cta.home>div{max-width:820px;margin:0 auto}.beta-cta.home .mini-pasos{display:inline-block;text-align:left;margin:4px auto 12px}.beta-cta.home .actions{justify-content:center}.beta-cta .soc-row{flex-basis:100%;justify-content:center;margin:4px 0 0}
.beta-face{width:96px;height:96px;border-radius:50%;border:3px solid #3ddc84;box-shadow:0 0 0 5px #0b1410;flex:none}
.mini-pasos{margin:8px 0 14px;padding-left:22px;color:#fff;font-weight:600}.mini-pasos li{margin:4px 0}
.pasos{list-style:none;counter-reset:paso;margin:0;padding:0;display:grid;gap:10px}
.pasos li{counter-increment:paso;position:relative;padding:14px 16px 14px 58px;border:1px solid #2c3444;border-radius:8px;background:#0f141d}
.pasos li:before{content:counter(paso);position:absolute;left:14px;top:12px;width:30px;height:30px;border-radius:50%;background:linear-gradient(#ffd97a,#b8842c);color:#1b1204;font:700 15px "Cinzel",Georgia,serif;display:flex;align-items:center;justify-content:center}
.pasos strong{display:block;color:var(--gold);font-size:16px}.pasos span{color:#dfe5ee}.pasos a{color:#ffe7a6}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:14px}.fact{padding:18px;border-radius:10px;border:1px solid #2fae6288;background:#0f1a14}.fact.wait{border-color:#c99a3c88;background:#1b1810}
.fact h3{margin:0 0 8px;color:#b6f5cb}.fact.wait h3{color:#ffe7a6}.fact ul{margin:0;padding-left:20px}.fact li{margin:6px 0;color:#dfe5ee}
.news-card{position:relative;display:block;padding:22px 24px;border:2px solid #3ddc84;border-radius:12px;background:linear-gradient(120deg,#0d3b22,#0b1410 70%);text-decoration:none;text-align:center;cursor:pointer;transition:box-shadow .2s,transform .2s;margin-bottom:10px}.news-card:hover{transform:translateY(-2px)}.lanz-inicio>.lead{text-align:center;max-width:820px;margin-left:auto;margin-right:auto}
.news-card:hover{box-shadow:0 0 24px #3ddc8444}.news-card.home-reserva{text-align:center;padding-top:30px;margin:0 0 26px;border-color:#c99a3c;background:linear-gradient(120deg,#2a2210,#0b0d12 70%)}.news-card.home-reserva:hover{box-shadow:0 0 24px #e8b84a44}.news-card.home-reserva .eyebrow{color:#e8b84a}.news-card.home-reserva>span:last-child{display:flex;flex-direction:column;align-items:center}.news-card.home-reserva p{max-width:720px;margin-left:auto;margin-right:auto}.news-card.home-reserva .badge-new{background:#8a5a12}.news-card h3{margin:4px 0 6px;font-size:22px;color:#fff}.news-card p{color:#d7f3e2}.news-card .eyebrow{color:#7ee0a0;margin:0}
.badge-new{position:absolute;top:-11px;right:18px;padding:3px 10px;border-radius:4px;background:#c81e1e;color:#fff;font:700 12px "Segoe UI",sans-serif;letter-spacing:.08em}
@media(max-width:700px){.facts{grid-template-columns:1fr}.beta-face{width:72px;height:72px}}
main{overflow-x:clip}.tile .fine{display:block;margin-top:6px;opacity:.8}''' + __import__('forever_portal').CSS + __import__('guias_portal').CSS + __import__('macros_portal').CSS + '''
footer.site-foot{position:relative;margin:64px calc(50% - 50vw) -72px;padding:44px 0 28px;border-top:1px solid var(--gold-line);font-size:14px;color:#aab4c4;
background:linear-gradient(180deg,#0b0e15f2,#05070bfa),url("{base}assets/horde.png") center 30%/cover;box-shadow:inset 0 1px 0 #f3c76a1f}
footer.site-foot:before{content:"";position:absolute;left:0;right:0;top:0;height:3px;background:linear-gradient(90deg,transparent,#c99a3c,transparent)}
.foot-in{max-width:1160px;margin:0 auto;padding:0 24px}
.foot-grid{display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr 1fr;gap:24px}
.foot-grid h4{margin:4px 0 12px;font:700 13px "Cinzel",Georgia,serif;letter-spacing:.12em;text-transform:uppercase;color:#f4d27a}
.foot-col a{display:block;color:#e8b84a;text-decoration:none;padding:3px 0;font-size:14px}.foot-col a:hover{color:#ffe7a6;text-decoration:underline}
.foot-icons{display:flex;flex-wrap:wrap;gap:8px}
.foot-icons .ico{display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:50%;background:#1a2130;border:1px solid #2f3a4f;color:#cfd6e3;transition:all .15s}
.foot-icons .ico .rrss-icon{width:18px;height:18px;margin:0}
.foot-icons .ico:hover{transform:translateY(-2px);color:#fff}.foot-icons .tw:hover{background:#9146ff}.foot-icons .yt:hover{background:#e62117}.foot-icons .kick:hover{background:#53fc18;color:#0b0b0b}
.foot-icons .tt:hover{background:#111}.foot-icons .x:hover{background:#000}.foot-icons .ig:hover{background:#dd2a7b}.foot-icons .dc:hover{background:#5865f2}
.foot-mini{display:flex;flex-wrap:wrap;gap:4px 0;margin-top:10px!important}.foot-mini a{color:#a99a7c;text-decoration:none;padding:0 10px;border-left:1px solid #3a4253}.foot-mini a:first-child{padding-left:0;border-left:0}.foot-mini a:hover{color:#ffe7a6}
.foot-brand .brand{display:inline-flex;align-items:center;gap:10px;text-decoration:none}.foot-brand .crest{width:28px;height:32px}
.foot-brand .brand b{display:block;font:700 17px "Cinzel",Georgia,serif;color:var(--gold);letter-spacing:.08em}.foot-brand .brand small{display:block;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#a99a7c}
.foot-brand p{margin:12px 0}
.foot-soc{display:flex;flex-wrap:wrap;gap:6px}.foot-soc .soc{padding:6px 9px;font-size:12px}.foot-soc .rrss-icon{width:16px;height:16px;margin-right:5px}
.foot-partners{margin-top:26px;padding:16px;border:1px solid #3b3222;border-radius:10px;background:#0f141d}
.foot-partners h4{margin:0 0 10px;font:700 13px "Cinzel",Georgia,serif;letter-spacing:.1em;color:var(--gold)}
.foot-partners div{display:flex;flex-wrap:wrap;gap:8px}
.foot-partners a{display:inline-flex;align-items:baseline;gap:8px;padding:7px 12px;border:1px solid #4b4330;border-radius:6px;background:#141a25;text-decoration:none;color:#eef2f8}
.foot-partners a:hover{border-color:var(--gold)}.foot-partners small{color:#c9b58a;font-size:12px}.foot-partners a.more{border-style:dashed;color:#c9b58a}
.foot-legal{margin-top:26px;padding-top:14px;border-top:1px solid #222a37;font-size:12px;color:#7f8a9c}.foot-legal p{margin:4px 0}.foot-legal a{color:#a99a7c}
@media(max-width:900px){.apartados{grid-template-columns:1fr 1fr}.foot-grid{grid-template-columns:1fr 1fr}.foot-brand{grid-column:1/-1}}
/* Van 15-10: pie centrado, sin cosas a media línea; patrocinadores en recuadros iguales con el código debajo */
.foot-grid{grid-template-columns:repeat(4,1fr);text-align:center;gap:20px 24px}
.foot-brand{grid-column:1/-1;display:flex;flex-direction:column;align-items:center;max-width:640px;margin:0 auto 8px}.foot-brand p{margin:10px 0 14px}/* Van 16-10: la frase del pie con toque mágico: Cinzel dorada con brillo y adornos */.foot-brand>p{position:relative;max-width:560px;margin:16px auto 18px;padding:14px 22px;font:700 clamp(15px,1.6vw,18px)/1.55 "Cinzel",Georgia,serif;letter-spacing:.04em;text-align:center;background:linear-gradient(90deg,#c8963a,#f7e2a1 30%,#fff4cf 50%,#f7e2a1 70%,#c8963a);background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 10px #e8b84a40);animation:pieBrillo 7s linear infinite}.foot-brand>p:before,.foot-brand>p:after{content:"";position:absolute;left:50%;width:min(320px,70%);height:1px;transform:translateX(-50%);background:linear-gradient(90deg,transparent,#e8b84a,transparent)}.foot-brand>p:before{top:0}.foot-brand>p:after{bottom:0}@keyframes pieBrillo{to{background-position:-200% center}}@media(prefers-reduced-motion:reduce){.foot-brand>p{animation:none}}
.foot-icons{justify-content:center;flex-wrap:nowrap;gap:10px}.foot-icons .ico{width:42px;height:42px;border:0;color:#fff;box-shadow:0 3px 10px #0008}.foot-icons .ico .rrss-icon{width:21px;height:21px}.foot-icons .tw,.foot-icons .tw:hover{background:#9146ff}.foot-icons .yt,.foot-icons .yt:hover{background:#e62117}.foot-icons .kick,.foot-icons .kick:hover{background:#53fc18;color:#0b0b0b}.foot-icons .tt,.foot-icons .tt:hover{background:linear-gradient(135deg,#25f4ee,#111 45%,#111 55%,#fe2c55)}.foot-icons .x,.foot-icons .x:hover{background:#000;box-shadow:0 0 0 1px #3a4253,0 3px 10px #0008}.foot-icons .ig,.foot-icons .ig:hover{background:radial-gradient(circle at 30% 107%,#fdf497 0,#fd5949 45%,#d6249f 60%,#285aeb 90%)}.foot-icons .dc,.foot-icons .dc:hover{background:#5865f2}.foot-icons .ico:hover{transform:translateY(-3px) scale(1.06);filter:brightness(1.12)}.foot-icons .tw .rrss-icon path+path{stroke:#9146ff}.foot-icons .yt .rrss-icon path{fill:#e62117}
.foot-partners{text-align:center}.foot-partners h4{margin-bottom:12px}
.foot-partners>div{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}@media(max-width:900px){.foot-partners>div{grid-template-columns:repeat(3,1fr)}}
.foot-partners a{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:62px;padding:8px 10px;text-align:center}
.foot-partners a small{display:block;font-size:11.5px}
/* Van 16-10: fondo fijo de toda la web, Alianza (Ventormenta) a la izquierda y Horda (Orgrimmar) a la derecha; se funden al centro, donde va el texto */body{background:#05070d!important}body:before,body:after{content:"";position:fixed;top:0;bottom:0;width:62vw;z-index:-1;pointer-events:none;background-size:cover;background-repeat:no-repeat}body:before{left:0;background-image:linear-gradient(rgba(5,8,16,.42),rgba(5,8,16,.62)),url("{base}assets/alliance.png");background-position:35% center;-webkit-mask-image:linear-gradient(90deg,#000 45%,transparent 100%);mask-image:linear-gradient(90deg,#000 45%,transparent 100%)}body:after{right:0;background-image:linear-gradient(rgba(5,8,16,.42),rgba(5,8,16,.62)),url("{base}assets/horde.png");background-position:60% center;-webkit-mask-image:linear-gradient(270deg,#000 45%,transparent 100%);mask-image:linear-gradient(270deg,#000 45%,transparent 100%)}@media(max-width:700px){body:before{display:none}body:after{width:100vw;-webkit-mask-image:none;mask-image:none;background-image:linear-gradient(rgba(5,8,16,.78),rgba(5,8,16,.86)),url("{base}assets/horde.png")}}.avisos{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:6px 0 18px}.aviso{position:relative;display:flex;flex-direction:column;gap:6px;padding:16px 18px 14px;border:1px solid #24466b;border-left:3px solid #148eff;border-radius:10px;background:linear-gradient(170deg,#0f1a2b,#0a0f18);text-decoration:none;color:#dfe5ee;transition:transform .15s,border-color .15s}.aviso:hover{border-color:#148eff;transform:translateY(-2px)}.aviso-meta{font:700 11px/1.35 "Segoe UI",sans-serif;letter-spacing:.07em;text-transform:uppercase;color:#6fb6ff}.aviso b{color:#fff;font-size:16px;line-height:1.3}.aviso-txt{flex:1;font-size:13.5px;line-height:1.5;color:#aab4c4}.aviso-mas{font-size:13px;font-weight:700;color:#e8b84a}@media(max-width:900px){.avisos{grid-template-columns:1fr}}.foot-icons .mail,.foot-icons .mail:hover{background:linear-gradient(#f3c76a,#c99a3c);color:#14100a;border:0;cursor:pointer;font:inherit}.correo-ver{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px 12px;margin:12px auto 0;padding:9px 14px;width:fit-content;border:1px solid #6b5a2e;border-radius:999px;background:#14100a;color:#ffe7a6;font-size:14px}.correo-ver a{color:#ffe7a6;font-weight:700}.correo-ver button{padding:4px 12px;border:1px solid #6b5a2e;border-radius:999px;background:#2a200c;color:#ffe7a6;cursor:pointer;font:inherit;font-size:13px}button.btn[data-correo]{display:inline-flex;align-items:center;gap:8px;cursor:pointer;font:inherit}button.btn[data-correo] .rrss-icon{width:18px;height:18px}.car{position:relative;margin:0 0 26px;border:1px solid #6b5a2e;border-radius:14px;overflow:hidden;box-shadow:0 14px 40px #000a}.car-vista{overflow:hidden}.car-pista{display:flex;transition:transform .6s cubic-bezier(.4,0,.2,1)}.car-slide{flex:0 0 100%;min-height:340px;display:flex;align-items:center;justify-content:center;text-align:center;padding:40px 76px 56px;background-size:cover;background-position:center;text-decoration:none;color:#eef2f8;box-sizing:border-box}.car-txt{max-width:740px}.car-txt .eyebrow{margin:0}.car-txt h2{margin:8px 0 10px;font-size:clamp(26px,3.6vw,40px);color:#ffe7a6}.car-txt p{margin:0 auto 14px;color:#dfe5ee;max-width:640px}.car-slide:hover h2{color:#fff;text-shadow:0 0 18px #f3c76acc}.cs-horda{background-image:linear-gradient(rgba(6,8,14,.68),rgba(6,8,14,.8)),url("{base}assets/horde.png")}.cs-alianza{background-image:linear-gradient(rgba(6,8,14,.66),rgba(6,8,14,.8)),url("{base}assets/alliance.png")}.cs-halloween{background-image:radial-gradient(ellipse at 50% 100%,#ff7a1a66,transparent 65%),linear-gradient(rgba(30,12,4,.72),rgba(8,5,3,.88)),url("{base}assets/warlock.jpg")}.cs-torneo{background-image:linear-gradient(rgba(40,6,8,.72),rgba(10,6,8,.85)),url("{base}assets/horde.png");background-position:center 30%}.cs-blizz{background-image:radial-gradient(ellipse at 50% 0,#148eff55,transparent 60%),linear-gradient(rgba(6,12,24,.8),rgba(5,9,18,.9)),url("{base}assets/alliance.png")}.cs-web{background-image:radial-gradient(ellipse at 50% 100%,#e8b84a40,transparent 60%),linear-gradient(rgba(6,8,14,.78),rgba(6,8,14,.88)),url("{base}assets/horde.png");background-position:center 70%}.car-flecha{position:absolute;top:50%;z-index:2;width:44px;height:44px;margin-top:-22px;border:1px solid #6b5a2e;border-radius:50%;background:#0b0f16cc;color:#ffe7a6;font-size:28px;line-height:1;cursor:pointer}.car-flecha:hover{border-color:#e8b84a}.car-flecha.prev{left:14px}.car-flecha.next{right:14px}.car-puntos{position:absolute;left:0;right:0;bottom:16px;z-index:2;display:flex;justify-content:center;gap:8px}.car-puntos button{width:10px;height:10px;padding:0;border:0;border-radius:5px;background:#ffffff55;cursor:pointer;transition:width .3s,background .3s}.car-puntos button.on{width:28px;background:#e8b84a}.car.solo .car-flecha,.car.solo .car-puntos{display:none}@media(max-width:700px){.car-slide{min-height:300px;padding:28px 18px 52px}.car-flecha{display:none}}@media(prefers-reduced-motion:reduce){.car-pista{transition:none}}.lienzo{margin:14px 0 0;padding:26px 32px 34px;border:1px solid #3b3222;border-radius:16px;background:linear-gradient(180deg,rgba(10,13,21,.88),rgba(7,9,15,.92));box-shadow:0 22px 60px #000b,inset 0 1px 0 #ffffff0a;-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px)}@media(max-width:700px){.lienzo{margin-top:8px;padding:16px 14px 24px;border-radius:12px}}/* Van 17-10: modo Retail, tono Midnight (violeta del Vacío) en vez de Alianza/Horda */html.modo-retail body{background:#07050f!important}/* Van 17-10: fondo de Retail, Lunargenta (capital de Midnight; arte oficial de Blizzard teñido de lila con tintar_lunargenta.py) */html.modo-retail body:before{width:100vw;-webkit-mask-image:none;mask-image:none;display:block;background-image:radial-gradient(ellipse at 50% 0,#7b3fd633,transparent 60%),linear-gradient(rgba(7,5,15,.12),rgba(7,5,15,.38) 65%,rgba(7,5,15,.7)),url("{base}assets/lunargenta.jpg");background-position:center top;background-size:cover}@media(max-width:700px){html.modo-retail body:before{background-position:38% top}html.modo-retail body:after{display:none}}html.modo-retail body:after{display:none}html.modo-retail .lienzo{border-color:#4a2f7a;box-shadow:0 22px 60px #000b,0 0 40px #7b3fd622,inset 0 1px 0 #ffffff0a}html.modo-retail .eyebrow{color:#b98cff}@font-face{font-family:"Cinzel Decorative";src:url("{base}assets/fonts/cinzel-decorative-700.woff2") format("woff2");font-weight:700;font-display:swap}@font-face{font-family:"Cinzel Decorative";src:url("{base}assets/fonts/cinzel-decorative-900.woff2") format("woff2");font-weight:900;font-display:swap}@font-face{font-family:"Marcellus SC";src:url("{base}assets/fonts/marcellus-sc.woff2") format("woff2");font-weight:400;font-display:swap}/* Van 17-10: letras de Retail con aire de logo de WoW (Cinzel Decorative en títulos, Marcellus SC en subtítulos) */html.modo-retail main h1{font-family:"Cinzel Decorative",Cinzel,Georgia,serif!important;font-weight:900!important;letter-spacing:.005em;background:linear-gradient(180deg,#fffbe8 0%,#ffe08a 38%,#d9a53f 62%,#8a5a1c 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 2px 0 #1a0d33) drop-shadow(0 0 1px #000) drop-shadow(0 0 22px #9a5cffaa)}html.modo-retail main h2,html.modo-retail main h3,html.modo-retail .r-card strong,html.modo-retail .r-mm strong,html.modo-retail .r-jefe strong,html.modo-retail .r-tl-i b{font-family:"Marcellus SC",Cinzel,Georgia,serif!important;font-weight:400!important;letter-spacing:.03em}html.modo-retail main h2{color:#f3d58c;text-shadow:0 0 14px #8b4fe466}html.modo-retail main h2.r-clsh{color:var(--c);text-shadow:0 0 14px var(--c)}html.modo-retail main h1{font-size:clamp(28px,4.6vw,52px)!important;line-height:1.12;font-variant-ligatures:none;font-feature-settings:"liga" 0,"dlig" 0}html.modo-retail .eyebrow{font-family:"Marcellus SC",sans-serif;letter-spacing:.14em}/* Van 21-10: horas de México, Chile y Argentina tras el asterisco */.latam{display:block;margin-top:6px;font-size:13px;line-height:1.45;color:#9aa6b8}/* Van 15-10: botón suelto al final de una caja, centrado */.prepare .actions{justify-content:center}.addon>div>a.btn,.prize>a.btn,.road>a.btn,.detail-body>a.calc-open{display:flex;width:fit-content;margin-left:auto;margin-right:auto}.cuadra-g{display:flex!important;flex-wrap:wrap;justify-content:center;gap:var(--g)!important}.cuadra-g>*{flex:0 0 calc((100% - (var(--cols) - 1) * var(--g)) / var(--cols));max-width:calc((100% - (var(--cols) - 1) * var(--g)) / var(--cols));min-width:0;box-sizing:border-box}.cuadra-g>.cuadra-sobra{display:none!important}.cuadra-c{justify-content:center;margin-left:auto!important;margin-right:auto!important}.quick,.race-chips,.mtags,.race-classes,.class-chips,.fnav,.soc-row{justify-content:center}.foot-legal{text-align:center}.foot-legal p{text-wrap:balance}.foot-mini{justify-content:center}
@media(max-width:600px){.foot-partners>div{grid-template-columns:1fr 1fr}}
@media(max-width:560px){.apartados{grid-template-columns:1fr}}
@media(max-width:820px){.media-stats{grid-template-columns:1fr 1fr}}
@media(max-width:1260px) and (min-width:1101px){header.site nav a,header.site .menu-btn{padding:21px 7px;font-size:13px}header.site .brand small{display:none}header.site nav a.live{padding:7px 10px}}
@media(max-width:820px){.tfo-stats{grid-template-columns:1fr 1fr}.roads,.cards3,.featured,.about{grid-template-columns:1fr}.avatar{width:160px;height:160px;margin:auto}}
'''

# Van 16-10: contador de visitas sin cookies (Cloudflare Web Analytics, cuenta de Van, sitio muchamielwow.github.io). El token es público.
CONTADOR = "<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{\"token\": \"a44ebced14ee440689bb5279b40e31e3\"}'></script>"

LIVE_JS = r'''/* Van 16-10: botón para volver arriba en todas las páginas (sale al bajar) */(function(){var en=(document.documentElement.lang||'').indexOf('en')===0,b=document.createElement('button'),s=document.createElement('style');s.textContent='.subir{position:fixed;right:22px;bottom:22px;z-index:60;width:48px;height:48px;border-radius:50%;border:1px solid #f3d27a;background:linear-gradient(#e8bf55,#a87a24);color:#1a1205;font:900 22px/1 Georgia,serif;cursor:pointer;box-shadow:0 4px 16px #000a,0 0 12px #e8b84a55;opacity:0;visibility:hidden;transform:translateY(10px);transition:opacity .25s,transform .25s,visibility .25s}.subir.ver{opacity:1;visibility:visible;transform:none}.subir:hover{filter:brightness(1.12);box-shadow:0 4px 16px #000a,0 0 20px #f3c76a99}.subir:focus-visible{outline:2px solid #fff;outline-offset:3px}@media(max-width:600px){.subir{right:14px;bottom:14px;width:44px;height:44px}}';document.head.appendChild(s);b.type='button';b.className='subir';b.textContent='▲';b.title=en?'Back to top':'Volver arriba';b.setAttribute('aria-label',b.title);b.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'})});document.body.appendChild(b);var f=function(){b.classList.toggle('ver',window.scrollY>500)};window.addEventListener('scroll',f,{passive:true});f()})();
document.addEventListener('click',function(e){var a=e.target.closest('a[data-abre]');if(!a)return;var d=document.getElementById(a.getAttribute('href').slice(1));if(!d)return;e.preventDefault();d.open=true;d.scrollIntoView({behavior:'smooth',block:'start'});history.replaceState(null,'',a.getAttribute('href'))});(function(){var h=location.hash&&document.getElementById(location.hash.slice(1));if(h&&h.tagName==='DETAILS'){h.open=true;for(var p=h.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true}})();
document.addEventListener('click',function(e){var b=e.target.closest('[data-correo]');if(!b)return;e.preventDefault();var EN=document.documentElement.lang==='en',m=b.getAttribute('data-correo').replace('|','@'),h=b.closest('.foot-icons,.actions,.soc-row')||b,v=h.nextElementSibling;if(v&&v.classList.contains('correo-ver')){v.remove();return}v=document.createElement('p');v.className='correo-ver';v.innerHTML='<span>'+(EN?'Email:':'Correo:')+'</span><a href="mailto:'+m+'">'+m+'</a><button type="button">'+(EN?'Copy':'Copiar')+'</button>';h.after(v);v.querySelector('button').onclick=function(){var t=this;(navigator.clipboard?navigator.clipboard.writeText(m):Promise.reject()).then(function(){t.textContent=EN?'Copied':'Copiado'},function(){t.textContent=m})}});
(function(){
var CH='muchamiel',KEY='mm-live3',root=document.documentElement,EN=root.lang==='en';
var URLS={tw:'https://www.twitch.tv/'+CH,kick:'https://kick.com/'+CH,yt:'https://www.youtube.com/@'+CH+'/live'},NAMES={tw:'Twitch',kick:'Kick',yt:'YouTube'};var BASE=(document.currentScript&&document.currentScript.src||'').replace(/assets\/live\.js.*$/,'');
function store(v){try{sessionStorage.setItem(KEY,JSON.stringify({t:Date.now(),v:v}))}catch(e){}}
function cached(){try{var c=JSON.parse(sessionStorage.getItem(KEY));if(c&&Date.now()-c.t<90000)return c.v}catch(e){}return null}
function chips(v){return ['tw','kick','yt'].map(function(p){var u=p==='yt'?(v.ytUrl||URLS.yt):URLS[p];return '<a class="lp '+p+(v[p]?'':' off')+'" href="'+u+'" target="_blank" rel="noopener noreferrer" title="'+NAMES[p]+(v[p]?(EN?': live':': en directo'):(EN?': offline':': sin directo'))+'">'+NAMES[p]+(v[p]?'':' · offline')+'</a>'}).join('')}
function apply(v){var on=!!(v.tw||v.kick||v.yt);root.classList.toggle('is-live',on);
document.querySelectorAll('a.live').forEach(function(a){a.textContent=on?(EN?'LIVE':'EN DIRECTO'):'OFFLINE';a.title=on?'Live':'Offline'});
document.querySelectorAll('.drop-live').forEach(function(d){d.innerHTML=['tw','kick','yt'].map(function(p){var u=p==='yt'?(v.ytUrl||URLS.yt):URLS[p];return v[p]?'<a class="lp-item '+p+'" href="'+u+'" target="_blank" rel="noopener noreferrer" title="Live"><span>'+NAMES[p]+'</span><b class="est"></b></a>':'<a class="lp-item '+p+' off" href="'+u+'" target="_blank" rel="noopener noreferrer" title="Offline"><span>'+NAMES[p]+'</span><b class="est"></b></a>'}).join('')})}
function txt(u){return fetch(u,{cache:'no-store'}).then(function(r){return r.ok?r.text():''}).catch(function(){return ''})}
function check(){var c=cached();if(c){apply(c);return}
Promise.all([txt('https://decapi.me/twitch/uptime/'+CH),fetch('https://kick.com/api/v2/channels/'+CH+'/livestream',{cache:'no-store'}).then(function(r){return r.ok?r.json():{}}).catch(function(){return {}}),fetch(BASE+'datos/directo.json?v='+Math.floor(Date.now()/6e4),{cache:'no-store'}).then(function(r){return r.ok?r.json():{}}).catch(function(){return {}})]).then(function(r){
var tw=!!r[0]&&!/offline|error|not found|invalid/i.test(r[0]),k=r[1]&&r[1].data?r[1].data:null,y=r[2]||{},v={tw:tw,kick:!!k,yt:!!y.youtube,ytUrl:y.url||'',title:k&&k.session_title||y.titulo||''};
if(tw&&!v.title)return txt('https://decapi.me/twitch/title/'+CH).then(function(t){v.title=t;store(v);apply(v)});store(v);apply(v)})}
document.querySelectorAll('.menu-btn').forEach(function(b){var m=b.parentNode;b.addEventListener('click',function(e){e.stopPropagation();var o=m.classList.toggle('open');b.setAttribute('aria-expanded',o);if(!o)b.blur()})});document.addEventListener('click',function(){document.querySelectorAll('.menu.open').forEach(function(m){m.classList.remove('open');m.firstChild.setAttribute('aria-expanded','false');if(document.activeElement&&m.contains(document.activeElement))document.activeElement.blur()})});
document.querySelectorAll('.menu-live>a.live').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();var m=a.parentNode,o=m.classList.toggle('open');a.setAttribute('aria-expanded',o)})});
check();setInterval(check,120000);
document.querySelectorAll('[data-twitch-followers]').forEach(function(el){txt('https://decapi.me/twitch/followcount/'+CH).then(function(t){var n=parseInt(t,10);if(n>0)el.textContent=String(n).replace(/\B(?=(\d{3})+(?!\d))/g,EN?',':'.')})});document.querySelectorAll('[data-kick-followers]').forEach(function(el){fetch('https://kick.com/api/v2/channels/'+CH,{cache:'no-store'}).then(function(r){return r.ok?r.json():{}}).then(function(d){var n=parseInt(d&&d.followers_count,10);if(n>0)el.textContent=String(n).replace(/\B(?=(\d{3})+(?!\d))/g,EN?',':'.')}).catch(function(){})});
/* Van 30-10: suscriptores de YouTube al día (datos/youtube.json, lo escribe la tarea de GitHub cada 20 min) */document.querySelector('[data-yt-subs]')&&fetch(BASE+'datos/youtube.json?v='+Math.floor(Date.now()/6e5),{cache:'no-store'}).then(function(r){return r.ok?r.json():{}}).then(function(d){var n=+d.subs;if(!(n>0))return;var k=(n/1000).toFixed(1);document.querySelectorAll('[data-yt-subs]').forEach(function(el){el.textContent=EN?k:k.replace('.',',')});document.querySelectorAll('[data-yt-bar]').forEach(function(el){el.style.width=Math.min(100,n/1000)+'%'});document.querySelectorAll('[data-yt-80]').forEach(function(el){el.textContent=n>=90000?(EN?'(done!)':'(¡conseguido!)'):(EN?'(almost!)':'(¡casi!)')})}).catch(function(){});
document.querySelectorAll('[data-countdown]').forEach(function(el){var d=new Date(el.getAttribute('data-countdown')+'T00:00:00'),now=new Date(),days=Math.ceil((d-now)/864e5);
el.textContent=EN?(days>1?days+' days':days===1?'Tomorrow!':days>=-1?'Today!':'Finished'):(days>1?days+' días':days===1?'¡Mañana!':days>=-1?'¡Es hoy!':'Terminado')});
})();'''


def fecha(iso):
    y, m, d = iso.split('-')
    return f'{int(d)} {MESES[int(m) - 1]} {y}'


def limpia(t):
    return re.sub(r'\s*💥\s*', ' · ', t).strip(' ·')


def vcard(v, kind):
    vid, iso, dur, title = v
    url = f'https://www.youtube.com/shorts/{vid}' if kind == 'short' else f'https://www.youtube.com/watch?v={vid}'
    img = f'https://i.ytimg.com/vi/{vid}/' + ('hqdefault.jpg' if kind == 'short' else 'mqdefault.jpg')
    badge = '<b class="badge">DIRECTO</b>' if kind == 'live' else ('<b class="badge">SHORT</b>' if kind == 'short' else '')
    return (f'<a class="vcard" href="{url}" target="_blank" rel="noopener noreferrer"><span class="thumb"><img loading="lazy" src="{img}" alt="">'
            + (f'<em>{dur}</em>' if dur else '') + badge + f'</span><strong>{E(limpia(title))}</strong><small>{fecha(iso)}</small></a>')


SOCIALS = [('Twitch', TWITCH, 'tw'), ('YouTube', YT_SUB, 'yt'), ('Kick', KICK, 'kick'), ('TikTok', 'https://www.tiktok.com/@muchamielwow', 'tt'),
           ('X / Twitter', 'https://twitter.com/Muchamiel_', 'x'), ('Instagram', 'https://www.instagram.com/muchamiel_/', 'ig'), ('Discord', DISCORD, 'dc')]
DISCORD_SVG = '<svg class="rrss-icon" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M20 5.3A17 17 0 0 0 15.7 4l-.5 1a15.6 15.6 0 0 0-4.4 0l-.5-1A17 17 0 0 0 6 5.3 17.6 17.6 0 0 0 3 17.2 17 17 0 0 0 8.2 20l1.1-1.8a11 11 0 0 1-1.7-.8l.4-.3a12.2 12.2 0 0 0 10 0l.4.3-1.7.8 1.1 1.8a17 17 0 0 0 5.2-2.8A17.6 17.6 0 0 0 20 5.3zM9.3 14.8c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2zm5.4 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2z"/></svg>'


def socials_row(correo=False):
    from embellecer_portal import social_icon
    out = ''
    for label, url, cls in SOCIALS:
        icon = DISCORD_SVG if label == 'Discord' else social_icon(label).replace('fill="#fff"', 'fill="#0c1017"').replace('stroke="#fff"', 'stroke="#0c1017"')
        out += f'<a class="soc {cls}" href="{url}" target="_blank" rel="noopener noreferrer">{icon}{label}</a>'
    if correo:  # Van 16-10: el correo como una red más, en la misma fila (antes, botón suelto debajo que saltaba de línea)
        out += f'<button type="button" class="soc mail" {CORREO_DATA}>{MAIL_SVG}Correo</button>'
    return '<div class="soc-row">' + out + '</div>'


def tfo(base, page=False):
    more = '' if page else f'<a class="btn ghost" href="{base}torneo/">Todo sobre el torneo</a>'
    return (f'<section class="tfo" id="torneo"><p class="eyebrow">TORNEO PVP · 17 Y 18 DE OCTUBRE</p><h2>The Forever Open 1v1 Tournament</h2>'
            '<div class="tfo-stats"><div><b>100.000 $</b><span>premio total</span></div><div><b>50.000 $</b><span>para el campeón</span></div>'
            '<div><b>5.555 $</b><span>al mejor de cada clase</span></div><div><b data-countdown="2026-10-17">17 oct</b><span>para empezar</span></div></div>'
            '<p>Muchamiel compite con su <strong>Brujo No-muerto</strong> y lleva semanas preparándolo en directo. <strong>Ese fin de semana, ven a animarle</strong>: '
            'cuantos más seamos en el chat, más fuerte pega el Shadow Bolt. Para verle, el botón de directo de arriba te lleva a Twitch, YouTube o Kick.</p>' +  # Van 16-10: sin repetir las redes (ya están en el pie)
           
            f'<div class="actions"><a class="btn gold" href="{TFO_RULES}" target="_blank" rel="noopener noreferrer">Reglamento oficial (raider.io)</a>{more}</div>'
            '<p class="fine">Las reglas cambian a menudo, por eso no las copiamos aquí: consulta siempre el reglamento oficial.</p></section>')


def miles(n):
    return f'{n:,}'.replace(',', '.')


def roads():
    yt, tw = STATS['yt_subs'], STATS['tw_subs']
    yt_txt = f'{yt / 1000:.1f}'.replace('.', ',')
    return ('<div class="roads">'
            f'<div class="road yt"><div class="road-top"><strong>Road to 100K</strong><span><span data-yt-subs>{yt_txt}</span> K / 100 K</span></div>'
            f'<div class="bar"><i data-yt-bar style="width:{yt / STATS["yt_goal"] * 100:.1f}%"></i></div>'
            f'<p>Suscriptores en YouTube. Sorteo de <strong>1 año de WoW a los 90 K</strong> <span data-yt-80>{"(¡conseguido!)" if yt >= 90000 else "(¡casi!)"}</span> y de <strong>una PS5 Digital, una Xbox Series S o un portátil a los 100 K</strong> (el ganador elige). <a href="https://muchamielwow.github.io/marcas/sorteo/">Cómo participar</a>.</p>'
            f'<a class="btn yt" href="{YT_SUB}" target="_blank" rel="noopener noreferrer">Suscribirme en YouTube</a></div>'
            f'<div class="road tw"><div class="road-top"><strong>Road to 2K subs</strong><span>{miles(tw)} / {miles(STATS["tw_goal"])}</span></div>'
            f'<div class="bar"><i style="width:{tw / STATS["tw_goal"] * 100:.1f}%"></i></div>'
            f'<p>Subs en Twitch. Al llegar a 2.000: <strong>sorteo de 1 año de WoW</strong>. Faltan {STATS["tw_goal"] - tw}.</p>'
            f'<a class="btn tw" href="https://www.twitch.tv/subs/muchamiel" target="_blank" rel="noopener noreferrer">Suscribirme en Twitch</a></div>'
            f'</div><p class="fine">Los suscriptores de YouTube se actualizan solos; los subs de Twitch, a mano (cifra del {FECHA_DATOS}).</p>')


CENTRADAS = {'addons', 'torneo', 'noticias', 'sorteos', 'colaboraciones', 'clases', 'calendario'}  # páginas con todo centrado (petición de Van)


def page(slug, title, desc, body):
    tpl = (dist / 'comunes' / 'index.html').read_text(encoding='utf-8')
    head = tpl[:tpl.index('<body')]
    head = re.sub(r'<title>.*?</title>', '<title>' + E(title) + '</title>', head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + E(desc, quote=True) + '">', head, count=1)
    footer = tpl[tpl.index('<footer'):tpl.index('</footer>') + 9]
    folder = dist / slug
    folder.mkdir(exist_ok=True)
    if slug in CENTRADAS:
        body = '<div class="centrado">' + body + '</div>'
    (folder / 'index.html').write_text(head + '<body><header></header><main>' + body + footer + '</main></body></html>', encoding='utf-8')


# Prueba de estrés gratis (pedido de Van, 15-10). Fuentes: anuncio oficial de la beta (varias horas abiertas a todo el mundo)
# y la opción «WoW: Forever – Prueba de estrés» del launcher. 19-10: Blizzard la pasó del lunes 19 al miércoles 21 (misma hora, 19:00 CEST; Kaivax, foro).
BNET_APP = 'https://download.battle.net/es-es/?product=bnetdesk'
BNET_CUENTA = 'https://account.battle.net/creation/flow/creation-full'
BLIZZ_BETA = 'https://news.blizzard.com/es-es/article/24304160/la-beta-de-world-of-warcraft-forever-ya-esta-disponible'
BETA_PASOS = [
    ('Crea tu cuenta de Battle.net', f'Es gratis. Si ya tienes una (aunque no juegues desde hace años), te sirve. <a href="{BNET_CUENTA}" target="_blank" rel="noopener noreferrer">Crear cuenta</a>'),
    ('Instala la app de Battle.net', f'Descárgala de la web oficial de Blizzard e inicia sesión con tu cuenta. <a href="{BNET_APP}" target="_blank" rel="noopener noreferrer">Descargar Battle.net</a>'),
    ('Elige World of Warcraft', 'En la lista de juegos de la app, entra en World of Warcraft.'),
    ('Cambia la versión del juego', 'Encima del botón azul, abre el desplegable «Versión del juego» y elige <strong>WoW: Forever – Prueba de estrés</strong>.'),
    ('Pulsa «Preinstalar»', 'Déjalo descargando desde ya. Así el día 21 no pierdes ni un minuto mientras los demás esperan la descarga.'),
    ('El miércoles 21 a las 19:00, a jugar', 'Cuando Blizzard abra los servidores (en México a las 15:00; en Chile y Argentina a las 18:00), el botón cambiará a «Jugar». Elige reino, crea tu personaje y nos vemos en Azeroth.'),
]
BLIZZ_ESTRES = 'https://worldofwarcraft.blizzard.com/es-es/news/24302072'
BLIZZ_ESTRES_FORO = 'https://us.forums.blizzard.com/en/wow/t/wow-forever-stress-test-october-21/2383617'


def beta_page():
    pasos = ''.join(f'<li><strong>{E(t)}</strong><span>{d}</span></li>' for t, d in BETA_PASOS)
    # 16-10: Blizzard publicó la hora (Kaivax, foro, 15-10 21:24 UTC): 19:00 CEST en Europa, unas horas, en los servidores del lanzamiento y con borrado total al cerrar.
    body = ('<p class="eyebrow">NOTICIA · PRUEBA DE ESTRÉS · ACTUALIZADA EL 19 DE OCTUBRE DE 2026</p><h1>Juega gratis a WoW Forever el miércoles 21 de octubre a las 19:00</h1><div class="prepare"><h3>Cambio de fecha</h3><p>Blizzard ha movido la prueba del lunes 19 al <strong>miércoles 21 de octubre</strong>, a la misma hora (19:00, hora peninsular)*. Si ya la tenías preinstalada, no tienes que hacer nada más. <span class="latam">* México: 15:00 · Chile y Argentina: 18:00.</span></p></div>'
            '<p class="lead">El <strong>miércoles 21 de octubre a las 19:00</strong> (hora peninsular)* Blizzard abre WoW Forever a <strong>todo el mundo</strong> durante unas horas, '
            'para una prueba de estrés en los servidores del lanzamiento. No necesitas suscripción ni invitación: basta con una cuenta de World of Warcraft. '
            'Y puedes dejarlo preinstalado desde hoy. <span class="latam">* México: 15:00 · Chile y Argentina: 18:00.</span></p>'
            '<div class="tfo-stats"><div><b data-countdown="2026-10-21">21 oct</b><span>para la prueba</span></div><div><b>19:00</b><span>hora peninsular</span></div>'
            '<div><b>Gratis</b><span>sin suscripción</span></div><div><b>Unas horas</b><span>y luego se borra todo</span></div></div>'
            '<div class="divider"><h2>Qué es una prueba de estrés</h2></div>'
            '<p>Ese día Blizzard <strong>apagará la beta</strong> y abrirá WoW Forever en los <strong>servidores de cada región que usará el día del lanzamiento</strong>, '
            'durante unas horas. Quiere llenarlos de gente para ver cuánto aguantan: pide que crees un personaje, hagas misiones, comercies, hables por el chat '
            'y hagas grupo, para encontrar ahora los fallos que si no saldrían el 4 de noviembre. En la app de Battle.net ya aparece la versión '
            '<strong>«WoW: Forever – Prueba de estrés»</strong>.</p>'
            '<p><strong>Ojo:</strong> al terminar la prueba se <strong>borran todos los personajes</strong>, nombres incluidos, y se vuelve a abrir la beta. '
            'Es para jugar un rato y ayudar, no para empezar tu personaje de verdad.</p>'
            '<div class="divider"><h2>Cómo descargarla paso a paso</h2></div><ol class="pasos">' + pasos + '</ol>'
            '<p class="fine">¿No te sale la opción? Cierra y vuelve a abrir la app de Battle.net para que se actualice, y comprueba que tienes elegida la región de Europa.</p>'
            '<div class="divider"><h2>Lo que sabemos y lo que no</h2></div><div class="facts">'
            '<div class="fact ok"><h3>Confirmado</h3><ul>'
            '<li>Miércoles 21 de octubre a las 19:00, hora peninsular, para Europa (antes era el lunes 19). En México, a las 15:00; en Chile y Argentina, a las 18:00.</li>'
            '<li>Dura unas horas, en los servidores del lanzamiento; mientras tanto, la beta está apagada.</li>'
            '<li>Puede entrar cualquiera con cuenta de WoW, sin suscripción.</li>'
            '<li>Al cerrar se borran todos los personajes de la prueba, nombres incluidos.</li>'
            '<li>La versión «WoW: Forever – Prueba de estrés» ya está en la app de Battle.net y se puede preinstalar.</li>'
            '<li>La beta normal también termina el 21 de octubre y el juego sale el 4 de noviembre.</li></ul></div>'
            '<div class="fact wait"><h3>Aún sin confirmar</h3><ul>'
            '<li>Cuántas horas exactas: Blizzard solo dice «unas horas».</li>'
            '<li>El nivel máximo (en la beta normal es el 30).</li>'
            '<li>Las colas: es una prueba de estrés, así que habrá colas y algo de lag. Paciencia.</li></ul></div></div>'
            '<div class="divider"><h2>¿Juegas con Muchamiel?</h2></div><div class="beta-cta">'
            f'<img class="beta-face" src="{AVATAR}" alt="Muchamiel"><div><h3>¡Nos vemos dentro!</h3>'
            '<p>Muchamiel entrará a jugar con la comunidad. Síguele en directo para saber cuándo empieza y únete al Discord para hacer grupo, '
            'que subir con la peña es otra cosa.</p></div>' + socials_row() + '</div>'
            '<div class="divider"><h2>Llega preparado</h2></div><div class="tiles">'
            '<a class="tile" href="../clases/"><strong>Clases</strong><span>Builds, macros y duelos de las nueve clases.</span></a>'
            '<a class="tile" href="../razas/"><strong>Razas</strong><span>Qué raza elegir y sus raciales.</span></a>'
            '<a class="tile" href="../addons/"><strong>Addons</strong><span>Los imprescindibles para Forever.</span></a>'
            '<a class="tile" href="../comunes/"><strong>Guía de macros</strong><span>Cómo funcionan y cuáles valen para todas.</span></a></div>'
            f'<p class="fine">Fuente: <a href="{BLIZZ_ESTRES}" target="_blank" rel="noopener noreferrer">anuncio oficial de la prueba de estrés (Blizzard)</a>, '
            f'<a href="{BLIZZ_ESTRES_FORO}" target="_blank" rel="noopener noreferrer">aviso de Blizzard en su foro</a> y la propia app de Battle.net.</p>')
    page('beta-gratis', 'Juega gratis a WoW Forever el 21 de octubre a las 19:00: prueba de estrés | Muchamiel',
         'El miércoles 21 de octubre a las 19:00 WoW Forever se abre gratis a todo el mundo durante unas horas, sin suscripción. Qué es la prueba de estrés y cómo preinstalarla en Battle.net.', body)


# Reserva de nombres (Van, 15-10). Fuente principal: anuncio oficial de Blizzard «Crea un nombre verdaderamente tuyo en WoW: Forever».
BLIZZ_NOMBRES = 'https://news.blizzard.com/es-es/article/24304161/crea-un-nombre-verdaderamente-tuyo-en-wow-forever'
RESERVA_PASOS = [
    ('Hazte con una edición que la incluya', 'La reserva viene con el pack Heroico, el Épico o la Colección Warcraft Forever, en la tienda de Battle.net. Con la suscripción sola no se reserva: creas tu personaje el día del lanzamiento.'),
    ('Piensa varias combinaciones', 'Nombre y apellido. Si el que quieres ya está en uso, tener un plan B (y un plan C) te ahorra quedarte en blanco en el momento.'),
    ('El 27 de octubre a las 18:00, entra en Battle.net', 'World of Warcraft → versión WoW: Forever → Jugar. En Europa abre a las 18:00 (hora peninsular); en los servidores de América, a las 14:00 en México y a las 17:00 en Chile y Argentina.'),
    ('Elige bien las reglas', 'Normal, JcJ, Rol o Rol-JcJ (este último, nuevo desde el 22 de octubre). Cambiarlas después cuesta una transferencia de pago, y en las de JcJ solo puedes tener una facción por cuenta.'),
    ('Crea y personaliza tu personaje', 'Raza, clase, aspecto, nombre y apellido. Puedes dejar listos hasta tres personajes. Los nombres se reservan por orden de llegada.'),
    ('El 5 de noviembre, a jugar', 'A las 00:00 hora peninsular (en México, el 4 a las 17:00; en Chile y Argentina, el 4 a las 20:00) tu personaje te estará esperando con su nombre.'),
]


def reserva_page():
    pasos = ''.join(f'<li><strong>{E(t)}</strong><span>{E(d)}</span></li>' for t, d in RESERVA_PASOS)
    body = ('<p class="eyebrow">NOTICIA · RESERVA DE NOMBRES · ACTUALIZADA EL 28 DE OCTUBRE DE 2026</p><h1>Reserva tu nombre en WoW Forever: del 27 de octubre al 3 de noviembre</h1>'
            '<p class="lead">Una semana antes del lanzamiento podrás crear tus personajes y <strong>asegurar su nombre</strong>. En Forever cada personaje lleva '
            '<strong>nombre y apellido</strong>, y la combinación tiene que ser única en toda Europa. Te contamos cómo funciona, quién puede reservar y cómo hacerlo.</p>'
            '<div class="tfo-stats"><div><b data-countdown="2026-10-27">27 oct</b><span>para la reserva</span></div><div><b>3</b><span>personajes por cuenta</span></div>'
            '<div><b>Nombre + apellido</b><span>únicos en la región</span></div><div><b>5 nov</b><span>lanzamiento</span></div></div>'
            '<div class="prepare" style="border-color:#5fd38a"><h3>✅ Ya funciona (desde la noche del 27)</h3><p>La reserva abrió con retraso el martes por la noche, tras unos problemas técnicos. Si te da algún problema, mira esto antes de nada:</p><ul><li><strong>Horda bloqueada en JcJ:</strong> Blizzard está frenando la creación de personajes de la Horda en las reglas JcJ porque hay muchos más que de la Alianza. Es temporal: vuelve a probar más tarde o elige otras reglas.</li><li><strong>«Ese nombre está restringido»:</strong> están bloqueados los nombres de personajes de la historia (Fordring, Proudmoore…). Además, por un fallo, se bloqueaban nombres normales, como los que llevan «con». Blizzard lo arregla con el próximo reinicio de los servidores: si te pasó, vuelve a intentarlo después.</li><li><strong>Los nombres valen para todas las reglas:</strong> si alguien reserva un nombre en Normal, nadie lo puede usar tampoco en JcJ ni en Rol.</li><li><strong>«Estas reglas no están disponibles temporalmente»:</strong> espera un rato y vuelve a probar.</li></ul></div>'
            '<div class="prepare"><h3>Ya hay hora: martes 27 de octubre a las 18:00</h3><p>Blizzard ha publicado la hora de apertura: en Europa, <strong>el martes 27 de octubre a las 18:00</strong> (hora peninsular)*. Y un detalle importante: los <strong>3 personajes son en total</strong>, sumando todas las reglas. Si reservas dos en JcJ, solo te queda uno para Normal o Rol. Ese límite es solo para la reserva. <span class="latam">* En los servidores de América, donde juegan México, Chile y Argentina, abre a otra hora: México 14:00 · Chile y Argentina 17:00 (13:00 de la costa oeste de EE. UU.).</span></p></div>'
            '<div class="prepare"><h3>Novedad del 22 de octubre: también habrá reinos de Rol-JcJ</h3><p>Blizzard ha decidido añadir las reglas de <strong>Rol-JcJ</strong> (reinos de rol con combate entre jugadores en el mundo abierto) para el lanzamiento. Y están trabajando para que <strong>se puedan elegir ya en la reserva de nombres</strong> del 27. En el podcast de JcJ lo veían con dudas, pero han hecho caso a los jugadores.</p></div>'
            '<div class="divider"><h2>Cómo son los nombres en Forever</h2></div>'
            '<p>Como en Forever no hay reinos, los nombres ya no se reparten por reino sino por región, y para que haya sitio para todos cada personaje lleva <strong>dos nombres</strong>: '
            'un nombre y un apellido. Lo que tiene que ser único es <strong>la combinación</strong>: si alguien ya es «Kaelith Martillo», tú puedes ser «Kaelith Rompeolas».</p>'
            '<p>El apellido da mucho juego: puedes ponerle el mismo a todos tus personajes, como una familia (Blizzard pone el ejemplo de Asha, Thalen y Mira Vallebrillante), '
            'o usarlo con tu hermandad. Y si no te gusta verlo encima de la cabeza, puedes ocultarlo: <strong>Esc → Opciones → Placas de nombre → «Mi nombre secundario»</strong>. '
            'En el chat se sigue viendo.</p>'
            '<div class="divider"><h2>Cómo reservar, paso a paso</h2></div><ol class="pasos">' + pasos + '</ol>'
            '<div class="divider"><h2>Lo que no te van a dejar poner</h2></div><div class="facts">'
            '<div class="fact wait"><h3>Normas de nombres</h3><ul>'
            '<li>Tienen que cumplir el código de conducta de nombres del juego.</li>'
            '<li>Nada que suplante a Blizzard o al equipo de World of Warcraft, ni nombres que confundan.</li>'
            '<li>El sistema mira <strong>el nombre completo</strong>: partir una palabra prohibida entre el nombre y el apellido no cuela.</li>'
            '<li>En la beta Blizzard ya ha echado a jugadores por nombres inapropiados. No te la juegues con el que quieres conservar para siempre.</li></ul></div>'
            '<div class="fact ok"><h3>Si tu nombre ya está en uso</h3><ul>'
            '<li>Prueba otro apellido: el nombre puede repetirse si la combinación es distinta.</li>'
            '<li>Usa el generador de nombres aleatorios del juego para inspirarte.</li>'
            '<li>Nadie garantiza un nombre: se reservan por orden de llegada, así que cuanto antes, mejor.</li>'
            '<li>Si no tienes la edición, entra el primer día: los nombres más buscados volarán esa misma noche.</li></ul></div></div>'
            '<div class="divider"><h2>Prepárate mientras tanto</h2></div><div class="tiles">'
            '<a class="tile" href="../lanzamiento/"><strong>El lanzamiento</strong><span>Fechas, ediciones y todo lo nuevo de Forever.</span></a>'
            '<a class="tile" href="../clases/"><strong>Builds de nivel 60</strong><span>Elige clase con cabeza.</span></a>'
            '<a class="tile" href="../calculadora/"><strong>Calculadora</strong><span>Planifica tus talentos.</span></a>'
            '<a class="tile" href="../razas/"><strong>Razas</strong><span>Qué raza le va a tu clase.</span></a></div>'
            f'<p class="fine">Fuente: <a href="{BLIZZ_NOMBRES}" target="_blank" rel="noopener noreferrer">anuncio oficial de Blizzard sobre los nombres en WoW Forever</a>. '
            'Lo de las reglas JcJ y la transferencia de pago, de los datos de la beta. La hora de apertura, del <a href="https://news.blizzard.com/en-us/article/24303866/claim-your-world-of-warcraft-forever-character-names" target="_blank" rel="noopener noreferrer">aviso de Blizzard del 20 de octubre</a>. Lo del Rol-JcJ, del <a href="https://us.forums.blizzard.com/en/wow/t/the-roleplay-pvp-ruleset-is-coming-to-wow-forever/2389502" target="_blank" rel="noopener noreferrer">aviso de Blizzard del 22 de octubre</a>.</p>')
    page('reserva-nombres', 'Reserva de nombres en WoW Forever: fechas y cómo hacerla | Muchamiel',
         'Del 27 de octubre al 3 de noviembre puedes reservar el nombre y apellido de hasta tres personajes de WoW Forever. Quién puede, cómo se hace y qué nombres no se permiten.', body)


# Van 20-10: noticia de las 9 mazmorras (Blizzard, 20-10) + novedades confirmadas de la semana. Fuentes en la propia noticia.
BLIZZ_MAZMORRAS = 'https://news.blizzard.com/en-us/article/24301455/explore-the-new-dungeons-of-world-of-warcraft-forever'
MAZ_NUEVAS = [  # (slug de nuestra página, nombre, niveles, dónde, lo que cuenta Blizzard)
    ('salon-de-los-feudales', 'Salón de los Feudales', '13-18', 'Bajo Forjaz, Dun Morogh',
     'La cripta de los reyes enanos, invadida por lo que parecen enanos Hierro Negro. La Alianza la tiene al lado; la Horda tiene que cruzar territorio enemigo.'),
    ('ruinas-de-lordaeron', 'Ruinas de Lordaeron', '15-20', 'Sobre Entrañas, Claros de Tirisfal',
     'Los Renegados intentan recuperar la ciudad, llena de Plaga y con un nigromante ganando poder. Fácil para la Horda; la Alianza tiene que ir a territorio horda.'),
    ('excavacion-de-whelgar', 'Excavación (Excavation Site)', '24-29', 'Sobre la Excavación de Whelgar, Los Humedales',
     'Una niebla extraña baja de las montañas: más allá de la excavación hay un lugar congelado en el tiempo, con constructos titánicos y fauna peligrosa.'),
    ('ciudad-de-dalaran', 'Ciudad de Dalaran', '28-33', 'Montañas de Alterac',
     'Cae la barrera y la ciudad está llena de magia descontrolada. Necesita cadena de acceso en las dos facciones; se entra por las cloacas y hay varios caminos.'),
    ('ciudad-sumergida', 'Ciudad Sumergida (The Drowned City)', '35-40', "Frente a la costa de Tuercespina, al oeste de Grom'gol",
     'Ruinas trol que han salido del mar, con trols y nagas. Se entra buceando; es al aire libre y se va formando una tormenta hasta el jefe final.'),
    ('bastion-kroldok', "Bastión Krol'dok", '40-45', 'Riverglades',
     'Una fortaleza ogra enorme, con talleres y campamentos, de donde salen los que secuestran viajeros. De noche se oyen cánticos extraños.'),
    ('prision-de-alcaz', 'Prisión de Alcaz', '48-53', 'Isla de Alcaz, Marjal Revolcafango',
     'Por fin se abre la prisión de los rumores (se dijo que tuvo preso al rey Varian Wrynn). Dentro, la Hermandad Defias y los nagas en guerra.'),
    ('bastion-faucenegra', 'Bastión Faucenegra (Blackmaw Hold)', '55-60', 'Azshara',
     'Una gran ciudad de fúrbolgs tras una puerta sellada, luchando contra una corrupción. Mazmorra grande de nivel máximo, con varios caminos y jefes.'),
    ('bancal-del-creador', "Bancal del Creador (Shaper's Terrace)", '58-60', "Colinas del norte del Cráter de Un'Goro",
     "Una instalación titánica sobre Un'Goro, con dinosaurios y pozos de alquitrán. Hay que llevar cristales de poder del cráter y usarlos en las consolas de dentro."),
]


def mazmorras_nuevas_page():
    tiles = ''.join(f'<a class="tile" href="../mazmorras/{s}/"><strong>{E(n)}</strong><span><b>Nivel {E(lv)}</b> · {E(z)}. {E(d)}</span></a>'
                    for s, n, lv, z, d in MAZ_NUEVAS)
    body = ('<p class="eyebrow">NOTICIA · BLIZZARD · 20 DE OCTUBRE DE 2026</p><h1>Las 9 mazmorras nuevas de WoW Forever</h1>'
            '<p class="lead">Blizzard ha presentado las <strong>nueve mazmorras nuevas</strong> de WoW Forever, para grupos de cinco y del <strong>nivel 13 al 60</strong>, '
            'repartidas entre los Reinos del Este y Kalimdor. Aquí las tienes en orden de nivel; pulsa cualquiera para ver sus jefes, botín, misiones y cómo llegar.</p>'
            '<div class="tfo-stats"><div><b>9</b><span>mazmorras nuevas</span></div><div><b>13-60</b><span>niveles</span></div>'
            '<div><b>6 + 3</b><span>Reinos del Este + Kalimdor</span></div><div><b>5</b><span>jugadores por grupo</span></div></div>'
            '<div class="divider"><h2>Las nueve, de menor a mayor nivel</h2></div><div class="tiles">' + tiles + '</div>'
            '<div class="divider"><h2>Más novedades de aquella semana (octubre)</h2></div><ul>'
            '<li><strong>Prueba de estrés gratis: ahora el miércoles 21 a las 19:00.</strong> Blizzard la ha movido del lunes 19. En México, a las 15:00; en Chile y Argentina, a las 18:00. <a href="../beta-gratis/">Cómo entrar</a>.</li>'
            '<li><strong>Mano dura con el oro comprado.</strong> Blizzard ya no va solo a por los vendedores: también castiga a quien compra, y estrena unos '
            '<strong>bloqueos temporales de economía</strong> que impiden comerciar, usar el correo, el banco de hermandad y la casa de subastas a las cuentas sospechosas mientras lo revisan. '
            'En la beta ya ha cerrado cerca de <strong>4.000 cuentas</strong> por comprar o vender oro.</li>'
            '<li><strong>Podcast de PvP (episodio 4).</strong> Los personajes no se podrán pasar entre el modo JcJ y el normal: para cambiar hay que crear otro. '
            'No habrá reinos de rol JcJ al principio, aunque no lo descartan (<strong>actualización del 22 de octubre:</strong> sí los habrá desde el lanzamiento). Y lo de las capas en el JcJ del mundo abierto quieren arreglarlo para el lanzamiento, pero no lo garantizan.</li>'
            '<li><strong>Ojo con los «datamines».</strong> Blizzard avisa de que los gráficos que han salido de los archivos de la beta <strong>no son para esta versión</strong> del juego.</li>'
            '<li><strong>Lo siguiente:</strong> reserva de nombres del 27 de octubre al 3 de noviembre (<a href="../reserva-nombres/">cómo hacerla</a>) y lanzamiento el 5 de noviembre a las 00:00 (en México, el 4 a las 17:00; en Chile y Argentina, el 4 a las 20:00).</li></ul>'
            f'<p class="fine">Fuentes: <a href="{BLIZZ_MAZMORRAS}" target="_blank" rel="noopener noreferrer">Blizzard: las mazmorras nuevas de WoW Forever</a> · '
            f'<a href="{BLIZZ_ESTRES_FORO}" target="_blank" rel="noopener noreferrer">Blizzard: prueba de estrés el 21 de octubre</a> · '
            '<a href="https://www.pcgamer.com/games/world-of-warcraft/wow-forever-has-a-new-kind-of-ban-to-deal-with-real-money-trading/" target="_blank" rel="noopener noreferrer">PC Gamer: los bloqueos de economía</a> · '
            '<a href="https://www.icy-veins.com/wow-forever/news/nearly-4000-accounts-banned-due-to-rmt-wow-forever-beta/" target="_blank" rel="noopener noreferrer">Icy Veins: casi 4.000 cuentas cerradas</a> · '
            '<a href="https://www.icy-veins.com/wow-forever/news/the-pvp-episode-wow-forever-podcast-episode-4/" target="_blank" rel="noopener noreferrer">Icy Veins: el podcast de PvP</a>. '
            'Consultado el 20 de octubre de 2026.</p>')
    page('mazmorras-nuevas', 'Las 9 mazmorras nuevas de WoW Forever: niveles y dónde están | Muchamiel',
         'Las nueve mazmorras nuevas de WoW Forever del nivel 13 al 60, con niveles, zona y lo que cuenta Blizzard de cada una. Más las novedades de la semana.', body)


# Van 22-10: las bandas del 9 de diciembre y la cadena del amuleto de Onyxia (Blizzard, 20-10).
BLIZZ_BANDAS = 'https://worldofwarcraft.blizzard.com/en-us/news/24303009'
CADENA_ALIANZA = [
    'En las <strong>Estepas Ardientes</strong>, Helendis Riverhorn te da «Dragonkin Menace».',
    'Sigue la cadena «The True Masters» (seis misiones) sobre el Vuelo Negro y los orcos Roca Negra.',
    'El Mariscal Maxwell, en la Vigilia de Morgan, te manda a las <strong>Profundidades de Roca Negra</strong> a buscar al Mariscal Windsor (o la prueba de su muerte). Vuelves con «Abandoned Hope».',
    'Dentro de las Profundidades, los enemigos sueltan «A Crumpled Up Note»: llévasela a Windsor, que está en su celda.',
    'En «A Shred of Hope», recupera la información de Windsor que tienen Golem Lord Argelmach y General Angerforge.',
    'Ayuda a Windsor a escapar («Jail Break!») y vuelve con Maxwell.',
    'En las puertas de <strong>Ventormenta</strong>, el Escudero Rower hace venir a Windsor («Stormwind Rendezvous»).',
    'Haz «The Great Masquerade» en Ventormenta con más jugadores.',
    'Bolvar Fordragón te encarga «The Dragon&#39;s Eye».',
    'En la <strong>Cumbre de Roca Negra</strong> (superior), mata al General Drakkisath y quédate su sangre: con ella te dan el <strong>Drakefire Amulet</strong>.',
]
CADENA_HORDA = [
    'En las <strong>Tierras Inhóspitas</strong>, el señor de la guerra Goretooth te da «Blood and Thunder» en Kargath.',
    'Sigue con «Warlord&#39;s Command» en la <strong>Cumbre de Roca Negra inferior</strong>.',
    'Habla con Eitrigg en Orgrimmar y después con Thrall.',
    'En «For the Horde!», vuelve a la Cumbre inferior y tráele a Thrall la cabeza de Rend Puño Negro.',
    'Tras «What the Wind Carries», busca a Rexxar en Desolace («The Champion of the Horde»).',
    'Lleva el testamento de Rexxar a Myranda la Bruja, en las Tierras de la Peste del Oeste, y consigue los ojos de dracónido negro («Oculus Illusions»).',
    'Con el Amulet of Draconic Subversion, busca al draco Emberstrife en el <strong>Marjal Revolcafango</strong>.',
    'Haz las cuatro «The Test of Skulls»: las calaveras de Scryer, Somnus, Chronalis y Axtroz.',
    'Emberstrife te da el amuleto apagado («Ascension...»); llévaselo a Rexxar.',
    'En la <strong>Cumbre de Roca Negra</strong> (superior), quítale la sangre al General Drakkisath y vuelve con Rexxar: te da el <strong>Drakefire Amulet</strong>.',
]


def bandas_page():
    ol = lambda pasos: '<ol class="pasos">' + ''.join(f'<li><span>{p}</span></li>' for p in pasos) + '</ol>'
    body = ('<p class="eyebrow">WOW FOREVER · NIVEL 60 · AL DÍA EL 20 DE DICIEMBRE DE 2026</p><h1>Las bandas de WoW Forever: dónde están y cómo entrar en Onyxia</h1>'
            '<p class="lead">Las tres primeras bandas de WoW Forever están abiertas desde el <strong>9 de diciembre</strong>, todas de <strong>nivel 60</strong>. '
            'Aquí tienes dónde está cada una, para cuántos jugadores es, sus jefes y la cadena de misiones que hay que hacer para entrar en Onyxia.</p>'
            '<div class="tfo-stats"><div><b>9 dic</b><span>abrieron las bandas</span></div><div><b>3</b><span>bandas</span></div>'
            '<div><b>10 · 20 · 40</b><span>jugadores</span></div><div><b>Semanal</b><span>reinicio</span></div></div>'
            '<div class="divider"><h2>Las tres bandas</h2></div><table class="keys">'
            '<tr><th>Cavernas del Túmulo<br><small>10 jugadores · 8 jefes</small></th><td>Escondidas bajo Kalimdor, en el monte Hyjal. Tiene varias entradas: desde Hyjal, desde Cuna del Invierno y desde el Bastión Faucenegra. Sin cadena de acceso.</td></tr>'
            '<tr><th>Cima Hyjal<br><small>20 jugadores · 13 jefes</small></th><td>En lo alto del monte Hyjal, junto al Árbol del Mundo, Nordrassil. Empieza con un guardián antiguo y luego eliges entre varios caminos por la montaña. Sin cadena de acceso.</td></tr>'
            '<tr><th>Guarida de Onyxia<br><small>40 jugadores</small></th><td>En el Marjal Revolcafango. Es el combate de siempre, en tres fases y con mucho fuego: conviene llevar <strong>resistencia al fuego</strong>. Para entrar hace falta el <strong>Drakefire Amulet</strong>.</td></tr></table>'
            '<div class="divider"><h2>Los jefes</h2></div><table class="keys">'
            '<tr><th>Cavernas del Túmulo</th><td>Chillhowl, Khalith the Dreadspinner, Amethrax, Ravus y Darlissa, Elder Tangleclaw, Well of Sorrow, Del\'lynar Songwood y Sonya Darkhallow. Hay además un jefe oculto y opcional, <strong>Umbrinoth</strong>, que Blizzard ha dejado difícil a propósito.</td></tr>'
            '<tr><th>Cima Hyjal</th><td>Entre otros, Bandalar, Ancient of Decay, Sylvestris Dusksong, Old Gloomlurker, Gharalis the Abyssal, Kathris the Haunted, Anara Chillwind, Elder Minderel, Council of Thorns, Nythus the Dreambound y, al final, The Wild King.</td></tr></table>'
            '<div class="prepare"><h3>Ahora son más fáciles</h3><p>Blizzard reconoció que las dos bandas nuevas salieron demasiado duras y pedían demasiados consumibles. El 10, el 15 y el 16 de diciembre bajó la vida y el daño de casi todos los jefes y de los enemigos normales, y el 14 mejoró la mayoría del botín. '
            'Todos los cambios, jefe a jefe, en <a href="../avisos-lanzamiento/">Avisos</a>.</p></div>'
            '<div class="prepare"><h3>Para entrar en Onyxia: el Drakefire Amulet</h3><p>Lo tiene que llevar <strong>cada jugador</strong> del grupo, en la bolsa (no hace falta ponérselo). '
            'Se consigue con una cadena de misiones distinta para cada facción, y las dos acaban matando al General Drakkisath en la Cumbre de Roca Negra. Empieza pronto: es larga y pasa por varias mazmorras.</p></div>'
            '<div class="divider"><h2>Cadena de la Alianza</h2></div>' + ol(CADENA_ALIANZA) +
            '<div class="divider"><h2>Cadena de la Horda</h2></div>' + ol(CADENA_HORDA) +
            '<p class="fine">Los nombres de las misiones van en inglés, como en el anuncio de Blizzard; en el juego en castellano pueden llamarse de otra forma.</p>'
            '<div class="divider"><h2>Lo que conviene saber</h2></div><div class="facts"><div class="fact ok"><h3>Cuándo abrieron</h3><ul>'
            '<li>Las tres bandas se desbloquearon el <strong>9 de diciembre a las 15:00 (hora del Pacífico), en todo el mundo a la vez</strong>. En España* fue a las <strong>00:00 de la noche del 9 al 10 de diciembre</strong>. México*: 17:00 del 9; Chile y Argentina*: 20:00 del 9.</li></ul></div>'
            '<div class="fact ok"><h3>Bloqueo semanal para todas</h3><ul>'
            '<li>Los desarrolladores han confirmado en el pódcast que <strong>las tres bandas tienen el mismo bloqueo, de una semana</strong>: las Cavernas del Túmulo (10 jugadores) no van a un ritmo más corto que Cima Hyjal y Onyxia.</li></ul></div>'
            '<div class="fact ok"><h3>Onyxia no es una copia exacta</h3><ul>'
            '<li>El vídeo del 1 de diciembre decía que Onyxia vuelve «como la recuerdas». En el pódcast del 3 aclaran que <strong>se parece mucho pero no es idéntica a la de 2004</strong>: está ajustada al poder de los jugadores de Forever, es bastante más dura y mecánicas como el Aliento Profundo se han limpiado. Hay algún cambio pequeño más que no quisieron contar.</li></ul></div>'
            '<div class="fact ok"><h3>La puerta final de las Cavernas del Túmulo</h3><ul>'
            '<li>La puerta que da a la parte final de la prisión pide reputación con The Watchers, así que <strong>no se limpia entera la primera semana</strong>: hace falta al menos un segundo reinicio. La mayor parte de la banda se puede hacer antes de abrirla. Detalles de cómo se abre, en <a href="../a-medias/">A medias</a>.</li></ul></div></div>'
            '<p class="latam">* Horas de España. México: restar 7 horas (invierno); Chile y Argentina: restar 4 horas.</p>'
            '<p class="fine">Novedad del 1 de diciembre: Blizzard ha publicado un vídeo de las tres bandas (<a href="https://www.youtube.com/watch?v=SiSLScfbQmQ" target="_blank" rel="noopener noreferrer">verlo</a>). Las Cavernas del Túmulo aparecen allí como Barrow Deeps. Los detalles sin confirmar por escrito, en <a href="../a-medias/">A medias</a>. Novedades del 3 de diciembre: <a href="https://www.youtube.com/watch?v=dHjbjHEVsCQ" target="_blank" rel="noopener noreferrer">episodio 9 del pódcast oficial</a> y <a href="https://us.forums.blizzard.com/en/wow/t/world-of-warcraft-forever-raids-go-live-december-9/2437911/1" target="_blank" rel="noopener noreferrer">anuncio de Blizzard</a>.</p>'
            '<div class="divider"><h2>Prepárate</h2></div><div class="tiles">'
            '<a class="tile" href="../mazmorras/profundidades-de-roca-negra/"><strong>Profundidades de Roca Negra</strong><span>Media cadena de la Alianza pasa por aquí.</span></a>'
            '<a class="tile" href="../mazmorras/cumbre-de-roca-negra-inferior/"><strong>Cumbre de Roca Negra inferior</strong><span>Parada de la cadena de la Horda.</span></a>'
            '<a class="tile" href="../mazmorras/"><strong>Mazmorras y bandas</strong><span>Todo lo que trae Forever, de un vistazo.</span></a>'
            '<a class="tile" href="../builds-60/"><strong>Builds de nivel 60</strong><span>Prepara tu personaje para las bandas.</span></a></div>'
            f'<p class="fine">Fuente: <a href="{BLIZZ_BANDAS}" target="_blank" rel="noopener noreferrer">Blizzard: las bandas de WoW Forever, tamaños y cómo entrar</a> (20 de octubre de 2026). '
            'Nombres de los jefes y ajustes: <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-16-2026/2403040/27" target="_blank" rel="noopener noreferrer">arreglos de Blizzard de diciembre</a> y <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-additional-raid-adjustments-december-16/2452302" target="_blank" rel="noopener noreferrer">su mensaje sobre la dificultad</a>.</p>')
    page('bandas-forever', 'Las bandas de WoW Forever y cómo entrar en Onyxia | Muchamiel',
         'Cavernas del Túmulo, Cima Hyjal y Guarida de Onyxia, ya abiertas en WoW Forever: dónde están, para cuántos jugadores, sus jefes y la cadena del Drakefire Amulet de cada facción.', body)


# Van 22-10: la fiesta de fin de la beta (Blizzard, 22-10) en las dos facciones y lo que cuentan los jugadores (elementales en Ventormenta, botín del Núcleo de Magma).
BLIZZ_FIESTA = 'https://us.forums.blizzard.com/en/wow/t/the-wow-forever-beta-celebration-is-underway/2389633'


PODCAST5 = 'https://www.youtube.com/watch?v=uOlxa3xvNq4'
PODCAST6 = 'https://www.youtube.com/watch?v=BVyhnixdPQg'  # 29-10: tecnología (faseo, reinos, comunidades)


def fin_beta_page():
    # Van 22-10: «que entras y solo se ve letras»: apartado con imágenes (jefes, mapas, sets, botín). Datos: Blizzard (zonas y fechas) e Icy Veins (botín y jefes).
    Z = 'https://wow.zamimg.com/images/wow/icons/large/'
    MAPA = 'https://wow.zamimg.com/images/wow/maps/enus/normal/'
    WH = 'https://www.wowhead.com/classic/item='
    css = ('<style>'
           '.fb-hero{position:relative;border:1px solid #6b5426;border-radius:12px;overflow:hidden;padding:34px 26px;margin:6px 0 22px;'
           'background:linear-gradient(100deg,rgba(6,8,12,.94) 35%,rgba(6,8,12,.55)),url(' + MAPA + '12.jpg) center/cover}'
           '.fb-hero h1{margin:.2em 0 .3em}.fb-hero .lead{max-width:720px}'
           '.fb-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:14px 0}.fb-grid.g4{grid-template-columns:repeat(4,1fr)}'
           '.fb-card{display:flex;gap:14px;align-items:flex-start;padding:16px;border:1px solid #2c3444;border-left:3px solid #c99a3c88;border-radius:10px;background:#0f141d}'
           '.fb-card img{width:52px;height:52px;border-radius:8px;border:1px solid #6b5426;flex:none}'
           '.fb-card h3{margin:0 0 .25em;font-size:1.05rem}.fb-card p{margin:0;font-size:.93rem;line-height:1.45}'
           '.fb-boss{border-left-color:#a335ee}.fb-boss img{border-color:#a335ee;box-shadow:0 0 12px #a335ee55}'
           '.fb-mapas{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:14px 0}.fb-mapa.fb-c{grid-column:1/-1;aspect-ratio:auto;min-height:120px;background-size:contain;background-repeat:no-repeat;background-position:center 20%}'
           '.fb-mapa{position:relative;display:block;border-radius:10px;overflow:hidden;border:1px solid #2c3444;aspect-ratio:3/2;background:#0f141d center/cover;text-decoration:none}'
           '.fb-mapa span{position:absolute;left:0;right:0;bottom:0;padding:10px 12px;background:linear-gradient(transparent,rgba(6,8,12,.95));color:#fff;font-weight:700}'
           '.fb-mapa small{display:block;font-weight:400;color:#f4d27a}'
           '.fb-a{border-color:#2f5fa8}.fb-h{border-color:#a8302f}.fb-c{border-color:#c99a3c}'
           '.fb-sets{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:14px 0}'
           '.fb-set{display:flex;gap:12px;align-items:center;padding:12px;border:1px solid #2c3444;border-radius:10px;background:#0f141d}'
           '.fb-set img{width:44px;height:44px;border-radius:8px;flex:none}.fb-set .cl{border:1px solid #6b5426}.fb-set .pz{border:1px solid #a335ee}'
           '.fb-set b{display:block;color:#a335ee}.fb-set span{font-size:.88rem}'
           '.fb-loot{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0}'
           '.fb-loot a{display:flex;gap:10px;align-items:center;padding:8px 10px;border:1px solid #2c3444;border-radius:8px;background:#0f141d;text-decoration:none}'
           '.fb-loot img{width:36px;height:36px;border-radius:6px;border:1px solid #a335ee;flex:none}'
           '.fb-loot b{color:#a335ee;font-weight:600;font-size:.92rem}.fb-loot .leg img{border-color:#ff8000}.fb-loot .leg b{color:#ff8000}'
           '@media(max-width:900px){.fb-grid,.fb-grid.g4,.fb-loot{grid-template-columns:repeat(2,1fr)}.fb-mapas,.fb-sets{grid-template-columns:repeat(3,1fr)}}'
           '@media(max-width:620px){.fb-grid,.fb-grid.g4,.fb-loot,.fb-sets{grid-template-columns:1fr}.fb-mapas{grid-template-columns:1fr}.fb-hero{padding:24px 16px}}'
           '</style>')
    que = [
        ('inv_sword_39', 'Épicos de cualquier enemigo', 'Todos los enemigos, de cualquier nivel (hasta los lobos de nivel 1 de Villanorte), sueltan objetos <strong>del botín del Núcleo de Magma</strong>, al azar.'),
        ('inv_helmet_09', 'Sets de tier 1', 'Entre ese botín están <strong>los sets de tier 1</strong> de las nueve clases. Con suerte te vistes el set entero.'),
        ('inv_potion_61', 'Elixires muy fuertes', 'También caen elixires que suben muchísimo las estadísticas y el daño.'),
        ('spell_shadow_summoninfernal', 'Infernales del cielo', 'Caen infernales y otros enemigos del cielo, como en la beta del WoW original.'),
        ('spell_fire_elemental_totem', 'Elementales en Ventormenta', 'Los jugadores cuentan que hay elementales atacando Ventormenta.'),
        ('inv_misc_note_01', 'Versión rebajada', 'Los épicos tienen <strong>nivel bajo y menos estadísticas</strong> (están pensados para nivel 30, el tope de la beta). Y nada pasa al juego.'),
    ]
    jefes = [
        ('spell_shadow_shadowfury', 'Lord Kazzak', 'El señor del terror de las Tierras Devastadas, suelto por las zonas de inicio.'),
        ('inv_misc_head_dragon_blue', 'Azuregos', 'El dragón azul de Azshara, ahora donde menos te lo esperas.'),
        ('inv_misc_head_gnoll_01', 'Super Hogger', 'Hogger, el gnoll de Elwynn, en versión gigante.'),
        ('achievement_boss_patchwerk', 'Patchwerk', 'El más peligroso: <strong>sube un nivel cada vez que mata a alguien</strong>. Cuanto más tarde lo matéis, peor.'),
    ]
    zonas = [  # (id del mapa de Wowhead o None, zona, facción, clase css)
        (12, 'Bosque de Elwynn', 'Alianza · humanos', 'fb-a'), (1, 'Dun Morogh', 'Alianza · enanos y gnomos', 'fb-a'), (141, 'Teldrassil', 'Alianza · elfos de la noche', 'fb-a'),
        (14, 'Durotar', 'Horda · orcos y trols', 'fb-h'), (85, 'Claros de Tirisfal', 'Horda · no-muertos', 'fb-h'), (215, 'Mulgore', 'Horda · tauren', 'fb-h'),
        (None, 'Isla de Zephras', 'Cielonatos (las dos facciones)', 'fb-c'),
    ]
    sets = [  # (clase, imagen de la web, set, icono del casco, id del casco)
        ('Guerrero', 'warrior', 'Might', 'inv_helmet_09', 16866), ('Paladín', 'paladin', 'Lawbringer', 'inv_helmet_05', 16854),
        ('Cazador', 'hunter', 'Giantstalker', 'inv_helmet_05', 16846), ('Pícaro', 'rogue', 'Nightslayer', 'inv_helmet_41', 16821),
        ('Sacerdote', 'priest', 'Prophecy', 'inv_helmet_34', 16813), ('Chamán', 'shaman', 'Earthfury', 'inv_helmet_09', 16842),
        ('Mago', 'mage', 'Arcanist', 'inv_helmet_53', 16795), ('Brujo', 'warlock', 'Felheart', 'inv_helmet_08', 16808),
        ('Druida', 'druid', 'Cenarion', 'inv_helmet_09', 16834),
    ]
    botin = [  # (id, nombre, icono, para quién)
        (18842, 'Staff of Dominance', 'inv_staff_13', 'bastón de lanzador'), (18821, 'Quick Strike Ring', 'inv_jewelry_ring_07', 'anillo físico'),
        (17076, "Bonereaver's Edge", 'inv_sword_12', 'espada a dos manos'), (18816, "Perdition's Blade", 'inv_sword_48', 'daga'),
        (18805, 'Core Hound Tooth', 'inv_weapon_shortblade_11', 'daga'), (18832, 'Brutality Blade', 'inv_sword_15', 'espada'),
        (17104, 'Spinal Reaper', 'inv_axe_09', 'hacha a dos manos'), (17103, 'Azuresong Mageblade', 'inv_sword_39', 'espada de lanzador'),
        (17069, "Striker's Mark", 'inv_weapon_bow_08', 'arco'), (17063, 'Band of Accuria', 'inv_jewelry_ring_15', 'anillo físico'),
        (19147, 'Ring of Spell Power', 'inv_jewelry_ring_38', 'anillo de lanzador'), (18814, 'Choker of the Fire Lord', 'inv_jewelry_amulet_05', 'collar de lanzador'),
        (18820, 'Talisman of Ephemeral Power', 'inv_misc_stonetablet_11', 'abalorio de lanzador'), (19137, 'Onslaught Girdle', 'inv_belt_29', 'cinturón de placas'),
        (18809, 'Sash of Whispered Secrets', 'inv_belt_12', 'cinturón de tela'), (19146, 'Wristguards of Stability', 'inv_bracer_04', 'brazales de cuero'),
    ]
    card = lambda i, t, d, extra='': f'<div class="fb-card{extra}"><img src="{Z}{i}.jpg" alt="" loading="lazy"><div><h3>{t}</h3><p>{d}</p></div></div>'
    mapa = lambda z: (f'<div class="fb-mapa {z[3]}" style="background-image:url(' + (f'{MAPA}{z[0]}.jpg' if z[0] else '../assets/skyborne.svg') + f')"><span>{z[1]}<small>{z[2]}</small></span></div>')
    body = (css +
            '<div class="prepare"><h3>La beta ya se ha cerrado</h3><p>Terminó el viernes 23 de octubre. Si jugaste, puedes ver tus estadísticas (misiones, muertes y algunas muy raras) en <a href="https://timewalking.blizzard.com/" target="_blank" rel="noopener noreferrer">la página Timewalking de Blizzard</a>, y crear una imagen para compartirlas. Lo siguiente: la reserva de nombres, el martes 27 a las 18:00; en los servidores de América, a las 14:00 en México y a las 17:00 en Chile y Argentina (<a href="../reserva-nombres/">cómo hacerla</a>).</p></div>'
            '<div class="fb-hero"><p class="eyebrow">EVENTO · BETA DE WOW FOREVER · 22 Y 23 DE OCTUBRE DE 2026</p>'
            '<h1>Fin de la beta: épicos, sets y jefes de mundo</h1>'
            '<p class="lead">Hasta el <strong>viernes 23 de octubre a las 19:00</strong> (hora peninsular)*, Blizzard despide la beta con 24 horas de caos en las zonas de inicio '
            'de <strong>la Alianza y la Horda</strong>: todos los enemigos sueltan épicos del Núcleo de Magma, hay sets de tier 1 y jefes de mundo por todas partes. '
            '<span class="latam">* México: 11:00 · Chile y Argentina: 14:00.</span></p></div>'
            '<div class="tfo-stats"><div><b data-countdown="2026-10-23">23 oct</b><span>se cierra la beta</span></div><div><b>7</b><span>zonas con evento</span></div>'
            '<div><b>4</b><span>jefes de mundo</span></div><div><b>9</b><span>sets de tier 1</span></div></div>'
            '<div class="divider"><h2>Qué está pasando</h2></div><div class="fb-grid">' + ''.join(card(*q) for q in que) + '</div>'
            '<div class="divider"><h2>Jefes de mundo</h2></div>'
            '<p class="sub">Como en el final de otras betas, Blizzard ha llenado el mundo de jefes. Salen por las zonas del evento y no tienen un sitio fijo: si ves mucha gente corriendo hacia un sitio, síguela.</p>'
            '<div class="fb-grid g4">' + ''.join(card(i, t, d, ' fb-boss') for i, t, d in jefes) + '</div>'
            '<div class="divider"><h2>Dónde ir: las 7 zonas</h2></div>'
            '<p class="sub">Las zonas de inicio de todas las razas. Azul, Alianza; rojo, Horda. En la Horda, Durotar es la zona de Orgrimmar.</p>'
            '<div class="fb-mapas">' + ''.join(mapa(z) for z in zonas) + '</div>'
            '<div class="divider"><h2>Los sets de tier 1</h2></div>'
            '<p class="sub">Los nueve sets del Núcleo de Magma, uno por clase, con sus 8 piezas: casco, hombros, pechera, brazales, guantes, cinturón, piernas y botas. Pulsa para verlo en Wowhead.</p>'
            '<div class="fb-sets">' + ''.join(
                f'<a class="fb-set" href="{WH}{hid}" target="_blank" rel="noopener noreferrer"><img class="cl" src="../assets/{img}.jpg" alt="" loading="lazy">'
                f'<img class="pz" src="{Z}{ic}.jpg" alt="" loading="lazy"><span><b>{s}</b>{c}</span></a>' for c, img, s, ic, hid in sets) + '</div>'
            '<div class="divider"><h2>Botín destacado del Núcleo de Magma</h2></div>'
            '<p class="sub">Algunos de los épicos más famosos del Núcleo de Magma. Puede salirte cualquiera del botín de la banda; estos son los más buscados.</p>'
            '<div class="fb-loot">' + ''.join(
                f'<a href="{WH}{i}" target="_blank" rel="noopener noreferrer"><img src="{Z}{ic}.jpg" alt="" loading="lazy"><span><b>{n}</b><br><small>{p}</small></span></a>'
                for i, n, ic, p in botin) + '</div>'
            '<div class="facts"><div class="fact wait"><h3>Ojo</h3><ul>'
            '<li>Blizzard avisa de que en la fiesta habrá objetos y cosas que <strong>no estarán en el juego</strong> después del lanzamiento.</li>'
            '<li>Nada de la beta pasa al juego: el 4 de noviembre todos empiezan de cero.</li></ul></div>'
            '<div class="fact ok"><h3>Cómo entrar</h3><ul>'
            '<li>Hace falta acceso a la beta: viene con el pack Épico y la Colección Warcraft Forever.</li>'
            '<li>Battle.net → World of Warcraft → versión de la beta de WoW Forever → Jugar.</li>'
            '<li>Si no se actualiza, <strong>cierra del todo la app de Battle.net</strong> y vuelve a abrirla: es lo que recomendó Blizzard cuando la beta tardó en volver.</li></ul></div></div>'
            '<div class="divider"><h2>Más novedades de estos días</h2></div><ul>'
            '<li><strong>Habrá reinos de Rol-JcJ.</strong> Blizzard ha decidido añadirlos para el lanzamiento y quiere que ya se puedan elegir en la reserva de nombres del 27. <a href="../reserva-nombres/">La reserva de nombres</a>.</li>'
            '<li><strong>Las bandas del 9 de diciembre</strong>, y la cadena para entrar en Onyxia. <a href="../bandas-forever/">Las bandas</a>.</li>'
            '<li><strong>La acampada</strong>, con los datos oficiales de cada objeto de campamento. <a href="../profesiones/">Profesiones</a>.</li>'
            f'<li><strong>Podcast oficial, episodio 5:</strong> especial de fin de la beta. <a href="{PODCAST5}" target="_blank" rel="noopener noreferrer">Verlo en YouTube</a>.</li></ul>'
            f'<p class="fine">Fuentes: <a href="{BLIZZ_FIESTA}" target="_blank" rel="noopener noreferrer">aviso de Blizzard «The WoW Forever Beta Celebration is Underway»</a> (zonas y horario) · '
            '<a href="https://www.icy-veins.com/wow-forever/news/the-wow-forever-beta-is-going-out-with-murlocs-dropping-molten-core-loot/" target="_blank" rel="noopener noreferrer">Icy Veins: botín del Núcleo de Magma y jefes de mundo</a> · '
            '<a href="https://www.icy-veins.com/wow-forever/news/epics-from-normal-mobs-infernals-from-the-sky-wow-forever-beta-ending-event-starts-now/" target="_blank" rel="noopener noreferrer">Icy Veins: infernales y épicos</a>. '
            'Lo de los elementales de Ventormenta lo cuentan los jugadores. Mapas e iconos: Wowhead. Consultado el 22 de octubre de 2026.</p>')
    page('fin-beta', 'Fin de la beta de WoW Forever: épicos, sets y jefes de mundo | Muchamiel',
         'Hasta el 23 de octubre a las 19:00, todos los enemigos de las zonas de inicio de WoW Forever sueltan épicos del Núcleo de Magma y sets de tier 1, y hay jefes de mundo: Kazzak, Azuregos, Super Hogger y Patchwerk.', body)


# Van 22-10: «una sección de cosas nuevas a medias, así no liamos a la gente». Todo lo que no está confirmado del todo, con su etiqueta.
# Fuentes: pódcast oficial 5 (22-10), anuncios de Blizzard y guías que sacan datos de la beta. Al confirmarse algo, sale de aquí y va a su página.
A_MEDIAS = [  # (nivel, icono, título, texto, fuente)
    ('juego', 'inv_potion_83', 'Aceites y consumibles: sin poder de hechizo en efectos de arma',
     'Según Wowhead, los arreglos del martes 22 quitan el coeficiente de poder de hechizo a varios efectos que saltan al golpear cuerpo a cuerpo (o con el disparo del cazador): Shadow Oil, Dragonbreath Chili, Frost Oil y Arcane Infused Gem, y también a efectos de objetos y bonificaciones de set como Venomhide Poison, Lightning Shield, Zulian Slice, Serpent\'s Hiss o Chain Lightning. El objetivo parece ser que chamanes de mejora, paladines de protección y de reprensión ya no se beneficien de forma desigual, ni de pociones de poder de hechizo, en ataques que no son de hechizo. No hay nota oficial con la lista.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_note_01', 'Arcanum of Rapidity: ahora da un 1 % de celeridad también a los lanzadores',
     'Según Wowhead, este encantamiento de casco y piernas (sale de la Libram of Rapidity) decía dar celeridad, pero solo subía la velocidad de ataque cuerpo a cuerpo y a distancia. Tras los últimos arreglos pone «Haste +1%» y sube también la velocidad de hechizo, así que pasa a ser muy buena opción para lanzadores. No hay nota oficial.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_coin_01', 'Dire Maul Tributo: el pícaro ya no puede dejar a Cho\'Rush dormido',
     'Según Wowhead, con el reinicio semanal del martes 22 Cho\'Rush the Observer es inmune a Agitar (Sap). Los pícaros hacían la mazmorra en solitario, sigilosos hasta el rey Gordok, por unos 100-150 de oro por hora; ahora recibirán mucho más daño y quizá interrupciones. También se ha visto a Warder Stilgiss, en Profundidades de Roca Negra, inmune a Agitar. Es lo visto en el juego, no una nota oficial.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'ability_mount_ridingelekk', 'Montura rara de Hyjal Summit: ahora se llama Mossmane Groverunner',
     'Según Wowhead, la montura rara que puede soltar el último jefe de Hyjal Summit (el Rey Salvaje) se llamaba Gray Druid Moose Mount, un nombre que parecía provisional, y ya figura como Mossmane Groverunner. Con los nerfeos de la banda cada vez más hermandades llegan a ese jefe. Esta semana la misión semanal de oro pide completar Stratholme (vivo y no muerto) y Scholomance, donde caen el casco y los pantalones del Tier 0 de la cadena 0.5.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_coin_02', 'Otra granja de oro del mago, retocada: Shaper\'s Terrace',
     'Según Wowhead, tras arreglar la semana pasada la granja de Bastión Krol\'dok, muchos magos se pasaron a Shaper\'s Terrace, donde saltaban un cristal verde cerca del último jefe para que los enemigos dieran toda la vuelta, y se sacaban unos 150-180 de oro o más por hora. Con los últimos arreglos los Lashers ya lanzan Poison Bolt y se habla de otros enemigos con ataques a distancia, así que esa granja ya no funciona igual. No hay nota oficial con el detalle.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_bone_humanskull_01', 'Sonya Darkhallow, otra bajada: su Shadow Sphere pega un 25 % menos',
     'Según Wowhead, un arreglo de urgencia del lunes 21 baja otra vez al octavo jefe de Barrow Deeps. La fase del 25 % de vida, con el esbirro de daño mágico puro y los clones que lanzan Shadow Sphere, era la más dura de la banda salvo Umbrinoth. Ahora Shadow Sphere hace un 25 % menos de daño. La resistencia a las sombras y los consumibles seguirán ayudando. Sin nota oficial detallada.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_note_02', 'Fichas de set: dónde se canjean y qué mazmorra pide cada pieza',
     'Según Wowhead, la ficha no se cambia sola por la pieza: hay que hablar con Loren Ravenlock, que da una misión que exige pasar por una mazmorra. Casco (ficha de Onyxia): UBRS. Hombros (Kathris): Stratholme. Pecho (Rey Salvaje): Shaper\'s Terrace. Guantes (Ravus y Darlissa): Dire Maul Oeste. Piernas (Sonya Darkhallow): Dire Maul Tributo. Botas (Tracker Chillwind): Scholomance. Ninguna pide Blackmaw Hold. Es lo visto en el juego, no una nota oficial.',
     'Visto en el juego (Wowhead)'),
    ('confirmado', 'inv_misc_map_01', 'Una zona nueva solo para nivel 60, con áreas de élite',
     'Según Wowhead, en el pódcast de diseño del 10 de diciembre el equipo adelantó una zona exterior nueva pensada para personajes de nivel 60 y no para subir de nivel. Tendría áreas de élite y sería un sitio para explorar el mundo fuera de mazmorras y bandas, al estilo de las Montañas Filospada o el exterior del Templo Oscuro de TBC. Llegaría en el mismo parche que los cambios de druida y chamán. Sin fecha ni más detalles.',
     'Pódcast oficial (vía Wowhead)'),
    ('confirmado', 'inv_misc_note_01', 'World of Warcraft llegará a la segunda temporada de Secret Level',
     'Blizzard anunció en los Game Awards que Azeroth tendrá un episodio en la segunda temporada de Secret Level, la serie de animación para adultos de Prime Video con historias originales de videojuegos conocidos. No se ha dado fecha ni historia concreta, y no es contenido jugable de Forever.',
     'Anuncio de Blizzard (vía Wowhead)'),
    ('juego', 'inv_jewelry_ring_03', 'The Watchers: la basura de Barrow Deeps da reputación hasta Amistoso y hay anillos',
     'Según Wowhead, se empieza en Neutral con The Watchers y cada bicho normal de la banda da entre 5 y 40 de reputación hasta llegar a Amistoso; después ya no. Como los últimos jefes están cerrados por esta reputación, conviene limpiar la basura antes de matar jefes. Al llegar a Amistoso, Nelanna Keeneye ofrece la misión «A Ring of Gems»: 8 Enchanted Thorium Bar por un anillo, y con Honorable se podrían comprar más para otra especialización. Sin nota oficial con los números.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_helmet_01', 'Fichas de set de la primera banda: qué clases compiten entre sí',
     'Según Wowhead, las fichas del primer set caen en las tres bandas: el casco en Onyxia (40), las botas en Tracker Stillwind (20) y los hombros en Kathris (20). Cada clase comparte ficha con otras dos: Harbinger para guerrero, chamán y brujo; Sentinel para paladín, pícaro y sacerdote; Warden para cazador, mago y druida. Es lo que se ha visto en el juego, no una nota oficial.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_pants_cloth_14', 'Moonwoven Leggings: pantalones de tela para sanar que doblan el poder con los hechizos de noche',
     'Wowhead ha visto en las bandas unos pantalones de tela de sanador cuyo poder con los hechizos se duplica por la noche. Por los datos del cliente, sería de las 21:00 a las 5:30 de la hora del servidor. Encaja con lo que dijo el equipo en un pódcast sobre querer acabar con el «mejor equipo único», pero no hay confirmación oficial del efecto.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_note_01', 'Las primeras bandas completadas: Cima Hyjal y, después, Barrow Deeps',
     'Según Wowhead, el gremio Vexillum ha conseguido la primera muerte mundial de Cima Hyjal, derrotando a The Wild King, tras una carrera muy igualada con otros gremios. Barrow Deeps cayó el 15 de diciembre, tras el primer reinicio semanal: el gremio Ice Bear fue el primero en completar las tres bandas, con 22 de 22 jefes. Es un dato de la carrera, no un anuncio de Blizzard.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_coin_01', 'Recorte masivo del coste de fabricación de más de 150 recetas',
     'Según Wowhead, los arreglos de estos días han bajado los materiales necesarios en más de 150 recetas: sobre todo menos barras de Thorium y Mithril, Globe of Water, Golden Pearl, Black Pearl, tintes y Elemental Air/Water. Algunas pierden o ganan un material y se ajustan encantamientos. La nota oficial solo menciona las recetas de reputación, así que el resto es lo que se ve en el juego.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_coin_02', 'Misión semanal «In Demand - Blackrock Legal Records»: las tres mazmorras de Roca Negra',
     'Esta semana la misión semanal de oro pide completar Upper Blackrock Spire, Lower Blackrock Spire y Blackrock Depths; cada jefe final da un objeto de misión. Se recoge en Pix Xizzix, en Bahía del Botín. Wowhead señala que serán más fáciles de agrupar que las de la semana pasada. Sin nota oficial.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_coin_01', 'Materiales de mazmorra de final de juego: precio de venta recortado',
     'Wowhead cuenta que seis materiales de fabricación de las mazmorras de nivel máximo (como el Corazón de Gólem, la Chispa de Creador o el Dedo de Lich) han bajado un 80 % su precio de venta a vendedor, y que varios objetos del Saco de Undermine de la misión semanal ahora se ligan al recogerlos. No hay nota oficial: es lo que se ve en el juego.',
     'Visto en el juego (Wowhead)'),
    ('rumor', 'inv_misc_book_09', 'Talentos retirados que se activarían con una macro',
     'Según Wowhead, que lo recoge de un vídeo de un creador, algunos talentos antiguos eliminados siguen en los archivos del juego y se podrían activar con una macro. Es un fallo y no conviene aprovecharlo: lo normal es que Blizzard lo corrija pronto, y el 7 de diciembre ya cerró el acceso a unos talentos tempranos de sacerdote y cazador con reembolso de puntos. Sin confirmar más.',
     'Wowhead'),
    ('confirmado', 'inv_misc_note_01', 'Reputación de profesiones más rápida con el Forged Delivery Receipt',
     'Blizzard explicó en su pódcast que mucha gente confunde la reputación con la Azeroth Commerce Authority o Durotar Supply and Logistics y el Favor del Mercader: la reputación se saca con los Craftsman\'s Writs y el Favor, con los Waylaid Crates. El truco: al llegar a Amistoso con tu facción, puedes entregar un Waylaid Crate completo junto con un Forged Delivery Receipt y también te da reputación. Lo vende el Uncertified Scribe de cada campamento (Dianne Softstep en Montañas Crestagrana para la Alianza, Kurvelk Shadowhoof en Los Baldíos para la Horda), así que ya no hace falta recorrer Azeroth para gastar los Writs. Aún no hay nota oficial con las cifras exactas.',
     'Wowhead (resumen del pódcast de Blizzard)'),
    ('confirmado', 'inv_misc_key_04', 'Barrow Deeps: puerta final y llave con reputación',
     'Según el resumen que hace Wowhead del vídeo de Blizzard, en Barrow Deeps hay una gran puerta cerrada cerca de la entrada que lleva a la parte final de la prisión. Para abrirla hay que derrotar a los cinco primeros jefes: cada uno suelta un fragmento con el que se forja el Broach of the Wardens, objeto que solo se puede hacer con suficiente reputación con The Watchers. '
     'El 3 de diciembre, en el pódcast oficial, un diseñador confirmó la idea general (una puerta sellada que se abre con reputación) y dijo que esperaban que llevase <strong>más de una semana</strong> llegar a la parte final. Así fue: según Wowhead, los tres últimos jefes solo se pudieron alcanzar tras el primer reinicio semanal, al juntar reputación de sobra. Blizzard no ha puesto por escrito los detalles exactos (fragmentos, objeto).',
     'Pódcast oficial, episodio 9 · Wowhead (resumen del vídeo de Blizzard)'),
    ('pista', 'inv_misc_note_01', 'Una banda nueva de 10 jugadores, con aire pirata',
     'Al final del episodio 9 del pódcast, Blizzard enseñó un avance de <strong>una banda de 10 jugadores de la que no habían hablado nunca</strong>, y dijeron que con las imágenes se podría adivinar de qué va. Wowhead interpreta por esas imágenes que tiene temática de piratas. No han dicho nombre ni fecha; la hoja de ruta ya habla de dos bandas nuevas (10 y 20 jugadores) para la primavera de 2027, pero no está claro si es una de ellas.',
     'Pódcast oficial, episodio 9 · Wowhead'),
    ('juego', 'inv_misc_map_07', 'Los biomas: lista de zonas y objetos conocidos',
     'Muchos objetos, como los abalorios, ganan poder según el bioma en el que estés. Wowhead ha documentado nueve de los diez biomas conocidos (del décimo, el volcánico, casi no hay datos): bosque y pradera tienen más de 20 objetos ligados y los demás, entre dos y tres. Es un sistema nuevo y lo que se sabe cambiará. Blizzard dijo en su pódcast que los biomas y los tipos de criatura serán importantes en las bandas.',
     'Wowhead (guía de biomas)'),
    ('confirmado', 'inv_misc_note_01', 'Ion Hazzikostas, nuevo productor ejecutivo de WoW',
     'Holly Longdale pasa a un nuevo puesto dentro de Blizzard, al frente de un grupo que se ocupará de las franquicias clásicas y de nuevas alianzas, y Ion Hazzikostas ocupa su lugar como productor ejecutivo de World of Warcraft. Anunciado el 30 de noviembre; no se ha dicho qué cambia para Forever.',
     'Wowhead'),
    ('juego', 'inv_misc_gear_01', 'El PTR de Forever aparece en el lanzador de Battle.net',
     'Desde el 30 de noviembre el lanzador de Battle.net muestra el PTR de WoW Forever y ha desaparecido la opción de la beta. Los servidores de pruebas aún no tienen contenido nuevo, así que es una señal de que la próxima actualización podría poder probarse pronto. Blizzard no ha dado fechas; las bandas llegan el 9 de diciembre.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_herb_07', 'Fallo: el talento Reagent Economy se desactiva al morir',
     'El talento heredado Reagent Economy deja de funcionar al morir, y eso impide lanzar hechizos como Renacer hasta que sales del juego y vuelves a entrar. En bandas puede obligar a reconectar tras cada wipe. Es un fallo conocido de la comunidad; Blizzard no ha publicado nota sobre esta nueva versión del problema.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_coin_02', 'Tributo de Dire Maul: el cofre da menos objetos azules si reinicias jefes',
     'Quienes han probado la carrera de Tributo de Dire Maul norte (matar solo al rey Gordok y dejar vivos a los cinco jefes anteriores) han visto que el cofre de Tributo ya no siempre suelta lo mismo. Parece que empieza con 3 objetos azules y pierde uno cada vez que se reinicia a un guardia, al capitán o al rey, o si no se aparta al capitán Kromcrush de su puesto (da igual hacerlo antes o después de matar al rey). '
     'En las pruebas, usar el traje de ogro con el capitán dio 3 objetos; sigilo sin apartarlo, 2; y reiniciar al capitán sin trampa, solo 1. La trampa del segundo jefe no cambió el resultado. Son pruebas de la comunidad: Blizzard no lo ha confirmado.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_note_01', 'De dónde salen los planos de las estaciones de artesanía de Tier 3',
     'Las estaciones de trabajo de Tier 3 se fabrican con la profesión y se gastan al usarlas; se pueden colocar donde cabría una hoguera de campamento. Los planos se pueden comerciar y están caros en la subasta, así que a veces compensa farmearlos. Dónde caen: Alquimia (Alchemy Laboratory), Ras Frostwhisper en Scholomance. Herrería (Master Forge), Golem Lord Argelmach en Profundidades de Roca Negra. Encantamiento (Arcane Forge), Nanaya en Shaper\'s Terrace. Ingeniería (Anarchist\'s Workbench), Ezra Grimm en Stratholme. Herboristería (Seed Hybridizer), Tendris Warpwood en Dire Maul. Peletería (Sewing Machine), Vectus en Scholomance. Minería (Molten Foundry), Ambassador Flamelash en Profundidades de Roca Negra. Desollado (Trapper\'s Workbench), The Beast en Cumbre de Roca Negra. Sastrería (Loom), Baroness Anastari en Stratholme. Cocina (Iron Oven), Quartermaster Zigris en Cumbre de Roca Negra; la Expert Campfire cae de Slavecrusher Grox en Krol\'dok Stronghold. Primeros Auxilios (Plague Doctor\'s Laboratory), Doctor Theolen Krastinov en Scholomance. Pesca (Fishing Hut), Jammal\'an the Prophet en el Templo Sumergido. Son datos de la comunidad, no de una nota de Blizzard.',
     'Wowhead'),
    ('juego', 'inv_misc_coin_01', 'El jefe de Uldaman vuelve a soltar botín, pero se vende por la mitad',
     'El Centinela de Obsidiana, junto a la entrada trasera de Uldaman, había dejado de soltar equipo azul. El hotfix del 23 de noviembre dice que ahora suelta botín como debe, así que para subir de nivel se puede volver a conseguir el Péndulo de la Fatalidad. Según Wowhead, además, el precio de venta a vendedor de esos objetos se ha reducido a la mitad, lo que junto al límite de 5 mazmorras por hora deja la granja de oro en unas pocas monedas. El recorte de precio no aparece en la nota oficial: es lo que se ve en el juego.',
     'Wowhead'),
    ('confirmado', 'inv_misc_ticket_tarot_beasts_01', 'Cajas con cerradura: no poder mirar dentro es temporal',
     'Tras un exploit con el contenido de las cajas de mithril, un arreglo quitó la opción de mirar dentro y el objeto se recoge directamente. Blizzard confirma que fue una medida temporal, hecha el domingo 22 a las 18:55 (España)*, y que trabaja en un arreglo definitivo que devuelva el mirar y el saqueo parcial. No hay fecha: avisarán cuando esté. Mientras tanto, las cajas no se pueden saquear a medias y entregar. México*: 11:55; Chile y Argentina*: 14:55.',
     'Wowhead'),
    ('confirmado', 'ability_mount_ridinghorse', 'Paladines y brujos no consiguen la montura épica: Blizzard trabaja en ello',
     'Al terminar la cadena de misiones de clase, paladines y brujos no desbloquean la habilidad de montar épica, así que no pueden usar monturas que la piden, como el Cerulean Prideclaw. Blizzard dice que ya ha encontrado el fallo y que el arreglo tardará uno o dos días más. Si eres paladín o brujo, puedes terminar la misión y esperar a la corrección. Aún no hay nota de arreglo oficial.',
     'Wowhead'),
    ('juego', 'inv_misc_gem_pearl_02', 'Motes of Unstable Magic ya se ligan al recoger',
     'Desde el 19 de noviembre, las Motes of Unstable Magic que sueltan los enemigos de Bastión Faucenegra quedan ligadas a la cuenta, así que ya no se pueden vender en la casa de subastas. Con ello se frena la entrada de oro que daba el farmeo de esa mazmorra. Es un cambio visto en el juego; Blizzard no ha publicado nota aparte y no se sabe si es definitivo.',
     'Wowhead'),
    ('juego', 'inv_misc_bag_10', 'Bolsa de 16 casillas con una cadena de misiones de Season of Discovery',
     'Llega a Forever una cadena de misiones heredada de Season of Discovery, ligada a la runa de Onda de choque del guerrero pero abierta a todas las clases. Da una bolsa de 16 casillas y acaba con un combate contra Harvest Golem V000-A, un élite con más de 200.000 de vida. Dato curioso: con la bolsa equipada, el nivel de sigilo de pícaros y druidas baja 2. Visto en el juego; sin nota oficial.',
     'Wowhead'),
    ('juego', 'ability_hunter_beastcall', 'Mascota secreta de cazador: Ta\'shkal',
     'Los cazadores pueden domar a Ta\'shkal, un gatito corrupto parecido al de Winna que no existía en el Classic original. Hace falta una Corrupted Cat Figurine, que aparece cerca del Fel Pool, y después usar la Lonely Lantern en el Monte Hyjal. Es un hallazgo de la comunidad; Blizzard no lo ha anunciado.',
     'Wowhead'),
    ('juego', 'inv_misc_coin_02', 'Misión semanal de oro al nivel 60: esta semana pide Cumbre y Profundidades de Roca Negra',
     'Los personajes de nivel 60 tienen en Puerto Bootín una misión semanal que da oro, «In Demand - Blackrock Legal Records». Esta semana hay que completar la Cumbre de Roca Negra y las Profundidades de Roca Negra para sacar tres objetos (Nefarion&#39;s Remit, Overseer&#39;s License y Bronzebeard Wedding Contract) y entregarlos a Pix Xizzix. '
     'La recompensa es una Undermine Satchel con hasta 100 de oro y algunos materiales. La semana pasada la misión pedía Dire Maul, así que parece que la mazmorra va rotando. Es lo que se ve en el juego: Blizzard no lo ha anunciado aparte.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_map_02', 'Marcadores de objetivo de misión sin addons',
     'El juego trae un marcador de navegación propio: con el comando <strong>/console showInGameNavigation 1</strong> aparece un rombo amarillo en el mundo sobre el objetivo de la misión que sigues, sin abrir el mapa. Sirve sobre todo cuando el objetivo está encima o debajo de ti, algo que el mapa en 2D no enseña bien. '
     'Es una función vista en el juego; Blizzard no la ha explicado en notas oficiales.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_coin_02', 'Bastión Faucenegra: el farmeo de oro que vació los bolsillos ya no suelta botín',
     'Una sala del Bastión Faucenegra con unos 30 Blackmaw Devotee, enemigos que solo atacan cuerpo a cuerpo, daba entre 25 y 50 de plata por cada uno, además de objetos y Motes of Unstable Magic y Blackmaw Pouch para misiones. Algunos jugadores sacaron cientos o miles de oros. Hace unas horas esos enemigos dejaron de soltar botín con un arreglo urgente. Los precios de los motes y las bolsas en la subasta pueden moverse. Blizzard ha dicho en una entrevista que vigila la economía, pero no ha publicado nota sobre este caso concreto ni sobre posibles sanciones.',
     'Wowhead'),
    ('juego', 'inv_misc_rune_01', 'Primera piedra de hogar cosmética: Scarlet Hearthstone',
     'Se ha encontrado la primera piedra de hogar cosmética de Forever: Scarlet Hearthstone. Da una animación distinta durante los 10 s de lanzamiento. Va a tu caja de juguetes, pero al usarla te da una piedra que sigue ocupando un hueco de la bolsa. Según un jugador del foro, la suelta High General Abbendis en las Plaguelands del Este. Blizzard no ha dicho nada oficial.',
     'Wowhead'),
    ('juego', 'inv_misc_bag_10', 'Bolsas de 8 a 18 casillas que dan misiones (y jefes) mientras subes de nivel',
     'Si tienes poco oro para bolsas, varias misiones de Forever las dan de recompensa: de 8 casillas desde el nivel 7 al 10 (Buzzbox 525, Poor Old Blanchy, Parts and Pieces, Captain Sander\'s Hidden Treasure), de 10 casillas entre el 13 y el 19 (Deviate Hides, Vyrin\'s Revenge, The Night Watch, Digging Through the Ooze), de 12 hacia el 29 (Stronger than Steel), de 14 en los niveles 35 y 40 (Cortello\'s Riddle, The Platinum Discs), de 16 en el 45 y el 55 (You Are Rakh\'likh, Demon; Red Bag Blues) y de 18 en el 56 (Top of the Post). Algunas misiones cuestan en solitario. También caen bolsas de ciertos jefes, como el Gnoll Hide Sack de Fedfennel en Elwynn. Visto en el juego, sin nota oficial.',
     'Wowhead'),
    ('juego', 'inv_misc_note_05', 'Secreto de Season of Discovery recuperado en Roca Negra: juguete de cartel y camisa especial',
     'Un secreto de Temporada de Descubrimiento ha vuelto a Forever con premios nuevos. Hay que llegar a una plataforma al este del Anillo, en Profundidades de Roca Negra, cruzando un puente hacia el norte sobre la lava: se limpian los enemigos del puente y luego toca algo de parkour. Allí se consigue un juguete que deja un cartel visible para otros jugadores durante 1 hora (eliges qué pone), además de Student Fodder y Premo\'s Poise-Demanding Uniform, una camisa que te gira hacia tu objetivo al usarla y que en la Temporada de Descubrimiento fue clave para otro secreto. Visto en el juego, sin nota oficial.',
     'Wowhead'),
    ('juego', 'inv_helmet_01', 'El set Krol\'dok Battlegear te convierte en ogro',
     'Quien reúne las cinco piezas del set Krol\'dok Battlegear, pensado para guerreros Protección y paladines y que sale de la mazmorra Bastión Krol\'dok (nivel 40-45), no solo recibe los bonus del conjunto: al llegar al máximo de cargas del bonus también se transforma en ogro. Algunas piezas son Se liga al equiparlo y otras Se liga al recogerlo, y caen de jefes. Sin nota oficial.',
     'Wowhead'),
    ('juego', 'spell_holy_greaterblessingofkings', 'Vuelve el beneficio mundial Might of Stormwind para la Alianza',
     'El beneficio mundial Might of Stormwind, que nació en Temporada de Descubrimiento como equivalente de la Bendición del Jefe de Guerra de la Horda, ya está en Forever para la Alianza. Se consigue completando la misión «End of the Dark Horde», que pide el Head of Rend Blackhand de Rend Blackhand en la Cumbre de Roca Negra. Como el resto de beneficios mundiales, solo funciona en el mundo abierto y en mazmorras, no en bandas. Sin nota oficial.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_note_01', 'Skyborne: sin descuento de montura por reputación',
     'Los Skyborne dejan de ganar reputación con sus facciones (High Order en la Alianza, Windshapers en la Horda) al salir de la isla de Zephras, porque casi no hay misiones que la den (unas 70-80, frente a más de 140 fuentes de los trols Darkspear). Por eso es difícil llegar a Honrado y no tendrás el 10 % de descuento al aprender a montar. Blizzard no lo ha comentado.',
     'Wowhead'),
    ('confirmado', 'inv_misc_note_06', 'La Enclave Escarlata volverá a Forever',
     'En el episodio 7 del pódcast, el equipo de Blizzard confirmó que la banda Enclave Escarlata, que fue exclusiva de Temporada de Descubrimiento, volverá a Forever algún día. También dijo que la historia de la Ashbringer regresará «en algún momento», aunque puede tardar. No hay fecha ni detalles.',
     'Pódcast de WoW Forever n.º 7 (Wowhead)'),
    ('confirmado', 'achievement_bg_winwsg', 'Bloqueo de creación de personajes en reinos JcJ',
     'En el mismo episodio, Josh Greenfield explicó que se ha cerrado la creación de personajes en la facción mayoritaria de los reinos JcJ y JcJ de rol, que en la mayoría es la Horda. Blizzard suele tolerar una diferencia del 10 % entre facciones al lanzar y ese tope ya se alcanzó. Su consejo a quien aún no tenga personaje de Horda en esos reinos es que busque otras opciones. Añadió que se revisó el equilibrio por zonas y que no cree que las cuentas de prueba o los personajes de nivel 1 distorsionen el reparto.',
     'Pódcast de WoW Forever n.º 7 (Wowhead)'),
    ('juego', 'inv_misc_bag_10', 'Nueva misión semanal a nivel 60 que da hasta 100 de oro',
     'A nivel 60 hay una misión semanal, «In Demand - Ancient Elven Curiosities», en Bahía del Botín: pide un objeto de cada una de las tres alas de Dire Maul. Al entregarla das un saquito con un objeto que se vende por oro: Pepita de oro (10), Gema de cuarzo enorme (20), Collar de plata (40) o Anillo de oro (100). Solo han pasado dos reinicios semanales y puede cambiar.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_mask_01', 'Juguete secreto del operativo de Alcaz',
     'Jugadores han descubierto un juguete secreto que empieza en la mazmorra Prisión de Alcaz: hay que limpiarla sin matar al Interrogador, necesario para la misión «The Man in the Iron Chains». Luego se va a Moonbrook (Páramos de Poniente) y a Ventormenta (Alianza) o Bahía del Botín (Horda) para recibir una Insignia fracturada. Con seis se forma la Insignia de operativo de Alcaz. El nombre exacto del objeto puede variar.',
     'Visto en el juego (Wowhead)'),
    ('juego', 'inv_misc_bedroll_01', 'Saco de dormir: el beneficio de experiencia también funciona con el de tu grupo',
     'El Saco de dormir acogedor da 2 horas de experiencia extra (un 1 % por cada minuto tumbado, hasta el 3 %) pero conseguirlo cuesta una o dos horas. Si un compañero lo está usando, invítale a tu grupo o pide que te invite y podrás usar su saco para el mismo beneficio. Visto en el juego, sin nota oficial.',
     'Wowhead'),
    ('juego', 'inv_misc_questionmark', 'Fallo: las barras de acción pueden vaciarse tras aprender doble especialización',
     'Al desconectarte después de aprender la doble especialización, algunas barras de acción pueden reiniciarse al azar (cambian cada vez). No afecta a poder lanzar habilidades. Muchos jugadores guardan su interfaz con el addon Myslot para volver a rellenar las barras. Blizzard no lo ha reconocido todavía.',
     'Wowhead'),
    ('juego', 'inv_sword_04', 'Dawn Waker: una larga cadena secreta de misiones que empieza en la isla de Zephras',
     'Los jugadores han descubierto una cadena de misiones secreta muy larga, llamada Dawn Waker, que arranca en la isla de Zephras, exige tener la Antorcha del vigilante nocturno de Crepúsculo y te lleva por medio mapa. Todavía no se sabe qué da al final. '
     'Al terminar la primera parte se puede reclamar Eluvi\'ana, una espada de una mano de calidad poco común; conviene guardarla por si más adelante se puede mejorar. Hay quien la relaciona con el mensaje escrito en la pizarra del sexto episodio del pódcast, pero es solo una teoría. Novedad del 25 de noviembre: un paso de la cadena exige llevar la Ancient Hilt hasta Altairus, el jefe de la zona inicial Skyborne (el de Vortex Pinnacle en Cataclysm), y hacer que aliente sobre ella; después se usa Eluvi\'ana sobre la empuñadura tras canalizar 10 segundos. Blizzard no ha dicho nada oficial.',
     'Wowhead'),
    ('confirmado', 'inv_misc_gem_pearl_05', 'Entrevista sobre las bandas de Forever: dificultad, ritmo y un solo modo',
     'En una entrevista a Joardee, del equipo, se ha hablado de cómo serán las bandas. Los combates serán asequibles, más o menos al nivel de las bandas de Temporada de Maestría y de Naxxramas básica, sin hacer falta addons, aunque habrá jefes difíciles y secretos con equipo para lucir en las capitales. '
     'Una hermandad media tardaría entre dos y tres semanas en completar cada banda. El contenido de banda tendrá una sola dificultad: no quieren dividirlo en normal y heroico. '
     'El equipo no será plano entre fases: se podrá volver a bandas antiguas a por objetos concretos, y no se descartan atajos futuros como el de Naxxramas. No han dado fechas nuevas ni cifras de jugadores; la Enclave Escarlata de Temporada de Descubrimiento, que quizá resultó demasiado difícil, podría volver más adelante.',
     'Entrevista con Blizzard (Wowhead)'),
    ('pista', 'spell_nature_lightning', 'Talentos de chamán y druida: revisión a principios de año',
     'Un responsable de Blizzard ha dicho que no le sorprendería revisar los talentos del chamán a principios del año que viene, y que no será antes: llegaría con un parche. Reconoce que algunas quejas de los chamanes son legítimas. '
     'Vigilan sobre todo al Mejora, que empuja a buscar demasiado poder de hechizo: quieren que lleve fuerza, intelecto y poder de hechizo, como el paladín Reprensión, y no que vaya en telas. También miran de cerca al Elemental; admite que Lava Burst salió con poco «cocinado». '
     'Mientras tanto habrá ajustes cuando tengan datos de banda. Según Wowhead, los talentos del druida también están en el radar para esa fecha. No hay fecha cerrada ni cambios concretos.',
     'Entrevista a Blizzard (Wowhead)'),
    ('juego', 'inv_misc_note_01', 'Misión de Alianza más rápida: el Sello de Wrynn',
     'La misión del evento de la Alianza que antes obligaba a esperar a que terminase la escena cambia en Forever. Tras empezarla hay una opción de diálogo para confirmar que tu grupo está listo, y se puede recoger y compartir la misión aunque el evento esté en marcha. '
     'Así se acaban las colas largas que se formaban en Clásico y se pueden sumar jugadores si hay hueco en el grupo. Es un cambio visto en el juego; Blizzard no lo ha anunciado aparte.',
     'Visto en el juego (Wowhead)'),
    ('confirmado', 'inv_misc_coin_01', 'Casa de subastas: el depósito mínimo bajará a 1 cobre',
     'Al lanzar Forever, poner un objeto en la casa de subastas costaba un depósito mínimo de 1 plata, aunque el objeto valiese muy poco, y se perdía si cancelabas o caducaba. '
     'Kris Zierhut, de Blizzard, anunció que ese mínimo se iba a cambiar a 1 cobre, y el arreglo del 10 de noviembre ya lo ha aplicado (mira Avisos del lanzamiento).',
     'Anuncio de Blizzard (Wowhead)'),
    ('confirmado', 'achievement_zone_durotar', 'Forever, el mayor lanzamiento de la historia de WoW',
     'Blizzard ha dicho que el lanzamiento de Forever ha sido el más grande de la historia del juego. No ha dado cifras concretas en lo que hemos podido comprobar. '
     'Además, ya hay un primer jugador en nivel 60 en menos de tres días desde el estreno. Es un dato de ambiente: no cambia nada en el juego, pero explica las colas y las capas que están ajustando.',
     'Blizzard (Wowhead)'),
    ('confirmado', 'inv_misc_gem_pearl_05', 'Entrevista a Blizzard: dificultad de las bandas, volar y casa de subastas negra',
     'Kris Zierhut y Josh Greenfield, del equipo, han hablado hoy en una entrevista. Las bandas se acercan en dificultad a Naxxramas: más duras que el Núcleo de Magma, pero no tanto como los Cuatro Jinetes, con combates más largos de lo habitual en Clásico, aunque lejos de la banda mítica de Retail. '
     'Las Cavernas del Túmulo se comparan con Karazhan y dicen que, tras unas semanas o meses, será fácil hacerlas en grupos al azar. Las monturas voladoras no se añadirán nunca. '
     'La casa de subastas del mercado negro arranca con pocas monturas y mascotas, y la montura de Rivendare se ha quitado de ella. Hay un vendedor de materiales raros, como el Loto Negro, que pone un techo al precio. '
     'Los objetos de las mazmorras se venden allí y hacen falta para la misión de Lord Valthalak. Fecha de las bandas ya conocida: 9 de diciembre.',
     'Entrevista con Blizzard (Wowhead)'),
    ('confirmado', 'inv_misc_note_01', 'Entrevista a Blizzard: PTR probable, ayuda de misiones y botín oculto',
     'El equipo cree probable abrir un reino de pruebas (PTR) por estabilidad, pero lo normal es que las bandas no pasen por él y que algunas cadenas de misiones queden ocultas. '
     'Quieren una ayuda de misiones ligera para que no haga falta Questie, que les parece demasiado dirigista. Parte de los datos de los objetos no llega al cliente hasta que alguien los consigue, y seguirá así con futuras mazmorras y bandas, así que no habrá listas de mejor clase hasta que se descubra el botín. '
     'Cada jefe tiene poca probabilidad de soltar objetos especiales (unos 10 en total en la banda) y se ha enseñado un nuevo bastón legendario. No han dado fechas para nada de esto.',
     'Entrevista con Blizzard (Wowhead)'),
    ('juego', 'inv_misc_book_09', 'Libros del mundo y la Investigación del mago',
     'Los libros que encuentras por el mundo se entregan a un bibliotecario (en la Torre de los Magos de Ventormenta para la Alianza y en Entrañas para la Horda) y dan experiencia. Por tramos de libros se eligen recompensas: primero un collar (aguante y espíritu, o agilidad y aguante), luego un anillo, '
     'y hacia el nivel 40 un arco, un escudo de sanador o una mano izquierda de fuego. No está claro cuántos libros pide cada tramo. '
     'El mago aprende además a <strong>investigar</strong> una vez al día con una pluma ligera y saca pergaminos; subiéndolo hay premios, entre ellos un arma para el mago cuerpo a cuerpo.',
     'Visto en la beta'),
    ('pista', 'inv_misc_bag_10', 'Un banco para toda la cuenta',
     'Blizzard estudia un banco compartido entre tus personajes, como el de la banda guerrera de Retail, para pasarte cosas sin usar el correo. Lo ve posible «en un futuro relativamente cercano», sin prometerlo.',
     'Entrevista a Blizzard'),
    ('pista', 'spell_nature_lightningshield', 'El chamán tanque',
     'El equipo dice que también lo quiere y que lo hablan a menudo, pero no hay fecha ni diseño.',
     'Entrevista a Blizzard'),
    ('confirmado', 'ability_mount_whitedirewolf', 'Monturas en los datos que no son de Forever',
     'En la beta aparecieron en los archivos una manada de lobos espectrales, una tortuga marina verde, un gallo carmesí, mascotas y conjuntos de transfiguración. Blizzard ha aclarado que <strong>no son para Forever</strong>. La tienda aparece desactivada en la creación de personajes.',
     'Blizzard · datos de la beta'),
    ('rumor', 'inv_misc_map_01', 'El Cráter de Azshara, rehecho',
     'En los datos del mapa el Cráter de Azshara aparece rehecho y casi terminado: lo más probable es que sea el Bastión Faucenegra, aunque podría ser un campo de batalla. También hay terreno nuevo al sur de Uldum y Gilneas completa.',
     'Datos del juego'),
    ('pista', 'spell_nature_sleep', 'Día y noche para los jugadores de Oceanía',
     'Los jugadores de Australia comparten servidor con Norteamérica, así que la hora del juego no siempre coincide con la suya. Blizzard podría poner la hora del mundo según dónde esté el líder del grupo, pero pasar de noche a día en un segundo al aceptar una invitación podría resultar brusco. Han preguntado a la comunidad qué prefiere antes de decidir. Si juegas desde Europa o América no te afecta.',
     'Pódcast oficial, episodio 6 · Wowhead'),
    ('pista', 'achievement_bg_killxenemies_generalsroom', 'Ejércitos de 80 a 120 jugadores',
     'Tras las batallas enormes de la beta (Orgrimmar, Vallefresno), Blizzard estudia unir varios grupos en un «ejército» de 80 a 120 personas para eventos de hermandad, rol o JcJ. También que el servidor detecte las peleas grandes de JcJ en el mundo y les dé más potencia. Nada anunciado: hoy el máximo sigue siendo una banda de 40.',
     'Pódcast oficial, episodio 6'),
    ('pista', 'inv_misc_fish_02', 'Eventos para más adelante',
     'Ideas que barajan: más eventos de JcJ grandes, concursos de pesca, algo como la Luna de Sangre, la arena de Mak&#39;gora y ferias de temporada como la de la Luna Negra. Los jefes de mundo y los eventos de comunidad podrían adaptarse al nuevo sistema de fases. Sin fechas.',
     'Pódcast oficial, episodio 6'),
    ('juego', 'inv_bannerpvp_02', 'Dos campos de batalla y una arena escondidos en el juego',
     'En la lista de campos de batalla del juego, además de los cuatro que abren (Alterac, Warsong, Arathi y las Islas Lanza Negra), hay tres más sin anunciar: <strong>Battle for Blackrock</strong>, de 15 contra 15 y para niveles 50-60, con los textos aún de relleno («[PH]»); <strong>Battle for Gilneas</strong>, puntuado (10 jugadores) y sin niveles asignados, o sea, apagado; y la <strong>Mak&#39;gora Arena</strong>, una arena puntuada de hasta 5 por equipo para niveles 1-60. Blizzard solo ha hablado de la arena de Mak&#39;gora como idea para más adelante. Que estén en los datos no quiere decir que vayan a salir pronto.',
     'Datos del juego (tabla BattlemasterList de la versión 1.60.1.70755, vista en wago.tools). Sin anuncio.'),
    ('confirmado', 'spell_holy_devotionaura', 'Ya es oficial: Blizzard cambia las nueve clases',
     'Los cambios de talentos que habían salido sin aviso a finales de octubre (druida, mago, paladín, cazador, sacerdote) ya están en la nota de Blizzard del 2 de noviembre, junto a muchos más: <strong>todas las clases hacen más daño</strong> y los enemigos de nivel alto tienen más vida. Llegan Shank para el pícaro y Call of Thunder para el chamán (adiós a Lava Burst), el guerrero y el oso generan mucha más amenaza, desaparece Blessing of Salvation y las mascotas del brujo tienen mucha menos vida. Todo, clase a clase, en <a href="../cambios/">Cambios</a> y en cada guía.',
     'Blizzard: notas de desarrollo de WoW Forever (2 de noviembre)'),
    ('juego', 'trade_engineering', 'Objetos: planeador y elixir',
     '<strong>Planeador goblin ultraligero</strong>: 5 minutos de reutilización (antes 3). <strong>Elixir de sabiduría</strong>: 3 de intelecto durante 30 minutos (antes 6 durante una hora). La <strong>gema corrupta</strong> pide nivel 60.',
     'Versión del juego del 28 de octubre (servidores de lanzamiento). Blizzard no ha publicado notas · recopilado por <a href="https://foreverchanges.pro/patch-notes" target="_blank" rel="noopener noreferrer">ForeverChanges</a>'),
    ('pista', 'spell_fire_incinerate', 'Un Núcleo de Magma «renovado»',
     'Para el verano de 2027 Blizzard anuncia una «banda clásica renovada», sin decir cuál. En el pódcast, al preguntarles por el Núcleo de Magma, no quisieron dar detalles, pero dejaron caer que no será quedarse quieto pegando a Golemagg: '
     'tendrá algo más. Sin fecha ni confirmación de que sea esa banda.',
     'Pódcast oficial, episodio 5 · Blizzard: hoja de ruta'),
    ('confirmado', 'inv_sword_39', 'La misión legendaria de primavera',
     'Confirmada para la primavera de 2027, junto a dos bandas nuevas (10 y 20) y dos mazmorras. Blizzard no ha dicho qué arma será ni para qué clase.',
     'Blizzard: hoja de ruta'),
    ('rumor', 'achievement_worganhead', 'Rumor: huargen, elfos oscuros y Gilneas en un paquete de pago',
     'Un mensaje anónimo en 4chan habla de un primer paquete de contenido de pago, «Sombras de Lordaeron», poco después del lanzamiento: <strong>huargen para la Alianza y elfos oscuros para la Horda</strong>, <strong>Gilneas</strong> como zona nueva, dos bandas, dos mazmorras (la Mansión Mistmantle, en el Bosque del Ocaso, y unas catacumbas en Riverglades) y un arma legendaria para sanadores. No hay ninguna prueba y Blizzard no ha dicho nada. Lo que sí es cierto: Gilneas y la Mansión Mistmantle ya están en el juego, cerradas (más arriba, en «Mansiones y portales escondidos»).',
     'Mensaje anónimo en 4chan, comentado por AlterTime (2-11). Sin ninguna confirmación.'),
    ('rumor', 'spell_shadow_raisedead', '¿La plaga zombi en Forever?',
     'En los datos del servidor del 28-10 aparecen los hechizos del evento de la plaga zombi de 2008 (el que precedió a Wrath of the Lich King). Blizzard no ha anunciado ningún evento: puede ser solo un resto de los ficheros.',
     'Datos del servidor recogidos por <a href="https://foreverchanges.pro/patch-notes" target="_blank" rel="noopener noreferrer">ForeverChanges</a> (28-10). Sin anuncio.'),
    ('confirmado', 'achievement_level_60', 'La beta en números: 8,8 millones de personajes',
     'Blizzard ha publicado las cifras de la beta: <strong>8.862.354 personajes</strong> creados (1.889.084 skyborne y 612.096 paladines renegados), <strong>9.959.014 muertes en JcJ</strong>, 1.248.125 duelos y 1.157.204 muertes por caída. La mazmorra más mortal fue el <a href="../mazmorras/salon-de-los-feudales/">Salón de los Feudales</a>, el enemigo más letal el Kobold Miner y la zona con más JcJ, Laderas de Trabalomas. Son personajes, no jugadores: Blizzard no ha dicho cuántas cuentas jugaron. Aun así, da una idea de las colas del día 4.',
     'Infografía oficial de <a href="https://x.com/Warcraft/status/2116245690200342529" target="_blank" rel="noopener noreferrer">World of Warcraft en X</a> (30-10)'),
    ('juego', 'ability_mount_ridinghorse', 'Un camino nuevo del Pantano de las Penas al norte',
     'En el mapa original no había forma de pasar del Pantano de las Penas hacia Crestagrana y lo que queda al norte. En Forever hay un <strong>camino nuevo</strong> en la parte norte del pantano que lleva a Crestagrana y a <strong>Riverglades</strong>, la zona nueva: atajo para viajar por esa parte de los Reinos del Este. En los reinos JcJ, ojo con las emboscadas.',
     'Visto en la beta y contado por AlterTime (30-10). Sin nota de Blizzard.'),
    ('confirmado', 'inv_misc_map_01', 'Riverglades por dentro',
     'En Riverglades (35-45), la Alianza tiene de su lado a la <strong>Brotherhood of the Horse</strong>, con base en <strong>Farholde Keep</strong>, y la Horda al clan ogro <strong>Boulderrock</strong>, que antes servía al Martillo Crepuscular. '
     'Hay un ring de peleas de ogros y el <strong>Bloodmasters Ring</strong>, una arena de desafíos parecida al Ring of Blood de Nagrand, a partir del nivel 36 más o menos.',
     'Vídeo de Blizzard, vía <a href="https://www.wowhead.com/news=383498" target="_blank" rel="noopener noreferrer">Wowhead</a>'),
    ('pista', 'inv_misc_key_03', 'Mansiones y portales escondidos',
     'En el pódcast, Blizzard adelantó que hay <strong>mansiones</strong> y <strong>portales de instancias</strong> escondidos por el mundo que serán contenido «en el futuro», sin decir cuándo ni qué. '
     'Icy Veins los ha buscado en la beta: una mansión enorme nueva en la <strong>Mansión Mistmantle</strong> (Bosque del Ocaso); portales de mazmorra en <strong>Bael Modan</strong> (Los Baldíos), en la <strong>Excavación Rustmaul</strong> (Las Mil Agujas), '
     'junto a <strong>Farholde Keep</strong> (Riverglades) y en la <strong>granja enana de Los Humedales</strong>; <strong>un portal de banda</strong> dentro del Bancal del Creador (Un&#39;Goro); una zona nueva cerrada en Windshear Crag (Sierra Espolón); '
     'restos del Enclave Escarlata de Season of Discovery en Nuevo Avalon (Tierras de la Peste del Este); y <strong>Gilneas</strong>, rodeada de tiburones y huargen de nivel 63. Ninguno se puede usar aún.',
     'Pódcast oficial, episodio 5 · <a href="https://www.icy-veins.com/wow-forever/news/wow-forever-is-hiding-instance-portals-nobody-can-enter-yet/" target="_blank" rel="noopener noreferrer">Icy Veins</a> (beta)'),
    ('pista', 'inv_misc_gem_01', '¿Joyería e Inscripción?',
     'En la beta hay un aprendiz de joyero en Dalaran y un escriba en Durotar que te dicen que vuelvas más adelante, y la habilidad de Inscripción ya sale en la hoja de personaje. Blizzard no lo ha anunciado.',
     'Cliente de la beta'),
    ('confirmado', 'achievement_bg_killxenemies_generalsroom', 'Reinos Hardcore',
     'Ya tienen fecha: se lanzan en todo el mundo el 4 de febrero a las 23:00 GMT (00:00 del jueves 5 en España) y ya se pueden probar en el PTR. Las reglas completas están en Avisos de lanzamiento. Por ahora los reinos son Normal, JcJ, Rol y Rol-JcJ.',
     'Blizzard'),
    ('pista', 'spell_fire_fire', 'Las hogueras harán menos daño',
     'En la beta la gente usaba las hogueras para matar a otros jugadores. Dicen que lo van a revisar sin quitarles todo el daño. No han dicho cómo quedará.',
     'Pódcast oficial, episodio 5'),
    ('pista', 'inv_misc_bag_10', 'Botín de misiones para todo el grupo',
     'Se lo pidieron en el pódcast: que los objetos de misión salgan para todo el grupo. Respuesta: «nunca digas nunca». Ya lo han mejorado algo y no descartan ajustarlo más.',
     'Pódcast oficial, episodio 5'),
    ('pista', 'inv_misc_map_01', 'Jugar con gente de América',
     'Por ahora no: Europa y América van separadas. No lo descartan para más adelante, pero tiene complicaciones técnicas. Dentro de Europa sí eliges tu idioma preferido en las opciones.',
     'Pódcast oficial, episodio 5'),
    ('pista', 'inv_misc_key_03', 'Algo parecido a una sintonización en las bandas nuevas',
     'Onyxia sigue con su cadena de siempre, por personaje. Las Cavernas del Túmulo y Cima Hyjal no tendrán una sintonización que te impida entrar, pero sí «algo parecido» que habrá que descubrir investigando para tener la experiencia completa. '
     'Y para más adelante: «no hay un mundo en el que no hagamos sintonizaciones», cada banda a su manera.',
     'Pódcast oficial, episodio 3'),
    ('pista', 'spell_shadow_shadowfury', 'Jefes de mundo: ¿instanciados o no?',
     'En Season of Discovery los metieron en instancias. Para Forever no lo han decidido: quieren recuperar la pelea por un recurso escaso, sin prometer nada.',
     'Pódcast oficial, episodio 4'),
    ('pista', 'achievement_bg_killxenemies_generalsroom', 'Eventos de JcJ en el mundo',
     'Les gustaría traer eventos de Season of Discovery como la Batalla por Vallefresno o la Luna de Sangre de Tuercespina. Las torres de las Tierras de la Peste del Este y la guerra de Silithus <strong>no llegaron con el lanzamiento</strong>; querrían rehacerlas más adelante.',
     'Pódcast oficial, episodio 4'),
    ('pista', 'inv_sword_39', 'Arena de duelos y desafíos entre grupos',
     'Ya existe una arena de duelos en un cráter del monte Hyjal (se usó en el torneo), con vendedores y quizá un PNJ que reinicia recargas, pero «no está lista». Podría abrirse en un parche futuro o por temporadas, como la Feria de la Luna Negra. '
     'Los desafíos de grupo contra grupo en campos de batalla (sin honor) llegarían «poco después» del lanzamiento.',
     'Pódcast oficial, episodio 4'),
    ('pista', 'inv_misc_note_01', 'Arenas y JcJ puntuado',
     'Muy reacios: no quieren arenas como en Burning Crusade ni estadísticas solo de JcJ. Prefieren peleas de 10 contra 10 y 15 contra 15. No lo descartan del todo.',
     'Pódcast oficial, episodio 4'),
    ('pista', 'inv_misc_map_01', 'Zonas nuevas y zonas «de mazmorra abierta»',
     'Quieren ir a <strong>Gilneas, Uldum y Quel&#39;Thalas</strong> (salieron en la BlizzCon), sin fecha. También hablan de zonas como Stromgarde, convertidas en zonas abiertas de nivel alto, y de entradas de mazmorra en zonas altas: '
     '«puede que ya haya una y nadie la haya encontrado».',
     'Pódcast oficial, episodios 1 y 3'),
    ('pista', 'inv_misc_bag_10', 'Botín y recetas ocultos',
     'Los objetos no aparecen en los archivos hasta que alguien los consigue: nadie sabe aún qué suelta cada jefe. Y habrá recetas raras sin descubrir, por ejemplo de bombas de Ingeniería, que solo saldrán farmeando.',
     'Pódcast oficial, episodios 4 y 5'),
    ('confirmado', 'inv_misc_head_dragon_blue', 'Modelos nuevos de los cielonatos',
     'Tras las críticas a sus modelos, llegarán unos nuevos en la primera gran actualización, a principios de 2027. Habrá entrada de blog.',
     'Pódcast oficial, episodio 3'),
    ('pista', 'inv_misc_book_09', 'Doble especialización',
     'Ahora se activa a nivel 40. Están hablando de si cambiar ese nivel.',
     'Pódcast oficial, episodio 3'),
    ('pista', 'inv_misc_gem_01', 'Sacerdotes cielonatos en la Horda',
     'Los cielonatos de la Horda no pueden ser sacerdotes. Lo piden mucho y la respuesta fue «nunca digas nunca».',
     'Pódcast oficial, episodio 1'),
    ('juego', 'inv_misc_ticket_tarot_madness', 'La Feria de la Luna Negra empezó en Bosque de Elwynn',
     'La feria se montó primero en Bosque de Elwynn, así que en Forever la primera parada fue de la Alianza. Según el calendario del juego, cada visita dura una semana. '
     'Trae minijuegos, reputación que farmear y objetos raros. Las bendiciones de la feria funcionan distinto que en Clásico: no valen en banda, pero sí en el mundo abierto. Blizzard no ha publicado una nota con las fechas.',
     'Visto en el juego (Wowhead)'),
    ('pista', 'inv_misc_coin_02', 'Las misiones no dan oro al nivel 60',
     'Al llegar al nivel máximo, las misiones dejan de dar oro, a diferencia de Era y Retail. Según el primer jugador en nivel 60, un desarrollador le contestó que es un cambio intencionado y que quizá una misión semanal dé una cantidad de oro al azar. '
     'Blizzard no lo ha comentado de forma oficial, así que conviene tomarlo con cautela.',
     'Mensaje de un desarrollador, según un jugador (Wowhead)'),
    ('juego', 'inv_misc_map_01', 'Capas rotas en la cueva de arpías de Mil Agujas',
     'En la Guarida de Plumafuga las capas no funcionan bien y hay demasiados jugadores en un espacio pequeño. Eso provoca disputas por los jefes de misión y alarga las misiones «Prueba de resistencia», «Detén los chillidos» y «Suministros robados de Brisa Libre». '
     'Además, «Prueba de resistencia» puede bloquearse si el objetivo no se actualiza tras recoger la garra: la solución es reconectar. Mejor dejar esas misiones para más tarde, hasta que lo arreglen.',
     'Visto en el juego (Wowhead)'),
]
A_MEDIAS_NIVEL = {
    'juego': ('EN EL JUEGO · SIN NOTA OFICIAL', '#4f7fd0'),
    'confirmado': ('CONFIRMADO, SIN DETALLES', '#3d9a5b'),
    'pista': ('PISTA DE BLIZZARD', '#c99a3c'),
    'rumor': ('RUMOR · DATOS DE LA BETA', '#a8302f'),
}


def a_medias_page():
    Z = 'https://wow.zamimg.com/images/wow/icons/large/'
    css = ('<style>'
           '.am-ley{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:10px 0 18px}'
           '.am-tag{display:inline-block;padding:3px 9px;border-radius:999px;font-size:.72rem;font-weight:700;letter-spacing:.04em;color:#06080c}'
           '.am-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:14px 0}'
           '.am-card{display:flex;gap:14px;align-items:flex-start;padding:16px;border:1px solid #2c3444;border-left:4px solid var(--am);border-radius:10px;background:#0f141d}'
           '.am-card img{width:52px;height:52px;border-radius:8px;border:1px solid #6b5426;flex:none}'
           '.am-card h3{margin:.35em 0 .3em;font-size:1.05rem}.am-card p{margin:0;font-size:.93rem;line-height:1.5}'
           '.am-card .am-src{margin-top:8px;font-size:.8rem;opacity:.75}'
           '@media(max-width:760px){.am-grid{grid-template-columns:1fr}}'
           '</style>')
    tag = lambda n: f'<span class="am-tag" style="background:{A_MEDIAS_NIVEL[n][1]}">{A_MEDIAS_NIVEL[n][0]}</span>'
    cards = ''.join(f'<div class="am-card" style="--am:{A_MEDIAS_NIVEL[n][1]}"><img src="{Z}{i}.jpg" alt="" loading="lazy"><div>{tag(n)}<h3>{t}</h3><p>{d}</p>'
                    f'<p class="am-src">Fuente: {f}</p></div></div>' for n, i, t, d, f in A_MEDIAS)
    body = (css + '<p class="eyebrow">NOTICIAS · ACTUALIZADO EL 29 DE OCTUBRE DE 2026</p><h1>A medias: lo que aún no es seguro</h1>'
            '<p class="lead">Aquí va todo lo de WoW Forever que <strong>todavía no está confirmado del todo</strong>: pistas que ha soltado Blizzard, cosas anunciadas sin detalles y lo que sale de los archivos de la beta. '
            'Así no lo mezclamos con lo seguro. Cuando Blizzard lo confirme, pasa a su página.</p>'
            '<div class="am-ley">' + tag('juego') + tag('confirmado') + tag('pista') + tag('rumor') + '</div>'
            '<div class="am-grid">' + cards + '</div>'
            '<div class="divider"><h2>Y esto ya es seguro: lo dijeron en el pódcast</h2></div><ul>'
            '<li><strong>Mazmorras sin mapa ni diario</strong>, y sin piedras de encuentro que invoquen: el viaje es parte de la mazmorra.</li>'
            '<li><strong>Las mazmorras dan un 20 % más de experiencia por enemigo</strong>, pero repetirlas en bucle no será lo más rápido: quieren que salgas al mundo.</li>'
            '<li><strong>Más de mil misiones nuevas</strong>, sobre todo a partir de Riverglades (nivel 40).</li>'
            '<li><strong>Vuelve el rango 14</strong> con su armadura. El Valle de Alterac dará menos honor y los demás campos de batalla bastante más, para que compense rotarlos.</li>'
            '<li><strong>Los grupos hechos se enfrentan a grupos hechos</strong>: si vas solo o con pocos amigos no deberías caer contra uno.</li>'
            '<li><strong>En los reinos JcJ no protegerán a los de nivel bajo</strong> de los de nivel 60: solo intervienen si hay trampas.</li>'
            '<li><strong>Sin buffs de mundo dentro de las bandas.</strong> Los consumibles clásicos siguen todos, y las resistencias cuentan.</li>'
            '<li><strong>Mano dura con el oro comprado</strong>: en la beta cerraron más de 2.100 cuentas de compradores y unas 1.600 de vendedores y bots.</li></ul>'
            '<div class="divider"><h2>Pódcast 6 (29 de octubre): cómo funcionan los servidores</h2></div><ul>'
            '<li><strong>Sin reinos de los de antes:</strong> eliges reglas (Normal, JcJ, Rol o Rol-JcJ) y a jugar. Puedes jugar con amigos de toda Europa; América sigue aparte.</li>'
            '<li><strong>Menos saltos de fase al cruzar de zona:</strong> en la beta la gente desaparecía al pasar de una zona a otra. Lo han mejorado mucho al final de la beta y habrá más arreglos para el lanzamiento, aunque avisan de que algún cambio de «mundo» seguirá pasando.</li>'
            '<li><strong>Unirte a un grupo ya no te cambia de mundo de golpe:</strong> te sale un aviso y eliges cuándo pasar.</li>'
            '<li><strong>Te ponen con gente conocida:</strong> el juego intenta meterte en la misma fase que tu hermandad, tus amigos y la gente con la que ya has jugado, para que haya comunidad. El idioma del cliente también cuenta.</li>'
            '<li><strong>Zonas con gente, pero sin agobios:</strong> en la beta Páramos de Poniente y Los Baldíos se llenaron demasiado y bajaron el tope. El primer día habrá más gente nueva en Durotar que en Orgrimmar.</li>'
            '<li><strong>Equilibrio de facciones:</strong> buscan cerca del 50 % en cada tipo de reglas. Si una facción se pasa del límite, <strong>pueden bloquear la creación de personajes</strong> de esa facción.</li>'
            '<li><strong>JcJ y JcE siguen separados</strong>, cada uno con su economía.</li>'
            '<li><strong>Ignorar a alguien no lo saca de tu mundo</strong>: solo dejas de leerle.</li>'
            '<li><strong>Sin casas (housing)</strong> en Forever.</li>'
            '<li><strong>El lanzamiento no trae eventos grandes nuevos:</strong> primero que todo funcione, y el contenido llegará poco a poco. Rehicieron el sistema de eventos tras los problemas de la Batalla por Vallefresno.</li>'
            '<li><strong>El pódcast descansa la semana del lanzamiento</strong> y vuelve dos semanas después con un episodio de historia.</li></ul>'
            '<div class="divider"><h2>Curiosidades vistas en la beta</h2></div>'
            '<p>Cosas que se vieron jugando la beta. Alguna puede haber cambiado en el juego final y de algunos nombres aún no sabemos la versión en castellano.</p><ul>'
            '<li><strong>Mascota secreta en Entrañas:</strong> con un personaje de la Horda, compra comida para babosas en el Apothecarium, busca el cieno excitable de la piscina verde y báilale (/bailar) varias veces hasta que se haga amigo. Te da una misión y aprendes la mascota, que es para toda la cuenta.</li>'
            '<li><strong>La antorcha del Bosque del Ocaso:</strong> junto a los cadáveres de la Guardia Nocturna que hay por la zona se activa una misión que te da la antorcha.</li>'
            '<li><strong>Ranas cantoras en la Isla de Zephras</strong> (la zona inicial de los célicos): seleccionas una de las cinco ranas, escribes /cantar y al final aparece una que te regala una mascota. Guiño a Zelda.</li>'
            '<li><strong>Atajo al Marjal Revolcafango:</strong> en el norte del Desierto de Sal (Las Mil Agujas) hay una subzona nueva, con un árbol quemado y unos tablones que bordean el mapa, que lleva al Marjal sin cruzar Los Baldíos.</li>'
            '<li><strong>Casa de subastas del mercado negro:</strong> como la de Retail. En la beta salió una montura tortuga desde unos 3.000 de oro, y solo se la lleva una persona.</li>'
            '<li><strong>Cadena del Mártir</strong> (pechera, la sueltan bichos de las Cavernas de Brazanegra): si mueres con ella puesta, hace daño sagrado a los enemigos que tengas cerca.</li>'
            '<li><strong>Pala de saqueatumbas</strong> (la suelta Dextren en las Mazmorras de Ventormenta, 20 usos): para cavar tumbas en Cerro del Cuervo y en el cementerio del Monasterio Escarlata. Sobre todo da musgo de tumba.</li>'
            '<li><strong>Ojo con el mortero goblin:</strong> al recargarlo con Ingeniería puede salir mal, mandarte por los aires y matarte.</li>'
            '<li><strong>Fingir muerte puede matarte:</strong> si dejas que dure hasta el final, el cazador muere de verdad.</li>'
            '<li><strong>Iconos de raza clásicos:</strong> si eliges los modelos clásicos, el icono de la raza también es el antiguo.</li>'
            '<li><strong>Tormentas de verdad:</strong> con la lluvia hay truenos y relámpagos que iluminan la zona.</li>'
            '<li><strong>La isla de los GM</strong> se ve en el horizonte desde Teldrassil gracias a la nueva distancia de visión. No se puede llegar.</li>'
            '<li><strong>Un goblin junto a una arena vacía</strong> en Riverglades dice que aún no funciona. Blizzard sigue sin querer arenas como en Burning Crusade.</li></ul>'
            '<div class="divider"><h2>Lo seguro, aquí</h2></div><div class="tiles">'
            '<a class="tile" href="../bandas-forever/"><strong>Las bandas</strong><span>Lo confirmado de las tres bandas y la cadena de Onyxia.</span></a>'
            '<a class="tile" href="../calendario/"><strong>Calendario</strong><span>Todas las fechas oficiales.</span></a>'
            '<a class="tile" href="../lanzamiento/"><strong>El lanzamiento</strong><span>Lo que trae Forever el 4 de noviembre.</span></a>'
            '<a class="tile" href="../noticias/"><strong>Noticias</strong><span>Lo último, con fuentes.</span></a></div>'
            f'<p class="fine">Fuentes: pódcast oficial de WoW Forever, episodios '
            '<a href="https://www.youtube.com/watch?v=m49-jvGPCkA" target="_blank" rel="noopener noreferrer">1</a> · <a href="https://www.youtube.com/watch?v=uDRcv_w85j8" target="_blank" rel="noopener noreferrer">2</a> · <a href="https://www.youtube.com/watch?v=LwOWAf06YPg" target="_blank" rel="noopener noreferrer">3</a> · <a href="https://www.youtube.com/watch?v=bzaMA5fZ1tE" target="_blank" rel="noopener noreferrer">4</a> · '
            f'<a href="{PODCAST5}" target="_blank" rel="noopener noreferrer">5</a> · <a href="{PODCAST6}" target="_blank" rel="noopener noreferrer">6</a> (septiembre y octubre de 2026) · '
            f'<a href="{BLIZZ_BANDAS}" target="_blank" rel="noopener noreferrer">Blizzard: las bandas</a> · '
            '<a href="https://conquestcapped.com/guides/wow-forever/wow-forever-barrow-deeps-guide/" target="_blank" rel="noopener noreferrer">Conquest Capped: Cavernas del Túmulo</a> · '
            '<a href="https://quissy.tv/forever/raids/hyjal-summit/" target="_blank" rel="noopener noreferrer">Quissy: Cima Hyjal</a>.</p>')
    page('a-medias', 'A medias: lo que aún no es seguro de WoW Forever | Muchamiel',
         'Pistas de Blizzard, anuncios sin detalles y datos de la beta de WoW Forever, separados de lo confirmado: la puerta final de las Cavernas del Túmulo, Núcleo de Magma renovado, legendaria, Hardcore y más.', body)


# Van 26-10: noticia del repaso final de raciales (Blizzard, 26-10, notas de desarrollo). Los textos de cada racial, en raciales_15oct.RACIALES_26.
RAC26 = [  # (imagen, raza, facción, [(signo, texto)])
    ('race_human_male.jpg', 'Humano', 'Alianza', [('▼', 'Ruthless: +1 % de crítico (era 2 %).'), ('▲', 'Human Spirit: +10 % de espíritu (era 5 %).')]),
    ('race_dwarf_male.jpg', 'Enano', 'Alianza', [('▼', 'Se quita Earth Fury (2 % de daño y sanación críticos).'), ('▲', 'Nueva: Artisan&#39;s Precision, +1 % de golpe con hechizos y ataques.')]),
    ('race_orc_male.jpg', 'Orco', 'Horda', [('▼', 'Se quita Savage (1 % de crítico).'), ('▲', 'Vuelve Command: +5 % de daño a las mascotas de brujos y cazadores.'), ('▲', 'Blood Fury: 2 min de reutilización (eran 3).')]),
    ('race_tauren_male.jpg', 'Tauren', 'Horda', [('▲', 'Plainsrunning: 2 % por acumulación, hasta un 60 % de velocidad (era 30 %).'), ('▼', 'Plainsrunning ya no funciona montado. Endurance se queda solo en +5 % de vida.')]),
    ('race_troll_male.jpg', 'Trol', 'Horda', [('▲', 'Berserking dura 15 s (eran 10).')]),
    ('race_scourge_male.jpg', 'No-muerto', 'Horda', [('▲', 'Touch of the Grave: 15 s de reutilización interna (eran 25).')]),
    ('skyborne.svg', 'Célicos', 'Las dos facciones', [('▼', 'Wind Blessed: 2 % de celeridad (era 3 %).'),
        ('●', 'Read Ley Line: +50 % de regeneración 15 s; usada en una línea ley, «Attuned» 1 hora al 100 %. No se puede usar con Innervate.'),
        ('●', 'Skysight: +15 % de velocidad 15 s; usada en una convergencia elemental, «Charged» 1 hora al 30 %.'),
        ('●', 'Las dos mejoras de 1 hora se mantienen aunque mueras, pero se pierden al entrar en una banda.')]),
]


def raciales26_page():
    css = ('<style>.rc-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:14px 0}'
           '.rc{display:flex;gap:14px;align-items:flex-start;padding:16px;border:1px solid #2c3444;border-left:3px solid #c99a3c88;border-radius:10px;background:#0f141d}'
           '.rc img{width:64px;height:64px;border-radius:10px;border:1px solid #6b5426;flex:none;object-fit:cover;background:#0b0f16}'
           '.rc h3{margin:0 0 .2em}.rc small{color:#f4d27a}.rc ul{margin:.5em 0 0;padding-left:0;list-style:none}.rc li{margin:.25em 0;font-size:.93rem}'
           '.rc .up{color:#5fd38a}.rc .dn{color:#e06a5f}.rc .eq{color:#c99a3c}.rc.full{grid-column:1/-1}'
           '@media(max-width:760px){.rc-grid{grid-template-columns:1fr}}</style>')
    sg = {'▲': 'up', '▼': 'dn', '●': 'eq'}
    cards = ''.join(f'<div class="rc{" full" if i == len(RAC26) - 1 else ""}"><img src="../assets/{img}" alt="" loading="lazy"><div><h3>{raza}</h3><small>{fac}</small><ul>'
                    + ''.join(f'<li><b class="{sg[s]}">{s}</b> {x}</li>' for s, x in cambios) + '</ul></div></div>'
                    for i, (img, raza, fac, cambios) in enumerate(RAC26))
    body = (css + '<p class="eyebrow">NOTICIA · BLIZZARD · 26 DE OCTUBRE DE 2026</p><h1>Cambian las raciales de WoW Forever a una semana del lanzamiento</h1>'
            '<p class="lead">Blizzard ha hecho el <strong>último repaso de las raciales</strong> antes del 4 de noviembre. Vuelven raciales pensadas para un rol o una clase en lugar de las genéricas de la beta, '
            'y retoca las que daban ventaja de más. Las de especialización en armas (espadas del humano, hachas del orco…) <strong>no vuelven</strong>: no quieren que el botín de las bandas dependa del tipo de arma.</p>'
            '<div class="tfo-stats"><div><b>7</b><span>razas cambian</span></div><div><b>+1 %</b><span>golpe del enano</span></div><div><b>60 %</b><span>velocidad del tauren</span></div><div><b>27 oct</b><span>reserva de nombres</span></div></div>'
            '<div class="divider"><h2>Raza a raza</h2></div><div class="rc-grid">' + cards + '</div>'
            '<p class="sub">▲ mejora · ▼ empeora · ● cambia. Elfos de la noche y gnomos no cambian. El 27 de octubre Blizzard añadió al aviso los cambios del orco (Blood Fury), el trol y el no-muerto, que se les habían olvidado.</p>'
            '<div class="prepare"><h3>¿Te cambia la raza que elegir?</h3><p>El martes 27 de octubre a las 18:00 (hora peninsular)* se abrió la reserva de nombres y la creación de personajes. '
            'Si dudabas de raza, míralo antes: el enano gana golpe, que siempre se agradece al principio, y el orco vuelve a ser la raza de los brujos y cazadores con mascota. '
            '<span class="latam">* En los servidores de América: México 14:00 · Chile y Argentina 17:00.</span></p></div>'
            '<div class="divider"><h2>Más</h2></div><div class="tiles">'
            '<a class="tile" href="../razas/"><strong>Razas</strong><span>Todas las raciales, ya al día.</span></a>'
            '<a class="tile" href="../cambios/"><strong>Notas del parche</strong><span>Todos los cambios, por clase.</span></a>'
            '<a class="tile" href="../reserva-nombres/"><strong>Reserva de nombres</strong><span>Cómo fue, paso a paso.</span></a>'
            '<a class="tile" href="../a-medias/"><strong>A medias</strong><span>Lo que aún no es seguro.</span></a></div>'
            '<p class="fine">Fuente: <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-beta-development-notes-updated-october-26/2360696/7" target="_blank" rel="noopener noreferrer">Blizzard: notas de desarrollo de WoW Forever, 26 de octubre</a>.</p>')
    page('raciales-forever', 'Cambian las raciales de WoW Forever antes del lanzamiento | Muchamiel',
         'Repaso final de raciales de WoW Forever (26 y 27 de octubre): humano, enano, orco, tauren, trol, no-muerto y célicos cambian a una semana del lanzamiento. Raza a raza, en castellano.', body)


# Van 04-11: guía oficial de Blizzard del 3-11 sobre el mando. Con nuestras palabras.
BLIZZ_MANDO = 'https://worldofwarcraft.blizzard.com/en-us/news/24316974/explore-wow-forever-with-a-gamepad'


def mando_page():
    body = ('<p class="eyebrow">BLIZZARD · 3 DE NOVIEMBRE · GUÍA OFICIAL</p><h1>Jugar a WoW Forever con mando: controles y ajustes</h1>'
            '<p class="lead">Blizzard ha publicado cómo funciona el mando en Forever. Está en <strong>fase beta</strong>: se puede jugar entero con él, pero faltan pulidos y el teclado sigue haciendo falta para escribir en el chat.</p>'
            '<div class="tfo-stats"><div><b>XInput</b><span>mandos compatibles</span></div><div><b>4</b><span>barras de acción</span></div><div><b>3</b><span>juegos de barras</span></div><div><b>84</b><span>huecos en total</span></div></div>'
            '<div class="divider"><h2>Cómo activarlo</h2></div><ol class="pasos">'
            '<li><strong>Abre el menú del juego</strong><span>Pulsa Esc y entra en Opciones.</span></li>'
            '<li><strong>Cambia el tipo de control</strong><span>En «Jugabilidad» elige «Mando» para dejar el teclado y el ratón.</span></li>'
            '<li><strong>Ajústalo a tu gusto</strong><span>Puedes tocar la cámara, el tamaño de la interfaz, el estilo del marco de foco, las barras, la selección de objetivos y las opciones de objetivo en banda.</span></li></ol>'
            '<p>Funciona con cualquier mando compatible con XInput y muestra los iconos de Xbox o de PlayStation. En los mandos con luz, se pone roja si tu personaje es de la Horda y azul si es de la Alianza.</p>'
            '<div class="divider"><h2>Los controles básicos</h2></div><table class="keys">'
            '<tr><th>Stick izquierdo / derecho</th><td>Mover al personaje / mover la cámara</td></tr>'
            '<tr><th>LB / RB</th><td>Elegir un objetivo amigo / un objetivo enemigo</td></tr>'
            '<tr><th>X · A · B · Y</th><td>Interactuar · saltar · volver · inspeccionar (también lanzan hechizos)</td></tr>'
            '<tr><th>LT, RT o los dos</th><td>Mantenlos pulsados para cambiar de barra de acción; al soltarlos vuelves a la principal</td></tr>'
            '<tr><th>Botón Menú</th><td>Abre el menú principal</td></tr>'
            '<tr><th>Botón Vista</th><td>Cambia el marco de foco</td></tr>'
            '<tr><th>LB + RB y stick derecho</th><td>Acercar o alejar la cámara</td></tr></table>'
            '<div class="divider"><h2>Más hechizos con los mismos botones</h2></div>'
            '<p>La interfaz del mando enseña cuatro barras de acción con la misma disposición de botones. Con LT, RT o ambos cambias de barra, así que un solo botón de la cruceta puede guardar cuatro hechizos distintos. '
            'Blizzard pone de ejemplo a un mago: arriba, Polimorfia; LT + arriba, Bola de fuego; RT + arriba, Descarga de escarcha; LT + RT + arriba, Ventisca. Son solo ejemplos: tú colocas lo que quieras.</p>'
            '<div class="facts"><div class="fact ok"><h3>Tres juegos de barras</h3><ul>'
            '<li>Cambia de juego con <strong>LB + RB</strong> y izquierda o derecha en la cruceta.</li>'
            '<li>Cada juego tiene 4 barras de 28 huecos en total: <strong>84 huecos</strong> entre los tres.</li>'
            '<li>Sirve para separar combate, utilidades y cosas de uso ocasional sin abrir menús.</li></ul></div>'
            '<div class="fact wait"><h3>Atajos a la interfaz (LB + RB + botón)</h3><ul>'
            '<li><strong>B:</strong> abrir la mochila.</li><li><strong>Arriba:</strong> registro de misiones.</li>'
            '<li><strong>Abajo:</strong> chat (para escribir sigues necesitando teclado).</li><li><strong>Y:</strong> gestionar beneficios.</li></ul></div></div>'
            '<div class="prepare"><h3>Lo que aún no está pulido</h3><p>Una leyenda de controles en la esquina superior izquierda te recuerda qué hace cada botón, y muchas pantallas llevan un pie con las opciones. '
            'Pero no todas lo tienen todavía, y Blizzard sigue mejorando las bolsas y los menús. A largo plazo quieren que no haga falta el teclado, pero de momento ten uno a mano.</p></div>'
            '<p>Si juegas con otro estilo de interfaz, mira también el <a href="../dia-1/">Día 1 en Forever</a> (Clásico o Mejorado) y los <a href="../addons/">addons</a>.</p>'
            f'<p class="fine">Fuente: <a href="{BLIZZ_MANDO}" target="_blank" rel="noopener noreferrer">Blizzard: Explore WoW: Forever with a Gamepad</a> (3 de noviembre). Texto con nuestras palabras.</p>')
    page('mando-forever', 'Jugar a WoW Forever con mando: controles y ajustes | Muchamiel',
         'Cómo jugar a WoW Forever con mando: activarlo, controles básicos, cuatro barras con los gatillos, tres juegos de barras y atajos. Función en beta.', body)


# Van 05-11 (extra): avisos de Blizzard en el día del lanzamiento. Con nuestras palabras.
def avisos_lanzamiento_page():
    body = ('<p class="eyebrow">BLIZZARD · DESDE EL 5 DE NOVIEMBRE · LANZAMIENTO</p><h1>Avisos y arreglos de Blizzard desde el lanzamiento</h1>'
            '<p class="lead">WoW Forever abrió el jueves 5 de noviembre. Aquí tienes, con nuestras palabras, los avisos que dio el equipo de Blizzard en las primeras horas y, más abajo, los arreglos y ajustes que han ido llegando después.</p>'
            '<div class="facts"><div class="fact ok"><h3>Barcos y zepelines perdidos</h3><ul>'
            '<li>Algunos transportes se quedaban «perdidos» en la tormenta durante mucho rato.</li>'
            '<li><strong>Arreglo temporal:</strong> han puesto portales cerca de la mayoría de los muelles y dentro de las torres de zepelines para que cambies de continente.</li>'
            '<li>Blizzard dice que el arreglo definitivo sale por la mañana y, cuando lo comprueben, quitarán los portales.</li>'
            '<li>Aviso publicado a las 07:39 (España)* del jueves 5.</li></ul></div>'
            '<div class="fact wait"><h3>Zonas que se ven vacías</h3><ul>'
            '<li>Blizzard sabe que algunas zonas, como las ciudades principales, se ven menos pobladas de lo que deberían.</li>'
            '<li>Van a <strong>ajustar unos números «mañana»</strong> para que se sienta más animado. No han dado más detalles de qué cambian.</li>'
            '<li>Aviso publicado a las 07:35 (España)* del jueves 5.</li></ul></div></div>'
            '<div class="facts"><div class="fact ok"><h3>Invita a un amigo: arreglado</h3><ul>'
            '<li>Quien entró con un código de «Invita a un amigo» se encontraba con límites raros: algunos canales de chat, subir de nivel 10, gremios, grupos e intercambios.</li>'
            '<li>Un arreglo ya activo lo soluciona. Si te pasó, <strong>sal del juego y vuelve a entrar</strong>.</li>'
            '<li>Aviso publicado a las 03:43 (España)* del jueves 5.</li></ul></div>'
            '<div class="fact ok"><h3>Juguete Bolsita de Polvo Violeta</h3><ul>'
            '<li>Ve cualquier directo elegible de World of Warcraft en Twitch durante la semana del lanzamiento y te llevas el juguete.</li>'
            '<li>Pone la hoguera de tu campamento de color morado y alarga una hora sus beneficios.</li>'
            '<li>Es efímero: solo se puede usar durante el evento de celebración, que acaba a principios de diciembre.</li>'
            '<li>Plazo: del 5 de noviembre a las 01:30 al 13 de noviembre a las 01:30 (España)*.</li></ul></div></div>'
            '<div class="facts"><div class="fact wait"><h3>Problemas conocidos (lista de Blizzard, 5-11)</h3><ul>'
            '<li><strong>Mazmorras:</strong> en Zahúrda Rajacieno hay un caldero junto a Roogug en el que puedes caerte y quedarte atascado.</li>'
            '<li><strong>Mando:</strong> puede salir un error al borrar más de un objeto raro o épico, y a veces aparecen las instrucciones del botón de pulsar para hablar al entrar en un canal de voz.</li>'
            '<li><strong>Vendedores de JcJ:</strong> no están disponibles de momento en ninguna ciudad (Orgrimmar, Ventormenta y Dalaran).</li>'
            '<li><strong>Misiones:</strong> «Vorsha la Azotadora», en Vallefresno, está desactivada hasta arreglar un fallo que cierra el juego.</li>'
            '<li><strong>Interfaz:</strong> las páginas del banco se muestran en páginas y las pestañas quedan fuera del marco.</li>'
            '<li><strong>Mundo:</strong> la entrada de la Fortaleza de Ventormenta puede verse mal, con texturas que parpadean.</li>'
            '<li>Blizzard avisa de que no es una lista completa y que la irá actualizando. Lista actualizada a las 16:42 (España)* del jueves 5.</li></ul></div>'
            '<div class="fact wait"><h3>Grupos: cambio de fase a mano</h3><ul>'
            '<li>Según Wowhead, al unirte a un grupo nuevo en Forever tienes que pedir tú el cambio de fase para ver a tus compañeros; ya no es automático.</li>'
            '<li>Encaja con lo que contó la beta: te sale un aviso y eliges cuándo moverte. No es un aviso oficial aparte.</li></ul></div></div>'
            '<div class="facts"><div class="fact"><h3>Primeros arreglos urgentes de Blizzard (parche del 5-11)</h3><ul>'
            '<li><strong>Durotar:</strong> Yarrog Baneshadow reaparecía más despacio de lo previsto; ya está corregido.</li>'
            '<li><strong>Isla de Zephras:</strong> el instructor Lotheluum Starbreeze ya entrena a los druidas, como debía. Los vendedores de oficios ya venden las bolsas de aprendiz.</li>'
            '<li><strong>Zonas:</strong> unos múrlocs del Marjal Revolcafango reaparecían demasiado rápido, y Pelluk, en el Pantano de las Penas, a veces no aparecía.</li>'
            '<li><strong>Objetos:</strong> las especias suaves ahora se venden al vendedor por 1 cobre cada una (antes 2).</li>'
            '<li><strong>JcJ:</strong> la Carrera por las llanuras ya no se acumula en la fase de preparación de un campo de batalla, y las acumulaciones se cancelan al llevar una bandera.</li>'
            '<li><strong>Misiones:</strong> corregido un texto erróneo en «La Hermandad de Elune», y Erland Mortífago (Deathstalker Erland) reaparece mucho antes para la misión «Escorting Erland».</li>'
            '<li>Publicado por Blizzard a las 03:34 (España)* del viernes 6 de noviembre (fecha de la nota: 5 de noviembre).</li></ul></div></div>'
            '<div class="facts"><div class="fact"><h3>Arreglos urgentes del 6 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Talento legado:</strong> «Este muerto está muy vivo» (The Quick and the Dead) ya funciona como debe; a veces fallaba. El gestor de recargas ahora muestra bien la duración de los controles, incluso con rendimientos decrecientes.</li>'
            '<li><strong>Druida:</strong> Bloom (Florecer) cura ahora al objetivo correcto. Se corrigen textos de Forma de oso, Ravage y Swiftmend; el daño real no cambia.</li>'
            '<li><strong>Mago:</strong> ya no se pierde el hechizo Research al reconectar (el Study llega al completar su misión), y Arcane Blast dura 18 segundos.</li>'
            '<li><strong>Brujo:</strong> el Voidwalker gana unos 40 puntos de vida en todos los niveles, y el talento Soul Siphon ya no hace que Wrack suba su propio daño.</li>'
            '<li><strong>Pícaro y guerrero:</strong> solo se corrigen textos de Shank y Reckless Swings.</li>'
            '<li><strong>Mazmorras:</strong> Zaetar&#39;s Spirit vuelve a aparecer en Maraudon; criaturas de Blackmaw Hold y The Drowned City ya no se sueltan por error, y el portal de The Drowned City te mete dentro bien.</li>'
            '<li><strong>Profesiones:</strong> el Tanning Rack de peletería pide habilidad 125 en vez de 140, y sus subidas bajan 15 puntos.</li>'
            '<li><strong>Misiones y mundo:</strong> «Vorsha la Azotadora» ya no ataca a todos; «El durmiente ha despertado» da el Cuerno del Despertar desde el principio; varias misiones sueltan más objetos; mejor visibilidad de otros jugadores a larga distancia.</li>'
            '<li><strong>Razas:</strong> los druidas elfos de la noche en forma de sombra ya no pueden usar Ravage ni Pounce, y algunas habilidades de mascotas de brujo orco se beneficiaban demasiado de Orden orca.</li>'
            '<li>Publicado por Blizzard a las 02:07 (España)* del sábado 7 de noviembre (nota del 6).</li></ul></div>'
            '<div class="fact wait"><h3>Ajustes de clase anunciados para el martes 10</h3><ul>'
            '<li><strong>Cazador y brujo (Voidwalker):</strong> las mascotas aguantan menos como tanque de lo previsto. Blizzard quiere que se acerquen a Classic Era y ajustará sus estadísticas.</li>'
            '<li><strong>Brujo Aflicción:</strong> hoy compensa usar solo Wrack. Blizzard hará que Siphon Life, Corruption y Bane of Agony valgan la pena junto a Wrack, sin cambiar el daño total de la especialización.</li>'
            '<li><strong>Chamán Mejora:</strong> Intelecto y Poder con hechizos rinden más que Fuerza y Poder de ataque. Quieren que la Fuerza sea siempre la estadística principal; si subes de nivel con un chamán Mejora, reúne equipo de Fuerza y Poder de ataque.</li>'
            '<li>Pueden aparecer más problemas este fin de semana y habrá más cambios los martes siguientes si hace falta. Los cambios grandes, en diciembre. El aviso no habla de la experiencia de mazmorras, el layering ni las tasas de la casa de subastas.</li>'
            '<li>Anuncio publicado a las 22:11 (España)* del viernes 6.</li></ul></div>'
            '<div class="fact"><h3>Más experiencia en mazmorras (8 de noviembre, Blizzard)</h3><ul>'
            '<li>Con un arreglo en caliente, Blizzard ha subido un 50 % la experiencia que dan los enemigos al morir dentro de las mazmorras, para que merezca más la pena volver a hacerlas.</li>'
            '<li>El aviso no da más detalles ni dice si afecta también a la experiencia de las misiones.</li>'
            '<li>Se aplicó sobre las 20:05 (España)* del domingo 8 de noviembre.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 9 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Mazmorras:</strong> la Ciudad Anegada hacía un 30 % más de daño del previsto y se ha corregido; en Médula de los Inmortales los enemigos tienen un 25 % menos de vida y sus ataques y el escudo del guardián se han suavizado. Zarla Ober (Prisión de Alcaz), Vitrix, Snowtalon y Cinder (Terraza del Moldeador) ya sueltan botín. En Profundidades de Roca Negra el Corazón de la montaña se puede saquear varias veces, y en Stratholme ya no se puede montar.</li>'
            '<li><strong>Clases:</strong> arreglos para druida (Feral y el gestor de enfriamientos), cazador, mago (Flamestrike ya no gasta Clarividencia), paladín (Consagración), sacerdote (Forma de sombras con Protección contra el miedo), chamán, brujo (Incinerar solo para Destrucción) y guerrero.</li>'
            '<li><strong>Misiones y objetos:</strong> varias misiones de grupo ya aparecen para todos los miembros; las Cajas de emboscada y los Certificados de artesano vuelven a caer en mazmorras; el Cronómetro ingenioso ya no comparte enfriamiento con las habilidades de movimiento.</li>'
            '<li>Además se ha reducido la población en zonas congestionadas, con un cambio mayor en las reglas JcJ.</li></ul></div>'
            '<div class="fact"><h3>Ajuste de la experiencia en mazmorras (14 y 15 de noviembre, Blizzard)</h3><ul>'
            '<li>La noche del 13 al 14, Blizzard anuló la experiencia de los enemigos de una mazmorra si eran triviales para algún miembro del grupo. Con las quejas de la comunidad, el equipo reconoció que en algunas mazmorras la regla «no dio en la diana» por la amplitud de niveles de sus enemigos.</li>'
            '<li><strong>Nueva regla:</strong> la experiencia solo se anula cuando el jugador de nivel más alto supera en más de 12 niveles al enemigo (ya no depende de que el enemigo esté en gris).</li>'
            '<li>El ajuste no afecta a las mazmorras que ya estaban en marcha cuando se aplicó.</li>'
            '<li>Publicado a las 02:18 (España)* del domingo 15 de noviembre. Hora de México*: 19:18 del sábado 14; Chile y Argentina*: 22:18 del sábado 14.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 16 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Clases:</strong> Druida: los rangos de Wild Growth ya entran en enfriamiento y, en Balance, Genesis ya aumenta el daño del sangrado de Pounce. Sacerdote: Dark Inspiration ya no se acumula con varios sacerdotes de Sombra en el grupo; con el mantenimiento semanal, Vampiric Embrace cura el 10 % del daño de Sombra del sacerdote que lo lanza (antes 20 %) y ese sacerdote recibe un 100 % más de curación de este efecto, así que en solitario no cambia. Pícaro: los rangos de veneno ya no superan el máximo, y Shank ya no quita tus puntos de combo de otros objetivos si no tienes Boot Knife. Chamán: los golpes de Windfury Totem ya no ignoran la armadura, tienen enfriamiento interno y generan ira; ya no hay un intento extra de activarlo con Mutilate y Execute, ni con Shield Slam, Shield Bash o los Holy Strikes con escudo. Mejora: Maelstrom Weapon ya no beneficia a dos lanzamientos y Thundering Strikes ya no exige arma equipada. Guerrero: el Campeón Reverenciado ya ofrece Legacy of Valor a los que cumplen los requisitos; en Furia, Unbridled Wrath, Flurry y Reckless Swings ya funcionan bien con Cleave y Heroic Strike.</li>'
            '<li><strong>Acampada:</strong> el Fishing Rack da cebos a todos y los Bloated Fish que caen de su efecto salen más y con botín ajustado.</li>'
            '<li><strong>Mazmorras:</strong> en The Drowned City, Captain Dreadrise ya no es inmune a aturdimientos, su Abyssal Bubble ya no bloquea, esquiva ni para, y el raro «Pyromancer» Braxton responde al combate. En el Templo Sumergido se arregla el orden de las estatuas de serpiente de Atal\'alarion.</li>'
            '<li><strong>Objetos y JcJ:</strong> la fórmula Enchant Boots - Speed por reputación ya se liga al recogerla, los Outrider\'s Gloves funcionan y el Violet Tragan ya no rompe el control de masas. Morir en la Mina de Oro de la Cuenca de Arathi ya no te manda a un cementerio de Riverglades.</li>'
            '<li><strong>Misiones:</strong> más probabilidad de soltar los Blood Red Bandanas; arreglos en «The Talisman of Kazdor», «No Soldier Left Behind», «Screecher Spirits» y la misión de Theramore «The Return of the King?»; la misión repetible «Water Pouch Bounty» ya no da experiencia.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 17 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Mazmorras:</strong> en Cumbre de Roca Negra Superior los enemigos tenían mucha menos vida y daño de lo previsto por un fallo; ya está corregido y vuelve a hacer falta un grupo completo y atento.</li>'
            '<li><strong>Shen&#39;dralas y misiones:</strong> varias misiones van más ágiles y los objetos de misión caen para todo el grupo (Depleted Crystal Heart); reparar pilones se comparte con los compañeros cercanos; la última misión de la cadena, Agamaggan&#39;s Blood, ya no es de mazmorra y se completa en la zona de élite de fuera de Razorfen Downs. Los mineros pueden rastrear Spectral Iron Ore y aparece más.</li>'
            '<li><strong>Clases:</strong> Might of Stormwind y Warchief&#39;s Blessing se quitan siempre al morir y ya no se aplican a criaturas que no son jugadores. Chamán: Flurry ya no pierde cargas cuando impactan los ataques de Windfury Totem. Paladín: el set Soulforge de tanque lleva poder con hechizos en lugar de Fuerza (Blizzard quiere que los paladines tanque dependan del poder con hechizos para su daño). Los sacerdotes de Sombra ya pueden llevar la Night Watchman&#39;s Torch.</li>'
            '<li><strong>Acampada:</strong> el Cozy Sleeping Bag solo se puede colocar en el suelo y en ciertos lugares, ya no se puede dormir montado y da un aura de descanso mientras estás dentro de su zona.</li>'
            '<li><strong>Objetos y economía:</strong> Escape Plan tiene el rango y el daño correctos; Whiteout Staff y Crackling Staff quedan con las mismas estadísticas; la Legacy Reagent Economy ya no deja de funcionar al azar.</li>'
            '<li><strong>JcJ:</strong> ya no se puede montar en las salas iniciales de Garganta Grito de Guerra y las misiones de Alterac exigen nivel 58.</li>'
            '<li><strong>Profesiones:</strong> los Waylaid Crate afectados por un error ya se pueden entregar por la recompensa correcta; Bronze Mace pasa a Se liga al equiparlo (y se puede añadir a transfiguración); la misión «The Old Ways» da la receta Orcish War Leggings mediante un objeto (si no la recibiste, Sumi te da otra); Cultivation ya funciona en Mageroyal; varias criaturas ya no se pueden despellejar; los Paletusks ya no se pueden robar.</li>'
            '<li><strong>Interfaz:</strong> la lista de ignorados ya se conserva al cerrar sesión.</li>'
            '<li>Publicado a las 04:24 (España)* del miércoles 18 de noviembre (nota del 17). México*: 21:24 del martes 17; Chile y Argentina*: 00:24 del miércoles 18.</li></ul></div>'
            '<div class="fact"><h3>Bastión Faucenegra: oro retirado y suspensiones (17 de noviembre, Blizzard)</h3><ul>'
            '<li>Un grupo de enemigos no élite de Blackmaw Hold soltaba por error todo el botín de un élite. Se arregló con un parche el 16, y un par de cientos de jugadores de todo el mundo lo farmearon en exclusiva durante mucho tiempo.</li>'
            '<li>Blizzard bloqueó la economía de esas cuentas mientras investigaba. Ahora les retira todo el oro obtenido de forma indebida (incluido el de vender el botín del fallo) y suspende a quienes abusaron de forma notable.</li>'
            '<li>Quien pasó por la mazmorra unas pocas veces y se benefició sin más no ha hecho nada malo ni arriesga su cuenta. El equipo avisa de que seguirá actuando contra el abuso intencionado.</li>'
            '<li>Publicado a las 19:38 (España)* del martes 17. México*: 12:38; Chile y Argentina*: 15:38.</li></ul></div>'
            '<div class="fact"><h3>Cómic animado «Al&#39;Aketh Rising» (24 de noviembre, Blizzard)</h3><ul>'
            '<li>Blizzard ha publicado un cómic animado nuevo de Forever, también disponible en PDF. Cuenta la historia de Aonda, una agente de los Skyborne que llega a un asentamiento remoto de la isla de Zephras.</li>'
            '<li>Allí todo está bajo un control muy estricto, con prisioneros vigilados y gente de sonrisa inquietante. Para acercarse a la verdad, Aonda tiene que seguirles el juego.</li>'
            '<li>Es lore de la historia Skyborne, la misma zona donde los jugadores investigan el secreto de Dawn Waker.</li>'
            '<li>Publicado a las 20:00 (España)* del martes 24. México*: 13:00; Chile y Argentina*: 16:00. <a href="https://www.youtube.com/watch?v=hlsH0ivB-6c" target="_blank" rel="noopener noreferrer">Ver el vídeo</a>.</li></ul></div>'
            '<div class="fact"><h3>Pódcast 9 y hora de apertura de las bandas (3 de diciembre, Blizzard)</h3><ul>'
            '<li>Blizzard confirma que Cavernas del Túmulo, Cima Hyjal y la Guarida de Onyxia abren el <strong>9 de diciembre a las 15:00 del Pacífico</strong>, es decir, a las 00:00 del 10 en España*. México*: 17:00 del 9; Chile y Argentina*: 20:00 del 9.</li>'
            '<li>En el episodio 9 del pódcast oficial dicen que <strong>las tres bandas llevan bloqueo semanal</strong>, que Onyxia no es idéntica a la original (más dura y con mecánicas pulidas) y que abrir la puerta final de las Cavernas del Túmulo llevará más de una semana. <a href="../bandas-forever/">Todo en la página de las bandas</a>.</li>'
            '<li>Además, la legendaria Taldramir es <strong>un arma para sanadores</strong> y costará mucho: se espera nivel 60 y la ayuda de toda la hermandad. <a href="../legendaria-taldramir/">Más sobre Taldramir</a>.</li>'
            '<li>Publicado a las 19:02 (España)* del jueves 3. México*: 12:02; Chile y Argentina*: 15:02. <a href="https://www.youtube.com/watch?v=dHjbjHEVsCQ" target="_blank" rel="noopener noreferrer">Ver el pódcast</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 4 de diciembre y compras de tiempo de juego (Blizzard)</h3><ul>'
            '<li><strong>Cazador:</strong> Blizzard quiere bajar el daño de todas las ramas, y de paso la ráfaga en JcJ. Strider Kick comparte ahora enfriamiento con Aimed Shot y Multi-Shot (su descripción se corregirá más adelante). Arcane Shot pega un 30 % menos en todos los rangos, Hunter&#39;s Mark da 90 de poder de ataque a distancia en el rango máximo (antes 143), Trueshot Aura 90 (antes 100), Lone Wolf sube un 15 % el daño sin mascota (antes 20 %), Volley tiene 30 segundos de enfriamiento y Summon Hawk pega un 25 % menos (compensa un aumento involuntario de daño de la mascota tras un arreglo anterior).</li>'
            '<li><strong>Mazmorras y misiones:</strong> en Blackmaw Hold, la Purge del Elder Bloodmane ya no puede quitar mejoras a los jugadores. Reginald Windsor es inmune a Sap y efectos parecidos durante «The Great Masquerade».</li>'
            '<li><strong>Tiempo de juego:</strong> algunas compras tardaron mucho en aplicarse a la cuenta; Blizzard avisó de que el problema ya está resuelto.</li>'
            '<li>Arreglos publicados a las 03:13 (España)* del sábado 5. México*: 20:13 del viernes 4; Chile y Argentina*: 23:13 del viernes 4. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-4-2026/2403040/19" target="_blank" rel="noopener noreferrer">Ver la nota</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 7 de diciembre (Blizzard)</h3><ul>'
            '<li><strong>Talentos:</strong> se cerró el acceso a unos talentos de sacerdote y cazador de fases tempranas del desarrollo que no deberían poder aprenderse, y los puntos gastados en ellos se devuelven.</li>'
            '<li><strong>Clases:</strong> entran los ajustes de druida, paladín, sacerdote Sombra, pícaro y chamán (la lista detallada está en el bloque de ajustes de clase de arriba). Del cazador no detallan nada nuevo: sus cambios salieron la semana pasada.</li>'
            '<li><strong>Mazmorras:</strong> el botín «Se liga al recogerlo» de los jefes es solo para quienes estaban presentes al caer el jefe. Incluye el cofre de Tributo del final de Dire Maul.</li>'
            '<li><strong>Objetos:</strong> las pociones de Matademonios y Matabestias dan poder de ataque a distancia contra esos enemigos; se corrige cómo se muestra la pericia de algunos objetos (por ejemplo el bono de 5 piezas del conjunto Deathbone); el Dragonling Infused Emblem ya no salta con traspasos de Soul Link de daño 0; y el Chapeau de Whitemane ya reduce bien el tiempo de lanzamiento de Revivir del druida.</li>'
            '<li><strong>Profesiones y misiones:</strong> el patrón Cenarion Herb Bag ya sale en la lista del vendedor Mishta (sastrería). En las Estepas Ardientes la Muda del Dragón Negro cae para todo el grupo en «A Taste of Flame». En Tierras Malditas, «Badlands Reagent Run» marca más sitios de buitres y hay más buitres.</li>'
            '<li>Publicado a las 02:19 (España)* del martes 8 (nota del 7). México*: 19:19 del lunes 7; Chile y Argentina*: 22:19 del lunes 7. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-7-2026/2403040/20" target="_blank" rel="noopener noreferrer">Ver la nota</a>.</li></ul></div>'
            '<div class="fact"><h3>Relato «The Road to Eternity», BlizzCon 2028 y cifras del año (7 y 8 de diciembre, Blizzard)</h3><ul>'
            '<li><strong>Relato corto:</strong> Blizzard ha publicado «The Road to Eternity», sobre el Rey Salvaje Blackthorne en el monte Hyjal, que gana seguidores prometiendo destino y vida eterna mientras otros dudan de lo que cuesta ese poder. Hay lectura en vídeo y versión en PDF. Publicado a las 19:01 (España)* del lunes 7. México*: 12:01; Chile y Argentina*: 15:01. <a href="https://www.youtube.com/watch?v=kuB1dkCGJjg" target="_blank" rel="noopener noreferrer">Ver el vídeo</a>.</li>'
            '<li><strong>BlizzCon vuelve:</strong> Blizzard ha anunciado que será los <strong>días 18 y 19 de noviembre de 2028</strong>, en el vídeo resumen de la edición de 2026.</li>'
            '<li><strong>Cifras de WoW:</strong> en Forever, el objeto más comprado fue la Flecha Afilada (más de 5.200 millones de compras) y el vuelo más usado fue Colina Centinela a Ventormenta, con más de 9 millones. Midnight y MoP Classic también tienen sus propias cifras. <a href="https://www.wowhead.com/news=384135/blizzard-reveals-new-wow-stats-for-wow-forever-midnight-and-mop-classic" target="_blank" rel="noopener noreferrer">Ver resumen en Wowhead</a>.</li></ul></div>'
            '<div class="fact"><h3>Ajuste del mago del 22 de diciembre y el Token de WoW (Blizzard)</h3><ul>'
            '<li><strong>Mago:</strong> con el mantenimiento semanal de este martes 22, Blizzard sube el daño base de varias habilidades de Fuego y Arcano, según datos preliminares: Pyroblast (el golpe inicial, no el daño periódico) un 11 %, Fire Blast un 9 %, Fireball (el golpe inicial) un 13 %, Scorch un 12 %, Arcane Missiles un 13 %, Arcane Blast un 14 % y Arcane Wrath un 19 %. El equipo seguirá vigilando el rendimiento de las clases y espera más ajustes en enero. <a href="../mage/">Guía del mago</a>.</li>'
            '<li><strong>Token de WoW:</strong> Blizzard vuelve a aclarar que no hay planes de traer el Token ni potenciadores de nivel a Forever. Johnny Cash, diseñador principal, lo dijo en X tras los rumores de que el Token aparecía en los archivos del juego: que algo esté en los archivos no quiere decir que vaya a llegar a esta versión, y no se ha añadido ningún Token nuevo. Ya lo habían dicho en la BlizzCon: Forever va de vivir el viaje.</li>'
            '<li>Nota del mago publicada a las 19:54 (España)* del lunes 21. México*: 12:54; Chile y Argentina*: 15:54. <a href="https://us.forums.blizzard.com/en/wow/t/mage-tuning-incoming-december-22/2457893/1" target="_blank" rel="noopener noreferrer">Ver la nota</a> · <a href="https://www.wowhead.com/news=384316/blizzard-once-again-confirms-no-plans-for-wow-token-or-boost-in-forever" target="_blank" rel="noopener noreferrer">Ver el Token en Wowhead</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 18 de diciembre, carta del equipo y serie de Warcraft (Blizzard y Xbox)</h3><ul>'
            '<li><strong>Acampada:</strong> los bufos de acampada ya no se pierden cuando recibes un bufo parecido. Ahora pasan a valer 0 mientras dura el otro bufo y vuelven cuando este termina o se cancela. Ejemplo de Blizzard: si un paladín te da Bendición de Sabiduría y tienes el bufo de un Pozo de maná, este queda a 0 de maná cada 5 s hasta que se quite la bendición, aunque el rango de la bendición sea menor.</li>'
            '<li><strong>Guerrero:</strong> Iron Will ya reduce de verdad los miedos y aturdimientos. <a href="../warrior/">Guía del guerrero</a>.</li>'
            '<li><strong>Mazmorras y bandas:</strong> en Blackmaw Hold el objeto de la misión «The Reliquary of Tyr» lo puede recoger más de un jugador del grupo; en Gadgetzan los hechizos ya no se comportan de forma extraña; en Maraudon los Shadowshard Fragments caen para todo el grupo; en Barrow Deeps ya no te quedas atascado en combate en el Seat of the Raven (Sonya Darkhallow) y el Cache of the Wardens ya no sale bloqueado y lo pueden saquear todos los participantes.</li>'
            '<li><strong>Navidad y objetos:</strong> los goblins de Powderfuse Port han arreglado el Winter Wonderform, así que puedes volver a transformarte en ayudante de invierno; y se corrige un fallo que impedía que algunos bonus de conjunto de poder de ataque contra ciertas criaturas afectaran al poder de ataque a distancia.</li>'
            '<li><strong>Montar gratis para paladines y brujos:</strong> si completaste la misión de clase del nivel 40 y te faltó Apprentice Riding, unos PNJ te la enseñan gratis: Lord Grayson Shadowbreaker (catedral de Ventormenta, paladines de la Alianza), Danitha Morr (Bandarion Keep, paladines renegados), Zevrost (Grieta de las Sombras de Orgrimmar, brujos de la Horda) y Ursula Deline (el Cordero Sacrificado de Ventormenta, brujos de la Alianza). <a href="../monturas/">Guía de monturas</a>.</li>'
            '<li><strong>Carta del equipo de Forever:</strong> Blizzard avisa de que el ritmo y el tamaño de los cambios del último mes no serán lo normal a partir de ahora. Dicen que era importante corregir y ajustar con decisión mientras casi todos siguen subiendo de nivel y equipándose, y que en el nuevo año hablarán de los planes de contenido y sistemas futuros.</li>'
            '<li><strong>Subasta:</strong> el viernes 18 la casa de subastas estuvo cerrada un rato en los servidores de Norteamérica, sin aviso de Blizzard; la noticia de Wowhead ya figura como arreglada.</li>'
            '<li><strong>Serie de Warcraft:</strong> Xbox ha anunciado una serie de televisión de Warcraft en desarrollo junto a Skydance, con Kilter Films (la productora de Westworld y Fallout) como productora ejecutiva. Aún no hay fecha ni reparto.</li>'
            '<li>Arreglos publicados a las 02:17 (España)* del sábado 19. México*: 19:17 del viernes 18; Chile y Argentina*: 22:17 del viernes 18. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-18-2026/2403040/29" target="_blank" rel="noopener noreferrer">Ver arreglos</a> · <a href="https://us.forums.blizzard.com/en/wow/t/a-letter-from-the-wow-forever-team/2455660/1" target="_blank" rel="noopener noreferrer">Ver la carta</a> · <a href="https://www.wowhead.com/news=384308/xbox-announces-warcraft-television-series" target="_blank" rel="noopener noreferrer">Ver la serie en Wowhead</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 17 de diciembre: más hierbas, más pociones de maná y retoques en Hyjal (Blizzard)</h3><ul>'
            '<li><strong>Más hierbas (Herboristería):</strong> cada nodo da de media el doble de hierbas (no vale para las escasas ni las exclusivas de una zona o misión) y las de nivel alto (Gromsblood, Golden Sansam, Dreamfoil, Mountain Silversage, Plaguebloom, Icecap, Black Lotus, Demonsage y Marefoil) tienen un 1-3 % de soltar además 1 Black Lotus. Blizzard lo hace para bajar los precios de los consumibles en contenido de nivel alto. <a href="../profesiones/herbalism/">Guía de Herboristería</a>.</li>'
            '<li><strong>Más pociones de maná:</strong> los enemigos que sueltan comida y pociones sueltan el doble de pociones de maná y algo menos de comida. Además, ocho recetas de Cocina (Soaring Pamplona, Bat Hachee, Savory Turtle Stew, Flank au Poivre, Bear Bruscitti, Swiftstrike Steak, Prehistoric Pulled Raptor y Clam Linguine) se venden por 5 platas y ya no se ligan al recogerlas; y Formula: Enchant Bracer - Agility tampoco se liga. <a href="../profesiones/cooking/">Guía de Cocina</a>.</li>'
            '<li><strong>Rey Salvaje, corregido por Blizzard:</strong> el «60 %» del día 16 era una errata; la bajada de vida que querían aplicar era del 40 %, que coincide con lo que se midió. Y el cambio al daño de Crushing Brambles de Nythus no funcionó como se esperaba, así que lo han quitado del todo.</li>'
            '<li><strong>Cima Hyjal:</strong> Healing Ala\'ro ya inicia el combate de Elder Minderel; el Consejo de las Espinas y Anara Chillwind se reinician al salir de su zona (la antecámara Esmeralda y su espacio de combate).</li>'
            '<li><strong>Barrow Deeps:</strong> si mueres dentro de la banda, en forma de fantasma puedes hablar con un Fallen Warden espectral cerca de la entrada de Winterspring para que te lleve a la entrada de Monte Hyjal. Se arregla además que no se diera el crédito de «Conquerer of the Deeps» al matar a los jefes finales: quien lo tenía pendiente ya consta como completado, pero el Punto de Legado llegará con su próxima victoria en la banda.</li>'
            '<li><strong>Clases:</strong> el mago Arcano: Arcane Wrath ya se beneficia de la racial gnoma Eureka! y de Arcane Subtlety, y Counterspell también de Arcane Subtlety. Brujo: el canal de Rain of Fire ya no se beneficia de la celeridad. Acampada: Leader of the Pack y Moonkin Aura ya no se acumulan con la mejora de la silla de campamento.</li>'
            '<li><strong>Festival del Festín de Invierno y otros:</strong> los gorros Red Winter Hat y Green Winter Hat pasan a ser cosméticos (los puede llevar cualquier clase); los Winter Revelers ya no se convierten en humanos sin gracia al morir ni reparten besos bajo el muérdago estando muertos; Darkmoon Card: Heroism ya no tenía el bonus extra permanente en ciudades y fortalezas; el Venomhide Ravasaur ya no pide Raptor Riding y tarda 3 segundos en invocarse, como el resto de monturas; el sastre ya compra Pants of Conviction con el Seal of Armorsmithing solo tras la misión «Friendly Advice»; y Archmage Xylem ya no ofrece la misión «Craftsman\'s Writ: Potion of Demonslaying», que sale del propio encargo.</li>'
            '<li>Arreglos publicados a las 02:04 (España)* del viernes 18. México*: 19:04 del jueves 17; Chile y Argentina*: 22:04 del jueves 17. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-17-2026/2403040/28" target="_blank" rel="noopener noreferrer">Ver arreglos</a> · <a href="https://www.wowhead.com/news=384290/more-mana-potions-and-herbalism-changes-wow-forever-hotfixes-for-december-17th" target="_blank" rel="noopener noreferrer">Ver resumen en Wowhead</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 16 de diciembre: gran bajada de las bandas y reglas Hardcore (Blizzard)</h3><ul>'
            '<li><strong>Hardcore tiene fecha:</strong> el reino con reglas Hardcore de Forever se lanza en todo el mundo el <strong>4 de febrero a las 23:00 GMT</strong>, es decir, a las 00:00 (España)* del jueves 5. México*: 17:00 del miércoles 4; Chile y Argentina*: 20:00 del miércoles 4. La muerte es permanente: no se puede volver al cadáver ni resucitar (ni con Reencarnación ni con piedra de alma), aunque el personaje muerto puede pasarse a otro tipo de reino con un servicio de traslado y ahí revivir con normalidad (ya no podrá volver a Hardcore).</li>'
            '<li><strong>Otras reglas de Hardcore:</strong> no te marcas para JcJ por atacar a alguien, hay que escribir /pvp; los campos de batalla y los maestros de batalla están desactivados; las criaturas vuelven a su sitio si las llevas a otra zona; las mazmorras tienen al menos 24 horas de bloqueo por debajo de nivel 60 y los de nivel 60 no pueden entrar con menores de 60; los paladines no pueden usar la piedra de hogar bajo Bendición de Protección, Protección Divina o Escudo Divino; y existe el «Duelo a muerte» (clic derecho en el retrato o /makgora), con un aura de trofeo llamada «String of Ears» (niveles 19 o más y como mucho 5 de diferencia). Molestar a otros a propósito (impedir misiones, llevar monstruos hacia otros jugadores, provocar un wipe) no se tolera.</li>'
            '<li><strong>Puntos de Legado en Hardcore:</strong> los puntos de otros reinos no valen allí (es de un solo sentido). Los de logros que también existen fuera de Hardcore sí pasan al resto de reinos; los de logros solo de Hardcore se quedan allí. Al lanzarse habrá 12 puntos de esos logros exclusivos, entre ellos retos de matar en solitario a jefes como King Bangalash, Overlord Kilgar o Myzrael antes de cierto nivel.</li>'
            '<li><strong>Hardcore ya se puede probar en el PTR:</strong> Blizzard lo ha activado para pruebas iniciales, avisa de que está en fase muy temprana y de que el PTR puede cerrarse sin previo aviso. Se informa de fallos con el reportador del juego (F6 sobre el objeto, criatura o hechizo rellena el aviso). Mensaje a las 22:18 (España)* del miércoles 16; México*: 15:18; Chile y Argentina*: 18:18.</li>'
            '<li><strong>Bandas, segunda bajada del 16:</strong> Barrow Deeps: los enemigos normales tienen un 15 % menos de vida y un 10 % menos de daño cuerpo a cuerpo; los Crystal Revenants pasan a ser inmunes al control de masas. Jefes: Chillhowl un 14 % menos de vida, Amethrax un 20 %, Del\'lynar Songwood un 20 %, Sonya Darkhallow un 20 %, y Ravus y Darlissa un 40 % menos de vida y de daño cuerpo a cuerpo; Well of Sorrow gana 60 segundos antes del enfurecimiento.</li>'
            '<li><strong>Cima Hyjal, segunda bajada del 16:</strong> los enemigos normales también bajan un 15 % de vida y un 10 % de daño. Kathris pierde un 20 % de vida, Ancient of Decay un 35 %, Sylvestris Dusksong y Stormwraith un 30 % cada uno, Nythus un 20 %, Onyxia un 33 % y el Rey Salvaje, según la nota, un 60 %. En el Consejo de las Espinas el jefe baja un 15 % y los Treants un 50 %; Anara Chillwind afecta con Lunar Mark a 3 objetivos (antes 6). Más abajo, un aviso sobre dos jefes.</li>'
            '<li><strong>Ojo con los dos últimos jefes:</strong> según análisis de los registros de combate (Wowhead), la vida del Rey Salvaje solo bajó un 40 % (de unos 3,98 M a 2,39 M) y el daño de Crushing Brambles de Nythus <em>subió</em> un 35 % en vez de bajar un 10 %. No es confirmación de Blizzard: puede que lo corrijan. Prepárate para usar poción de salud si te atrapan las zarzas y mata antes las Brambles.</li>'
            '<li><strong>Otros arreglos:</strong> el guerrero Furia ya recibe el daño correcto de Enrage al sufrir un golpe crítico; las bolas de nieve ya no activan otros efectos salvo la alegría navideña; las Hyjal Berries caen de osos de Hyjal y de furbolgs Deadwood de la zona; y la misión «In Dreams» de Plaguelands del Oeste se arregla (Taelan desaparece al terminar, Tirion al cabo de 1 minuto aprox., y se puede entregar a Tirion en Plaguelands del Este). Además, Blizzard confirma que el bloqueo de bandas se reinició bien aunque el buscador de grupos mostraba otra cosa: es solo un fallo visual. <a href="../warrior/">Guía del guerrero</a>.</li>'
            '<li>Arreglos publicados a las 02:45 (España)* del jueves 17. México*: 19:45 del miércoles 16; Chile y Argentina*: 22:45 del miércoles 16. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-16-2026/2403040/27" target="_blank" rel="noopener noreferrer">Ver arreglos</a> · <a href="https://us.forums.blizzard.com/en/wow/t/ptr-patch-1602-development-notes/2453136/1" target="_blank" rel="noopener noreferrer">Ver PTR</a> · <a href="https://www.wowhead.com/news=384264/world-of-warcraft-forever-hardcore-ruleset-goes-live-february-4th" target="_blank" rel="noopener noreferrer">Ver reglas Hardcore en Wowhead</a> · <a href="https://www.wowhead.com/news=384276/additional-changes-to-last-two-bosses-of-hyjal-summit" target="_blank" rel="noopener noreferrer">Ver análisis de los dos últimos jefes</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 15 de diciembre, bajada de dificultad de las bandas y PTR 1.60.2 (Blizzard)</h3><ul>'
            '<li><strong>Ajustes de clase ya aplicados:</strong> los cambios de sanadores y guerrero que Blizzard avanzó el viernes 11 (ver el bloque de abajo) entran con estos arreglos. Además, Iron Will del guerrero Protección pasa a ser un talento de 3 puntos que reduce un 5/10/15 % la duración de miedos y aturdimientos (antes 5 puntos, 3/6/9/12/15 %).</li>'
            '<li><strong>Barrow Deeps:</strong> los enemigos que no son jefes tienen un 15 % menos de vida. Chillhowl: Stalagmite Upheaval hace un 10 % menos de daño. Khalith: Ruinous Blight baja un 10 % (golpe inicial) y un 15 % (periódico), y se corrige un fallo de Coiled Gallows. Elder Tangleclaw: Flame Nova un 9 % menos y se arregla un reinicio del combate. Well of Sorrow: el daño periódico de Power Overwhelming baja un 10 %. Del\'lynar Songwood ya termina su encuentro como debe.</li>'
            '<li><strong>Cima Hyjal:</strong> enemigos que no son jefes con un 15 % menos de vida. Bandalar: Thorns Aura un 15 % menos. Kathris: Fragmented Soul un 20 % menos de vida. Ancient of Decay: Mycosis periódico un 33 % menos. Gharalis: Boiling Scream periódico un 20 % menos. Anara Chillwind: Lunar Mark afecta a 4 objetivos (antes 5) y baja un 10 %; Lunar Bombardment baja un 15 %. El Rey Salvaje: Wild Spirits un 25 % menos de vida y Dreamfall periódico un 15 % menos.</li>'
            '<li><strong>Más cambios:</strong> los cuatro jefes de Shaper\'s Terrace (Snowtalon, Cinder, Bolt y Vitrix) ya sueltan Tarnished Undermine Reals; en Silverpine Forest los enemigos de Beren\'s Peril reaparecen más despacio; se arregla que no se activaran las bonificaciones de 4 piezas de Rock Sentinel Slicer, Matron\'s Call y Spirit of Eskhandar; y la misión de banda «The Wild King Must Die» ya da recompensa (quien ya la hizo puede cobrarla con Rix Xizzix, el vendedor de objetos perdidos de Bahía del Botín).</li>'
            '<li><strong>La dificultad de las bandas era demasiado alta:</strong> Blizzard admite que Cima Hyjal y Barrow Deeps salieron muy duras y obligaban a gastar demasiados consumibles. Desde el miércoles 16 bajarán de forma notable la vida y el daño de casi todos los encuentros de las dos bandas, salvo Umbrinoth, el jefe oculto descubierto en Barrow Deeps, que se queda como reto opcional. También estudian ajustes puntuales a la disponibilidad de consumibles y materiales. Explicarán su postura sobre consumibles y futuras bandas en el próximo pódcast de Forever, en enero.</li>'
            '<li><strong>PTR 1.60.2 abierto:</strong> Blizzard ha abierto el reino de pruebas del parche 1.60.2 con el cliente propio (en Battle.net, versión «PTR (WoW: Forever)»). Dicen que darán más detalles del contenido muy pronto, así que de momento no hay lista de cambios.</li>'
            '<li>Arreglos publicados a las 22:50 (España)* del martes 15. México*: 15:50; Chile y Argentina*: 18:50. Mensaje de dificultad: 03:13 (España)* del miércoles 16; México*: 20:13 del martes 15; Chile y Argentina*: 23:13 del martes 15. PTR: 01:04 (España)* del miércoles 16. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-15-2026/2403040/26" target="_blank" rel="noopener noreferrer">Ver arreglos</a> · <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-additional-raid-adjustments-december-16/2452302/1" target="_blank" rel="noopener noreferrer">Ver ajustes de las bandas</a> · <a href="https://us.forums.blizzard.com/en/wow/t/the-wow-forever-patch-1602-public-test-realm/2452142/1" target="_blank" rel="noopener noreferrer">Ver PTR</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 14 de diciembre y mejora del equipo JcJ (Blizzard)</h3><ul>'
            '<li><strong>Mago:</strong> la probabilidad de que Frostbolt aplique Winter\'s Chill ahora depende del tiempo de lanzamiento del Frostbolt frente al máximo. Por ejemplo, con 1 s y Improved Frostbolt es un 40 %, y con 1,5 s sin ese talento un 50 %. Así el tiempo medio hasta 5 acumulaciones es el mismo que lanzando 5 Frostbolt de rango máximo, sea cual sea el rango. <a href="../mage/">Guía del mago</a>.</li>'
            '<li><strong>Botín de banda:</strong> la mayoría de recompensas de Barrow Deeps, Cima Hyjal y la Guarida de Onyxia mejoran un poco. Blizzard insiste en que cuidan mucho no subir el poder de los jugadores a largo plazo.</li>'
            '<li><strong>Barrow Deeps y Cima Hyjal:</strong> se arregla que no se pudieran lanzar hechizos con Power Overwhelming y Clearcasting activos a la vez; las Underdusk Frenzies de Cima Hyjal bajan mucho su poder cuerpo a cuerpo; y Power Overwhelming ya no se puede sacar fuera de las bandas.</li>'
            '<li><strong>Misiones y PNJ:</strong> en Ventormenta, Lady Katrana Prestor y el Alto Señor Bolvar Fordragon (misión «The True Masters») están disponibles más tiempo mientras dure «The Great Masquerade». Hay más guardias en el punto de vuelo de la Cumbre de la Eternidad, en Hyjal, para frenar las peleas, y la intendente de Argent Dawn ya no habla de forma rara a la Horda.</li>'
            '<li><strong>Equipo JcJ en camino:</strong> un desarrollador explicó en el foro que ya trabajan en mejorar los objetos JcJ: armadura épica JcJ a nivel de objeto 68, petos y pantalones épicos a 70, y armas de rango 14 (Alto Señor de la Guerra / Gran Mariscal) a 68 con más parte de las estadísticas en aguante. Lo confirmarán en las próximas correcciones, probablemente el miércoles 16. Aún no está aplicado: espera a las notas.</li>'
            '<li>Arreglos publicados a las 02:09 (España)* del martes 15. México*: 19:09 del lunes 14; Chile y Argentina*: 22:09 del lunes 14. Mensaje del equipo sobre JcJ: 04:21 (España)*; México*: 21:21 del lunes 14; Chile y Argentina*: 00:21 del martes 15. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-14-2026/2403040/25" target="_blank" rel="noopener noreferrer">Ver arreglos</a> · <a href="https://us.forums.blizzard.com/en/wow/t/is-pvp-gear-going-to-be-updated-as-well/2450860/2" target="_blank" rel="noopener noreferrer">Ver equipo JcJ</a>.</li></ul></div>'
            '<div class="fact"><h3>Ajustes de clase del 15 de diciembre y botín de las bandas el 14 (Blizzard)</h3><ul>'
            '<li><strong>Sanadores (con el mantenimiento semanal del 15):</strong> Blizzard quiere subir la curación de tres clases que se han quedado atrás en grupo a nivel máximo.</li>'
            '<li><strong>Paladín:</strong> Holy Shock cura un 100 % más de base; el bonus de Oath of Light a Holy Shock sube un 74 % (600 a nivel máximo, antes 345) y el de Flash of Light un 100 % (350, antes 175), y Oath of Light deja de costar maná. Infusion of Light ya no tiene cargas: acorta 1 s el lanzamiento de Holy Light durante los 15 s completos. Illumination devuelve el 70 % del maná base (antes 50 %) y Light\'s Vigil cuesta un 20 % menos.</li>'
            '<li><strong>Sacerdote:</strong> Soul Warding rebaja un 60 % el maná de Power Word: Shield (antes 15 %); Penance cura un 100 % más de base; Power Infusion afecta siempre también al sacerdote y Power Word: Shield se beneficia de ella.</li>'
            '<li><strong>Chamán:</strong> Riptide se recarga en 8 s (antes 12), usa un 20 % de poder con hechizos por tick (antes 10 %), tiene un primer tick al lanzarse y potencia Chain Heal un 50 % (antes 25 %). Purification también acorta el lanzamiento de Healing Wave y Chain Heal 0,1/0,2/0,3/0,4/0,5 s; Tidal Focus baja el maná un 2/4/6/8/10 % (antes la mitad) y Mana Tide Totem da un 25 % más de maná.</li>'
            '<li><strong>Guerrero (más JcJ):</strong> Arms: Spearing Strike pasa a generar 15 de ira (antes costaba 15) y también hace su daño aumentado contra objetivos con absorción física activa (Ice Barrier, Mana Shield, Power Word: Shield o Templar\'s Bulwark); Mortal Strike hace el 150 % del daño del arma (antes 100 %). Fury: Enrage da un 30 % de probabilidad de +2/4/6/8/10 % de daño físico tras recibir un golpe y un 100 % de +5/10/15/20/25 % tras recibir un crítico, durante 12 s; el efecto de crítico solo se pisa con el flojo si le quedan menos de 3 s. Protection: Iron Will pasa a 3 puntos y reduce la duración de miedo y aturdimiento un 5/10/15 % (antes 5 puntos y 3/6/9/12/15 %).</li>'
            '<li><strong>Botín de las bandas (lunes 14):</strong> Blizzard dice que muchos objetos de las bandas no encajaban con quien ya había equipado mucho antes de entrar. Con los arreglos del lunes 14 casi todos cambiarán: en la primera mitad de cada banda mejoran su utilidad y en la segunda mitad suben también un poco de nivel de objeto. Aconsejan <strong>guardar lo que caiga</strong>, porque puede volverse más interesante. Insisten en que mantienen su compromiso de no subir mucho el poder de los jugadores.</li>'
            '<li>Ajustes de clase publicados a las 06:55 (España)* del sábado 12. México*: 23:55 del viernes 11; Chile y Argentina*: 02:55 del sábado 12. Botín: 02:35 (España)*. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-class-tuning-incoming-december-15/2447984/1" target="_blank" rel="noopener noreferrer">Ver ajustes de sanadores</a> · <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-class-tuning-incoming-december-15/2447984/2" target="_blank" rel="noopener noreferrer">Ver guerrero</a> · <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-raid-items-update-incoming/2447823/1" target="_blank" rel="noopener noreferrer">Ver botín</a>.</li></ul></div>'
            '<div class="fact"><h3>Consumibles y arreglos del 11 de diciembre (Blizzard)</h3><ul>'
            '<li><strong>Elixires más largos:</strong> todos los elixires de estadísticas de 30 minutos duran ahora <strong>1 hora</strong>. Los que ya duraban una hora y las pociones cortas no cambian. Winterfall Firewater y Distilled Firewater duran 30 minutos (antes 20).</li>'
            '<li><strong>Frascos más baratos:</strong> Flask of the Titans pide 20 Gromsblood y 6 Stonescale Oil (antes 30 y 10); Flask of Distilled Wisdom, 20 Dreamfoil y 6 Icecap; Flask of Supreme Power, 20 Dreamfoil y 6 Mountain Silversage; Flask of Chromatic Resistance, 20 Icecap y 6 Mountain Silversage. Además unas 20 recetas de elixires y pociones (Greater Mageblood, Phalanx, Ferocity, Cunning, Grizzly, Whale, Sages, Owl, Shadow Power, Major Mana, Mighty Rage…) gastan una hierba menos, y varias cambian Imbued Vial por Crystal Vial. <a href="../profesiones/alchemy/">Guía de Alquimia</a>.</li>'
            '<li><strong>Cajas de Undermine:</strong> la Damaged Undermine Supply Crate da bastantes más materiales (sobre todo hierbas de banda), mucha más probabilidad de material raro, y ahora puede traer Dark Rune y Death Lotus. Deja de dar Raw Winter Squid, Stonescale Eel, Devilsaur Leather y Huge Emerald.</li>'
            '<li><strong>Escudos y Drain Life de rangos bajos:</strong> Ice Barrier rangos 1-2 +20 % y 3 +10 %; Mana Shield rangos 1-4 +20 % y 5 +8 %; Fire Ward y Frost Ward rangos 1-3 +30 % y 4 +15 %; Power Word: Shield rangos 1-6 +30 %, 7 +20 %, 8 +15 %, 9 +7 %; Drain Life rangos 1-4 +20 % y 5 +9 %. Blizzard dice que es para subir más cómodo sin dar poder a nivel 60.</li>'
            '<li><strong>Cima Hyjal, Anara Chillwind:</strong> Singularity y Starfall hacen un 35 % menos de daño y ahora se pueden resistir; Starfall tarda 2 s más al empezar; Lunar Mark se recarga 7 s más lento, afecta a 5 objetivos (antes 6) y pega un 4 % menos; Lunar Fire se recarga 2 s antes y Lunar Venting baja un 35 %.</li>'
            '<li><strong>Otros:</strong> desencantar objetos de banda fabricados ya no da Malleable Essence of Nature, y se han quitado dos enemigos que aparecían junto al portal de Barrow Deeps en Cuna del Invierno.</li>'
            '<li>Consumibles publicados a las 23:06 (España)* del viernes 11 y arreglos a las 02:07 del sábado 12. México*: 16:06 y 19:07 del viernes 11; Chile y Argentina*: 19:06 y 22:07 del viernes 11. <a href="https://us.forums.blizzard.com/en/wow/t/adjustments-to-consumables-are-now-live-december-11/2447585/1" target="_blank" rel="noopener noreferrer">Ver consumibles</a> · <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-11-2026/2403040/24" target="_blank" rel="noopener noreferrer">Ver arreglos</a>.</li></ul></div>'
            '<div class="fact"><h3>Ajustes de las bandas y arreglos del 10 de diciembre (Blizzard)</h3><ul>'
            '<li><strong>Por qué:</strong> el equipo dice que muchos jefes del principio de las bandas hacían demasiado daño o tenían demasiada vida, y que pedían más curación de la deseada. Quieren que grupos que ya van bien en las mazmorras de nivel máximo (Cumbre de Roca Negra, Stratholme, Scholomance, Shaper\'s Terrace) avancen de forma apreciable en su primera entrada, dejando retos para los últimos jefes. Seguirán vigilando los próximos días.</li>'
            '<li><strong>Barrow Deeps:</strong> el daño cuerpo a cuerpo de todos los enemigos baja un 25 %. Chillhowl pierde un 20 % de vida y un 10 % de daño de Blizzard (y deja de golpear dos veces con Stalagmite Upheaval). Khalith the Dreadspinner y Broodweaver Arrax, un 10 % de vida; Elder Tangleclaw, sus cuatro tótems y Crushing Waters, un 20 %; Well of Sorrow y Corrupted Tears, un 20 % de vida, y Power Overwhelming un 20 % menos de daño por acumulación. Amethrax: Geode Pulse un 10 % menos. Las criaturas normales también bajan (Deepscar Brute: War Stomp -30 %, Cleave -40 % y ahora salta a 3 objetivos en vez de 5, Execute -30 %).</li>'
            '<li><strong>Cima Hyjal:</strong> también -25 % de daño cuerpo a cuerpo a todos los enemigos. Los gigantes de nieve lanzan Frostbolt Volley con menos frecuencia y a 10 objetivos (antes 15) con un 20 % más de daño, y Frost Nova pierde un 50 %. Bandalar y sus treants, -20 % de vida; Ancient of Decay, -20 % de vida y de Mycosis; Anara Chillwind, -20 % de vida y de Lunar Cascade y Singularity, y Starfall tarda 0,5 s más, avisa con un indicador visual y fija la zona al terminar el lanzamiento; Old Gloomlurker, -25 % de vida a sus Horrors; Elder Minderel, -10 % de vida y de Moonfire; The Wild King, -10 % de Dreamfall, y se arregla un fallo que a veces le impedía lanzar Dreamfall o Convoke the Spirits.</li>'
            '<li><strong>Fallo conocido:</strong> la misión «The Wild King Must Die» no da recompensas ahora mismo. Blizzard la arreglará la semana que viene y entregará lo que falte a quien la complete antes.</li>'
            '<li><strong>Cazador:</strong> Explosive Trap golpea de forma fiable y activa Entrapment; Explosive Trap y Frost Trap pueden estar a la vez en un enemigo puestas por varios cazadores.</li>'
            '<li><strong>Cumbre de Roca Negra:</strong> Rend Blackhand, Pyroguard Emberseer y Lord Valthalak pasan a ser élite, y los Chromatic Elite Guards reaparecen con el General Drakkisath (acaba el truco de reiniciar con el jefe). En Ruinas de Lordaeron, Ghoul Plague pierde fuerza.</li>'
            '<li><strong>Enemigos y objetos:</strong> los Ashen Acolyte de Felblood Scar ya no disparan Shadow Bolt sin parar desde lejos y usan más hechizos; los Murloc Tideskimmer de Riverglades curan menos y tardan 1,5 s en beber la poción; el Draconic Infused Emblem ya es único equipado.</li>'
            '<li><strong>JcJ:</strong> capturar la bandera en Garganta Grito de Guerra da 180 de honor (antes 80).</li>'
            '<li><strong>Misiones:</strong> en Gargantas de Fuego, «Suntara Stones» se abandona si borras la Singed Letter (y al revés); la carta cerca de la muerte de Dorius ya se puede recoger sin escoltarlo si lo hiciste antes.</li>'
            '<li>Ajustes de las bandas publicados a las 00:20 (España)* del viernes 11 y arreglos a las 03:13. México*: 17:20 y 20:13 del jueves 10; Chile y Argentina*: 20:20 y 23:13 del jueves 10. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-raid-adjustments-%E2%80%93-december-10/2446356/1" target="_blank" rel="noopener noreferrer">Ver los ajustes</a> · <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-10-2026/2403040/23" target="_blank" rel="noopener noreferrer">Ver los arreglos</a>.</li></ul></div>'
            '<div class="fact"><h3>Pódcast 10 de WoW Forever: filosofía de diseño (10 de diciembre)</h3><ul>'
            '<li>Blizzard ha publicado el décimo y último episodio de 2026, dedicado a cómo diseñan y desarrollan el juego, con Josh «Aggrend» Greenfield, Nora Mills y Kris Zierhut. Publicado a las 20:08 (España)* del jueves 10 en el foro. México*: 13:08; Chile y Argentina*: 16:08. <a href="https://www.youtube.com/watch?v=7ZpIqLlEYKw" target="_blank" rel="noopener noreferrer">Ver el pódcast</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 9 de diciembre: bufos de mundo en todas las capitales y barajas de la Luna Negra (Blizzard)</h3><ul>'
            '<li><strong>Bufos de mundo:</strong> Warchief\'s Blessing, Might of Stormwind y Rallying Cry of the Dragonslayer ahora afectan a quien esté en cualquiera de las seis capitales (Orgrimmar, Entrañas, Cima del Trueno, Ventormenta, Forjaz y Darnassus). Warchief\'s Blessing y Might of Stormwind dejan de aplicarse en Durotar, Los Baldíos, Bosque de Elwynn, Páramos de Poniente y Montañas Crestagrana.</li>'
            '<li><strong>Por qué:</strong> Blizzard quiere que las capitales sean el sitio donde la gente se junta antes de salir de aventura, y que no solo Ventormenta y Orgrimmar valgan la pena. Además, en un mundo sin reinos, los bufos en las zonas de nivel bajo dejaban a los personajes nuevos potenciados todo el tiempo y empujaban a subir solo por ahí. Un personaje nuevo aún puede ir a su capital cercana para conseguirlo.</li>'
            '<li><strong>Feria de la Luna Negra:</strong> las barajas ya funcionan.</li>'
            '<li><strong>Mazmorras:</strong> en Stratholme, el Premium Grimm Tobacco ya hace aparecer siempre a Ezra Grimm, y el Gran Cruzado Dathrohan siempre se transforma al llegar al 40 % de vida.</li>'
            '<li><strong>Encantamiento:</strong> Enchant Bracer - Lesser Deflection y Enchant Necklace - Deflection dan de verdad los +5 de defensa que dicen (daban +2 por error).</li>'
            '<li><strong>Misiones:</strong> «The Man in the Iron Chains» se puede entregar a Mason Connery, a la entrada de la Prisión de Alcaz, tras liberar al preso junto al jefe final. Los paladines que pierdan el objeto de «Elrick, Paladin of the Silver Hand» pueden comprar «The Bloody Missive» a la camarera Lillian, en la posada de Theramore. En Gargantas de Fuego baja mucho la espera para poder recoger el Twilight Artifact de «Release Them», y se ajusta la reaparición de Magregan Deepshadow en «Amulet of Secrets».</li>'
            '<li>Publicado a las 22:48 (España)* del miércoles 9. México*: 15:48; Chile y Argentina*: 18:48. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-9-2026/2403040/22" target="_blank" rel="noopener noreferrer">Ver la nota</a>.</li></ul></div>'
            '<div class="fact wait"><h3>Reinicio urgente de reinos (noche del 9 al 10 de diciembre)</h3><ul>'
            '<li>Blizzard avisó dentro del juego de que reiniciaría los reinos para arreglar un «problema crítico». Estaba previsto a las 08:00 (España)* del jueves 10; México*: 01:00; Chile y Argentina*: 04:00. El mensaje decía que sería breve, pero el aviso del launcher hablaba de cerca de una hora. <a href="https://www.wowhead.com/news=384176/emergency-realm-maintenance-tonight-for-wow-forever" target="_blank" rel="noopener noreferrer">Ver en Wowhead</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 8 de diciembre: mascotas, vida y profesiones (Blizzard)</h3><ul>'
            '<li><strong>Cazador y brujo:</strong> la vida base y su escalado de todas las mascotas sube un 25 % para compensar el aumento de aguante de los jugadores, y Mend Pet y Health Funnel curan un 25 % más. El daño del ataque automático de las mascotas baja un 20 % (era un error que les daba de más). Las mascotas del cazador ahora heredan la probabilidad de golpe de su amo en vez de ganar demasiada, y se corrige el daño de Summon Hawk.</li>'
            '<li><strong>Curación y absorciones:</strong> suben un 25 % las Healthstones de todos los rangos, los bizcochos de maná, el Ankh of Life, los Recombobulator, las orbes de Noh\'Orahil y Dar\'Orahil, y varios abalorios y absorciones (Talisman of Arathor, Gnomish Harm Prevention Belt, Blazing Emblem y otros).</li>'
            '<li><strong>Razas:</strong> Touch of the Grave de los no-muertos hace un 4 % de su vida máxima (antes 5 %) y cura un 25 % más.</li>'
            '<li><strong>Montura de aprendiz:</strong> paladines y brujos a los que no se les daba bien la monta de aprendiz al conseguir su montura de nivel 40 la reciben al intentar montarla.</li>'
            '<li><strong>Craftsman\'s Writs:</strong> ahora son misiones de una sola vez (antes diarias). Dan más reputación (Journeyman 175, Expert 225, Artisan 300), Expert pide nivel 20 y Artisan nivel 35, y el coste de fabricación de muchas recetas de reputación baja bastante. Dos misiones nuevas de una sola vez con Dokimi y Marcy Baker: «You\'re Hired!» (3000 de reputación) y «Special Deliveries» (4000).</li>'
            '<li><strong>Profesiones:</strong> vuelven a poder comprarse el patrón Stormshroud Pants (Leonard Porter y Werg Thickblade) y el esquema Gyrofreeze Ice Reflector (Xizzer Fizzbolt); si te falta Mooncloth Boots, habla con Meilosh con más de 240 de sastrería.</li>'
            '<li>Publicado a las 02:09 (España)* del miércoles 9. México*: 19:09 del martes 8; Chile y Argentina*: 22:09 del martes 8. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-8-2026/2403040/21" target="_blank" rel="noopener noreferrer">Ver la nota</a>.</li></ul></div>'
            '<div class="fact"><h3>Dungeon Dynamics: vídeo de mazmorras de Blizzard (8 de diciembre)</h3><ul>'
            '<li>Blizzard ha publicado un vídeo sobre cómo hacer grupo, sobrevivir en mazmorras y repartir el botín. Su regla: tira Need solo por lo que vayas a equiparte o usar como mejora, y Greed por todo lo demás. Funciona por honradez entre jugadores. <a href="https://www.youtube.com/watch?v=pgyvNJhMLNw" target="_blank" rel="noopener noreferrer">Ver el vídeo</a>.</li></ul></div>'
            '<div class="fact"><h3>Ajustes de clase antes de las bandas (4 y 7 de diciembre, Blizzard)</h3><ul>'
            '<li>Con los datos y los comentarios de los jugadores que llegan al nivel 60, Blizzard ajusta varias clases antes de abrir las bandas. Los cambios entran con arreglos urgentes los días 4 y 7; el aviso no dice qué cambio va en cada día.</li>'
            '<li><strong>Druida (oso):</strong> Natural Reaction da 2/4/6/8/10 % de esquiva (antes 1/2/3/4/5 %), Thick Hide da 1/2/3 de armadura por nivel y Lacerate hace un 20 % del daño del arma por acumulación (antes 10 %). Baja la amenaza: Maul 1,2 (antes 1,75), Lacerate 1,5 en el golpe y 2,3 en el sangrado (antes 3,33) y Primal Bite 2,1 (antes 3).</li>'
            '<li><strong>Paladín:</strong> Righteous Fury sube la amenaza un 80 % (antes 33 %) y Improved Righteous Fury reduce el daño 4/8/12 %. Seal of Fury, Judgement of Fury y Holy Shield hacen un 18 % menos de daño, y Seal of Fury convierte todo su daño en escudo (antes la mitad). Sagrado: Holy Shock cura un 20 % más y Oath of Light mejora un 50 %.</li>'
            '<li><strong>Sacerdote (Sombra):</strong> Shadow Weaving da un 3 % de daño de Sombra por acumulación (antes 2 %) e Improved Mind Flay sube el daño de cada pulso siguiente un 18/25 % (antes 10/20 %).</li>'
            '<li><strong>Pícaro:</strong> Eviscerate +11 %, Deadly Poison +35 %, Instant Poison +20 %, Garrote y Rupture +18 %. Asesinato: Mutilate hace el 100 % del daño del arma y un 50 % más a objetivos envenenados. Combate: Aggression sube Eviscerate y Sinister Strike un 10/20/30 %. Sutileza: Hemorrhage hace el 145 % (210 % con daga) y sube Rupture y Garrote un 40 %; Boot Knife abarata 10 de energía el siguiente remate y el tope de daño de Death Mark sube un 50 %.</li>'
            '<li><strong>Chamán:</strong> Elemental: Call of Thunder reduce a la mitad el maná de Lightning Bolt y Chain Lightning y Lightning Mastery se recarga en 2 minutos (antes 3). Mejora: Maelstrom Weapon da 1/3/5/7/9 % de probabilidad de acierto con hechizos y sube el daño de Lightning Bolt un 3/6/9/12/15 % por acumulación.</li>'
            '<li><strong>Cazador:</strong> los mismos recortes de la lista de arriba. Blizzard corrigió después una errata de la publicación relacionada con Garrote.</li>'
            '<li>Anuncio publicado a las 20:36 (España)* del viernes 4. México*: 13:36; Chile y Argentina*: 16:36. <a href="https://us.forums.blizzard.com/en/wow/t/class-tuning-incoming-%E2%80%93-december-4-7/2438971/1" target="_blank" rel="noopener noreferrer">Ver el anuncio</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 3 de diciembre (Blizzard)</h3><ul>'
            '<li><strong>Paladín (Reprensión):</strong> Eye for an Eye ya daña a quien te golpea y no a tu objetivo actual, y no hace daño cuando una curación periódica te cura con crítico. Sanctified Judgements ya no devuelve más maná del debido con Benediction.</li>'
            '<li><strong>Pícaro:</strong> Relentless Strikes ya no actúa como si siempre estuviera al máximo (Asesinato) y Preparation vuelve a reiniciar las esperas de Shank (Sutileza). <strong>Brujo (Demonología):</strong> Demonic Aegis ya no hace que se caigan Piel de demonio y Armadura de demonio al entrar o salir de instancias.</li>'
            '<li><strong>Tributo de Dire Maul:</strong> los beneficios del Tributo ya no se mantienen al morir. <strong>Stratholme:</strong> el Barón Rivendare abre el rastrillo exterior al morir o reiniciarse.</li>'
            '<li><strong>Otros:</strong> el Discombobulator Ray vuelve a desmontar al objetivo; en el evento de pesca de la Vega de Tuercespina los bancos de peces siguen apareciendo hasta el final aunque ya haya ganadores; «A Crumpled-Up Note» ya no cae a la Horda en las Profundidades de Roca Negra. En Ventormenta, un pregonero ya cuenta la muerte de Rend Blackhand y se prepara el anuncio sobre un dragón negro.</li>'
            '<li>Publicado a la 01:06 (España)* del viernes 4. México*: 18:06 del jueves 3; Chile y Argentina*: 21:06 del jueves 3. <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-3-2026/2403040/18" target="_blank" rel="noopener noreferrer">Ver la nota</a>.</li></ul></div>'
            '<div class="fact"><h3>Bandas del 9 de diciembre: vídeo de Blizzard (1 de diciembre)</h3><ul>'
            '<li>Blizzard ha publicado un vídeo con las tres primeras bandas: Barrow Deeps (Cavernas del Túmulo, 10 jugadores), Cima Hyjal (20) y la Guarida de Onyxia (40). Abren el 9 de diciembre para jugadores de nivel 60. <a href="../bandas-forever/">Más en la página de las bandas</a>.</li>'
            '<li>Onyxia vuelve «como la recuerdas», según el resumen de Wowhead (el 3 de diciembre, en el pódcast, matizaron que no es una copia exacta de la de 2004).</li>'
            '<li>Publicado a las 19:00 (España)* del martes 1. México*: 12:00; Chile y Argentina*: 15:00. <a href="https://www.youtube.com/watch?v=SiSLScfbQmQ" target="_blank" rel="noopener noreferrer">Ver el vídeo</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 1 de diciembre (Blizzard)</h3><ul>'
            '<li><strong>Más vida y más daño de enemigos:</strong> cada punto de Aguante por encima de 20 da ahora 15 de vida (antes 10). Los vendas, la comida y las pociones de curación curan un 25 % más, y las bebidas devuelven un 25 % más de maná. Blizzard calcula que un personaje que sube de nivel gana un 25 % de vida y que, en nivel 60 con equipo de mazmorra o de honor, la subida ronda el 35 %.</li>'
            '<li>A cambio, los enemigos hacen más daño: un 20 % más los del mundo exterior y un 10 % más en las mazmorras de nivel 50 o más (las de nivel bajo no cambian). En JcJ el cambio de vida va contra los daños explosivos, y el equipo avisa de que habrá más ajustes de equilibrio.</li>'
            '<li><strong>Clases:</strong> Mago: Fingers of Frost tira una vez por oleada de Blizzard (no una por objetivo), Frostfire Bolt ya no gana el doble de las cargas de Arcane Blast, y Frigid Power pasa a ser Magia y se puede disipar. Pícaro: Sap ya no sube la habilidad con armas. Chamán: Windfury Totem vuelve a dar su poder de ataque en el golpe. Brujo: se corrigen la crítica de súcubo e íncubo, Demonic Sacrifice al conectarte y Bane of Havoc al cambiar de objetivo. Sacerdote: Soulstone funciona con Spirit of Redemption y Shadow Focus mejora el acierto de Mana Burn. Druida: Demoralizing Roar ya reparte bien el golpe de aparición.</li>'
            '<li><strong>Mazmorras y objetos:</strong> los jefes de Dire Maul, Scholomance y Stratholme que no reaparecían tras reiniciar ya lo hacen, y las puertas de Stratholme se abren y cierran bien con Barón Rivendare. El botín de Jarien y Sothos va ahora para todo el grupo. La Magician&#39;s Cord de Undermine Reals sirve también a sacerdotes y brujos, Don Rodrigo&#39;s Band ya no tiene restricción de clase (solo se puede llevar una de las dos Don).</li>'
            '<li><strong>Profesiones y razas:</strong> Cocina: Pincer Bites y Skywall Souffle piden Mild Spices en lugar de harina simple. Muertos vivientes: Touch of the Grave ya no salta con aturdimientos que se rompen ni raíces como Frost Nova.</li>'
            '<li>Publicado a las 22:58 (España)* del martes 1. México*: 15:58; Chile y Argentina*: 18:58. <a href="../objetos/">Guía de objetos</a>.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 25 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Druida (Equilibrio):</strong> rehacen varios talentos. Improved Wrath pasa a llamarse Starlight Wrath y recorta el lanzamiento de Starfire; Improved Moonfire pasa a ser Moon and Stars (Starfire puede lanzarse al instante al recibir daño); Improved Starfire baja de 5 a 2 puntos; Eclipse siempre sube el crítico de Wrath; Moonfury desaparece y entra Dreamstate (da parte del beneficio de Innervate al lanzarlo sobre otro jugador). Además, Moonkin Form suma un 10 % de daño Arcano y de Naturaleza. Aviso del propio equipo: quien tuviera 3 o más puntos en Improved Starfire podría ver sus talentos reiniciados; la redacción es ambigua, así que revisa tus talentos antes de jugar. También se corrigen Hurricane, Génesis y el crítico de Wrath.</li>'
            '<li><strong>Cazador y brujo:</strong> las mascotas tenían 0 % de crítico cuerpo a cuerpo y se arregla; los halcones de Beast Mastery cambian de comportamiento; Súcubo e Íncubo tenían un 5 % de crítico de más.</li>'
            '<li><strong>Paladín:</strong> Judgement se refresca bien y Exorcism puede ser crítico. <strong>Chamán:</strong> Chain Lightning consume Clearcasting con las 5 cargas de Maelstrom Weapon. <strong>Guerrero:</strong> Weaponmaster se reaplica al morir en campos de batalla. <strong>Pícaro:</strong> venenos y Polvo Cegador pasan a ser ligados al recoger de forma temporal; Poised se quita al usar Sap o Distract en sigilo.</li>'
            '<li><strong>Valle de Alterac (JcJ):</strong> menos reputación y honor por matar al general enemigo; más reputación por torres, graneros, minas, tenientes y PNJ enemigos. El bonus de partida larga se activa a los 20 minutos (antes 60). Los generales y mariscales son más duros, ven el sigilo y tienen bonos mientras queden objetivos en pie. Los objetos de misión sin recoger ya no se envían por correo.</li>'
            '<li><strong>Profesiones:</strong> el encantamiento Revelation tira su probabilidad una sola vez por oleada de área, no por objetivo.</li>'
            '<li><strong>Equitación:</strong> paladines y brujos reciben la montura de oficial al completar sus misiones de clase; quienes ya las hicieron pueden pedirla gratis a ciertos PNJ.</li>'
            '<li><strong>Mazmorras y objetos:</strong> el Altar de las Profundidades de Blackfathom vuelve a dar su bendición; el Avatar de Hakkar ya puede aparecer en el Templo de Atal&#39;Hakkar. La Antorcha del vigilante nocturno se puede usar montado. Se corrigen varios objetos (Blade of Shahram, Libram, Eranikus, abalorio de Blackhand).</li>'
            '<li><strong>Legado y razas:</strong> los logros de JcJ de Legado vuelven a dar crédito al llegar a Exaltado y The Quick and the Dead hace gratis otra vez las formas de druida y sombras. Gnomos, humanos, elfos de la noche y enanos ya no pueden entrar en guerra con el Kirin Tor.</li>'
            '<li>Publicado a las 00:25 (España)* del jueves 26. México*: 17:25 del miércoles 25; Chile y Argentina*: 20:25 del miércoles 25.</li></ul></div>'
            '<div class="fact"><h3>WoW Celebration Pass y más (Blizzard, 25 de noviembre)</h3><ul>'
            '<li>Blizzard presenta el <strong>WoW Celebration Pass</strong>: una oferta por tiempo limitado de 365 días de tiempo de juego por 120 dólares en la tienda. Según la comunidad es un único bloque de 12 meses, no una suscripción que se renueva; Blizzard no lo ha detallado en el foro.</li>'
            '<li>También anuncian el cómic <strong>Al&#39;Aketh Rising</strong> de Forever, el Trading Post de diciembre, un botín de Twitch (el Cuddly Seafoam Grrgle) y equipo Mítico 2/6 en el Laberinto de Kindo&#39;jan.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 23 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Los world buffs ya no se pierden al cambiar de zona</strong> (pantallas de carga), aunque seguirán quitándose al entrar en bandas. Se rebajan a la mitad los bonos de la Feria de la Luna Oscura y el de Fengus&#39; Ferocity, que daba el doble de poder con hechizos de lo previsto.</li>'
            '<li><strong>Druida:</strong> el set Feralheart de 4 piezas vuelve a dar 4 de energía cada segundo durante 5 segundos.</li>'
            '<li><strong>Sacerdote:</strong> Mind Vision ya no activa efectos. En Sombra, Dark Inspiration da el % de Espíritu correcto con Mind Flay y Chastise se puede usar otra vez en Forma de Sombra.</li>'
            '<li><strong>Brujo (Destrucción):</strong> Intensity ya funciona con Incinerate.</li>'
            '<li><strong>Guerrero:</strong> Mortal Strike ya no se puede lanzar desde el libro de hechizos sin tener el punto de talento (el hechizo sigue en el libro).</li>'
            '<li><strong>Mazmorras y objetos:</strong> el Centinela de Obsidiana de Uldaman suelta botín como debe. El Filcher&#39;s Cowl ya no pide nivel. Se corrige que algunos hechizos y habilidades daban más procs de arma de lo previsto.</li>'
            '<li><strong>Profesiones:</strong> varias recetas de almeja de Cocina dan los bonos de «bien alimentado» correctos y pasan a comida de aguante; la Murloc Fin Soup mejora. En Ingeniería, los regalos de renovación de gnomo y goblin ya no salen como signos de interrogación y The Mortar: Reloaded se aprende con Goblin Mortar. En Peletería se puede aprender otra vez el patrón Centaur Hoofwarmers.</li>'
            '<li><strong>Misiones y razas:</strong> arreglo de la escolta «Dunston Checks Out» (Riverglades) y recompensas y reputación con Forjaz en misiones de Wetlands. Wisp Form ya no se puede poner a jugadores vivos.</li>'
            '<li>Publicado a las 03:06 (España)* del martes 24. México*: 20:06 del lunes 23; Chile y Argentina*: 23:06 del lunes 23.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 20 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Mazmorras:</strong> el límite de reinicios baja de 10 a 5 por hora y por mazmorra. Se corrige un pilar de piedra de Roca Negra (Cumbre) que atrapaba a los jugadores.</li>'
            '<li><strong>Pícaro (Combate):</strong> Torbellino de cuchillas ya hace que el daño de Shank golpee a un objetivo adicional.</li>'
            '<li><strong>Brujo (Demonología):</strong> se arregla un fallo por el que los efectos de Égida demoníaca podían quedarse fijados en Armadura de demonio o Piel de demonio aunque quitaras el talento. Ahora se eliminan al desaprender los talentos.</li>'
            '<li><strong>Objetos:</strong> el bonus de 3 piezas del set Stormshroud baja a un 3% de probabilidad por ataque cuerpo a cuerpo (antes 4%) y restaura 18 de energía en vez de 30.</li>'
            '<li><strong>Profesiones:</strong> la forja y el yunque de la Cumbre de la Eternidad (Summit of Eternity) ya se pueden usar para herrería y fundición.</li>'
            '<li><strong>Interfaz:</strong> se corrige un fallo por el que algunos jugadores veían menos grupos de los debidos al buscar grupo. También hay arreglos de misiones en Tierras del Interior, Feralas, Tanaris y Riverglades.</li>'
            '<li>Publicado a la 01:18 (España)* del sábado 21. México*: 18:18 del viernes 20; Chile y Argentina*: 21:18 del viernes 20.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 19 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Herboristería:</strong> el Hibridador de semillas vuelve a estar disponible, con valores de hibridación ajustados y riesgo de fallo al combinar semillas. Las Scarce Herb Seeds ya no se pueden usar en él.</li>'
            '<li><strong>Paladín:</strong> se corrige un fallo de Represalia: la especialización en armas a dos manos ahora aumenta todo el daño Sagrado.</li>'
            '<li><strong>Skyborne:</strong> ya pueden recibir el descuento de reputación Honorable en las habilidades de montura. Según Wowhead, se necesita mucho Runecloth para llegar a ese nivel.</li>'
            '<li>Además hay arreglos menores en mazmorras, enemigos, objetos y misiones. Blizzard también investiga varias misiones con errores.</li></ul></div>'
            '<div class="fact"><h3>Podcast de Forever, episodio 8: clases, itemización y BiS (19 de noviembre, Blizzard)</h3><ul>'
            '<li>Aidan Moon, diseñador sénior, quiere acabar con la idea de un único «mejor equipo» universal: la meta es que lo mejor dependa del tipo de criatura y del bioma del encuentro.</li>'
            '<li>Kris Zierhut reconoce que hay poco equipo con poder con hechizos entre los niveles 15 y 40 y promete añadir más en parches futuros.</li>'
            '<li>El próximo episodio, después de Acción de Gracias en EE. UU., hablará de las bandas.</li></ul></div>'
            '<div class="fact"><h3>Cifras de las dos primeras semanas (Blizzard)</h3><ul>'
            '<li>Más de 15,1 millones de personajes creados, casi 1.480 millones de misiones completadas, 140.764 hermandades y más de 71 millones de grupos formados.</li>'
            '<li>El jefe en el que más se ha muerto es Archmage Arugal (Colmillo de Shadowfang). Blizzard también dice que cada semana juega más gente que en cualquier momento de los últimos 15 años de WoW.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 13 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Clases:</strong> ya funcionan los rendimientos decrecientes contra los aturdimientos de las criaturas (y los tuyos contra ellas). Druida Restauración: Wild Growth no se puede lanzar en movimiento y su coeficiente de curación pasa del 3,3 % al 6,6 %. Mago: Frost Nova se rompe con el daño de procs y de Blizzard. Paladín: Judgement of Command activa efectos al golpear y cuenta como ataque cuerpo a cuerpo (el resto de juicios siguen siendo a distancia). Sacerdote: la perk de Legado The Quick and the Dead ya reduce el maná de Divine Spirit. Chamán: Windfury Totem se activa con cualquier habilidad cuerpo a cuerpo. Brujo: Siphon Life rango 1 no se puede lanzar silenciado. Guerrero: Berserker Rage quita Sap.</li>'
            '<li><strong>Mazmorras:</strong> matar enemigos triviales para alguno del grupo ya no da experiencia a nadie. En The Drowned City los enemigos normales reaparecen a las 2 horas (antes 1). Se arreglan Deadmines (Sneed), y derrotar a Balnazzar cuenta para el reto de Legado Master Spelunker.</li>'
            '<li><strong>Objetos:</strong> varios objetos con estadísticas corregidas. Si tienes Blessed Band of Light, puedes cambiarla por Channeler\'s Ring (poder de hechizo en vez de Espíritu) con Pix Xizzix; el cambio no se puede deshacer.</li>'
            '<li><strong>Misiones y zonas:</strong> menos apariciones de jabalíes y Venture Co. en la zona inicial de Mulgore; más tigres, panteras y raptores en Vega de Tuercespina; arreglos en misiones de Riverglades, Feralas, Mount Hyjal y otras. Las misiones semanales de mazmorra de Pix Xizzix ya se quitan del registro al reiniciar la semana.</li></ul></div>'
            '<div class="fact"><h3>Reinicio urgente y reembolso de entrenamientos (Blizzard)</h3><ul>'
            '<li>El viernes 13 Blizzard reinició todos los reinos por un fallo grave: de 20:00 a 21:00 en España (hora de México*: 13:00 a 14:00; Chile y Argentina*: 16:00 a 17:00).</li>'
            '<li>Quien perdió habilidades que compró durante el fallo del lunes 9 (de 22:17 a 23:17 en España; 15:17 a 16:17 en México*; 18:17 a 19:17 en Chile y Argentina*) ha recibido por correo el oro equivalente. Mira tu buzón.</li></ul></div>'
            '<div class="fact"><h3>Cambios del chamán Mejora del 12 de noviembre (Blizzard)</h3><ul>'
            '<li>Por un retraso al desplegarlos, los cambios llegaron a todas las regiones el jueves 12 a las 19:45 en España (10:45 de la mañana en la costa del Pacífico de EE. UU.). Hora de México*: 12:45; Chile y Argentina*: 15:45.</li>'
            '<li><strong>Imbuiciones y tótems de arma:</strong> ya se pueden usar a la vez.</li>'
            '<li><strong>Stormstrike</strong> pega ahora el 100 % del daño del arma (antes 150 %) y su reutilización sube a 8 s (antes 6). <strong>Mental Dexterity</strong> convierte menos Intelecto en poder de ataque: 33/66/100 % según el rango (antes 50/100/150 %).</li>'
            '<li><strong>Maelstrom Weapon:</strong> cada carga reduce un 20 % el tiempo de lanzamiento y el maná en todos los rangos (antes 4/8/12/16/20 % según el rango), y su probabilidad ahora depende del rango: salta 6/7/8/9/10 veces por minuto (antes 20 sin importar el rango). El texto del talento muestra la probabilidad según la velocidad del arma de la mano derecha.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 11 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Misiones:</strong> la mayoría de las misiones de nivel 48 o más dan ahora también oro. Blizzard explica que en Forever no existe la conversión de experiencia en oro a nivel 60 del juego original, y quiere que compense hacer esas misiones mientras subes y después. No cambian las que ya dan objetos valiosos, las repetibles y las triviales. También se arreglan varias misiones concretas (Costa Oscura, Feralas, Tierras de la Peste del Oeste, Tierras Altas de Arathi, Riverglades y Bosque del Ocaso).</li>'
            '<li><strong>Sastrería:</strong> varias bolsas habían salido más pequeñas de lo previsto. Ahora cuestan un rollo más y son más grandes: Red Mageweave Bag (5 rollos, 14 huecos), Green Silk Pack (5, 12), Black Silk Pack (6, 12), Green Woolen Bag (5, 10) y Red Woolen Bag (5, 10). Además, Blizzard bajó lo que los vendedores pagan por algunas piezas fabricadas que solo se hacen una vez para uno mismo.</li>'
            '<li><strong>Druida:</strong> Rend and Tear de Feral ya funciona con el sangrado de Pounce. <strong>Cazador:</strong> Volley deja de activar efectos por probabilidad y se corta si te mueves. <strong>Paladín:</strong> Judgement pasa a contar como ataque a distancia (ya no activa efectos de cuerpo a cuerpo y usa tu probabilidad de acierto a distancia). Retribución: Unsealed Fury ya no genera ecos con los ataques de Windfury Totem. <strong>Chamán:</strong> Flametongue Totem rango 2 vuelve a funcionar. <strong>Sacerdote:</strong> arreglos de Confounding Flash (gnomo) y Twilight Focus en Forma de sombras. <strong>Brujo y guerrero:</strong> se arregla Bane of Havoc y Sweeping Strikes ya no pierde cargas si no golpeas a un segundo objetivo.</li>'
            '<li><strong>Objetos y oficios:</strong> las monturas de vendedor de raza son ahora Se liga al recogerlo; Coarse Grinding Stone da subidas hasta 90; el Journeyman Campfire Kit pide Cocina 90; Swiftstrike Shot y Swiftfeather Arrow ya no se ligan al recogerlos (no estarán hasta que abran las bandas).</li>'
            '<li><strong>Servicio de restauración de objetos:</strong> desactivado de forma temporal mientras se investiga un fallo grave.</li>'
            '<li><strong>Casa de subastas:</strong> los cambios del día 10 se han retirado por ahora y volverán con el mantenimiento semanal del 17 de noviembre.</li></ul></div>'
            '<div class="fact"><h3>Arreglos del 10 de noviembre (Blizzard)</h3><ul>'
            '<li><strong>Casa de subastas y correo:</strong> el depósito mínimo baja a 1 cobre (antes 1 plata). Se corrige que el correo sin leer apareciera como de la «Casa de subastas de Ventormenta» para todos y que algún correo llegara en 2 minutos en vez de en los 60 previstos.</li>'
            '<li><strong>Cazador:</strong> las mascotas tenían un 150 % de su vida por error y quedan en el 115 %. Arcane Shot y Summon Hawk gastan el 11 % del maná base en todos los rangos (en los niveles 6 y 60 casi no cambia; entre medias, algo menos). El ataque cuerpo a cuerpo del halcón sube un 80 % aprox.</li>'
            '<li><strong>Chamán:</strong> ahora puedes usar a la vez un encantamiento de arma y un tótem de arma (por ejemplo, Furia del viento con su tótem). Mejora: Stormstrike hace el 100 % del daño del arma (antes 150 %) y tarda 8 s en recargarse (antes 6); Destreza mental convierte menos Intelecto en poder de ataque (33/66/100 %); Maelstrom Weapon pasa a reducir un 20 % el lanzamiento y el maná por acumulación y su probabilidad sube con el rango (6 a 10 veces por minuto), según la velocidad del arma. Blizzard quiere que Mejora vuelva a girar en torno a Furia del viento y la Fuerza, antes de que abra la banda.</li>'
            '<li><strong>Brujo:</strong> las mascotas ganan un 15 % de vida y el Diablillo sube el daño de sus primeros rangos de Firebolt. Aflicción: Soul Siphon solo cuenta Corrupción, Siphon Life y Bane of Agony (hasta el 36 %); Wrack baja un 30 % su daño y se convierte en un canalizado de 6 s que hace que esos tres daños periódicos golpeen el doble de rápido, sin cambiar su duración.</li>'
            '<li><strong>Druida, paladín y sacerdote:</strong> Naturaleza veloz hace instantáneo también Crecimiento salvaje (Restauración); se puede seguir Redoubt y Maelstrom Weapon en el gestor de recargas; arreglos de Presencia de claridad, Revelación y Nova sagrada.</li>'
            '<li>Hecho con los reinicios de servidor del 10 de noviembre.</li></ul></div>'
            '<div class="fact"><h3>Equilibrio de facciones en JcJ (10 de noviembre, Blizzard)</h3><ul>'
            '<li>El equipo quiere acercarse a un reparto 50/50 entre Alianza y Horda en las reglas JcJ. Según Blizzard, la región más desequilibrada ronda el 55/45.</li>'
            '<li>La creación de personajes tendrá en cuenta el equilibrio de cada región: a corto plazo será más difícil crear en la facción con más gente, que ahora es la Horda en JcJ de Norteamérica y la Alianza en Rol-JcJ de Europa.</li>'
            '<li>Muchos jugadores creen que la cifra se queda corta y piden medidas más fuertes; Blizzard dice no haber visto pruebas de que los personajes de prueba alteren el reparto.</li></ul></div></div>'
            '<div class="prepare"><h3>Truco: la misión «El aire libre»</h3><p>La misión del tutorial de campamento se atasca a veces en «siéntate junto a la hoguera». Según Wowhead, funciona si usas /sentarse estando ya sentado. Espera un minuto y recibirás un pequeño beneficio de descanso. No es un aviso oficial: es lo que han comprobado los jugadores.</p></div>'
            '<p class="latam">* Horas de España. México: restar 7 horas (invierno); Chile y Argentina: restar 4 horas. Por ejemplo, los arreglos urgentes salieron a las 20:34 del jueves 5 en México y a las 23:34 en Chile y Argentina; la lista de problemas conocidos salió a las 09:42 en México y a las 12:42 en Chile y Argentina; los arreglos del 6 salieron a las 19:07 del viernes 6 en México y a las 22:07 en Chile y Argentina; el anuncio de ajustes de clase, a las 15:11 y a las 18:11 del viernes 6; el aumento de experiencia en mazmorras se aplicó a las 13:05 en México y a las 16:05 en Chile y Argentina del domingo 8; el aviso de los transportes salió a las 00:39 en México y a las 03:39 en Chile y Argentina. El plazo del juguete empieza el 4 de noviembre a las 18:30 en México y a las 21:30 en Chile y Argentina, y acaba el 12 a esas mismas horas.</p>'
            '<p>Mira también el <a href="../dia-1/">Día 1 en Forever</a> y la <a href="../faq/">FAQ</a>.</p>'
            '<p class="fine">Fuentes: <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-1-2026/2403040/17" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 1-12</a>, <a href="https://www.wowhead.com/news=384036/no-onyxia-changes-and-possible-rep-locked-bosses-blizzard-releases-raid-teaser" target="_blank" rel="noopener noreferrer">Wowhead: vídeo de las bandas</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-25-2026/2403040/16" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 25-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/balance-druid-adjustments-november-25/2429007/1" target="_blank" rel="noopener noreferrer">Blizzard: ajustes del druida Equilibrio</a>, <a href="https://us.forums.blizzard.com/en/wow/t/alterac-valley-adjustments-november-25/2429074/1" target="_blank" rel="noopener noreferrer">Blizzard: Valle de Alterac</a>, <a href="https://us.forums.blizzard.com/en/wow/t/get-more-from-world-of-warcraft-with-the-wow-celebration-pass/2428989/1" target="_blank" rel="noopener noreferrer">Blizzard: WoW Celebration Pass</a>, <a href="https://us.forums.blizzard.com/en/wow/t/don%E2%80%99t-miss-the-world-of-warcraft-forever-comic-%E2%80%9Calaketh-rising%E2%80%9D/2427978/1" target="_blank" rel="noopener noreferrer">Blizzard: cómic Al&#39;Aketh Rising</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-23-2026/2403040/15" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 23-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-20-2026/2403040/14" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 20-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-19-2026/2403040/13" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 19-11</a>, <a href="https://www.wowhead.com/news=383926/wow-forever-podcast-episode-8-classes-itemization-and-bis" target="_blank" rel="noopener noreferrer">Wowhead: episodio 8 del pódcast</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-17-2026/2403040/12" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 17-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/actions-for-blackmaw-hold-abuse-november-17/2419757/1" target="_blank" rel="noopener noreferrer">Blizzard: abuso en Blackmaw Hold</a>, <a href="https://www.wowhead.com/news=383912/wow-forever-continuing-to-break-records-with-over-15-million-characters-created" target="_blank" rel="noopener noreferrer">Wowhead: cifras de las dos semanas</a>, <a href="https://us.forums.blizzard.com/en/wow/t/player-level-dungeon-xp-adjustment-november-14/2416343/1" target="_blank" rel="noopener noreferrer">Blizzard: ajuste de experiencia en mazmorras</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-16-2026/2403040/11" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 16-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-13-2026/2403040/10" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 13-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/lost-training-purchase-refunds-november-13/2415068/1" target="_blank" rel="noopener noreferrer">Blizzard: reembolsos</a>, <a href="https://us.forums.blizzard.com/en/wow/t/pvp-faction-balance-updates-november-10/2408781/1" target="_blank" rel="noopener noreferrer">Blizzard: equilibrio de facciones</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-9-2026/2403040/5" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 9-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-11-2026/2403040/9" target="_blank" rel="noopener noreferrer">Blizzard: cambios del chamán del 12-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-11-2026/2403040/8" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 11-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-10-2026/2403040/6" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 10-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/dungeon-enemy-xp-increased-november-8/2406595/1" target="_blank" rel="noopener noreferrer">Blizzard: experiencia en mazmorras</a>, <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-november-6-2026/2403040/4" target="_blank" rel="noopener noreferrer">Blizzard: arreglos del 6-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/class-tuning-incoming-november-10/2404092/1" target="_blank" rel="noopener noreferrer">Blizzard: ajustes del 10-11</a>, <a href="https://us.forums.blizzard.com/en/wow/t/zeppelins-broken/2401777/15" target="_blank" rel="noopener noreferrer">Blizzard: transportes</a>, <a href="https://us.forums.blizzard.com/en/wow/t/why-do-i-see-maybe-8-people-inside-the-main-city/2401806/27" target="_blank" rel="noopener noreferrer">Blizzard: población</a>, <a href="https://us.forums.blizzard.com/en/wow/t/issues-resolved-for-invite-a-friend-players/2401646/1" target="_blank" rel="noopener noreferrer">Blizzard: Invita a un amigo</a>, <a href="https://us.forums.blizzard.com/en/wow/t/set-your-campfire-ablaze-with-the-pouch-of-violet-dust/2401461/1" target="_blank" rel="noopener noreferrer">Blizzard: Polvo Violeta</a> y <a href="https://www.wowhead.com/news=383753/the-great-outdoors-quest-bugged-and-how-to-complete" target="_blank" rel="noopener noreferrer">Wowhead</a>. Texto con nuestras palabras.</p>')
    page('avisos-lanzamiento', 'Avisos de Blizzard en el lanzamiento de WoW Forever | Muchamiel',
         'Lo que ha avisado Blizzard desde el lanzamiento de WoW Forever: los avisos del primer día y todos los arreglos urgentes y ajustes de clase de las semanas siguientes.', body)


# Van 05-11 (extra 2): legendaria Taldramir, insignias de Twitch y misión de Discord.
def legendaria_page():
    body = ('<p class="eyebrow">BLIZZARD · 4-5 DE NOVIEMBRE · LANZAMIENTO</p><h1>Taldramir, la primera legendaria de Forever, y otros extras del lanzamiento</h1>'
            '<p class="lead">Durante el lanzamiento Blizzard ha enseñado la primera arma legendaria de Forever y ha repartido varios extras por Twitch y Discord.</p>'
            '<div class="facts"><div class="fact ok"><h3>Taldramir, el Bosque Susurrante</h3><ul>'
            '<li>Blizzard fabricó el arma en directo en el canal de Warcraft en Twitch (vídeo «Forging Forever»).</li>'
            '<li>Es un <strong>bastón a dos manos</strong> con un aire claro de druida; también sale en la ilustración de la Llave del Cielo.</li>'
            '<li><strong>Novedad del 3 de diciembre:</strong> en el episodio 9 del pódcast, Blizzard ha confirmado que es <strong>una legendaria para sanadores</strong>. Hará falta nivel 60 y «aventuras» para ganarse el derecho a empuñarla, y no será fácil: la idea es que cueste mucho y que ayude toda la hermandad, no solo quien la lleve.</li>'
            '<li>Blizzard todavía <strong>no ha dicho</strong> los efectos ni los pasos concretos. En cuanto lo cuenten, lo pondremos aquí.</li>'
            '<li>Se reveló la noche del 4 de noviembre (España: pasada la medianoche del 5)*.</li></ul></div>'
            '<div class="fact ok"><h3>Insignias de Twitch: Horda y Alianza</h3><ul>'
            '<li>Si te suscribes a un streamer de WoW, o regalas una suscripción, puedes reclamar una insignia de chat de tu facción.</li>'
            '<li>Disponible desde el lanzamiento hasta el <strong>30 de noviembre</strong> a medianoche.</li></ul></div></div>'
            '<div class="facts"><div class="fact wait"><h3>Misión de Discord: 700 Orbes</h3><ul>'
            '<li>Hay una misión de Discord que pide jugar a Forever <strong>15 minutos</strong> y da 700 Orbes (840 con Nitro).</li>'
            '<li>Se encuentra en Mensajes directos &gt; Misiones &gt; Misión de jugar a World of Warcraft.</li>'
            '<li>Los Orbes se gastan en cosméticos de la tienda de Discord. Dato de Wowhead, no de Blizzard.</li></ul></div></div>'
            '<p class="latam">* Horas de España. México: restar 7 horas (invierno); Chile y Argentina: restar 4 horas.</p>'
            '<p>Mira también los <a href="../avisos-lanzamiento/">avisos del día del lanzamiento</a> y la guía de <a href="../objetos/">objetos</a>.</p>'
            '<p class="fine">Fuentes: <a href="https://www.wowhead.com/news=383747/taldramir-the-whispering-wood-revealed-as-wow-forever-legendary" target="_blank" rel="noopener noreferrer">Wowhead: Taldramir</a>, <a href="https://www.wowhead.com/news=383740/new-alliance-and-horde-twitch-chat-badges-for-subs-to-wow-streamers" target="_blank" rel="noopener noreferrer">Wowhead: insignias</a> y <a href="https://www.wowhead.com/news=383754/earn-700-discord-orbs-with-new-wow-forever-quest" target="_blank" rel="noopener noreferrer">Wowhead: Discord</a>. Texto con nuestras palabras.</p>')
    page('legendaria-taldramir', 'Taldramir, la primera legendaria de WoW Forever | Muchamiel',
         'Taldramir, el Bosque Susurrante: primera legendaria de WoW Forever (bastón a dos manos), insignias de Twitch de facción y misión de Discord con 700 Orbes.', body)


# Van 29-10: «Día 1 en WoW Forever». Fuentes: guías de Blizzard del 28-10 (jugadores nuevos) y 29-10 (los que vuelven) y las páginas de la web.
BLIZZ_NUEVOS = 'https://worldofwarcraft.blizzard.com/en-us/news/24315280'
BLIZZ_VUELVEN = 'https://worldofwarcraft.blizzard.com/en-us/news/24315643'


def dia1_page():
    body = ('<p class="eyebrow">GUÍA · LANZAMIENTO · JUEVES 5 DE NOVIEMBRE</p><h1>Día 1 en WoW Forever: qué hacer antes y en las primeras horas</h1>'
            '<p class="lead">WoW Forever salió el <strong>jueves 5 de noviembre a las 00:00</strong> (hora peninsular)*. Si empiezas ahora, aquí tienes lo que conviene dejar listo antes de entrar y lo que te ahorrará tiempo en las primeras horas, con lo que publicó Blizzard la semana del lanzamiento. '
            '<span class="latam">* México: miércoles 4 a las 17:00 · Chile y Argentina: miércoles 4 a las 20:00.</span></p>'
            '<div class="tfo-stats"><div><b>5 nov</b><span>salió Forever</span></div><div><b>1-60</b><span>niveles</span></div>'
            '<div><b>+1.000</b><span>misiones nuevas</span></div><div><b>9</b><span>mazmorras nuevas</span></div></div>'
            '<div class="divider"><h2>Antes de entrar</h2></div><ol class="pasos">'
            '<li><strong>Instálalo ya</strong><span>Battle.net → World of Warcraft → en «Versión del juego», WoW: Forever → Instalar. Actualiza también los controladores de la tarjeta gráfica.</span></li>'
            '<li><strong>Suscripción o tiempo de juego activos</strong><span>Forever va incluido en la suscripción. Los packs solo añaden extras (célicos, reserva de nombres, montura…). <a href="../pagar-menos/">Cuánto cuesta y cómo pagar menos</a>.</span></li>'
            '<li><strong>Prepara los addons</strong><span>Deja instalados los que vayas a usar (interfaz, misiones, subasta). <a href="../addons/">Los addons para Forever</a>. Si jugaste la beta o la prueba de estrés, guarda las carpetas <code>WTF</code> e <code>Interface</code> y cópialas en la instalación nueva para no rehacer tu interfaz.</span></li>'
            '<li><strong>Elige clase, raza y talentos</strong><span>Con las raciales nuevas del 26 y 27 de octubre ya puedes decidir. <a href="../clases/">Clases</a> · <a href="../raciales-forever/">Raciales nuevas</a> · <a href="../calculadora/">Calculadora</a>.</span></li>'
            '<li><strong>Quedad con los amigos</strong><span>Para jugar juntos, hermandad, mazmorras y bandas, tenéis que estar en las <strong>mismas reglas</strong> (Normal, JcJ, Rol o Rol-JcJ) y la <strong>misma facción</strong>.</span></li></ol>'
            '<div class="divider"><h2>Al entrar por primera vez: Clásico o Mejorado</h2></div>'
            '<p>La primera vez que entras, el juego te pide elegir un estilo. Blizzard aconseja <strong>Mejorado</strong> si dudas. Se cambia después en Opciones → Sistema → Preajuste.</p>'
            '<table class="keys"><tr><th>Ajuste</th><td><strong>Clásico</strong></td><td><strong>Mejorado</strong></td></tr>'
            '<tr><th>Modelos</th><td>Los de siempre (SD)</td><td>Alta definición (HD)</td></tr>'
            '<tr><th>Objetivos de misión en el mapa</th><td>No</td><td>Sí</td></tr>'
            '<tr><th>Una sola bolsa</th><td>No</td><td>Sí</td></tr>'
            '<tr><th>Transfiguración</th><td>No</td><td>Sí</td></tr>'
            '<tr><th>Teclas de movimiento</th><td>Girar la cámara</td><td>Desplazamiento lateral</td></tr>'
            '<tr><th>Interfaz</th><td>La clásica</td><td>Centrada</td></tr></table>'
            '<div class="divider"><h2>Las primeras horas</h2></div><div class="facts">'
            '<div class="fact ok"><h3>Hazlo desde el nivel 1</h3><ul>'
            '<li><strong>Recolecta</strong> (minería, herboristería o desuello): es lo que más dinero da al principio, y la equitación sale cara (100 de oro a nivel 40). <a href="../profesiones/">Profesiones</a>.</li>'
            '<li><strong>Cocina y Primeros auxilios</strong> en todos tus personajes: la cocina es la base de la hoguera (mejoras de una hora) y en Forever los Primeros auxilios hacen las pociones de sanación.</li>'
            '<li><strong>Vuelve al instructor</strong> de tu clase cada dos niveles y aprende las rutas de vuelo.</li>'
            '<li><strong>Fija tu piedra de hogar</strong> en la posada donde más vayas a estar.</li></ul></div>'
            '<div class="fact wait"><h3>Errores típicos</h3><ul>'
            '<li><strong>Revivir con el Ángel de la Resurrección</strong> del cementerio: estropea el equipo y te deja muy débil un rato. Mejor corre hasta tu cuerpo.</li>'
            '<li><strong>Vender los materiales</strong> que luego vas a necesitar: guárdalos en el banco.</li>'
            '<li><strong>Tirar de varios enemigos a la vez</strong> mientras aprendes la clase.</li>'
            '<li><strong>No leer las misiones:</strong> muchas pistas están en el texto.</li></ul></div></div>'
            '<h3>Teclas que vas a usar todo el rato</h3><table class="keys">'
            '<tr><th>L</th><td>Registro de misiones</td></tr><tr><th>M</th><td>Mapa del mundo</td></tr><tr><th>P</th><td>Libro de hechizos (arrástralos a tus barras)</td></tr>'
            '<tr><th>C</th><td>Personaje</td></tr><tr><th>K</th><td>Profesiones</td></tr><tr><th>Esc</th><td>Menú y opciones (teclas, barras, interfaz)</td></tr></table>'
            '<div class="divider"><h2>Lo nuevo que vas a encontrar</h2></div><ul>'
            '<li><strong>Combinaciones nuevas de raza y clase:</strong> humano cazador, enano chamán y gnomo sacerdote en la Alianza; orco mago, trol brujo y no-muerto paladín en la Horda.</li>'
            '<li><strong>Los célicos</strong> empiezan en la Isla de Zephras (niveles 1 a 12) y necesitan el pack Heroico o superior.</li>'
            '<li><strong>Zonas nuevas:</strong> el monte Hyjal, Shen\'dralas, Riverglades y la Isla de Zephras. <a href="../subir-nivel/">Cómo subir de nivel</a>.</li>'
            '<li><strong>El Legado:</strong> ventajas para toda tu cuenta. <a href="../legacy/">Cómo funciona</a>.</li>'
            '<li><strong>Nuevo campo de batalla, las Islas Lanza Negra:</strong> 15 contra 15, de nivel 30 a 60, frente al Marjal Revolcafango. Gana el primero que llega a 2.000 puntos.</li>'
            '<li><strong>Las 9 mazmorras nuevas</strong>, del nivel 13 al 60: <a href="../mazmorras-nuevas/">dónde está cada una</a>. Las bandas, abiertas desde el 9 de diciembre: <a href="../bandas-forever/">cómo entrar en Onyxia</a>.</li></ul>'
            '<div class="prepare"><h3>Si no puedes entrar</h3><p>Si te pide recuperar la cuenta, usa «¿No puedes iniciar sesión?» en la web de Battle.net. Si te la han robado, cambia la contraseña de tu correo y de Battle.net y añade el autenticador de Battle.net. '
            'Las primeras horas de un lanzamiento suele haber colas: paciencia, y no reinstales nada.</p></div>'
            f'<p class="fine">Fuentes: <a href="{BLIZZ_NUEVOS}" target="_blank" rel="noopener noreferrer">Blizzard: guía para jugadores nuevos</a> (28 de octubre) · '
            f'<a href="{BLIZZ_VUELVEN}" target="_blank" rel="noopener noreferrer">Blizzard: guía para los que vuelven</a> (29 de octubre) y las páginas de esta web.</p>')
    page('dia-1', 'Día 1 en WoW Forever: qué hacer antes y en las primeras horas | Muchamiel',
         'Para empezar en WoW Forever, que salió el jueves 5 de noviembre: qué dejar listo antes de entrar, Clásico o Mejorado, qué hacer en las primeras horas y los errores típicos.', body)


# Van 29-10: lo que dijo Blizzard esta semana (entrevista a IGN y pódcast 6). Con nuestras palabras.


def novedades29_page():
    body = ('<p class="eyebrow">NOTICIAS · 29 DE OCTUBRE DE 2026</p><h1>Blizzard: un parche grande cada 4 meses, y lo que viene después</h1>'
            '<p class="lead">A una semana del lanzamiento, Blizzard ha contado en una entrevista y en el pódcast oficial cómo será el ritmo de Forever, a dónde puede ir y cómo funcionarán los servidores. Esto es lo importante.</p>'
            '<div class="tfo-stats"><div><b>4 meses</b><span>entre parches grandes</span></div><div><b>3</b><span>parches al año</span></div><div><b>4 meses</b><span>cada temporada JcJ</span></div><div><b>2</b><span>configuraciones de talentos</span></div></div>'
            '<div class="divider"><h2>El ritmo: un parche grande cada 4 meses</h2></div><ul>'
            '<li><strong>Unos 4 meses (17 semanas) entre parches grandes</strong>, unas tres veces al año. En Season of Discovery iban cada 8-10 semanas y les pareció demasiado rápido.</li>'
            '<li><strong>Dentro de cada parche se irán abriendo cosas</strong> al mes, a los dos o a los tres meses, para que no salga todo el primer día.</li>'
            '<li><strong>Las temporadas de JcJ también durarán 4 meses.</strong></li>'
            '<li>Encaja con el calendario que ya conocemos: bandas el 9 de diciembre y la primera gran actualización a principios de 2027. <a href="../calendario/">Calendario</a>.</li></ul>'
            '<div class="divider"><h2>A dónde puede ir Forever</h2></div><ul>'
            '<li><strong>El camino clásico:</strong> Núcleo de Magma, Guarida Alanegra y Ahn&#39;Qiraj llegarán, pero más espaciados que en Classic.</li>'
            '<li><strong>Sitios nuevos que «encajan»</strong>, como Riverglades: ahí irán también mazmorras y bandas futuras.</li>'
            '<li><strong>Cosas muy distintas</strong>, como los célicos y la Isla de Zephras.</li>'
            '<li><strong>El Portal Oscuro, Rasganorte y Pandaria existen</strong>, y podrían hacer visitas cortas (una mazmorra o una misión que te lleve y te traiga), <strong>pero no pronto</strong>. Siempre se volverá a los Reinos del Este y Kalimdor.</li>'
            '<li><strong>Sin casas</strong> (housing) en Forever.</li>'
            '<li><strong>Dos configuraciones de talentos</strong> les parecen suficientes de momento.</li></ul>'
            '<div class="divider"><h2>Los servidores, según el pódcast 6</h2></div><ul>'
            '<li><strong>Sin reinos:</strong> eliges reglas y juegas con gente de toda Europa.</li>'
            '<li><strong>Menos cambios de fase forzados:</strong> al unirte a un grupo ya no te mueven de golpe; te sale un aviso y tienes un rato para elegir cuándo.</li>'
            '<li><strong>Te juntan con tu comunidad:</strong> el juego intenta ponerte con tu hermandad, tus amigos y la gente con la que ya has jugado.</li>'
            '<li><strong>Al cruzar de zona aún puede desaparecer gente</strong>, aunque lo han mejorado. El primer día habrá mucha más gente en Durotar que en Orgrimmar y lo irán ajustando.</li>'
            '<li><strong>Batallas enormes de JcJ:</strong> estudian que el servidor las detecte y les dé más capacidad. Lo que viste al final de la beta es lo que habrá al lanzamiento.</li>'
            '<li>Más detalles y lo que aún es idea: <a href="../a-medias/">A medias</a>.</li></ul>'
            '<div class="tiles"><a class="tile" href="../dia-1/"><strong>Día 1 en Forever</strong><span>Qué hacer antes y en las primeras horas.</span></a>'
            '<a class="tile" href="../a-medias/"><strong>A medias</strong><span>Lo que aún no es seguro y los cambios sin anunciar.</span></a>'
            '<a class="tile" href="../calendario/"><strong>Calendario</strong><span>Todas las fechas oficiales.</span></a></div>'
            '<p class="fine">Fuentes: entrevista de IGN a Kris Zierhut y Tim Jones (Blizzard), 29 de octubre · '
            '<a href="https://www.youtube.com/watch?v=BVyhnixdPQg" target="_blank" rel="noopener noreferrer">pódcast oficial, episodio 6</a> · '
            '<a href="https://www.wowhead.com/news=383635" target="_blank" rel="noopener noreferrer">Wowhead</a>.</p>')
    page('novedades-29-octubre', 'Blizzard: un parche grande cada 4 meses en WoW Forever | Muchamiel',
         'Lo que contó Blizzard el 29 de octubre: parches cada 4 meses, temporadas JcJ de 4 meses, a dónde puede ir Forever y cómo funcionarán los servidores.', body)


# Van 3-11: notas de desarrollo de la beta (actualizadas el 2-11), ya oficiales
def notas2nov_page():
    body = ('<p class="eyebrow">BLIZZARD · NOTAS DE DESARROLLO · 2 DE NOVIEMBRE DE 2026</p><h1>Notas de la beta del 2 de noviembre: lo que cambia en clases y razas</h1>'
            '<p class="lead">A dos días del lanzamiento, Blizzard ha resumido los cambios de las últimas dos semanas y media. Muchos ya los habíamos visto en los datos del servidor: ahora son <strong>oficiales</strong>. Aquí tienes lo más importante, con los nombres de las habilidades en inglés como en el cliente.</p>'
            '<div class="divider"><h2>Clases</h2></div><ul>'
            '<li><strong>Druida:</strong> Shred sube al 200% del daño de arma (antes 155%), Claw al 140% (antes 110%) y Ravage al 435% (antes 350%). Rip, Rake, Ferocious Bite y Pounce suben cerca de un 25%, y Starfire cerca de un 40%. Bear Form pasa de 50% a 115% de amenaza. Llegan Poised (nivel 32) y un rango nuevo de Ferocious Bite (nivel 24), además de los talentos Bloom y Predatory Discipline.</li>'
            '<li><strong>Cazador:</strong> Aimed Shot gana cerca de un 110% de bonificación de daño; Arcane Shot sube cerca de un 30% y su coeficiente de poder de ataque pasa de 0,1 a 0,15; Serpent Sting pasa de 3% a 5% por tick. Aspect of the Hawk da 20/35/50/70/90/110 de poder de ataque a distancia. Todas las trampas comparten 30 s de enfriamiento.</li>'
            '<li><strong>Mago:</strong> desaparece Frost Blast. Arcane Blast baja el coste por acumulación de 175% a 100% y el daño de 15% a 12% de la inteligencia, durante 18 s. Ice Lance tiene 8 s de enfriamiento compartido con Fire Blast y vuelve al 300% contra objetivos congelados. Winter&#39;s Chill da 20% por acumulación. Se quita Piercing Ice.</li>'
            '<li><strong>Paladín:</strong> Righteous Fury se aprende en el nivel 10 (antes 16) y da +33% de amenaza. Se quitan Blessing of Light, Salvation, Mass Salvation y Revoke. Llegan Oath of Light, Boundless Light, Shieldsworn, Turn Evil y Unsealed Wrath. Champion of the Light escala con la inteligencia hasta un 60%.</li>'
            '<li><strong>Sacerdote:</strong> Shadow Word: Death hace al sacerdote el 30% de su vida máxima si no mata (antes 10%). Binding Heal se sustituye por Holy Binding, que le devuelve el 50% de lo que cura Flash Heal.</li>'
            '<li><strong>Pícaro:</strong> nueva Shank (nivel 24, 5 de energía, 10 s de enfriamiento). Los coeficientes de Deadly Poison e Instant Poison se duplican. Mutilate hace el 90% del daño de arma. Se quitan Murder, Quietus, Cutthroat y Thousand Cuts; llega Death Mark. Hemorrhage sube un 15% el daño de Rupture y Garrote.</li>'
            '<li><strong>Chamán:</strong> Windfury ya muestra la animación de su golpe extra. Totemic Projection pasa a llamarse Totemic Call (30 s). Lava Burst desaparece y entra Call of Thunder (+5% de crítico). Stormstrike hace el 150% y su enfriamiento baja a 6 s. Riptide cuesta cerca de un 40% menos de maná, tiene 12 s de enfriamiento y ya no cura al lanzarse. Chain Lightning tarda 2,5 s. Las Shocks vuelven a los valores de Classic.</li>'
            '<li><strong>Brujo:</strong> las Spellstones solo suben el daño de Sombra. Las mascotas ganan 2 de vida por punto de aguante del amo (antes 7,5). Wrack duplica su coeficiente y Shadow and Flame sube a 4/8/12/16/20%.</li>'
            '<li><strong>Guerrero:</strong> Defensive Stance sube de 30% a 80% de amenaza. Slam tiene 15 s de enfriamiento. Flurry pasa a 3 puntos con 10/20/30% de velocidad de ataque tras un crítico. Llegan Reckless Swings e Improved Whirlwind, y Defiance sube a 7/13/20%.</li></ul>'
            '<div class="divider"><h2>Razas</h2></div><ul>'
            '<li><strong>Enano:</strong> sale Earth Fury y entra Artisan&#39;s Precision (+1% de golpe).</li>'
            '<li><strong>Humano:</strong> Ruthless da 1% de crítico y Human Spirit, 10% de espíritu.</li>'
            '<li><strong>Orco:</strong> sale Savage, vuelve Command (+5% de daño de mascotas) y Blood Fury tiene 2 min de enfriamiento.</li>'
            '<li><strong>Skyborne:</strong> Read Leyline da 50% de regeneración (100% si está «Attuned») y Skysight, 15% de velocidad (30% si está «Charged»).</li>'
            '<li><strong>Tauren:</strong> Plainsrunning da 2% por acumulación, hasta un 60%, sin afectar a la velocidad de montura.</li>'
            '<li><strong>Trol:</strong> Berserking dura 15 s. <strong>No-muerto:</strong> Touch of the Grave tiene 15 s de enfriamiento interno.</li></ul>'
            '<p>Las razas, con más detalle, en <a href="../raciales-forever/">Raciales nuevas</a>.</p>'
            '<div class="divider"><h2>Jugabilidad, interfaz y JcJ</h2></div><ul>'
            '<li><strong>Correcciones:</strong> las estadísticas base de todas las razas están arregladas (un guerrero tauren tiene +5 de fuerza sobre uno humano). La penalización por abandonar una partida dura 40 s (antes 5 min). Las raíces por procs tienen rendimientos decrecientes.</li>'
            '<li><strong>Mando:</strong> Blizzard da el soporte de mando por completo, con mejoras en objetivos, inventario, cinemáticas, vuelos y mascotas.</li>'
            '<li><strong>Hechizos y bolsas:</strong> aprender un hechizo ya no lo pone solo en tus barras, y las bolsas ya no se equipan solas.</li>'
            '<li><strong>Entrenadores:</strong> subir de nivel 1 a 60 cuesta entre 206 y 207 de oro de entrenamiento por clase.</li>'
            '<li><strong>Misiones y mazmorras:</strong> se ajustan la reaparición de enemigos y la experiencia de muchas misiones. Las misiones de las Ruinas de Lordaeron piden nivel 15, y las bandas se abrirán el mes que viene.</li>'
            '<li><strong>Isla Lanza Oscura:</strong> soltar la bandera ya no te pone el debuff «Recently Dropped Flag».</li></ul>'
            '<div class="tiles"><a class="tile" href="../clases/"><strong>Guías de clase</strong><span>Talentos y rotaciones de cada clase.</span></a>'
            '<a class="tile" href="../a-medias/"><strong>A medias</strong><span>Lo que aún no es seguro.</span></a>'
            '<a class="tile" href="../dia-1/"><strong>Día 1 en Forever</strong><span>Qué hacer antes de entrar.</span></a></div>'
            '<p class="fine">Fuente: <a href="https://us.forums.blizzard.com/en/wow/t/wow-forever-beta-development-notes-%E2%80%93-updated-november-2/2360696/9" target="_blank" rel="noopener noreferrer">notas de desarrollo de la beta de Blizzard</a> (actualizadas el 2 de noviembre) · '
            '<a href="https://www.wowhead.com/news=383704/wow-forever-official-development-notes-and-class-tuning" target="_blank" rel="noopener noreferrer">Wowhead</a>. Resumen con palabras propias; puede haber retoques antes del lanzamiento.</p>')
    page('notas-2-noviembre', 'Notas de la beta del 2 de noviembre: cambios de clases y razas | Muchamiel',
         'Blizzard confirma los cambios de última hora de la beta de WoW Forever: druida, cazador, mago, paladín, pícaro, chamán, brujo, guerrero y razas.', body)


# Van 30-10: página pública de la zona de subs. El botón no lleva a ningún sitio hasta que Muchamiel active las integraciones
# de Discord (los roles de sub) y lo confirme: entonces se pone SUBS_ABIERTA = True y se vuelve a generar. Abierta el 30-10-2026.
SUBS_ABIERTA = True
SUBS_URL = 'https://muchamiel-subs.pages.dev'


def zona_subs_page():
    boton = (f'<a class="btn gold" href="{SUBS_URL}" rel="noopener">Entrar con Discord</a>' if SUBS_ABIERTA else
             '<span class="btn ghost" aria-disabled="true" style="opacity:.6;cursor:not-allowed">Muy pronto</span>')
    body = ('<p class="eyebrow">COMUNIDAD · PARA QUIEN APOYA EL CANAL</p><h1>⭐ Zona de subs</h1>'
            '<p class="lead">Una parte de la web solo para subs de Twitch, miembros de YouTube y mecenas de Patreon. Las guías, macros y la calculadora siguen <strong>gratis para todos</strong>; aquí va lo de antes, lo extra y lo de la comunidad.</p>'
            f'<p>{boton}</p>'
            + ('' if SUBS_ABIERTA else '<p class="fine">La estamos terminando: se abre en cuanto el Discord tenga los roles de sub.</p>')
            + '<div class="tiles">'
            '<div class="tile"><strong>📘 Guías antes que nadie</strong><span>Lo nuevo sale ahí unos días antes que en la web.</span></div>'
            '<div class="tile"><strong>🪄 Creador de macros</strong><span>Elige clase y hechizo, marca opciones (ratón, foco, modificadores…) y copia, en el idioma de tu juego.</span></div>'
            '<div class="tile"><strong>📅 Eventos con Muchamiel</strong><span>Bandas, mazmorras y JcJ con la comunidad: apúntate con tu rol.</span></div>'
            '<div class="tile"><strong>🗳️ Votaciones y preguntas</strong><span>Decide la próxima guía y pregunta lo que quieras: lo más votado se contesta en directo.</span></div>'
            '<div class="tile"><strong>💛 Muro de agradecimiento</strong><span>Si quieres, tu nombre en la web.</span></div>'
            '<div class="tile"><strong>⭐ Canal #subs</strong><span>Charla privada en el Discord y avisos antes que nadie.</span></div></div>'
            '<div class="divider"><h2>Cómo se entra</h2></div><ol>'
            '<li>Sé sub en <a href="https://www.twitch.tv/muchamiel" target="_blank" rel="noopener noreferrer">Twitch</a> (con Prime Gaming es gratis cada mes), miembro en YouTube o mecenas en Patreon.</li>'
            '<li>Únete al <a href="https://discord.gg/U8VkN5yXJ8" target="_blank" rel="noopener noreferrer">Discord de Muchamiel</a> y conecta tu Twitch o tu YouTube en Discord (Ajustes de usuario → Conexiones): te da el rol solo.</li>'
            '<li>Pulsa «Entrar con Discord». Sin contraseñas: Discord solo nos dice tu nombre y si tienes el rol.</li></ol>')
    page('zona-subs', 'Zona de subs de Muchamiel: guías antes, creador de macros y eventos',
         'La zona de Muchamiel para subs de Twitch, miembros de YouTube y Patreon: guías antes que nadie, creador de macros, eventos con la comunidad y votaciones.', body)


# Calendario (Van, 16-10-2026): todas las fechas clave de WoW Forever en orden, solo con datos que ya están en la web.
# Origen de cada fecha: torneo (carrusel y página /torneo/), prueba de estrés (carrusel, /beta-gratis/ y research/prueba-estres-hora.md),
# fin de beta y reserva, lanzamiento y bandas (FECHAS de forever_portal y research/forever-lanzamiento.md).
# Las del lanzamiento no se copian: salen de forever_portal.FECHAS, así una fecha se cambia en un solo sitio.
CALENDARIO_BETA = [
    ('22 y 23 oct', 'Fiesta de despedida de la beta: 24 horas de evento en las zonas de inicio, hasta el viernes 23 a las 19:00. <a href="../fin-beta/">Qué hay</a>.'),
    ('21 oct, 19:00', 'Prueba de estrés gratis (Blizzard la pasó del 19 al 21): WoW Forever se abre a todo el mundo unas horas, sin suscripción, en los servidores del lanzamiento. <a href="../beta-gratis/">Cómo entrar</a>.'),
]


def calendario_filas():
    from forever_portal import FECHAS
    filas = list(CALENDARIO_BETA)
    for f, t in FECHAS:
        filas.append((f, t if '<a ' in t else t + ' <a href="../lanzamiento/">El lanzamiento</a>.'))
    return filas


def calendario_page():
    filas = ''.join(f'<tr><th>{E(f)}</th><td>{t}</td></tr>' for f, t in calendario_filas())
    body = ('<p class="eyebrow">WOW FOREVER · FECHAS CLAVE</p><h1>Calendario de WoW Forever</h1>'
            '<p class="lead">Todas las fechas de WoW Forever en orden, desde el final de la beta y el lanzamiento hasta lo que llega en 2027. '
            'Cada una con su enlace, para que no se te escape ninguna.</p>'
            '<div class="divider"><h2>Fechas clave</h2></div><table class="keys">' + filas + '</table>'
            '<p class="fine">Hora peninsular. Prueba de estrés del 21: en México a las 15:00; en Chile y Argentina a las 18:00. Fin de la beta, el 23 a las 19:00: en México a las 11:00; en Chile y Argentina a las 14:00. ''Lanzamiento: en la península, las 00:00 del 5; en México, el 4 a las 17:00; en Chile y Argentina, el 4 a las 20:00. '
            'Hardcore: en la península, las 00:00 del 5 de febrero; en México, el 4 a las 17:00; en Chile y Argentina, el 4 a las 20:00. Blizzard puede cambiar las fechas.</p>')
    page('calendario', 'Calendario de WoW Forever: todas las fechas clave | Muchamiel',
         'Todas las fechas de WoW Forever en orden: el lanzamiento (4 de noviembre), las primeras bandas (9 de diciembre), '
         'los reinos Hardcore (4 de febrero de 2027) y los parches de 2027.', body)


def build_pages():
    base = '../'
    beta_page()
    reserva_page()
    mazmorras_nuevas_page()
    bandas_page()
    fin_beta_page()
    a_medias_page()
    raciales26_page()
    dia1_page()
    mando_page()
    avisos_lanzamiento_page()
    legendaria_page()
    notas2nov_page()
    novedades29_page()
    zona_subs_page()
    calendario_page()
    import forever_portal
    import guias_portal  # Van 30-10: guías de 1 a 300 de cada profesión (/profesiones/<slug>/)
    guias_portal.build(page, dist)
    forever_portal.build(page)  # juego completo (4-11, nivel 60): desplegable «WoW Forever»
    import mazmorras_portal
    mazmorras_portal.build()  # Van 16-10: una página por mazmorra (/mazmorras/<slug>/)
    import retail_portal
    retail_portal.build()  # Van 17-10: apartado WoW Retail (/retail/)
    import auras_portal
    auras_portal.build()  # Van 17-10: auras de ForeverAuras por clase (/auras/)
    import macros_portal
    macros_portal.build()  # Van 15-10: portada de macros (elegir clase + comunes + raciales) y una página por clase
    # Noticias
    feat = VIDEOS['video'][-2]  # ¿Qué es WoW Forever?
    body = ('<p class="eyebrow">BLIZZARD Y YOUTUBE · WOW FOREVER</p><h1>Noticias de WoW Forever</h1>'
            '<p class="lead">Lo último de WoW Forever desde el lanzamiento, lo que contamos durante la beta y los vídeos de Muchamiel, también los del camino al torneo de 100.000 $. Pulsa una miniatura para verlo en YouTube.</p>'
            '<div class="divider ultima"><h2>Última hora</h2></div>'  # Van 15-10: lo primero de Noticias (clase propia para que youtube_auto meta su bloque después)
            '<a class="news-card" href="../avisos-lanzamiento/"><span class="badge-new">ÚLTIMA HORA</span><span><p class="eyebrow">BLIZZARD · DESDE EL 5 DE NOVIEMBRE</p>'
            '<h3>Avisos y arreglos de Blizzard desde el lanzamiento</h3><p>Todos los arreglos urgentes y ajustes de clase publicados desde que abrió Forever, con los avisos del primer día: portales por zepelines rotos, zonas vacías, Invita a un amigo y el Polvo Violeta.</p>'
            '</span></a>'
            '<a class="news-card" href="../cambios/"><span><p class="eyebrow">BLIZZARD · 2 DE NOVIEMBRE</p>'
            '<h3>Blizzard cambia las nueve clases a dos días de abrir</h3><p>Última nota antes del lanzamiento: todas las clases hacen más daño y los enemigos de nivel alto tienen más vida. El druida y el cazador pegan mucho más, el guerrero y el oso generan mucha más amenaza, el pícaro estrena Shank, el chamán cambia Lava Burst por Call of Thunder, desaparece Blessing of Salvation, Shadow Word: Death castiga más y las mascotas del brujo tienen mucha menos vida. Entrenar del 1 al 60 cuesta unos 206 de oro. Blizzard no prevé grandes cambios hasta las bandas de diciembre.</p>'
            '</span></a>'
            '<a class="news-card" href="../lanzamiento/"><span><p class="eyebrow">BLIZZARD · 2 DE NOVIEMBRE</p>'
            '<h3>Mantenimiento largo antes del lanzamiento</h3><p>Blizzard cerró los servidores el miércoles 4 para un mantenimiento largo antes de abrir WoW Forever, que se estrenó a las 00:00 del jueves 5 (hora peninsular; el 4 a las 17:00 en México y a las 20:00 en Chile y Argentina).</p>'
            '</span></a>'
            '<a class="news-card" href="../a-medias/"><span><p class="eyebrow">SIN NOTA OFICIAL · 30 DE OCTUBRE</p>'
            '<h3>Cambios de última hora: el druida rehace su árbol y el mago de Escarcha sube</h3><p>Han salido en los datos del servidor sin que Blizzard los anuncie: adiós a Berserk, Bloom y Predatory Discipline nuevos, Ice Lance al 300% contra congelados, Ice Barrier con más daño y más. Ya están en las guías de cada clase.</p>'
            '</span></a>'
            '<a class="news-card" href="../a-medias/"><span><p class="eyebrow">BLIZZARD · 30 DE OCTUBRE</p>'
            '<h3>La beta en números: 8,8 millones de personajes</h3><p>9,9 millones de muertes en JcJ, 1,1 millones de muertes por caída, el Salón de los Feudales como mazmorra más mortal y Laderas de Trabalomas como la zona con más JcJ.</p>'
            '</span></a>'
            '<a class="news-card" href="../reserva-nombres/"><span><p class="eyebrow">RESERVA DE NOMBRES · TERMINADA EL 3 DE NOVIEMBRE</p>'
            '<h3>La reserva de nombres abrió con retraso</h3><p>Empezó el martes por la noche, más tarde de lo previsto. Por qué la Horda salía bloqueada en JcJ y qué significa que un nombre esté restringido.</p>'
            '</span></a>'
            '<a class="news-card" href="../novedades-29-octubre/"><span><p class="eyebrow">BLIZZARD · 29 DE OCTUBRE</p>'
            '<h3>Un parche grande cada 4 meses, y a dónde puede ir Forever</h3><p>Temporadas JcJ de 4 meses, visitas cortas a Rasganorte o Pandaria algún día (no pronto) y cómo funcionarán los servidores.</p>'
            '</span></a>'
            '<a class="news-card" href="../a-medias/"><span><p class="eyebrow">SIN NOTA OFICIAL · 28 DE OCTUBRE</p>'
            '<h3>Cambios sin anunciar: Lanza de Hielo con 8 s de reutilización y cazadores con menos poder de ataque</h3><p>Han aparecido en el juego sin notas de Blizzard: magos, cazadores y algunos objetos. Los tienes en «A medias» hasta que Blizzard los confirme.</p>'
            '</span></a>'
            '<a class="news-card" href="../legendaria-taldramir/"><span><p class="eyebrow">BLIZZARD · 4-5 DE NOVIEMBRE</p>'
            '<h3>Taldramir, la primera legendaria de Forever</h3><p>Un bastón a dos manos de aire druida, forjado en directo. Más insignias de Twitch y misión de Discord.</p>'
            '</span></a>'
            '<a class="news-card" href="../mando-forever/"><span><p class="eyebrow">BLIZZARD · 3 DE NOVIEMBRE</p>'
            '<h3>Cómo jugar a Forever con mando</h3><p>Controles, cuatro barras con los gatillos, tres juegos de barras y atajos. Función en beta: el chat sigue pidiendo teclado.</p>'
            '</span></a>'
            '<a class="news-card" href="../dia-1/"><span><p class="eyebrow">GUÍA · JUEVES 5 DE NOVIEMBRE</p>'
            '<h3>Día 1 en WoW Forever: qué hacer antes y en las primeras horas</h3><p>Instalación, Clásico o Mejorado, qué hacer desde el nivel 1, los errores típicos y todo lo nuevo que te vas a encontrar.</p>'
            '</span></a>'
            '<a class="news-card" href="../raciales-forever/"><span><p class="eyebrow">BLIZZARD · 26 DE OCTUBRE</p>'
            '<h3>Cambian las raciales a una semana del lanzamiento</h3><p>Humano, enano, orco, tauren, trol, no-muerto y célicos: qué gana y qué pierde cada raza en el repaso final de Blizzard.</p>'
            '</span></a>'
            '<a class="news-card" href="../a-medias/"><span class="badge-new">NUEVO</span><span><p class="eyebrow">PISTAS Y RUMORES · SIN CONFIRMAR</p>'
            '<h3>A medias: lo que aún no es seguro</h3><p>La puerta final de las Cavernas del Túmulo, el Núcleo de Magma renovado, dónde están los portales escondidos y más, separado de lo confirmado y con su etiqueta. Con lo que contó el pódcast oficial.</p>'
            '</span></a>'
            '<a class="news-card" href="../fin-beta/"><span><p class="eyebrow">BETA · TERMINADA EL 23 DE OCTUBRE</p>'
            '<h3>Fiesta de despedida de la beta: ataques y épicos en las dos facciones</h3><p>24 horas de evento en las zonas de inicio de la Alianza y de la Horda, con elementales en Ventormenta y botín del Núcleo de Magma. Más: reinos de Rol-JcJ y el podcast de fin de beta.</p>'
            '</span></a>'
            '<a class="news-card" href="../bandas-forever/"><span><p class="eyebrow">BLIZZARD · BANDAS · ABIERTAS DESDE EL 9 DE DICIEMBRE</p>'
            '<h3>Las bandas de Forever y cómo entrar en Onyxia</h3><p>Cavernas del Túmulo, Cima Hyjal y Onyxia: dónde están, para cuántos, sus jefes y la cadena del Drakefire Amulet de cada facción.</p>'
            '</span></a>'
            '<a class="news-card" href="../mazmorras-nuevas/"><span><p class="eyebrow">BLIZZARD · 20 DE OCTUBRE</p>'
            '<h3>Las 9 mazmorras nuevas de WoW Forever</h3><p>Del nivel 13 al 60: dónde está cada una y qué cuenta Blizzard. Más las novedades de la semana: mano dura con el oro comprado y el podcast de PvP.</p>'
            '</span></a>'
            '<a class="news-card" href="../reserva-nombres/"><span><p class="eyebrow">RESERVA DE NOMBRES · 27 OCT – 3 NOV · TERMINADA</p>'
            '<h3>Así fue la reserva de nombres de WoW Forever</h3><p>Nombre y apellido únicos en toda Europa, hasta tres personajes por cuenta, también en reinos de Rol-JcJ. Quién podía reservar y cómo se hacía.</p>'
            '</span></a>'
            '<a class="news-card" href="../beta-gratis/"><span><p class="eyebrow">PRUEBA DE ESTRÉS · TERMINADA EL 21 DE OCTUBRE</p>'
            '<h3>La prueba gratis de WoW Forever del miércoles 21</h3><p>Unas horas en los servidores del lanzamiento, sin suscripción; al acabar se borró todo. Cómo se entraba, paso a paso.</p>'
            '</span></a>'
            '<div class="divider" id="avisos"><h2>Avisos oficiales de Blizzard</h2></div>'
            '<p class="sub">Lo último que publica Blizzard en su foro sobre WoW Forever: mantenimientos, notas de parche y anuncios. Se actualiza solo; los mensajes van en inglés, tal cual los escribe Blizzard.</p>'
            '<div class="avisos" data-avisos data-n="6"><p class="fine">Cargando los avisos de Blizzard…</p></div>'
            '<div class="divider top-shorts"><h2>Últimos shorts</h2></div><div class="vgrid shorts">' + ''.join(vcard(v, 'short') for v in sorted(VIDEOS['short'], key=lambda v: v[1], reverse=True)[:3]) + '</div>'  # Van 15-10: 3 últimos shorts encima de los vídeos largos
            '<div class="divider"><h2>Empieza por aquí</h2></div>'
            f'<a class="featured" href="https://www.youtube.com/watch?v={feat[0]}" target="_blank" rel="noopener noreferrer"><span class="thumb"><img loading="lazy" src="https://i.ytimg.com/vi/{feat[0]}/hqdefault.jpg" alt=""><em>{feat[2]}</em></span>'
            f'<span><p class="eyebrow">PARA EMPEZAR</p><h3>{E(limpia(feat[3]))}</h3><p>Qué es WoW Forever y por qué está revolucionando el Classic. Si llegas nuevo, empieza por aquí.</p></span></a>'
            '<div class="divider"><h2>Noticias y guías</h2></div><div class="vgrid">' + ''.join(vcard(v, 'video') for v in VIDEOS['video']) + '</div>'
            '<div class="divider"><h2>Directos rumbo al torneo</h2></div><p class="sub">El Brujo «winner» preparando The Forever Open, sesión a sesión.</p><div class="vgrid">' + ''.join(vcard(v, 'live') for v in VIDEOS['live']) + '</div>'
            '<div class="divider"><h2>Shorts</h2></div><div class="vgrid shorts">' + ''.join(vcard(v, 'short') for v in VIDEOS['short']) + '</div>'
            f'<div class="actions" style="justify-content:center;margin:30px 0"><a class="btn yt" href="{YT_SUB}" target="_blank" rel="noopener noreferrer">Suscribirme al canal</a><a class="btn ghost" href="{YT}/videos" target="_blank" rel="noopener noreferrer">Todos sus vídeos</a></div>')
    page('noticias', 'Noticias de WoW Forever y torneo The Forever Open | Muchamiel',
         'Noticias y vídeos de WoW Forever de Muchamiel: avisos y arreglos de Blizzard desde el lanzamiento, clases, razas, profesiones, la beta y el torneo The Forever Open de 100.000 $ (17 y 18 de octubre).', body)
    # Sorteos
    body = ('<p class="eyebrow">SORTEOS EN MARCHA</p><h1>Sorteos de Muchamiel</h1>'
            '<p class="lead">Premios por apoyar al canal. Cada meta que se alcanza, se sortea. Así de sencillo.</p>' + roads() +
            '<div class="divider"><h2>Qué se sortea</h2></div><div class="cards3">'
            + ('<div class="prize"><span class="tag">META CONSEGUIDA</span><h3>1 año de WoW</h3><p>Su YouTube ya ha pasado de los <strong>90.000 suscriptores</strong>. Muchamiel anunciará en directo cuándo lo sortea.</p>' if STATS['yt_subs'] >= 90000 else '<div class="prize"><span class="tag">EN MARCHA</span><h3>1 año de WoW</h3><p>Al llegar a <strong>90.000 suscriptores en YouTube</strong>. Solo tienes que suscribirte.</p>')
            + f'<a class="btn yt" href="{YT_SUB}" target="_blank" rel="noopener noreferrer">Suscribirme</a></div>'
            '<div class="prize"><span class="tag">EN MARCHA</span><h3>PS5, Xbox o portátil</h3><p>Al llegar a <strong>100.000 suscriptores en YouTube</strong>: una PS5 Digital, una Xbox Series S o un portátil, a elegir por el ganador, con premios sorpresa por el camino. Se participa gratis en la página del sorteo.</p>'
            '<a class="btn yt" href="https://muchamielwow.github.io/marcas/sorteo/">Participar en el sorteo</a></div>'
            '<div class="prize"><span class="tag">EN MARCHA</span><h3>1 año de WoW</h3><p>Al llegar a <strong>2.000 subs en Twitch</strong>. Si tienes Amazon Prime, tu sub de Prime Gaming es gratis cada mes: úsala aquí.</p>'
            '<a class="btn tw" href="https://www.twitch.tv/subs/muchamiel" target="_blank" rel="noopener noreferrer">Suscribirme</a></div></div>'
            '<div class="divider"><h2>Sorteos en directo</h2></div>'
            '<p class="sub">Durante la beta ha regalado ediciones Epic de WoW Forever en directo. Los próximos se anuncian en el stream: activa las notificaciones para no perderte ninguno.</p>'
            '<div class="vgrid">' + vcard(VIDEOS['live'][5], 'live') + vcard(VIDEOS['live'][7], 'live') + '</div>'
            f'<div class="actions" style="margin:22px 0"><a class="btn tw" href="{TWITCH}" target="_blank" rel="noopener noreferrer">Seguir en Twitch</a><a class="btn kick" href="{KICK}" target="_blank" rel="noopener noreferrer">Seguir en Kick</a></div>'
            '<div class="divider"><h2>Apoyo directo</h2></div><div class="donate-box"><div><h3>Donar a Muchamiel</h3>'
            '<p>El mismo enlace de donaciones que tiene en su Twitch. Si no puedes suscribirte con tarjeta, dona 5 € y te regala la sub (palabra suya).</p></div>'
            f'<a class="btn donar" href="{DONAR}" target="_blank" rel="noopener noreferrer">Donar</a></div>'
            '<p class="fine">Las condiciones, fechas y ganadores de cada sorteo los anuncia Muchamiel en sus canales; esta página solo los recopila.</p>')
    page('sorteos', 'Sorteos de Muchamiel: WoW gratis, Road to 100K y Road to 2K subs',
         'Sorteos activos de Muchamiel: 1 año de WoW a los 90K suscriptores en YouTube, una PS5, una Xbox o un portátil a los 100K, y 1 año de WoW a los 2.000 subs de Twitch.', body)
    # Muchamiel
    bios = ''.join(f'<a class="bio" href="{u}" target="_blank" rel="noopener noreferrer"><strong>{E(n)}</strong><small>{E(c)}</small><q>{E(b)}</q></a>' for n, u, c, b in BIOS)
    bios += f'<a class="bio" href="{DISCORD}" target="_blank" rel="noopener noreferrer"><strong>Discord</strong><small>La comunidad</small><q>Únete al servidor para hablar de WoW, torneos y directos.</q></a>'
    bios += f'<a class="bio" href="{PATREON}" target="_blank" rel="noopener noreferrer"><strong>Patreon</strong><small>Apoyo mensual</small><q>Para quien quiera apoyar su contenido cada mes.</q></a>'
    bios += f'<a class="bio" href="{DONAR}" target="_blank" rel="noopener noreferrer"><strong>Donaciones</strong><small>StreamElements, como en su Twitch</small><q>Si no puedes suscribirte con tarjeta, dona 5 € y te regala la sub.</q></a>'
    bios += '<a class="bio" href="../colaboraciones/"><strong>Para marcas</strong><small>Colaboraciones y contacto</small><q>Con quién ha trabajado, sus números y cómo contactarle.</q></a>'
    body = ('<p class="eyebrow">EL STREAMER DETRÁS DE LA GUÍA</p>'
            f'<div class="about"><img class="avatar" src="{AVATAR}" alt="Muchamiel"><div><h1>Muchamiel</h1>'
            '<p class="lead">Streamer y creador de contenido de World of Warcraft: Hardcore, Classic, algo de Retail y, ahora, WoW Forever. En directo todos los días en Twitch y Kick.</p>'
            f'<div class="actions"><a class="btn tw" href="{TWITCH}" target="_blank" rel="noopener noreferrer">Twitch · <span data-twitch-followers>{miles(STATS["tw_followers"])}</span> seguidores</a>'
            f'<a class="btn yt" href="{YT_SUB}" target="_blank" rel="noopener noreferrer">YouTube · 79,1 K suscriptores</a>'
            f'<a class="btn kick" href="{KICK}" target="_blank" rel="noopener noreferrer">Kick · <span data-kick-followers>{miles(STATS["kick_followers"])}</span> seguidores</a></div></div></div>'  # Van 16-10: seguidores de Kick y sin «Donar» aquí
            '<div class="divider"><h2>La versión oficial (más o menos)</h2></div>'
            '<p>Muchamiel lleva subiendo vídeos de WoW desde 2016 y ya suma más de <strong>73 millones de visualizaciones</strong>, que se dice pronto y se farmea despacio.</p>'  # Van 16-10: fuera lo del «brujo más malo de España» (no es verdad)
            '<p>Si no está jugando un torneo, está retransmitiendo uno: Go Again, la TBC League, Bronzebeard… y ahora <strong>The Forever Open</strong>, con 100.000 $ en juego. '
            'Su método de entrenamiento es científico: duelos a CD, BiS completo y horas de directo hasta que la rotación sale sola.</p>'
            '<p>Su filosofía cabe en un tuit (literalmente, es su bio de X): <em>«Que la suerte me pille trabajando. El clavo no va a entrar dándole flojo. OSS»</em>.</p>'
            '<div class="divider"><h2>Con sus propias palabras</h2></div><p class="sub">Lo que pone Muchamiel en cada una de sus redes.</p><div class="bios">' + bios + '</div>'
            '<div class="divider"><h2>Échale una mano</h2></div>' + roads())
    page('muchamiel', 'Quién es Muchamiel: streamer de WoW Classic y WoW Forever',
         'Muchamiel, streamer de World of Warcraft en Twitch, Kick y YouTube: de The Forever Open a WoW Forever. Sus redes, sus descripciones y cómo apoyarle.', body)
    # Clases
    body = ('<p class="eyebrow">LAS NUEVE CLASES</p><h1>Clases</h1>'
            '<p class="lead">Elige tu clase: guía completa para subir del 1 al 60 con los talentos punto a punto, cómo se juega, nivel 60, JcJ y macros listas para copiar. '
            '¿No sabes cuál? Mira <a href="../elegir-clase/">qué clase elegir</a>.</p>' + clases_grid(base) +
            '<div class="tiles" style="margin-top:24px"><a class="tile" href="../razas/"><strong>Razas</strong><span>Raciales de cada raza con su macro.</span></a>'
            '<a class="tile" href="../calculadora/"><strong>Calculadora</strong><span>Prueba tu reparto de talentos.</span></a>'
            '<a class="tile" href="../comunes/"><strong>Guía de macros</strong><span>Cómo funcionan y cuáles valen para todas.</span></a></div>')  # Van 16-10: fuera «El brujo de Muchamiel"
    page('clases', 'Clases de WoW Forever: guías completas de las nueve clases | Muchamiel',
         'Guías completas de las nueve clases de WoW Forever: Guerrero, Paladín, Cazador, Pícaro, Sacerdote, Chamán, Mago, Brujo y Druida, del 1 al 60.', body)
    # Torneo
    chips =''.join(f'<a class="class-chip" href="../{slug}/"><img src="../assets/{slug}.jpg" alt="">{E(name)}</a>' for slug, name, *_ in classes)
    body = ('<p class="eyebrow">THE FOREVER OPEN</p><h1>The Forever Open</h1>'
            '<p class="lead">El torneo 1v1 de duelos a nivel 30 de la beta de WoW Forever. Aquí tienes premios, fechas y cómo seguir a Muchamiel; las reglas, siempre en la web oficial.</p>'
            + tfo(base, page=True) +
            '<div class="divider"><h2>Prepárate</h2></div><div class="prepare"><ol>'
            '<li>Carga tus 26 puntos exactos en el árbol del cliente y comprueba que tienes las habilidades aprendidas.</li>'
            '<li>Prueba cada macro en el juego: foco, ratón, modificadores y enfriamientos.</li>'
            '<li>Juega varias rondas contra cada clase con equipo y consumibles parecidos a los del torneo.</li>'
            '<li>Apunta por qué pierdes (burst, control, maná, interrupciones o falta de daño) y ajusta la build.</li>'
            f'<li>Antes de competir, vuelve a leer el <a href="{TFO_RULES}" target="_blank" rel="noopener noreferrer">reglamento oficial</a>: cambia a menudo.</li></ol></div>'
            '<div class="divider"><h2>La guía de tu clase</h2></div><p class="sub">Builds de 26 puntos, macros y duelos contra las nueve clases.</p>'
            f'<div class="quick class-chips">{chips}</div>'
            '<div class="divider"><h2>Muchamiel preparando el torneo</h2></div><div class="vgrid">' + ''.join(vcard(v, 'live') for v in VIDEOS['live'][:3]) + '</div>'
            '<div class="actions" style="justify-content:center;margin:22px 0"><a class="btn ghost" href="../noticias/">Más vídeos y noticias</a></div>')
    page('torneo', 'The Forever Open 1v1 Tournament: premios, fechas y directo | Muchamiel',
         'The Forever Open, el torneo 1v1 de WoW Forever con 100.000 $ en premios, 17 y 18 de octubre. Sigue a Muchamiel en directo y consulta el reglamento oficial.', body)
    # Addons (su vídeo del top 10, patrocinado por Overgear)
    vid = VIDEOS['video'][0]
    cards = ''.join(
        f'<article class="addon"><span class="rank">{n}</span><img src="{ZAML}{icon}.jpg" alt=""><div><p class="eyebrow">{E(cat)}</p><h3>{E(name)}</h3>'
        f'<p>{E(what)}</p><q>{E(says)}</q><a class="btn ghost" href="https://www.curseforge.com/wow/addons/{slug}" target="_blank" rel="noopener noreferrer">Descargar en CurseForge</a></div></article>'
        for n, (name, slug, icon, cat, what, says) in enumerate(ADDONS, 1))
    body = ('<p class="eyebrow">WOW FOREVER · INTERFAZ</p><h1>Addons</h1>'
            '<p class="lead">Los 10 addons que Muchamiel recomienda para WoW Forever: nada de los tres típicos de siempre, sino addons nuevos, muchos hechos para Forever. '
            'Todos están en CurseForge con versión para WoW Forever.</p>'
            f'<a class="featured" href="https://www.youtube.com/watch?v={vid[0]}" target="_blank" rel="noopener noreferrer"><span class="thumb"><img loading="lazy" src="https://i.ytimg.com/vi/{vid[0]}/hqdefault.jpg" alt=""><em>{vid[2]}</em></span>'
            f'<span><p class="eyebrow">EL VÍDEO</p><h3>{E(limpia(vid[3]))}</h3><p>Muchamiel los enseña uno a uno dentro del juego. Aquí tienes la lista con los enlaces.</p></span></a>'
            '<div class="sponsor-box"><div><p class="eyebrow">PATROCINA EL VÍDEO</p><h3>Overgear</h3>'
            '<p>Coaching de WoW (Classic, Forever y Retail), PvE y PvP: aprendes builds, talentos y a jugar mejor sin dar tu cuenta a nadie. '
            'Con el código <b>MUCHAMIEL10</b> tienes un 10 % de descuento.</p></div>'
            f'<a class="btn gold" href="{OVERGEAR}" target="_blank" rel="sponsored noopener noreferrer">Ir a Overgear</a></div>'
            '<div class="divider"><h2>Ya vienen de serie</h2></div><div class="tiles">'
            '<div class="tile"><strong>Barras de acción</strong><span>Escape → Modo edición: mueves y ajustas las barras como con Bartender.</span></div>'
            '<div class="tile"><strong>Medidor de daño</strong><span>El cliente ya trae su medidor, como un Details básico.</span></div>'
            '<div class="tile"><strong>Misiones en el mapa</strong><span>Activa los objetivos de misión en el mapa y tienes lo esencial de Questie.</span></div></div>'
            '<p class="fine">Si prefieres los de toda la vida (Bartender, Details, Questie), puedes seguir instalándolos.</p>'
            f'<div class="divider"><h2>El top 10 de Muchamiel</h2></div><div class="addons">{cards}</div>'
            '<div class="divider"><h2>Cómo instalarlos</h2></div><div class="prepare"><ol>'
            '<li>Con la app de CurseForge: elige WoW Forever, busca el addon e instálalo. Se actualizan solos.</li>'
            '<li>A mano: descarga el .zip de la versión <strong>Forever</strong> y descomprímelo en la carpeta <code>Interface\\AddOns</code> de tu WoW Forever.</li>'
            '<li>En el juego, abre la lista de addons en la pantalla de personajes. Si alguno sale como desactualizado, marca «Cargar addons desactualizados».</li>'
            '<li>¿Te falta alguno? Muchamiel pide que dejéis vuestros favoritos en los comentarios del vídeo.</li></ol></div>')
    page('addons', 'Los 10 mejores addons para WoW Forever | Muchamiel',
         'Los 10 addons que recomienda Muchamiel para WoW Forever: Talents Forever, GearQuest, Attune, DungeonJournal, EllesmereUI, SkillUp y más, con enlace a CurseForge.', body)
    # Colaboraciones (para marcas)
    activos = ''.join(f'<a class="code" href="{u}" target="_blank" rel="sponsored noopener noreferrer"><strong>{E(n)}</strong><small>{E(cat)}</small>'
                      + (f'<span>Código <b>{E(c)}</b>' + (f' · {E(d)}' if d else '') + '</span>' if c else '<span>Enlace de afiliado</span>') + '</a>'
                      for n, cat, _, _, u, c, d, act in BRANDS if act)
    marcas = ''.join(f'<div class="brand"><strong>{E(n)}</strong><small>{E(cat)}</small><span>{E(tipo)} · {E(y)}</span></div>' for n, cat, y, tipo, *_ in BRANDS)
    stats = ''.join(f'<div><b>{v}</b><span>{E(k)}</span></div>' for v, k in MEDIA)
    body = ('<p class="eyebrow">PARA MARCAS</p><h1>Colaboraciones</h1>'
            '<p class="lead">Muchamiel crea contenido de World of Warcraft para una comunidad hispanohablante que le ve a diario en directo y en YouTube. '
            'Si tu marca quiere llegar a ellos, aquí tienes sus números, con quién ha trabajado ya y cómo contactar.</p>'
            '<div class="actions" style="justify-content:center"><a class="btn gold" href="#contacto">Cómo contactar</a></div>'
            f'<div class="divider"><h2>Sus números</h2></div><div class="media-stats">{stats}</div><p class="fine">Cifras públicas del {FECHA_DATOS}.</p>'
            '<div class="divider"><h2>Marcas con las que ha trabajado</h2></div><p class="sub">Han aparecido en su canal con código, enlace o vídeo patrocinado.</p>'
            f'<div class="brands">{marcas}</div>'
            '<div class="divider"><h2>Formatos</h2></div><div class="tiles">'
            '<div class="tile"><strong>Mención en directo</strong><span>Twitch y Kick, todos los días, con enlace en el chat.</span></div>'
            '<div class="tile"><strong>Código y enlace</strong><span>En la descripción de sus vídeos y en los paneles de sus canales.</span></div>'
            '<div class="tile"><strong>Vídeo patrocinado</strong><span>Integración en vídeos de YouTube, como su colaboración con Planeta DeAgostini.</span></div>'
            '<div class="tile"><strong>Sorteos y eventos</strong><span>Sorteos con la comunidad y torneos como la TBC League.</span></div></div>'
            '<div class="divider"><h2>Códigos para la comunidad</h2></div><p class="sub">Los que usa en sus últimos vídeos. Comprueba en la web de cada marca que sigan vigentes.</p>'
            f'<div class="codes">{activos}</div>'
            '<div class="divider" id="contacto"><h2>Cómo contactar</h2></div>'
            '<p class="sub">Lo más rápido es un mensaje privado en cualquiera de sus redes. Si prefieres el correo, pulsa «Correo» y te lo enseñamos.</p>'
            + socials_row(correo=True) +
            '<div class="divider"><h2>Apoyo directo</h2></div><div class="tiles">'
            f'<a class="tile" href="{PATREON}" target="_blank" rel="noopener noreferrer"><strong>Patreon</strong><span>Apoya su contenido cada mes.</span></a>'
            f'<a class="tile" href="{DONAR}" target="_blank" rel="noopener noreferrer"><strong>Donar</strong><span>El enlace de donaciones de su Twitch (StreamElements).</span></a>'
            '<a class="tile" href="https://www.twitch.tv/subs/muchamiel" target="_blank" rel="noopener noreferrer"><strong>Sub en Twitch</strong><span>Con Prime Gaming es gratis cada mes.</span></a>'
            f'<a class="tile" href="{DISCORD_CREADORES}" target="_blank" rel="noopener noreferrer"><strong>¿Quieres crear contenido?</strong><span>«¿Quieres vivir de crear contenido de videojuegos? Háblame por Discord.»</span></a></div>')
    page('colaboraciones', 'Colaboraciones y patrocinios de Muchamiel: marcas y contacto',
         'Marcas que han trabajado con Muchamiel (LagZapper, Instant Gaming, Knoweats, Planeta DeAgostini…), sus números en Twitch, YouTube y Kick y su contacto para marcas.', body)
    # Juegos de WoW en el navegador (Van, 30-10-2026): lo que se juega en los directos, para todos.
    def jg(nombre, url, que, extra=''):
        return (f'<a class="tile" href="{url}" target="_blank" rel="noopener noreferrer"><strong>{E(nombre)}</strong>'
                f'<span>{que}</span>' + (f'<span class="fine">{extra}</span>' if extra else '') + '</a>')
    body = ('<section class="hero"><p class="eyebrow">MATA LA ESPERA</p><h1>Juegos de WoW en el navegador</h1>'
            '<p class="lead">Gratis, sin instalar nada y hechos por fans. Para practicar tu clase, retar al chat o pasar el rato mientras llega Forever.</p></section>'
            '<div class="divider"><h2>Para jugar</h2></div><div class="tiles">'
            + jg('Arena of Champions', 'https://arenaofchampions.live/',
                 'Arenas de WoW con gráficos de Warcraft 3. Eliges una de las 9 clases clásicas y peleas en arena, ideal para practicar el JcJ de la clase que vas a llevar.',
                 'Se juega como invitado, sin cuenta. Web oficial: arenaofchampions.live (las demás son guías de fans).')
            + jg('Azeroth Survivors', 'https://wow.aethus.pl',
                 'Al estilo de Vampire Survivors en el WoW clásico: eliges clase, los ataques salen solos, subes de nivel y cada pocos minutos aparece un jefe.',
                 'Sin cuenta. Usa solo wow.aethus.pl: hay copias con anuncios.')
            + jg('WoWdle', 'https://www.wowdle.app/',
                 'El Wordle de WoW: cada día, adivinar un personaje, una zona o una imagen con pistas.')
            + jg('WoW Guesser', 'https://wowguesser.com/es',
                 'Adivina la clase de una habilidad por su icono o la zona por una captura, como GeoGuessr. Muy bueno para repasar el mapa.')
            + '</div><div class="divider"><h2>Para probar tu clase de Forever</h2></div><div class="tiles">'
            + jg('Forever Practice Yard', 'https://argorlant.github.io/forever-practice-yard/',
                 'Un muñeco de entrenamiento para practicar la rotación de las 9 clases de Forever.',
                 'No da el daño exacto: es para aprender las teclas.')
            + jg('Forever Sims', 'https://foreversims.com/',
                 'Simulador de daño, tanque y sanación de Forever para todas las clases.')
            + jg('Forever Sixty', 'https://foreversixty.gg/sim',
                 'Otro simulador: pegas tu build y te da el daño. Sirve para comparar con Forever Sims.')
            + '</div><p class="fine">Ninguno es de Blizzard ni de Muchamiel: los hacen fans. Nunca pongas tu cuenta de Battle.net en ninguno. '
            'Los simuladores usan datos de la beta y pueden cambiar con el lanzamiento. Comprobados el 30 de octubre de 2026.</p>'
            '<p class="fine">¿Conoces otro que merezca estar aquí? Díselo a Muchamiel en el chat o en el Discord.</p>')
    page('juegos', 'Juegos de WoW gratis en el navegador: arenas, Survivors y simuladores de Forever | Muchamiel',
         'Juegos de WoW gratis en el navegador para matar la espera de Forever: Arena of Champions (arenas con las 9 clases), Azeroth Survivors, WoWdle, WoW Guesser y simuladores de Forever.', body)
    # 404
    tpl = (dist / 'comunes' / 'index.html').read_text(encoding='utf-8')
    head = re.sub(r'<title>.*?</title>', '<title>Página no encontrada · WoW Forever</title>', tpl[:tpl.index('<body')], count=1, flags=re.S)
    head = head.replace('<meta name="description"', '<meta name="robots" content="noindex"><meta name="description"', 1)
    head = re.sub(r'(<meta name="description" content=")[^"]*', r'\1La página que buscas no existe. Vuelve a la guía de WoW Forever de la comunidad de Muchamiel.', head, count=1)  # Van 30-10: sin nivel 30
    (dist / '404.html').write_text(head.replace('href="../', 'href="/').replace('src="../', 'src="/') +
                                   '<body><header></header><main><section class="hero"><p class="eyebrow">ERROR 404</p><h1>Te has perdido en Azeroth</h1>'
                                   '<p class="lead">Esta página no existe (o se la ha llevado un pícaro en sigilo).</p><div class="actions"><a class="btn gold" href="/">Volver al inicio</a></div></section></main></body></html>',
                                   encoding='utf-8')


ZAML = 'https://wow.zamimg.com/images/wow/icons/large/'
APARTADOS = [
    ('lanzamiento/', ZAML + 'inv_misc_tournaments_banner_human.jpg', 'WoW Forever: el lanzamiento', 'Salió el 4 de noviembre con nivel 60: fechas, builds, mazmorras y Legacy.'),
    ('clases/', 'assets/warlock.jpg', 'Clases', 'Las nueve clases: del 1 al 60, cómo se juega, nivel 60 y macros.'),
    ('razas/', 'assets/race_orc_male.jpg', 'Razas', 'Alianza y Horda: raciales de cada raza con su macro.'),
    ('calculadora/', ZAML + 'inv_misc_book_11.jpg', 'Calculadora', 'Talentos del nivel 10 al 60 con Legacy. Comparte tu build.'),
    ('comunes/', ZAML + 'inv_inscription_scroll.jpg', 'Guía de macros', 'Por qué usarlas, cómo crearlas y las comunes a todas las clases.'),
    ('addons/', ZAML + 'trade_engineering.jpg', 'Addons', 'El top 10 de Muchamiel para WoW Forever, con enlace de descarga.'),
    ('noticias/', ZAML + 'inv_scroll_03.jpg', 'Noticias', 'Los vídeos de Muchamiel sobre WoW Forever, con miniaturas.'),
    ('sorteos/', ZAML + 'inv_misc_gift_05.jpg', 'Sorteos', 'WoW gratis: Road to 100K en YouTube y Road to 2K subs en Twitch.'),
    ('muchamiel/', AVATAR, 'Muchamiel', 'El streamer detrás de la guía: sus redes, su lema y cómo apoyarle.'),
    ('cambios/', ZAML + 'inv_misc_note_06.jpg', 'Cambios de la beta', 'Nerfs y mejoras de cada parche, por clase y en castellano.'),
    ('juegos/', ZAML + 'inv_misc_dice_01.jpg', 'Juegos', 'Juegos de WoW gratis en el navegador: arenas, Survivors y simuladores.'),
    ('colaboraciones/', ZAML + 'inv_misc_coin_01.jpg', 'Patrocinadores', 'Las marcas que colaboran con Muchamiel, sus números y contacto.'),
]


def clases_grid(base):
    return '<div class="classes">' + ''.join(
        f'<a class="class-card" style="--class-color:{color}" href="{base}{slug}/"><img class="class-icon" src="{base}assets/{slug}.jpg" alt="">'
        f'<span class="number">{cls}</span><h3>{E(name)}</h3><p>{E(tag)}</p><span class="enter">Builds · Macros · Estrategias</span></a>'
        for slug, name, cls, color, tag in classes) + '</div>'



# Carrusel de la portada (Van, 16-10): lo más importante sin bajar. carrusel.js lo mueve y quita lo caducado (data-hasta).
def carrusel(latest):
    v = latest[0]
    hoy = __import__('datetime').date.today().isoformat()  # 28-11: las caducadas ya no se escriben (antes solo las quitaba carrusel.js y seguían en el HTML)
    slide = lambda href, fondo, hasta, ojo, titulo, txt, boton, extra='', ext=False: '' if hasta and hasta <= hoy else (
        f'<a class="car-slide {fondo}" href="{href}"' + (f' data-hasta="{hasta}"' if hasta else '') + extra
        + (' target="_blank" rel="noopener noreferrer"' if ext else '') + f'><div class="car-txt"><p class="eyebrow">{ojo}</p><h2 data-car-titulo>{titulo}</h2>'
        f'<p data-car-txt>{txt}</p></div></a>')  # Van 16-10: sin botón, se pulsa la diapositiva entera
    slides = [
        slide('lanzamiento/', 'cs-blizz', '2026-11-05', 'BLIZZARD · MIÉRCOLES 4 DE NOVIEMBRE', 'Mantenimiento largo antes de abrir',
              'Blizzard cierra los servidores unas horas antes del lanzamiento. Según la hora que circula, desde las 19:00 del día 4 hasta las 00:00 del 5 (hora peninsular), sin confirmar aún.', 'Ver el lanzamiento'),
        slide('mazmorras/', 'cs-halloween', '2026-11-01', 'HALLOWEEN · 31 DE OCTUBRE', 'Las mazmorras más siniestras de Forever',
              'Scholomance, Stratholme, el Castillo de Colmillo Oscuro y el Monasterio Escarlata: dónde están, a qué nivel y qué te espera dentro. Feliz Halloween.', 'Ver las mazmorras'),
        slide('novedades-29-octubre/', 'cs-alianza', '2026-11-12', 'BLIZZARD · 29 DE OCTUBRE', 'Un parche grande cada 4 meses',
              'Lo que ha contado Blizzard del futuro de Forever y de sus servidores.', 'Leer'),
        slide('cambios/', 'cs-blizz', '2026-11-12', 'BLIZZARD · NOTA OFICIAL · 2 DE NOVIEMBRE', 'Blizzard cambia las nueve clases',
              'Más daño para todas las clases y más vida para los enemigos de nivel alto. Shank para el pícaro, adiós a Lava Burst y a Salvation, y mucha más amenaza para tanques. Todo en castellano.', 'Ver los cambios'),
        slide('legendaria-taldramir/', 'cs-blizz', '2026-11-12', 'BLIZZARD · 5 DE NOVIEMBRE', 'Taldramir, la primera legendaria',
              'Un bastón a dos manos de aire druida, forjado en directo por Blizzard.', 'Leer'),
        slide('avisos-lanzamiento/', 'cs-blizz', '2026-11-12', 'BLIZZARD · 5 DE NOVIEMBRE', 'Avisos del día del lanzamiento',
              'Portales por barcos y zepelines rotos, zonas vacías y juguete de Twitch.', 'Leer'),
        slide('mando-forever/', 'cs-blizz', '2026-11-12', 'BLIZZARD · 3 DE NOVIEMBRE', 'Juega a Forever con mando',
              'Controles, barras con los gatillos y atajos. Función en beta.', 'Ver los controles'),
        slide('dia-1/', 'cs-alianza', '2026-11-12', 'GUÍA · JUEVES 5 DE NOVIEMBRE', 'Día 1 en WoW Forever',
              'Qué dejar listo antes, Clásico o Mejorado y qué hacer en las primeras horas.', 'Ver la guía'),
        slide('reserva-nombres/', 'cs-alianza', '2026-11-04', 'RESERVA DE NOMBRES · HASTA EL 3 DE NOVIEMBRE', 'La reserva de nombres ya funciona',
              'Abrió con retraso el martes. Si la Horda te sale bloqueada o el nombre restringido, aquí te explicamos por qué.', 'Ver la reserva'),
        slide('raciales-forever/', 'cs-blizz', '2026-11-05', 'BLIZZARD · 26 DE OCTUBRE', 'Cambian las raciales',
              'Repaso final antes del lanzamiento: siete razas cambian, raza a raza.', 'Ver los cambios'),
        slide('fin-beta/', 'cs-alianza', '2026-10-24', 'FIN DE LA BETA · HASTA EL VIERNES 23 · 19:00', 'Ataques y épicos en las dos facciones',
              'Blizzard despide la beta con 24 horas de evento en las zonas de inicio de la Alianza y de la Horda, con botín del Núcleo de Magma. Última ocasión de entrar.', 'Qué hay'),
        slide('bandas-forever/', 'cs-blizz', '2026-12-10', 'BANDAS · 9 DE DICIEMBRE', 'Cómo entrar en Onyxia',
              'Las tres primeras bandas de Forever y la cadena del Drakefire Amulet, paso a paso para cada facción.', 'Ver las bandas'),
        slide('beta-gratis/', 'cs-horda', '2026-10-22', 'MIÉRCOLES 21 DE OCTUBRE · 19:00 · GRATIS', '¿Quieres jugar conmigo en la beta?',
              'WoW Forever se abre gratis unas horas para todo el mundo, sin suscripción. Déjala preinstalada y nos vemos dentro.', 'Cómo descargarla'),
        # Van 16-10: el último parche de la beta, a Cambios (hasta que acabe la beta).
        slide('cambios/', 'cs-blizz', '2026-10-22', 'NUEVO PARCHE DE LA BETA · 15 DE OCTUBRE', 'Raciales rehechas, varitas quietas y talentos nuevos',
              'Cambian las raciales de casi todas las razas, las varitas piden estar quieto y llegan Frost Blast, Arcane Wrath y Elemental Mastery. Todo por clase y en castellano.', 'Ver los cambios'),
        slide('reserva-nombres/', 'cs-alianza', '2026-11-04', 'RESERVA DE NOMBRES · 27 OCT – 3 NOV', 'Reserva el nombre de tu personaje',
              'Nombre y apellido únicos en toda Europa, hasta tres personajes por cuenta, una semana antes del lanzamiento.', 'Cómo reservar mi nombre'),
        slide('noticias/#avisos', 'cs-blizz', None, 'ÚLTIMO AVISO DE BLIZZARD', 'Avisos oficiales de Blizzard',
              'Mantenimientos, notas de parche y anuncios de WoW Forever, al momento.', 'Ver los avisos', ' data-aviso-car'),
        slide(f'https://www.youtube.com/watch?v={v[0]}', 'cs-video', None, 'ÚLTIMO VÍDEO DEL CANAL', E(limpia(v[3])),
              'Míralo en YouTube y suscríbete para no perderte ninguno.', 'Ver el vídeo',
              f' style="background-image:linear-gradient(rgba(6,8,14,.84),rgba(6,8,14,.9)),url(https://i.ytimg.com/vi/{v[0]}/maxresdefault.jpg)"', True),
        slide('comunes/', 'cs-web', None, 'NOVEDADES DE LA WEB', 'Macros por clase y calculadora de talentos',
              'Copia las macros de tu clase con un clic y planifica tu build del 10 al 60 con el Legado.', 'Ver las macros'),
    ]
    return ('<section class="car" data-car aria-roledescription="carrusel" aria-label="Lo más nuevo">'
            '<div class="car-vista"><div class="car-pista">' + ''.join(slides) + '</div></div>'
            '<button type="button" class="car-flecha prev" aria-label="Anterior">‹</button><button type="button" class="car-flecha next" aria-label="Siguiente">›</button>'
            '<div class="car-puntos"></div></section>')

def home(s):
    """Inicio: saludo, todos los apartados arriba, el torneo y lo último. El contenido vive en su página."""
    a, b = s.index('<main>') + len('<main>'), s.index('<footer')
    banner = f'<a class="live-banner" href="{TWITCH}" target="_blank" rel="noopener noreferrer"><b>MUCHAMIEL EN DIRECTO</b><span class="t">Entra a verlo en Twitch</span><span class="go"></span></a>'
    # Saludo en boca de Muchamiel: «¡Qué pasa, pililas!» lo propuso Van; «mil gracias por…» es la frase de sus bios.
    hero = ('<section class="hero"><p class="eyebrow">GUÍAS · NOTICIAS · DIRECTOS</p><h1>WoW Forever</h1><p class="greet">¡Qué pasa, pililas!</p>'
            '<p class="lead">Vengáis de Twitch, de YouTube o de Kick, bienvenidos a mi web de WoW Forever: '
            'builds, macros y duelos para las nueve clases, guías para subir del 1 al 60 y las noticias del juego, al día desde el lanzamiento del 4 de noviembre. Mil gracias por estar aquí. ¿Por dónde empezamos?</p>'
            f'<p class="firma"><img src="{AVATAR}" alt="">Muchamiel</p></section>')
    cards = '<nav class="apartados" id="apartados" aria-label="Apartados de la web">' + ''.join(
        f'<a class="apartado" href="{href}"><img src="{img}" alt=""><span><strong>{E(t)}</strong><small>{E(d)}</small></span></a>' for href, img, t, d in APARTADOS) + '</nav>'
    latest = sorted(VIDEOS['video'] + VIDEOS['live'], key=lambda v: v[1], reverse=True)[:4]
    kinds = {v[0]: k for k, vs in VIDEOS.items() for v in vs}
    news = ('<div class="divider"><h2>Lo último</h2></div><div class="vgrid">' + ''.join(vcard(v, kinds[v[0]]) for v in latest) +
            '</div><div class="actions" style="justify-content:center;margin-top:18px"><a class="btn ghost" href="noticias/">Ver todas las noticias</a></div>')
    beta = ('<section class="beta-cta home" id="beta-gratis"><div>'
            '<p class="eyebrow">MIÉRCOLES 21 DE OCTUBRE · 19:00 · GRATIS PARA TODO EL MUNDO</p><h2>¿Quieres jugar conmigo en la beta?</h2>'
            '<p>El miércoles 21 a las 19:00* WoW Forever se abre gratis unas horas para todos, aunque no tengáis suscripción. Dejadla preinstalada ya y nos vemos dentro. <span class="latam">* México: 15:00 · Chile y Argentina: 18:00.</span></p>'
            '<ol class="mini-pasos"><li>Cuenta de Battle.net gratis</li><li>App de Battle.net → World of Warcraft</li>'
            '<li>Versión «WoW: Forever – Prueba de estrés» → Preinstalar</li></ol>'
            f'<div class="actions"><a class="btn gold" href="beta-gratis/">Cómo descargarla paso a paso</a>'
            f'<a class="btn ghost" href="{BNET_APP}" target="_blank" rel="noopener noreferrer">Descargar Battle.net</a></div></div></section>')
    # Van 15-10: aviso de la reserva de nombres también en la portada, bajo el de la beta gratis.
    reserva = ('<a class="news-card home-reserva" href="reserva-nombres/"><span class="badge-new">27 OCT – 3 NOV</span><span><p class="eyebrow">RESERVA DE NOMBRES</p>'
               '<h3>Reserva el nombre de tu personaje</h3><p>Nombre y apellido únicos en toda Europa y hasta tres personajes por cuenta, una semana antes del lanzamiento. Te contamos quién puede y cómo hacerlo.</p>'
               '</span></a>')
    # Van 16-10: los últimos avisos de Blizzard sobre Forever, también en la portada (avisos.js + datos/avisos-blizzard.json).
    avisos = ('<div class="divider"><h2>Últimos avisos de Blizzard</h2></div><div class="avisos" data-avisos data-n="3"><p class="fine">Cargando los avisos de Blizzard…</p></div>'
              '<div class="actions" style="justify-content:center;margin-bottom:10px"><a class="btn ghost" href="noticias/#avisos">Ver todos los avisos</a></div>')
    # Van 16-10: la beta y la reserva pasan al carrusel, lo primero de la portada.
    import forever_portal  # Van 16-10: el lanzamiento, tras el saludo (a prueba: «a ver si me gusta»)
    # Van 16-10: «Empieza aquí» (plan de crecimiento): el camino del que llega nuevo, en 6 pasos.
    pasos = [('clases/', '1 · Elige tu clase', 'Las 9 clases, qué hace cada una y su guía.'),
             ('razas/', '2 · Elige tu raza', 'Alianza u Horda, y las raciales de cada una.'),
             ('calculadora/', '3 · Planifica tus talentos', 'La calculadora del 10 al 60 con Legado.'),
             ('comunes/', '4 · Copia tus macros', 'Todas, por clase, con botón de copiar.'),
             ('addons/', '5 · Instala los addons', 'Los imprescindibles y los de PvP.'),
             ('subir-nivel/', '6 · Sube del 1 al 60', 'Zonas, consejos y mazmorras por nivel.')]
    empieza = ('<section class="empieza" id="empieza"><div class="divider"><h2>¿Nuevo en WoW Forever? Empieza aquí</h2></div><div class="tiles">'
               + ''.join(f'<a class="tile" href="{h}"><strong>{E(t)}</strong><span>{E(d)}</span></a>' for h, t, d in pasos) + '</div></section>')
    return s[:a] + carrusel(latest) + hero + empieza + forever_portal.lanzamiento_inicio() + avisos + cards + news + s[b:]  # Van 30-10: fuera el bloque del torneo (nivel 30, ya pasó)

SEO = {
    '': ('WoW Forever: guías, builds, noticias y lanzamiento | Muchamiel', 'La web de WoW Forever de Muchamiel: lanzamiento del 4 de noviembre, builds de nivel 60, subir de nivel, mazmorras, guías de las nueve clases, macros y noticias.'),
    'calculadora': ('Calculadora de talentos WoW Forever (nivel 10–60 + Legacy) | Muchamiel', 'Calculadora de talentos de WoW Forever para las nueve clases, del nivel 10 al 60 y con Legacy de 0 a 5 puntos. Comparte tu build con un enlace.'),
    'comunes': ('Macros de WoW Forever por clase, comunes y raciales | Muchamiel', 'Todas las macros de WoW Forever: elige tu clase, copia las comunes a todas las clases y las raciales de Horda y Alianza, y aprende a crearlas.'),
    'clases': ('Clases de WoW Forever: guías completas de las nueve clases | Muchamiel', 'Guías completas de las nueve clases de WoW Forever: subir del 1 al 60 con talentos punto a punto, cómo se juega, nivel 60, JcJ y macros.'),
    'razas': ('Razas de WoW Forever: raciales de Alianza y Horda | Muchamiel', 'Todas las razas de WoW Forever, Alianza y Horda, con sus raciales, macros y las clases que pueden jugar.'),
}
for slug, name, cls, color, tagline in classes:
    SEO[slug] = (f'Guía de {name} en WoW Forever: subir del 1 al 60, talentos y nivel 60 | Muchamiel',  # Van 30-10: guía completa
                 f'Guía completa de {name} ({cls}) en WoW Forever: talentos punto a punto para subir del 1 al 60, habilidades por nivel, rotación, razas, nivel 60, JcJ y macros. {tagline}.')


def seo(s, file):
    rel = file.relative_to(dist)
    path = '' if rel.parts[0] == 'index.html' else '/'.join(rel.parts[:-1]) + '/'
    section = rel.parts[0] if len(rel.parts) > 1 else ''
    if rel.name == '404.html':
        return s
    title = desc = None
    if path in ('', 'calculadora/', 'comunes/', 'razas/') or (section in SEO and len(rel.parts) == 2):
        title, desc = SEO[path.rstrip('/') if path else '']
    elif section == 'razas':
        race = of.RACES[rel.parts[1]]
        es = of.RACE_ES[race['race']]
        label = race['race'] if es in race['race'] else f'{race["race"]} ({es})'
        title = f'{label} en WoW Forever: raciales y macros | Muchamiel'
        desc = f'Raciales de {race["race"]} en WoW Forever con su macro: ' + ', '.join(a[0] for a in race['abilities']) + '. Clases: ' + ', '.join(race['classes']) + '.'
    if title:
        s = re.sub(r'<title>.*?</title>', '<title>' + E(title) + '</title>', s, count=1, flags=re.S)
        s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + E(desc, quote=True) + '">', s, count=1)
    title = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S)[1])
    desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s)[1])
    url = SITE + path
    tags = (f'<link rel="canonical" href="{url}"><meta name="theme-color" content="#0b0e15"><meta name="robots" content="index,follow,max-image-preview:large">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="WoW Forever · Muchamiel"><meta property="og:locale" content="es_ES">'
            f'<meta property="og:title" content="{E(title, quote=True)}"><meta property="og:description" content="{E(desc, quote=True)}"><meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{SITE}assets/og.jpg"><meta property="og:image:width" content="1920"><meta property="og:image:height" content="1080">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@Muchamiel_"><meta name="twitter:title" content="{E(title, quote=True)}">'
            f'<meta name="twitter:description" content="{E(desc, quote=True)}"><meta name="twitter:image" content="{SITE}assets/og.jpg">')
    ld = []
    if path == '':
        ld.append({'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'WoW Forever · Muchamiel', 'url': SITE, 'inLanguage': 'es'})
    if path in ('', 'muchamiel/'):
        ld.append({'@context': 'https://schema.org', '@type': 'Person', 'name': 'Muchamiel', 'url': SITE + 'muchamiel/', 'image': AVATAR,
                   'description': 'Streamer y creador de contenido de World of Warcraft en Twitch, Kick y YouTube.',
                   'sameAs': [TWITCH, YT, KICK, 'https://www.tiktok.com/@muchamielwow', 'https://twitter.com/Muchamiel_', 'https://www.instagram.com/muchamiel_/']})
    if path == 'reserva-nombres/':
        ld.append({'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': 'Reserva tu nombre en WoW Forever: del 27 de octubre al 3 de noviembre',
                   'datePublished': '2026-10-15', 'dateModified': '2026-10-15', 'inLanguage': 'es', 'image': SITE + 'assets/og.jpg', 'mainEntityOfPage': url,
                   'author': {'@type': 'Organization', 'name': 'Comunidad de Muchamiel'}, 'about': 'Reserva anticipada de nombres de World of Warcraft: Forever'})
    if path == 'beta-gratis/':
        ld.append({'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': 'Juega gratis a WoW Forever el miércoles 21 de octubre a las 19:00',
                   'datePublished': '2026-10-15', 'dateModified': '2026-10-16', 'inLanguage': 'es', 'image': SITE + 'assets/og.jpg', 'mainEntityOfPage': url,
                   'author': {'@type': 'Organization', 'name': 'Comunidad de Muchamiel'}, 'about': 'Prueba de estrés gratuita de la beta de World of Warcraft: Forever'})
    if path == 'noticias/':
        items = [{'@type': 'VideoObject', 'name': limpia(t), 'uploadDate': d, 'thumbnailUrl': f'https://i.ytimg.com/vi/{i}/hqdefault.jpg',
                  'contentUrl': f'https://www.youtube.com/watch?v={i}', 'embedUrl': f'https://www.youtube.com/embed/{i}', 'description': limpia(t)}
                 for i, d, _, t in VIDEOS['video'] + VIDEOS['live']]
        ld.append({'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': [dict(position=n, **{'@type': 'ListItem', 'item': it}) for n, it in enumerate(items, 1)]})
    tags += ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('</', '<\\/') + '</script>' for x in ld)
    s = re.sub(r'<!--seo-->.*?<!--/seo-->', '', s, flags=re.S)
    return s.replace('</head>', '<!--seo-->' + tags + '<!--/seo--></head>', 1)


def footer(base):
    """Pie fijo, igual en todas las páginas (estilo banda de raider.io): columnas, redes, colaboradores y créditos."""
    from embellecer_portal import social_icon
    ext = lambda h: ' target="_blank" rel="noopener noreferrer"' if h.startswith('http') else ''
    col = lambda t, items: f'<div class="foot-col"><h4>{t}</h4>' + ''.join(f'<a href="{h}"{ext(h)}>{E(l)}</a>' for l, h in items) + '</div>'
    icons = ''.join(f'<a class="ico {c}" href="{u}" target="_blank" rel="noopener noreferrer" aria-label="{l}" title="{l}">'
                    + (DISCORD_SVG if l == 'Discord' else social_icon(l).replace('fill="#fff"', 'fill="#0b0e15"').replace('stroke="#fff"', 'stroke="#0b0e15"')) + '</a>'
                    for l, u, c in SOCIALS)
    partners = ''.join(f'<a href="{u}" target="_blank" rel="sponsored noopener noreferrer"><b>{E(n)}</b>' + (f'<small>Código {E(c)}</small>' if c else '') + '</a>'
                       for n, cat, y, tipo, u, c, d, act in BRANDS if act)
    return ('<footer class="site-foot"><div class="foot-in"><div class="foot-grid">'
            f'<div class="foot-brand"><a class="brand" href="{base}">{of.BRAND}{of.BRAND_TXT}</a>'
            '<p>La guía de la comunidad de Muchamiel para WoW Forever: lanzamiento, builds, macros, calculadora y noticias para las nueve clases.</p>'
            f'<div class="foot-icons">{icons}<button type="button" class="ico mail" {CORREO_DATA} aria-label="Correo" title="Correo">{MAIL_SVG}</button></div></div>'
            + col('WoW Forever', [('Lanzamiento', base + 'lanzamiento/'), ('Subir de nivel', base + 'subir-nivel/'), ('Mazmorras', base + 'mazmorras/'), ('Profesiones', base + 'profesiones/'), ('Legacy', base + 'legacy/'), ('Calendario', base + 'calendario/')])
            + col('Guía de la beta', [('Clases', base + 'clases/'), ('Razas', base + 'razas/'), ('Calculadora', base + 'calculadora/'), ('Guía de macros', base + 'comunes/'), ('Addons', base + 'addons/')])
            + col('Comunidad', [('Noticias', base + 'noticias/'), ('Sorteos', base + 'sorteos/'), ('Quién es Muchamiel', base + 'muchamiel/'), ('Juegos de WoW', base + 'juegos/'),
                                ('Directo en Twitch', TWITCH), ('Donar a Muchamiel', DONAR)])
            + col('Patrocinadores', [('Colaboraciones', base + 'colaboraciones/'), ('Contacto profesional', base + 'colaboraciones/#contacto'), ('Patreon', PATREON), ('Discord', DISCORD)])
            + f'</div><div class="foot-partners"><h4>Colaboran con Muchamiel</h4><div>{partners}</div></div>'
            '<div class="foot-legal"><p>© 2026 Comunidad de Muchamiel · Guía no oficial, hecha por y para la comunidad. Contenido al día con lo que publica Blizzard; '
            'builds y macros son propuestas para practicar.</p>'
            '<p>World of Warcraft, Warcraft y Blizzard Entertainment son marcas comerciales o registradas de Blizzard Entertainment, Inc. Arte e iconos: Blizzard Entertainment. '
            'Datos de talentos y raciales: <a href="https://talentsforever.com/" target="_blank" rel="noopener noreferrer">Talents Forever</a> '
            '(<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>).</p>'
            f'<p class="foot-mini"><a href="{base}colaboraciones/">Colaboraciones</a><a href="{base}colaboraciones/#contacto">Contacto</a>'
            f'<a href="/sitemap.xml">Mapa del sitio</a></p></div></div></footer>')


# Letra «épica» (Van 15-10, opción 2 de la prueba): Cinzel más gruesa (900) con contorno oscuro y brillo dorado.
EPIC = (# Van 16-10: el menú con vida: apartados en dorado WoW, desplegables en claro y «Notas del parche» como botón azul Blizzard.
        'header.site nav>a:not(.live):not(.nav-parche),header.site .menu-btn{color:#f3c76a;text-shadow:0 0 10px #e8b84a33}'
        'header.site nav>a:not(.live):not(.nav-parche):hover,header.site .menu-btn:hover{color:#fff;text-shadow:0 0 12px #f3c76a99}'
        'header.site nav>a[aria-current]:not(.nav-parche),header.site .menu-btn.cur{color:#fff}'
        'header.site .drop a{color:#e8ecf3;text-shadow:none}header.site .drop a:hover,header.site .drop a[aria-current]{color:#f3c76a}'
        'header.site nav a.nav-parche{margin:12px 6px!important;padding:7px 13px!important;border:1px solid #6fc0ff!important;border-radius:5px;'
        'background:linear-gradient(#2a9bff,#0b5fc4);color:#fff;font-weight:800;text-shadow:0 1px 1px #0008;box-shadow:0 0 14px #148eff66}'
        'header.site nav a.nav-parche:hover{background:linear-gradient(#4fb0ff,#1373e0);color:#fff}'
        'header.site nav a.nav-parche[aria-current]{box-shadow:0 0 0 2px #fff6,0 0 16px #148eff99}'
        'h1{font-weight:900!important;filter:drop-shadow(0 1px 0 #3a2508) drop-shadow(0 0 1px #000) drop-shadow(0 3px 10px #000) drop-shadow(0 0 18px #e8b84a55)!important}'
        'h2,h3,.section>summary,.faction h2,.class-card h3,.tree h2,.tile strong,.apartado strong,.addon h3,.brand b{font-weight:900}'
        'h2,.divider h2,.section>summary{text-shadow:0 1px 0 #3a2508,0 2px 6px #000,0 0 14px #e8b84a40}'
        # Van 15-10: las cajas que no llevan a ningún sitio no deben parecer botones.
        'div.tile{cursor:default;border-left:3px solid #c99a3c88}div.tile:hover{border-color:#3b3222;border-left-color:#c99a3c88;transform:none}'
        '.addon:not(:has(a)):hover{border-color:#2c3444}'
        # El menú se queda con su letra (con Cinzel no cabe) y se aprieta entre 1101 y 1420 px: con dos desplegables se salía a 1280 y 1150.
        '@media(max-width:1640px) and (min-width:1101px){header.site nav a,header.site .menu-btn{padding:21px 6px;font-size:13px}header.site nav a.live{padding:7px 9px}}'
        '@media(max-width:1300px) and (min-width:1101px){header.site nav a,header.site .menu-btn{padding:21px 4px;font-size:12px}header.site .menu-btn:after{margin-left:4px}}'
        '@media(max-width:1300px) and (min-width:1101px){header.site .brand small{display:none}}'
        '@media(max-width:1200px) and (min-width:1101px){header.site nav a,header.site .menu-btn{padding:21px 3px;font-size:11.5px}header.site nav a.live{padding:6px 7px}}')


def extras(s, file):
    base = of.depth_prefix(file) if file.name != '404.html' else '/'
    s = re.sub(r'<style id="comunidad-css">.*?</style>', '', s, flags=re.S)
    s = s.replace('</head>', '<style id="comunidad-css">' + CSS.replace('{base}', base) + EPIC + '</style></head>', 1)
    s = re.sub(r'font:700 (\d+px) "Cinzel"', r'font:900 \1 "Cinzel"', s)
    s = re.sub(r'<script src="[^"]*assets/live\.js" defer></script>', '', s)
    s = re.sub(r'href="((?:\.\./)*|\./|/)#clases"', r'href="\1clases/"', s)
    s = re.sub(r'<footer\b.*?</footer>', footer(base), s, count=1, flags=re.S)
    if 'class="lienzo"' not in s:  # Van 16-10: todo el contenido en un panel; con el fondo de imagen, el texto suelto «flotaba»
        s = re.sub(r'(<main>)(.*?)(<footer\b)', r'\1<div class="lienzo">\2</div>\3', s, count=1, flags=re.S)
    return s.replace('</body>', CONTADOR + f'<script src="{base}assets/live.js" defer></script><script src="{base}assets/cuadra.js" defer></script>' + (f'<script src="{base}assets/avisos.js" defer></script>' if 'data-avisos' in s or 'data-aviso-car' in s else '') + (f'<script src="{base}assets/carrusel.js" defer></script>' if 'data-car' in s else '') + '</body>', 1)


def sitemap():
    urls = [''] + sorted('/'.join(f.relative_to(dist).parts[:-1]) + '/' for f in dist.rglob('index.html') if f.parent != dist)
    prio = {'': '1.0', 'noticias/': '0.9', 'calculadora/': '0.9'}
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'  <url><loc>{SITE}{u}</loc><lastmod>2026-10-09</lastmod><priority>{prio.get(u, "0.7")}</priority></url>\n' for u in urls) + '</urlset>\n'
    (dist / 'sitemap.xml').write_text(xml, encoding='utf-8')
    (dist / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n', encoding='utf-8')


# Macros pedidas por Van después de la entrega de GPT: (clase, id tras el que va, id nuevo, título, explicación, etiquetas, macro).
MACROS_EXTRA = [
    ('warlock', 'C7', 'C7b', 'Elements o, con Shift, Weakness',
     'Las dos maldiciones en un botón: normal, Curse of the Elements; con Shift, Curse of Weakness. Solo una Curse por objetivo: la nueva reemplaza a la otra.',
     ['Shift: variante'], '#showtooltip\n/cast [mod:shift] Curse of Weakness; Curse of the Elements'),
    ('warlock', 'D2', 'D2b', 'Todos los demonios en un botón',
     'Normal: manáfago. Shift: abisario. Ctrl: súcubo. Alt: diablillo. Sin Fel Domination, con el tiempo de invocación normal; si llevas el talento, usa D2.',
     ['Shift/Ctrl/Alt: variante'], '#showtooltip\n/cast [mod:alt] Summon Imp; [mod:shift] Summon Voidwalker; [mod:ctrl] Summon Succubus; Summon Felhunter'),
]


VARITA_TXT = ('Dispara con la varita sin apagarla: con «!» no se cancela si vuelves a pulsar. Ideal para rematar o para gastar los ratos sin maná. '
              'Si el objetivo no es válido, no hace nada.')
VARITA = '#showtooltip Shoot\n/cast !Shoot'
# Van 15-10: macro de varita para las tres clases que la llevan, y en la guía de macros comunes.
MACROS_EXTRA += [
    ('priest', 'M18', 'M19', 'Varita sin apagarla', VARITA_TXT, ['Auto-repetición'], VARITA),
    ('mage', 'M17', 'M18', 'Varita sin apagarla', VARITA_TXT, ['Auto-repetición'], VARITA),
    ('comunes', 'G5', 'G6', 'Varita sin apagarla (Sacerdote, Mago y Brujo)', VARITA_TXT, ['Auto-repetición'], VARITA),
]

# Van 17-10: control de la mascota con el ratón (Cazador y Brujo): mover a un punto (= Ctrl+3, el botón Mover de la barra de mascota),
# quieta/sígueme y las habilidades del demonio sobre el enemigo bajo el ratón.
QUIETA_TXT = ('Normal: la mascota se queda quieta donde está (para que no se coma un control o no tire a un grupo). '
              'Shift: vuelve contigo. Las dos en un botón.')
QUIETA = '/petstay [nomod]\n/petfollow [mod:shift]'
MOVER_TXT = ('Hace lo mismo que Ctrl+3 (el botón «Mover» de la barra de la mascota): sale la peana en el suelo y haces clic donde quieras que vaya. '
             'Así la tienes en el botón que quieras, junto a las demás.')
MOVER = '/petmoveto'
MACROS_EXTRA += [
    ('hunter', 'M2', 'M2b', 'Mascota quieta o conmigo', QUIETA_TXT, ['Shift: variante', 'Mascota'], QUIETA),
    ('hunter', 'M2b', 'M2c', 'Mover la mascota a un punto', MOVER_TXT, ['Ratón: suelo', 'Mascota'], MOVER),
    ('warlock', 'C2', 'C2b', 'Demonio quieto o contigo', QUIETA_TXT, ['Shift: variante', 'Mascota'], QUIETA),
    ('warlock', 'C2b', 'C2c', 'Mover el demonio a un punto', MOVER_TXT, ['Ratón: suelo', 'Mascota'], MOVER),
    ('warlock', 'C2c', 'C2d', 'Spell Lock: enemigo bajo el ratón u objetivo',
     'El manáfago corta el lanzamiento del enemigo que tengas bajo el ratón, sin cambiar de objetivo; si no hay ninguno, al objetivo. Necesita el manáfago fuera.',
     ['Ratón: enemigo', 'Mascota'], '#showtooltip Spell Lock\n/cast [@mouseover,harm,nodead][harm,nodead] Spell Lock'),
    ('warlock', 'C13', 'C13b', 'Seduction: enemigo bajo el ratón u objetivo',
     'La súcubo seduce al enemigo que tengas bajo el ratón sin cambiar de objetivo; si no hay ninguno, al objetivo. La pone en pasivo para que no lo rompa.',
     ['Ratón: enemigo', 'Mascota'], '#showtooltip Seduction\n/petpassive\n/cast [@mouseover,harm,nodead][harm,nodead] Seduction'),
]


def macros_extra():
    for cls, after, new, title, txt, tags, macro in MACROS_EXTRA:
        f = dist / cls / 'index.html'
        s = f.read_text(encoding='utf-8')
        i = re.search(rf'<details[^>]*\bid="{after}"', s).start()
        j = of.block(s, i)[1]
        letra = cls == 'warlock'  # el Brujo numera en el título («C7 · …»); las demás clases y la guía, no
        entry = (f'<details id="{new}" class="entry"><summary>' + (f'{new} · ' if letra else '') + f'{E(title)}</summary><div class="detail-body">'
                 f'<a class="permalink" href="#{new}">' + (f'Enlace a {new}' if letra else 'Enlace directo') + '</a>'
                 f'<p>{E(txt)}</p><p class="mtags">' + ''.join(f'<span>{E(t)}</span>' for t in tags) + '</p>'
                 f'<div class="macro"><button class="copy" type="button">Copiar macro</button><pre><code>{E(macro)}</code></pre></div></div></details>')
        s = s[:j] + entry + s[j:]
        s = re.sub(r'<summary>(\d+) macros para copiar</summary>', lambda m: f'<summary>{int(m[1]) + 1} macros para copiar</summary>', s, count=1)
        f.write_text(s, encoding='utf-8')
    # La varita del Brujo (C17, de GPT) pasa a la versión con «!», igual que las demás.
    f = dist / 'warlock' / 'index.html'
    s = f.read_text(encoding='utf-8')
    a = s.index('<details id="C17" ')
    b = of.block(s, a)[1]
    bloque = s[a:b]
    bloque = re.sub(r'<p>Uso manual\..*?</p>', f'<p>{E(VARITA_TXT)}</p>', bloque, count=1, flags=re.S).replace('/cast Shoot</code>', '/cast !Shoot</code>')
    f.write_text(s[:a] + bloque + s[b:], encoding='utf-8')


def run():
    # Siempre desde la entrega limpia de GPT: así cada cambio se aplica una sola vez.
    base = dist.parent / 'base-gpt'
    from datos_clases import BUILDS, validate
    errores = validate()
    if errores:  # una build de ejemplo con un talento que ya no existe o en otra fila: hay que rehacerla en datos_clases.py
        print('AVISO, builds de ejemplo que no cuadran con los talentos nuevos:', errores)
    if actualizar_talentos.ULTIMO:
        actualizar_talentos.aplicar(actualizar_talentos.ULTIMO, base / 'calculadora' / 'index.html',
                                    presets=dict(BUILDS), con_fecha=False)  # 28-11: 27 builds de 51 puntos (nivel 60), también las del Brujo
    shutil.rmtree(dist)
    shutil.copytree(base, dist)
    shutil.copyfile(dist / 'assets' / 'horde.png', dist / 'assets' / 'og.jpg')
    (dist / 'assets' / 'live.js').write_text(LIVE_JS, encoding='utf-8')
    shutil.copyfile(Path(__file__).with_name('cuadra.js'), dist / 'assets' / 'cuadra.js')
    shutil.copyfile(Path(__file__).with_name('avisos.js'), dist / 'assets' / 'avisos.js')  # Van 16-10: avisos de Blizzard
    shutil.copyfile(Path(__file__).with_name('carrusel.js'), dist / 'assets' / 'carrusel.js')  # Van 16-10: carrusel de la portada
    shutil.copyfile(Path(__file__).with_name('idioma_macros.js'), dist / 'assets' / 'idioma-macros.js')  # 30-10: macros en el idioma del cliente
    shutil.copyfile(Path(__file__).with_name('hechizos_idiomas.json'), dist / 'assets' / 'hechizos-idiomas.json')  # nombres oficiales de Forever (wago.tools, build 1.60.1.70685)
    import avisos_blizzard
    avisos_blizzard.run(dist)
    import youtube_directo  # Van 16-10: ¿en directo en YouTube? (lo actualiza la tarea de GitHub)
    youtube_directo.run(dist)  # Van 15-10: filas completas y centradas en toda la web
    import reorganizar_portal
    reorganizar_portal.run()
    macros_extra()
    build_pages()
    of.run()  # cabecera, estilo, orden e iconos (también en las páginas nuevas)
    for file in sorted(dist.rglob('*.html')):
        s = file.read_text(encoding='utf-8')
        if file == dist / '404.html':
            s = re.sub(r'<header\b.*?</header>', of.header('/', ''), s, count=1, flags=re.S)
            s = s.replace('href="../', 'href="/').replace('src="../', 'src="/').replace('href="./', 'href="/').replace('src="./', 'src="/').replace('url("./', 'url("/')
        if 'class="macro"' in s and 'idioma-macros.js' not in s and (dist / 'en') not in file.parents:  # 30-10: selector de idioma de las macros
            s = s.replace('</body>', '<script src="/assets/idioma-macros.js" defer></script></body>', 1)
        if file == dist / 'index.html':
            s = home(s)
        if file == dist / 'calculadora' / 'index.html':  # Van 15-10: fuera el párrafo de instrucciones de la calculadora
            s = re.sub(r'<p>Diseña tu reparto entre las tres ramas\..*?</p>', '', s, count=1, flags=re.S)
            import calculadora_bonita
            s = calculadora_bonita.apply(s, classes)
            calculadora_bonita.patch_js(dist / 'calculadora' / 'calculator.js')  # Van 15-10: calculadora centrada, botones de clase y flechas de requisitos
        if file.parent.parent == dist and file.name == 'index.html' and file.parent.name in {c[0] for c in classes}:
            import forever_portal  # Van 16-10: builds de nivel 60 al final de la guía de la clase
            import guias_portal  # Van 30-10: con guía completa, las builds de 60 van dentro de ella
            if not guias_portal.cargar_clase(file.parent.name):
                s = s.replace('<footer', forever_portal.builds60_clase(file.parent.name) + '<footer', 1)
            import calculadora_bonita  # Van 15-10: las builds de ejemplo abren la calculadora con los puntos puestos
            s = calculadora_bonita.guide_links(s, file.parent.name, json.loads(re.search(r'id="talent-data"[^>]*>(.*?)</script>', (dist.parent / 'base-gpt' / 'calculadora' / 'index.html').read_text(encoding='utf-8'), re.S)[1]))
        import raciales_15oct  # Van 16-10: raciales según las notas de la beta del 15-10 (Razas y Macros)
        s = raciales_15oct.aplicar(s)[0]
        s = reorganizar_portal.castellano(s, file)
        s = extras(s, file)
        s = seo(s, file)
        s = raciales_15oct.aplicar(s)[0]  # otra vez tras seo(): las descripciones de las páginas de raza
        import guias_portal  # Van 30-10: guía completa de la clase arriba y la beta debajo; guías de profesiones en su página
        if file.parent.parent == dist and file.name == 'index.html' and file.parent.name in {c[0] for c in classes}:
            s = guias_portal.insertar_clase(s, file.parent.name)[0]
        if file == dist / 'profesiones' / 'index.html':
            s = guias_portal.insertar_prof_index(s)
        if file == dist / 'addons' / 'index.html':
            import guias_extra2  # Van 30-10: más addons y addons de ruta de subida
            s = guias_extra2.insertar_addons(s)
        if file == dist / 'subir-nivel' / 'index.html':
            s = guias_portal.insertar_subir(s)
        file.write_text(s, encoding='utf-8')
    import guias_portal
    print(f"Guías: {guias_portal.registrar_en()} textos en inglés registrados")
    import idiomas
    total, hechas, en = idiomas.construir()
    print(f'Inglés: {hechas}/{total} textos traducidos' + (' → /en/ publicado' if en else ' → /en/ aún no (falta traducir)'))
    sitemap()
    import youtube_auto
    youtube_auto.install(dist)
    import addons_pvp
    addons_pvp.install(dist)
    # Van 30-10: fuera los duelos de nivel 30 (duelos_win) con el resto de la beta
    if actualizar_talentos.ULTIMO:  # la fecha de los datos en «generados el …» (es) y «generated on …» (en)
        for f in (dist / 'calculadora' / 'index.html', dist / 'en' / 'calculadora' / 'index.html'):
            if f.exists():
                actualizar_talentos.aplicar(actualizar_talentos.ULTIMO, f)


if __name__ == '__main__':
    run()
    package()
    print('Comunidad, noticias, sorteos, directo y SEO listos.')
