"""
Build script for Sacra Barcelona.

index.html (English) is the SOURCE. Edit it, then run:   python build.py

It will:
  * refresh the SEO block (canonical, hreflang, Open Graph, Schema.org JSON-LD)
    and the language switcher in index.html
  * generate es/index.html (Spanish) and ca/index.html (Catalan) from it
  * regenerate sitemap.xml and robots.txt

When you get a custom domain, change BASE below and run the script again.
"""
import json
import re
import sys
from pathlib import Path

BASE = "https://sacrabarcelona.com/"
ROOT = Path(__file__).parent
IG = "https://www.instagram.com/sacrabarcelona/"
PHONE = "+34656368444"

LANGS = {
    "en": {"dir": "", "label": "EN", "locale": "en_GB"},
    "es": {"dir": "es/", "label": "ES", "locale": "es_ES"},
    "ca": {"dir": "ca/", "label": "CA", "locale": "ca_ES"},
}

META = {
    "en": {
        "title": "Therapeutic Massage & Herbal Yoni Steam in Barcelona | Sacra Barcelona",
        "desc": "Therapeutic wellness massage and herbal yoni steam (V-steam) in Barcelona's Gothic Quarter, next to Milk Bar & Bistro. Private sessions, €60/hour. Book on WhatsApp.",
        "steam": "Herbal yoni steam ritual for relaxation, menstrual comfort and feminine self-care. Private 60-minute session.",
        "massage": "Therapeutic wellness massage tailored to you: deep relaxation, stress release and targeted work on back, neck and shoulders.",
        "massage_name": "Body Massage & Therapies",
        "steam_name": "Yoni Steam & Body Care",
    },
    "es": {
        "title": "Masaje terapéutico y Yoni Steam de hierbas en Barcelona | Sacra Barcelona",
        "desc": "Masaje terapéutico y yoni steam (vaporización vaginal con hierbas) en el Barrio Gótico de Barcelona, junto a Milk Bar & Bistro. Sesiones privadas, 60 €/hora. Reserva por WhatsApp.",
        "steam": "Ritual de yoni steam (vaporización vaginal) con hierbas para la relajación, el bienestar menstrual y el autocuidado femenino. Sesión privada de 60 minutos.",
        "massage": "Masaje terapéutico adaptado a ti: relajación profunda, alivio del estrés y trabajo específico en espalda, cuello y hombros.",
        "massage_name": "Masaje corporal y terapias",
        "steam_name": "Yoni Steam y cuidado corporal",
    },
    "ca": {
        "title": "Massatge terapèutic i Yoni Steam d'herbes a Barcelona | Sacra Barcelona",
        "desc": "Massatge terapèutic i yoni steam (vaporització vaginal amb herbes) al Barri Gòtic de Barcelona, al costat del Milk Bar & Bistro. Sessions privades, 60 €/hora. Reserva per WhatsApp.",
        "steam": "Ritual de yoni steam (vaporització vaginal) amb herbes per a la relaxació, el benestar menstrual i l'autocura femenina. Sessió privada de 60 minuts.",
        "massage": "Massatge terapèutic adaptat a tu: relaxació profunda, alliberament de l'estrès i treball específic a l'esquena, el coll i les espatlles.",
        "massage_name": "Massatge corporal i teràpies",
        "steam_name": "Yoni Steam i cura corporal",
    },
}

JS_T = {
    "es": "  const T = {days:['Dom','Lun','Mar','Mié','Jue','Vie','Sáb'],longDays:['domingo','lunes','martes','miércoles','jueves','viernes','sábado'],closed:'Cerrado',openNow:'Abierto ahora',closedNow:'Cerrado ahora',openUntil:'Abierto · hasta las ',reopens:'Pausa de mediodía · volvemos a las ',opensToday:'Abre hoy a las ',opensTomorrow:'Cerrado · abre mañana a las ',opensOn:'Cerrado · abre el ',at:' a las '};",
    "ca": "  const T = {days:['Dg','Dl','Dt','Dc','Dj','Dv','Ds'],longDays:['diumenge','dilluns','dimarts','dimecres','dijous','divendres','dissabte'],closed:'Tancat',openNow:'Obert ara',closedNow:'Tancat ara',openUntil:'Obert · fins a les ',reopens:'Pausa de migdia · tornem a les ',opensToday:'Obre avui a les ',opensTomorrow:'Tancat · obre demà a les ',opensOn:'Tancat · obre el ',at:' a les '};",
}

# (English, Spanish, Catalan). Applied longest-first, only inside <body>.
STRINGS = [
    # --- WhatsApp prefilled messages
    ("Hi%20Sacra!%20I%27d%20like%20to%20book%20a%20session.",
     "Hola%20Sacra!%20Me%20gustar%C3%ADa%20reservar%20una%20sesi%C3%B3n.",
     "Hola%20Sacra!%20Voldria%20reservar%20una%20sessi%C3%B3."),
    ("Hi!%20I%27d%20like%20to%20book%20a%20Yoni%20Steam%20session.",
     "Hola!%20Me%20gustar%C3%ADa%20reservar%20una%20sesi%C3%B3n%20de%20Yoni%20Steam.",
     "Hola!%20Voldria%20reservar%20una%20sessi%C3%B3%20de%20Yoni%20Steam."),
    ("Hi!%20I%27d%20like%20to%20book%20a%20Therapeutic%20Massage.",
     "Hola!%20Me%20gustar%C3%ADa%20reservar%20un%20masaje%20terap%C3%A9utico.",
     "Hola!%20Voldria%20reservar%20un%20massatge%20terap%C3%A8utic."),
    # --- nav
    ('<a href="#about">About</a>', '<a href="#about">Filosofía</a>', '<a href="#about">Filosofia</a>'),
    ("The Journey", "La experiencia", "L'experiència"),
    ("The journey", "La experiencia", "L'experiència"),
    ('<a href="#visit">Visit</a>', '<a href="#visit">Visítanos</a>', '<a href="#visit">Visita\'ns</a>'),
    ('<a href="#faq">FAQ</a>', '<a href="#faq">Preguntas</a>', '<a href="#faq">Preguntes</a>'),
    ("Book now", "Reservar", "Reservar"),
    ('aria-label="Open menu"', 'aria-label="Abrir menú"', 'aria-label="Obrir menú"'),
    ('aria-label="Sacra home"', 'aria-label="Sacra inicio"', 'aria-label="Sacra inici"'),
    ("Book on WhatsApp", "Reserva por WhatsApp", "Reserva per WhatsApp"),
    # --- hero
    ("Therapeutic Massage &amp; Herbal Steam · Barcelona", "Masaje terapéutico y vapor de hierbas · Barcelona", "Massatge terapèutic i vapor d'herbes · Barcelona"),
    ("<span>Return to</span>", "<span>Vuelve</span>", "<span>Torna</span>"),
    ("<em>your body,</em>", "<em>a tu cuerpo,</em>", "<em>al teu cos,</em>"),
    ("<span>gently.</span>", "<span>con calma.</span>", "<span>amb calma.</span>"),
    ("A small sanctuary for feminine wellbeing. Herbal yoni steam rituals and therapeutic massage, steps away from the bustle of the old town.",
     "Un pequeño santuario para el bienestar femenino. Rituales de yoni steam con hierbas y masaje terapéutico, a pocos pasos del bullicio del casco antiguo.",
     "Un petit santuari per al benestar femení. Rituals de yoni steam amb herbes i massatge terapèutic, a pocs passos del bullici de la ciutat vella."),
    ("Reserve your ritual", "Reserva tu ritual", "Reserva el teu ritual"),
    ("Explore rituals", "Descubre los rituales", "Descobreix els rituals"),
    ("Checking today's hours…", "Consultando el horario…", "Consultant l'horari…"),
    ("MASSAGE · THERAPY · HERBAL STEAM · ", "MASAJE · TERAPIA · VAPOR HERBAL · ", "MASSATGE · TERÀPIA · VAPOR HERBAL · "),
    ("Scroll<i>", "Desliza<i>", "Llisca<i>"),
    # --- marquee
    ("<span>Therapeutic massage</span>", "<span>Masaje terapéutico</span>", "<span>Massatge terapèutic</span>"),
    ("<span>Herbal rituals</span>", "<span>Rituales de hierbas</span>", "<span>Rituals d'herbes</span>"),
    ("<span>Slow down</span>", "<span>Baja el ritmo</span>", "<span>Abaixa el ritme</span>"),
    ("<span>Breathe</span>", "<span>Respira</span>", "<span>Respira</span>"),
    ("<span>Feminine wellness</span>", "<span>Bienestar femenino</span>", "<span>Benestar femení</span>"),
    # --- about
    ("Our philosophy", "Nuestra filosofía", "La nostra filosofia"),
    ("A sacred conjunction of ideas, beauty and <em>ancient practices</em> that nurture the body, awaken the heart and honour the feminine essence.",
     "Una conjunción sagrada de ideas, belleza y <em>prácticas ancestrales</em> que nutren el cuerpo, despiertan el corazón y honran la esencia femenina.",
     "Una conjunció sagrada d'idees, bellesa i <em>pràctiques ancestrals</em> que nodreixen el cos, desperten el cor i honoren l'essència femenina."),
    ("<em>Sacra</em> means sacred — and that is how we see the body: something to be honoured, listened to and cared for. That belief lives in every session we offer.",
     "<em>Sacra</em> significa sagrada — y así vemos el cuerpo: algo que merece ser honrado, escuchado y cuidado. Esa convicción vive en cada sesión que ofrecemos.",
     "<em>Sacra</em> vol dir sagrada — i així veiem el cos: quelcom que mereix ser honrat, escoltat i cuidat. Aquesta convicció viu en cada sessió que oferim."),
    ("Here, time slows. You are welcomed with tea, held in a warm and private space, and guided through rituals that reconnect you with your body: herbal yoni steaming for womb care and deep relaxation, and therapeutic massage to release what the week has stored in your muscles.",
     "Aquí el tiempo se detiene. Te recibimos con un té, en un espacio cálido y privado, y te guiamos a través de rituales que te reconectan con tu cuerpo: yoni steam con hierbas para el cuidado del útero y una relajación profunda, y masaje terapéutico para soltar todo lo que la semana ha acumulado en tus músculos.",
     "Aquí el temps s'atura. T'acollim amb un te, en un espai càlid i privat, i et guiem a través de rituals que et reconnecten amb el teu cos: yoni steam amb herbes per a la cura de l'úter i una relaxació profunda, i massatge terapèutic per alliberar tot el que la setmana ha acumulat als teus músculs."),
    ("No rush. No judgement. Just care.", "Sin prisas. Sin juicios. Solo cuidado.", "Sense presses. Sense judicis. Només cura."),
    ("<span>Natural herbs</span>", "<span>Hierbas naturales</span>", "<span>Herbes naturals</span>"),
    ("<span>Private sessions</span>", "<span>Sesiones privadas</span>", "<span>Sessions privades</span>"),
    ("<span>Per hour</span>", "<span>Por hora</span>", "<span>Per hora</span>"),
    ("<b>€60</b>", "<b>60 €</b>", "<b>60 €</b>"),
    # --- services
    ("Two paths to <em>deep rest</em>", "Dos caminos hacia el <em>descanso profundo</em>", "Dos camins cap al <em>descans profund</em>"),
    ("Each session is private and tailored to you. Not sure where to begin? Send us a message and we'll help you choose.",
     "Cada sesión es privada y adaptada a ti. ¿No sabes por dónde empezar? Escríbenos y te ayudamos a elegir.",
     "Cada sessió és privada i adaptada a tu. No saps per on començar? Escriu-nos i t'ajudarem a triar."),
    ("Tue – Sun · 10–14 &amp; 16–20", "Mar – dom · 10–14 y 16–20", "Dt – dg · 10–14 i 16–20"),
    ("A gentle, centuries-old ritual: you sit, fully clothed in a warm robe, above a bowl of steaming organic herbs. The warmth and plant essences soothe, relax and help you reconnect with your cycle and your centre.",
     "Un ritual suave y centenario: te sientas, cubierta con un albornoz cálido, sobre un recipiente de hierbas ecológicas humeantes. El calor y las esencias de las plantas calman, relajan y te ayudan a reconectar con tu ciclo y con tu centro.",
     "Un ritual suau i centenari: t'asseus, coberta amb un barnús càlid, sobre un recipient d'herbes ecològiques fumejants. La calor i les essències de les plantes calmen, relaxen i t'ajuden a reconnectar amb el teu cicle i amb el teu centre."),
    ("Custom herbal blend chosen for your needs", "Mezcla de hierbas personalizada según tus necesidades", "Barreja d'herbes personalitzada segons les teves necessitats"),
    ("Supports menstrual comfort &amp; post-cycle care", "Alivio menstrual y cuidado después del ciclo", "Alleujament menstrual i cura després del cicle"),
    ("Deeply calming for body and nervous system", "Profundamente calmante para el cuerpo y el sistema nervioso", "Profundament calmant per al cos i el sistema nerviós"),
    ("Private, warm and cosy steaming seat", "Asiento de vapor privado, cálido y acogedor", "Seient de vapor privat, càlid i acollidor"),
    ("/ 60 min session", "/ sesión de 60 min", "/ sessió de 60 min"),
    ("Tuesday – Sunday", "Martes – domingo", "Dimarts – diumenge"),
    ("Monday — closed", "Lunes — cerrado", "Dilluns — tancat"),
    ("Midday break 14:00 – 16:00 · Closed on Mondays", "Pausa de mediodía 14:00 – 16:00 · Lunes cerrado", "Pausa de migdia 14:00 – 16:00 · Dilluns tancat"),
    ("Massage &amp; Yoni Steam <span", "Masaje y Yoni Steam <span", "Massatge i Yoni Steam <span"),
    ("Book steam", "Reservar yoni steam", "Reservar yoni steam"),
    ("Yoni Steam <em>&amp; Body Care</em>", "Yoni Steam <em>y cuidado corporal</em>", "Yoni Steam <em>i cura corporal</em>"),
    ("Body Massage <em>&amp; Therapies</em>", "Masaje corporal <em>y terapias</em>", "Massatge corporal <em>i teràpies</em>"),
    ("Yoni Steam &amp; Body Care", "Yoni Steam y cuidado corporal", "Yoni Steam i cura corporal"),
    ("Body Massage &amp; Therapies", "Masaje corporal y terapias", "Massatge corporal i teràpies"),
    ("Therapeutic body massage and holistic therapies, shaped around what your body needs. We combine techniques to melt tension, ease pain and restore flow — every session begins with a short conversation, so the pressure and focus are right for you.",
     "Masaje corporal terapéutico y terapias holísticas, adaptados a lo que tu cuerpo necesita. Combinamos técnicas para disolver tensiones, aliviar el dolor y devolver la fluidez — cada sesión empieza con una breve conversación, para que la presión y las zonas a trabajar sean las adecuadas para ti.",
     "Massatge corporal terapèutic i teràpies holístiques, adaptats al que el teu cos necessita. Combinem tècniques per dissoldre tensions, alleujar el dolor i retornar la fluïdesa — cada sessió comença amb una breu conversa, perquè la pressió i les zones a treballar siguin les adequades per a tu."),
    ("Deep relaxation &amp; stress release", "Relajación profunda y alivio del estrés", "Relaxació profunda i alliberament de l'estrès"),
    ("Targeted work on back, neck &amp; shoulders", "Trabajo específico en espalda, cuello y hombros", "Treball específic a l'esquena, el coll i les espatlles"),
    ("Warm natural oils, calm music, soft light", "Aceites naturales templados, música suave, luz tenue", "Olis naturals tebis, música suau, llum tènue"),
    ("Holistic approach — body, breath &amp; mind", "Enfoque holístico — cuerpo, respiración y mente", "Enfocament holístic — cos, respiració i ment"),
    ("Book massage", "Reservar masaje", "Reservar massatge"),
    # --- journey
    ("What to expect <em>from arrival</em> to afterglow", "Qué esperar, <em>desde la llegada</em> hasta el después", "Què esperar, <em>des de l'arribada</em> fins al després"),
    ("Arrive &amp; unwind", "Llega y desconecta", "Arriba i desconnecta"),
    ("A warm welcome, herbal tea and a quiet moment to leave the city behind you.", "Una cálida bienvenida, una infusión y un momento de calma para dejar la ciudad atrás.", "Una càlida benvinguda, una infusió i un moment de calma per deixar la ciutat enrere."),
    ("A short consultation", "Una breve consulta", "Una breu consulta"),
    ("We talk about how you feel, your cycle or areas of tension, so your session fits you.", "Hablamos de cómo te sientes, de tu ciclo o de tus zonas de tensión, para que la sesión se adapte a ti.", "Parlem de com et sents, del teu cicle o de les teves zones de tensió, perquè la sessió s'adapti a tu."),
    ("<h4>Your ritual</h4>", "<h4>Tu ritual</h4>", "<h4>El teu ritual</h4>"),
    ("Steam, massage — or both. A private, unhurried space devoted entirely to you.", "Vapor, masaje — o ambos. Un espacio privado y sin prisas, dedicado solo a ti.", "Vapor, massatge — o tots dos. Un espai privat i sense presses, dedicat només a tu."),
    ("Rest &amp; integrate", "Descansa e integra", "Descansa i integra"),
    ("Time to rest, hydrate and take gentle aftercare tips home with you.", "Tiempo para descansar, hidratarte y llevarte a casa consejos de cuidado.", "Temps per descansar, hidratar-te i endur-te a casa consells de cura."),
    # --- quote
    ("“Caring for yourself is not indulgence — it is <em>coming home</em> to the body that carries you.”",
     "«Cuidarte no es un capricho — es <em>volver a casa</em>, al cuerpo que te sostiene.»",
     "«Cuidar-te no és un caprici — és <em>tornar a casa</em>, al cos que et sosté.»"),
    ("— The Sacra way", "— La filosofía Sacra", "— La filosofia Sacra"),
    # --- visit
    ("Hours &amp; location", "Horario y ubicación", "Horari i ubicació"),
    ("Come <em>visit</em> us", "Ven a <em>visitarnos</em>", "Vine a <em>visitar-nos</em>"),
    ("Tucked into the Gothic Quarter, right next to Milk Bar &amp; Bistro. Sessions are by appointment — message us to reserve your time.",
     "En pleno Barrio Gótico, justo al lado de Milk Bar &amp; Bistro. Las sesiones son con cita previa — escríbenos para reservar tu hora.",
     "En ple Barri Gòtic, just al costat del Milk Bar &amp; Bistro. Les sessions són amb cita prèvia — escriu-nos per reservar la teva hora."),
    ("<h3>Opening hours</h3>", "<h3>Horario</h3>", "<h3>Horari</h3>"),
    ("<small>Call</small>", "<small>Llámanos</small>", "<small>Truca'ns</small>"),
    ("<strong>Message to book</strong>", "<strong>Escríbenos para reservar</strong>", "<strong>Escriu-nos per reservar</strong>"),
    ("<small>Find us</small>", "<small>Dónde estamos</small>", "<small>On som</small>"),
    ("Next to Milk Bar &amp; Bistro<br/>Gothic Quarter, Barcelona", "Al lado de Milk Bar &amp; Bistro<br/>Barrio Gótico, Barcelona", "Al costat del Milk Bar &amp; Bistro<br/>Barri Gòtic, Barcelona"),
    ("Map — Sacra, next to Milk Bar & Bistro, Barcelona", "Mapa — Sacra, al lado de Milk Bar & Bistro, Barcelona", "Mapa — Sacra, al costat del Milk Bar & Bistro, Barcelona"),
    ("&z=17&output=embed", "&z=17&hl=es&output=embed", "&z=17&hl=ca&output=embed"),
    ("<span>Next to Milk Bar &amp; Bistro · Barcelona</span>", "<span>Al lado de Milk Bar &amp; Bistro · Barcelona</span>", "<span>Al costat del Milk Bar &amp; Bistro · Barcelona</span>"),
    ("Directions <span", "Cómo llegar <span", "Com arribar-hi <span"),
    # --- getting here
    ("Getting here", "Cómo llegar", "Com arribar-hi"),
    ("A few minutes from <em>everywhere</em>", "A pocos minutos de <em>todo</em>", "A pocs minuts de <em>tot</em>"),
    ("Walking times from our door, calculated on real walking routes.", "Tiempos a pie desde nuestra puerta, calculados sobre rutas reales.", "Temps a peu des de la nostra porta, calculats sobre rutes reals."),
    ("<h5>Bus</h5>", "<h5>Autobús</h5>", "<h5>Autobús</h5>"),
    ("Lines may vary during the Via Laietana works.", "Las líneas pueden variar durante las obras de Via Laietana.", "Les línies poden variar durant les obres de la Via Laietana."),
    ("Metro &amp; train", "Metro y tren", "Metro i tren"),
    ("<h5>Nearby</h5>", "<h5>Muy cerca</h5>", "<h5>Molt a prop</h5>"),
    ("<small>train</small>", "<small>tren</small>", "<small>tren</small>"),
    ("Barcelona Cathedral", "Catedral de Barcelona", "Catedral de Barcelona"),
    ("Barceloneta beach", "Playa de la Barceloneta", "Platja de la Barceloneta"),
    # --- faq
    ("Good to know", "Información útil", "Bo de saber"),
    ("Questions, <em>gently</em> answered", "Tus preguntas, <em>con calma</em>", "Les teves preguntes, <em>amb calma</em>"),
    ("What exactly is a yoni steam?", "¿Qué es exactamente el yoni steam?", "Què és exactament el yoni steam?"),
    ("Yoni steaming (also called vaginal or V-steam) is a traditional practice in which you sit above a bowl of warm, herb-infused steam. It's used for relaxation, comfort around the menstrual cycle and as a nurturing ritual of self-care. You stay covered with a robe the entire time.",
     "El yoni steam (también llamado vaporización vaginal o V-steam) es una práctica tradicional en la que te sientas sobre un recipiente con vapor templado de hierbas. Se utiliza para relajarse, para el bienestar durante el ciclo menstrual y como un ritual de autocuidado. Permaneces cubierta con un albornoz en todo momento.",
     "El yoni steam (també anomenat vaporització vaginal o V-steam) és una pràctica tradicional en què t'asseus sobre un recipient amb vapor tebi d'herbes. S'utilitza per relaxar-se, per al benestar durant el cicle menstrual i com un ritual d'autocura. Romans coberta amb un barnús en tot moment."),
    ("Is there anything I should prepare?", "¿Tengo que preparar algo?", "He de preparar alguna cosa?"),
    ("Come as you are. Wear something comfortable, drink some water beforehand and avoid booking a yoni steam while you're menstruating. We'll take care of everything else.",
     "Ven tal como eres. Lleva ropa cómoda, bebe agua antes de venir y evita reservar un yoni steam durante la menstruación. Del resto nos encargamos nosotras.",
     "Vine tal com ets. Porta roba còmoda, beu aigua abans de venir i evita reservar un yoni steam durant la menstruació. De la resta ens n'encarreguem nosaltres."),
    ("Who should not steam?", "¿Quién no debería hacer yoni steam?", "Qui no hauria de fer yoni steam?"),
    ("Yoni steam isn't recommended during pregnancy, menstruation, with an IUD (please ask us first), or with active infections. If you have any medical condition, please consult your doctor — and always let us know before your session.",
     "El yoni steam no se recomienda durante el embarazo, la menstruación, si llevas DIU (consúltanos antes) ni con infecciones activas. Si tienes alguna condición médica, consulta a tu médico — y avísanos siempre antes de la sesión.",
     "El yoni steam no es recomana durant l'embaràs, la menstruació, si portes DIU (consulta'ns abans) ni amb infeccions actives. Si tens alguna condició mèdica, consulta el teu metge — i avisa'ns sempre abans de la sessió."),
    ("When are you open?", "¿Cuál es vuestro horario?", "Quin és el vostre horari?"),
    ("We're open Tuesday to Sunday, 10:00 – 14:00 and 16:00 – 20:00, for both Yoni Steam and Therapeutic Massage. We're closed on Mondays.",
     "Abrimos de martes a domingo, de 10:00 a 14:00 y de 16:00 a 20:00, tanto para Yoni Steam como para masaje terapéutico. Los lunes cerramos.",
     "Obrim de dimarts a diumenge, de 10:00 a 14:00 i de 16:00 a 20:00, tant per al Yoni Steam com per al massatge terapèutic. Els dilluns tanquem."),
    ("How much does a session cost?", "¿Cuánto cuesta una sesión?", "Quant costa una sessió?"),
    ("Both Yoni Steam and Therapeutic Massage are €60 per hour.", "Tanto el Yoni Steam como el masaje terapéutico cuestan 60 € la hora.", "Tant el Yoni Steam com el massatge terapèutic costen 60 € l'hora."),
    ("How do I book?", "¿Cómo reservo?", "Com puc reservar?"),
    ("The easiest way is a WhatsApp message or a call to ", "Lo más fácil es enviarnos un WhatsApp o llamar al ", "El més fàcil és enviar-nos un WhatsApp o trucar al "),
    (". Tell us which ritual you'd like and your preferred time — we'll confirm right away.",
     ". Dinos qué ritual te apetece y a qué hora prefieres venir — te confirmamos enseguida.",
     ". Explica'ns quin ritual vols i a quina hora prefereixes venir — t'ho confirmem de seguida."),
    # --- cta
    ("Your time is now", "Tu momento es ahora", "El teu moment és ara"),
    ("Give yourself <em>this hour.</em>", "Regálate <em>esta hora.</em>", "Regala't <em>aquesta hora.</em>"),
    ("Message us on WhatsApp, choose your ritual and we'll prepare everything for your arrival.",
     "Escríbenos por WhatsApp, elige tu ritual y lo prepararemos todo para tu llegada.",
     "Escriu-nos per WhatsApp, tria el teu ritual i ho prepararem tot per a la teva arribada."),
    ("Call +34 656 368 444", "Llamar al +34 656 368 444", "Trucar al +34 656 368 444"),
    ("Follow @sacrabarcelona on Instagram", "Sigue a @sacrabarcelona en Instagram", "Segueix @sacrabarcelona a Instagram"),
    # --- footer
    ("Yoni steam rituals &amp; therapeutic wellness massage in the heart of Barcelona.",
     "Rituales de yoni steam y masaje terapéutico en el corazón de Barcelona.",
     "Rituals de yoni steam i massatge terapèutic al cor de Barcelona."),
    ("<h6>Hours</h6>", "<h6>Horario</h6>", "<h6>Horari</h6>"),
    ("€60 / hour", "60 € / hora", "60 € / hora"),
    ("<h6>Contact</h6>", "<h6>Contacto</h6>", "<h6>Contacte</h6>"),
    ("Next to Milk Bar &amp; Bistro,<br/>Barcelona", "Al lado de Milk Bar &amp; Bistro,<br/>Barcelona", "Al costat del Milk Bar &amp; Bistro,<br/>Barcelona"),
    ("Follow us on Instagram ✦", "Síguenos en Instagram ✦", "Segueix-nos a Instagram ✦"),
    # --- generic words last (shorter strings are applied after longer ones anyway)
    ("Rituals", "Rituales", "Rituals"),
]


def url(lang):
    return BASE + LANGS[lang]["dir"]


def rel(from_lang, to_lang):
    up = "../" if LANGS[from_lang]["dir"] else ""
    return (up + LANGS[to_lang]["dir"]) or "./"


def lang_switcher(lang):
    links = []
    for l, cfg in LANGS.items():
        cls = ' class="on" aria-current="page"' if l == lang else ""
        links.append(f'<a href="{rel(lang, l)}" hreflang="{l}" lang="{l}"{cls}>{cfg["label"]}</a>')
    return '<div class="lang">' + "".join(links) + "</div>"


def esc(t):
    return t.replace("&", "&amp;").replace('"', "&quot;")


def seo_block(lang):
    m = META[lang]
    og_img = BASE + "og.png"
    lines = [f'<link rel="canonical" href="{url(lang)}" />']
    for l in LANGS:
        lines.append(f'<link rel="alternate" hreflang="{l}" href="{url(l)}" />')
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{url("en")}" />')
    lines += [
        '<meta property="og:type" content="website" />',
        '<meta property="og:site_name" content="Sacra Barcelona" />',
        f'<meta property="og:title" content="{esc(m["title"])}" />',
        f'<meta property="og:description" content="{esc(m["desc"])}" />',
        f'<meta property="og:url" content="{url(lang)}" />',
        f'<meta property="og:image" content="{og_img}" />',
        '<meta property="og:image:width" content="1200" />',
        '<meta property="og:image:height" content="630" />',
        f'<meta property="og:locale" content="{LANGS[lang]["locale"]}" />',
        '<meta name="twitter:card" content="summary_large_image" />',
        f'<meta name="twitter:image" content="{og_img}" />',
        '<meta name="geo.region" content="ES-CT" />',
        '<meta name="geo.placename" content="Barcelona" />',
    ]
    ld = {
        "@context": "https://schema.org",
        "@type": "DaySpa",
        "@id": BASE + "#business",
        "name": "Sacra Barcelona",
        "url": url(lang),
        "image": og_img,
        "description": m["desc"],
        "telephone": PHONE,
        "priceRange": "€60",
        "currenciesAccepted": "EUR",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Barcelona",
            "addressRegion": "Catalonia",
            "addressCountry": "ES",
        },
        "areaServed": {"@type": "City", "name": "Barcelona"},
        "sameAs": [IG],
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification",
             "dayOfWeek": ["Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
             "opens": o, "closes": c}
            for o, c in (("10:00", "14:00"), ("16:00", "20:00"))
        ],
        "makesOffer": [
            {"@type": "Offer", "price": "60", "priceCurrency": "EUR",
             "itemOffered": {"@type": "Service", "name": m["steam_name"], "description": m["steam"]}},
            {"@type": "Offer", "price": "60", "priceCurrency": "EUR",
             "itemOffered": {"@type": "Service", "name": m["massage_name"], "description": m["massage"]}},
        ],
    }
    lines.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>")
    return "<!--SEO-->\n" + "\n".join(lines) + "\n<!--/SEO-->"


def apply_common(html, lang):
    m = META[lang]
    html = re.sub(r"<html lang=\"[a-z]+\">", f'<html lang="{lang}">', html, count=1)
    html = re.sub(r"<title>.*?</title>", f"<title>{m['title'].replace('&', '&amp;')}</title>", html, count=1)
    html = re.sub(r'<meta name="description" content="[^"]*" />',
                  f'<meta name="description" content="{esc(m["desc"])}" />', html, count=1)
    html = re.sub(r"<!--SEO-->.*?<!--/SEO-->", lambda _: seo_block(lang), html, count=1, flags=re.S)
    html = re.sub(r"<!--LANG-->.*?<!--/LANG-->", lambda _: "<!--LANG-->" + lang_switcher(lang) + "<!--/LANG-->",
                  html, flags=re.S)
    return html


def translate(html, lang):
    idx = 1 if lang == "es" else 2
    head, body = html.split("<body>", 1)
    missing = []
    for row in sorted(STRINGS, key=lambda r: -len(r[0])):
        en, tr = row[0], row[idx]
        if en not in body:
            missing.append(en)
            continue
        body = body.replace(en, tr)
    body, n = re.subn(r"  const T = \{.*?\};", lambda _: JS_T[lang], body, count=1)
    if n != 1:
        missing.append("JS const T")
    if missing:
        print(f"[{lang}] WARNING – not found in index.html (text changed?):")
        for s in missing:
            print("   -", s[:90])
    return head + "<body>" + body


def main():
    src_path = ROOT / "index.html"
    src = src_path.read_text(encoding="utf-8")

    src_path.write_text(apply_common(src, "en"), encoding="utf-8", newline="")
    for lang in ("es", "ca"):
        out = ROOT / LANGS[lang]["dir"] / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(apply_common(translate(src, lang), lang), encoding="utf-8", newline="")

    alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{url(l)}"/>' for l in LANGS)
    alt += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{url("en")}"/>'
    urls = "".join(f"\n  <url>\n    <loc>{url(l)}</loc>{alt}\n  </url>" for l in LANGS)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
        f"{urls}\n</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    print("Built: index.html, es/index.html, ca/index.html, sitemap.xml, robots.txt")


if __name__ == "__main__":
    sys.exit(main())
