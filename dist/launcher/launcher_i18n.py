"""The launcher's text in the six languages the MH3U games use.

Each entry is keyed by the English text exactly as launcher.py passes it to T(). Words in
{braces} are filled in at run time and must stay as they are in every language. A missing
translation falls back to English, and `python launcher.py --selftest` lists any gaps.

Translations other than English are machine-made and may read oddly; the launcher says so
on its Home tab. Corrections are welcome: change the text here and keep the {braces}.
"""

# (code, name shown in the language picker), English first
LANGUAGES = (
    ("en", "English"),
    ("fr", "Français"),
    ("de", "Deutsch"),
    ("it", "Italiano"),
    ("es", "Español"),
    ("ja", "日本語"),
)

STRINGS = {
    # ---- window, Home tab, language picker ----------------------------------------
    "version {v}": {
        "fr": "version {v}",
        "de": "Version {v}",
        "it": "versione {v}",
        "es": "versión {v}",
        "ja": "バージョン {v}",
    },
    "Language:": {
        "fr": "Langue :",
        "de": "Sprache:",
        "it": "Lingua:",
        "es": "Idioma:",
        "ja": "言語：",
    },
    "Translations other than English may be inaccurate.": {
        "fr": "Les traductions autres que l'anglais peuvent être inexactes.",
        "de": "Übersetzungen außer Englisch können ungenau sein.",
        "it": "Le traduzioni diverse dall'inglese potrebbero essere imprecise.",
        "es": "Las traducciones distintas del inglés pueden ser inexactas.",
        "ja": "英語以外の翻訳は不正確な場合があります。",
    },
    "Stop the server before changing the language.": {
        "fr": "Arrêtez le serveur avant de changer de langue.",
        "de": "Stoppe den Server, bevor du die Sprache änderst.",
        "it": "Arresta il server prima di cambiare lingua.",
        "es": "Detén el servidor antes de cambiar el idioma.",
        "ja": "言語を変更する前にサーバーを停止してください。",
    },
    "checking for updates…": {
        "fr": "recherche de mises à jour…",
        "de": "Suche nach Updates…",
        "it": "controllo aggiornamenti…",
        "es": "buscando actualizaciones…",
        "ja": "アップデートを確認中…",
    },
    "Update now": {
        "fr": "Mettre à jour",
        "de": "Jetzt aktualisieren",
        "it": "Aggiorna ora",
        "es": "Actualizar ahora",
        "ja": "今すぐアップデート",
    },
    "Home": {
        "fr": "Accueil",
        "de": "Start",
        "it": "Home",
        "es": "Inicio",
        "ja": "ホーム",
    },
    "What do you want to do?": {
        "fr": "Que voulez-vous faire ?",
        "de": "Was möchtest du tun?",
        "it": "Cosa vuoi fare?",
        "es": "¿Qué quieres hacer?",
        "ja": "何をしますか？",
    },
    "JOIN A GAME": {
        "fr": "REJOINDRE UNE PARTIE",
        "de": "SPIEL BEITRETEN",
        "it": "UNISCITI A UNA PARTITA",
        "es": "UNIRSE A UNA PARTIDA",
        "ja": "ゲームに参加",
    },
    "HOST A SERVER": {
        "fr": "HÉBERGER UN SERVEUR",
        "de": "SERVER HOSTEN",
        "it": "OSPITA UN SERVER",
        "es": "ALOJAR UN SERVIDOR",
        "ja": "サーバーを立てる",
    },
    "JOIN = play on the official server or a friend's.\nHOST = run the server for your friends.": {
        "fr": "REJOINDRE = jouer sur le serveur officiel ou celui d'un ami.\n"
              "HÉBERGER = faire tourner le serveur pour vos amis.",
        "de": "BEITRETEN = auf dem offiziellen Server oder dem eines Freundes spielen.\n"
              "HOSTEN = den Server für deine Freunde betreiben.",
        "it": "UNISCITI = gioca sul server ufficiale o su quello di un amico.\n"
              "OSPITA = avvia il server per i tuoi amici.",
        "es": "UNIRSE = jugar en el servidor oficial o en el de un amigo.\n"
              "ALOJAR = ejecutar el servidor para tus amigos.",
        "ja": "「ゲームに参加」：公式サーバーかフレンドのサーバーで遊びます。\n"
              "「サーバーを立てる」：フレンドのためにサーバーを動かします。",
    },

    # ---- Join tab -------------------------------------------------------------------
    "Join": {
        "fr": "Rejoindre",
        "de": "Beitreten",
        "it": "Unisciti",
        "es": "Unirse",
        "ja": "参加",
    },
    "Where do you want to play?": {
        "fr": "Où voulez-vous jouer ?",
        "de": "Wo möchtest du spielen?",
        "it": "Dove vuoi giocare?",
        "es": "¿Dónde quieres jugar?",
        "ja": "どこで遊びますか？",
    },
    "Official server: checking…": {
        "fr": "Serveur officiel : vérification…",
        "de": "Offizieller Server: wird geprüft…",
        "it": "Server ufficiale: verifica in corso…",
        "es": "Servidor oficial: comprobando…",
        "ja": "公式サーバー：確認中…",
    },
    "A friend's server, IP:": {
        "fr": "Le serveur d'un ami, IP :",
        "de": "Server eines Freundes, IP:",
        "it": "Server di un amico, IP:",
        "es": "Servidor de un amigo, IP:",
        "ja": "フレンドのサーバー、IP：",
    },
    "Ask the host for their Tailscale (100.x), Radmin (26.x), LAN or public IP.": {
        "fr": "Demandez à l'hôte son IP Tailscale (100.x), Radmin (26.x), LAN ou publique.",
        "de": "Frag den Host nach seiner Tailscale- (100.x), Radmin- (26.x), LAN- oder öffentlichen IP.",
        "it": "Chiedi all'host il suo IP Tailscale (100.x), Radmin (26.x), LAN o pubblico.",
        "es": "Pide al anfitrión su IP de Tailscale (100.x), Radmin (26.x), LAN o pública.",
        "ja": "ホストにTailscale（100.x）、Radmin（26.x）、LAN、またはグローバルIPを聞いてください。",
    },
    "Add the official event quests to my game (your own quests are never changed)": {
        "fr": "Ajouter les quêtes d'événement officielles à mon jeu (vos propres quêtes ne sont jamais modifiées)",
        "de": "Die offiziellen Event-Quests zu meinem Spiel hinzufügen (deine eigenen Quests werden nie verändert)",
        "it": "Aggiungi le missioni evento ufficiali al mio gioco (le tue missioni non vengono mai modificate)",
        "es": "Añadir las misiones de evento oficiales a mi juego (tus propias misiones nunca se modifican)",
        "ja": "公式イベントクエストをゲームに追加する（自分のクエストは変更されません）",
    },
    "Save + Play": {
        "fr": "Enregistrer + Jouer",
        "de": "Speichern + Spielen",
        "it": "Salva + Gioca",
        "es": "Guardar + Jugar",
        "ja": "保存してプレイ",
    },
    "Test connection": {
        "fr": "Tester la connexion",
        "de": "Verbindung testen",
        "it": "Prova connessione",
        "es": "Probar conexión",
        "ja": "接続テスト",
    },
    "[MH3U Online] That server isn't in the list anymore; pick one again.": {
        "fr": "[MH3U Online] Ce serveur n'est plus dans la liste ; choisissez-en un autre.",
        "de": "[MH3U Online] Dieser Server ist nicht mehr in der Liste; wähle erneut einen aus.",
        "it": "[MH3U Online] Quel server non è più nell'elenco; scegline di nuovo uno.",
        "es": "[MH3U Online] Ese servidor ya no está en la lista; elige otro.",
        "ja": "[MH3U Online] そのサーバーはリストにありません。もう一度選んでください。",
    },
    "[MH3U Online] ERROR: couldn't look up {name} ({err}). Check your internet connection.": {
        "fr": "[MH3U Online] ERREUR : impossible de trouver {name} ({err}). Vérifiez votre connexion Internet.",
        "de": "[MH3U Online] FEHLER: {name} konnte nicht aufgelöst werden ({err}). Prüfe deine Internetverbindung.",
        "it": "[MH3U Online] ERRORE: impossibile risolvere {name} ({err}). Controlla la connessione a Internet.",
        "es": "[MH3U Online] ERROR: no se pudo resolver {name} ({err}). Comprueba tu conexión a Internet.",
        "ja": "[MH3U Online] エラー：{name} が見つかりません（{err}）。インターネット接続を確認してください。",
    },
    "your friend's server": {
        "fr": "le serveur de votre ami",
        "de": "der Server deines Freundes",
        "it": "il server del tuo amico",
        "es": "el servidor de tu amigo",
        "ja": "フレンドのサーバー",
    },
    "[Test] Type your friend's IP first.": {
        "fr": "[Test] Saisissez d'abord l'IP de votre ami.",
        "de": "[Test] Gib zuerst die IP deines Freundes ein.",
        "it": "[Test] Inserisci prima l'IP del tuo amico.",
        "es": "[Test] Escribe primero la IP de tu amigo.",
        "ja": "[Test] 先にフレンドのIPを入力してください。",
    },
    "[Test] Asking {name} ({ip}) on UDP {port} ...": {
        "fr": "[Test] Interrogation de {name} ({ip}) sur UDP {port}...",
        "de": "[Test] Frage {name} ({ip}) über UDP {port} ab ...",
        "it": "[Test] Interrogo {name} ({ip}) su UDP {port} ...",
        "es": "[Test] Consultando a {name} ({ip}) por UDP {port} ...",
        "ja": "[Test] {name}（{ip}）にUDP {port} で問い合わせ中...",
    },
    "[Test] OK: the server answered and sees you at {addr}. Your connection to it works.": {
        "fr": "[Test] OK : le serveur a répondu et vous voit à l'adresse {addr}. Votre connexion fonctionne.",
        "de": "[Test] OK: Der Server hat geantwortet und sieht dich unter {addr}. Deine Verbindung funktioniert.",
        "it": "[Test] OK: il server ha risposto e ti vede come {addr}. La connessione funziona.",
        "es": "[Test] OK: el servidor respondió y te ve en {addr}. Tu conexión funciona.",
        "ja": "[Test] OK：サーバーが応答し、あなたを {addr} として認識しました。接続は正常です。",
    },
    "[Test] FAILED ({info}). Either the server is down, or something on your side blocks UDP: "
    "a firewall, a VPN, or a school/work network.": {
        "fr": "[Test] ÉCHEC ({info}). Soit le serveur est hors ligne, soit quelque chose de votre côté "
              "bloque l'UDP : un pare-feu, un VPN ou un réseau d'école/de travail.",
        "de": "[Test] FEHLGESCHLAGEN ({info}). Entweder ist der Server offline, oder etwas auf deiner "
              "Seite blockiert UDP: eine Firewall, ein VPN oder ein Schul-/Firmennetz.",
        "it": "[Test] FALLITO ({info}). O il server è offline, oppure qualcosa dalla tua parte blocca "
              "l'UDP: un firewall, una VPN o una rete scolastica/aziendale.",
        "es": "[Test] FALLÓ ({info}). O el servidor está caído, o algo de tu lado bloquea UDP: "
              "un firewall, una VPN o una red escolar/de trabajo.",
        "ja": "[Test] 失敗（{info}）。サーバーが停止しているか、ファイアウォール、VPN、学校や職場の"
              "ネットワークなど、あなたの側でUDPがブロックされています。",
    },
    "[Test] FAILED ({info}). Check that your friend's server is running, that their router forwards "
    "UDP 1223, 1224 and {port} to their PC, and their firewall allows them.": {
        "fr": "[Test] ÉCHEC ({info}). Vérifiez que le serveur de votre ami est lancé, que son routeur "
              "redirige les ports UDP 1223, 1224 et {port} vers son PC, et que son pare-feu les autorise.",
        "de": "[Test] FEHLGESCHLAGEN ({info}). Prüfe, ob der Server deines Freundes läuft, ob sein Router "
              "UDP 1223, 1224 und {port} an seinen PC weiterleitet und ob seine Firewall sie zulässt.",
        "it": "[Test] FALLITO ({info}). Controlla che il server del tuo amico sia avviato, che il suo "
              "router inoltri le porte UDP 1223, 1224 e {port} al suo PC e che il suo firewall le consenta.",
        "es": "[Test] FALLÓ ({info}). Comprueba que el servidor de tu amigo esté en marcha, que su router "
              "redirija UDP 1223, 1224 y {port} a su PC y que su firewall los permita.",
        "ja": "[Test] 失敗（{info}）。フレンドのサーバーが起動しているか、ルーターがUDP 1223、1224、"
              "{port} をそのPCに転送しているか、ファイアウォールで許可されているかを確認してください。",
    },
    "[Test] Server status: {status}": {
        "fr": "[Test] État du serveur : {status}",
        "de": "[Test] Serverstatus: {status}",
        "it": "[Test] Stato del server: {status}",
        "es": "[Test] Estado del servidor: {status}",
        "ja": "[Test] サーバーの状態：{status}",
    },
    "[Test] Status page didn't answer ({err}).": {
        "fr": "[Test] La page d'état n'a pas répondu ({err}).",
        "de": "[Test] Die Statusseite hat nicht geantwortet ({err}).",
        "it": "[Test] La pagina di stato non ha risposto ({err}).",
        "es": "[Test] La página de estado no respondió ({err}).",
        "ja": "[Test] 状態ページが応答しませんでした（{err}）。",
    },
    "[Events] Skipped the event quests ({err}).": {
        "fr": "[Events] Quêtes d'événement ignorées ({err}).",
        "de": "[Events] Event-Quests übersprungen ({err}).",
        "it": "[Events] Missioni evento saltate ({err}).",
        "es": "[Events] Se omitieron las misiones de evento ({err}).",
        "ja": "[Events] イベントクエストをスキップしました（{err}）。",
    },
    "Official server: not available yet.": {
        "fr": "Serveur officiel : pas encore disponible.",
        "de": "Offizieller Server: noch nicht verfügbar.",
        "it": "Server ufficiale: non ancora disponibile.",
        "es": "Servidor oficial: aún no disponible.",
        "ja": "公式サーバー：まだ利用できません。",
    },
    "Official server: couldn't load the server list (offline?).": {
        "fr": "Serveur officiel : impossible de charger la liste des serveurs (hors ligne ?).",
        "de": "Offizieller Server: Serverliste konnte nicht geladen werden (offline?).",
        "it": "Server ufficiale: impossibile caricare l'elenco dei server (offline?).",
        "es": "Servidor oficial: no se pudo cargar la lista de servidores (¿sin conexión?).",
        "ja": "公式サーバー：サーバーリストを読み込めませんでした（オフライン？）。",
    },
    "checking…": {
        "fr": "vérification…",
        "de": "wird geprüft…",
        "it": "verifica…",
        "es": "comprobando…",
        "ja": "確認中…",
    },
    "Official server: {name}": {
        "fr": "Serveur officiel : {name}",
        "de": "Offizieller Server: {name}",
        "it": "Server ufficiale: {name}",
        "es": "Servidor oficial: {name}",
        "ja": "公式サーバー：{name}",
    },
    "not responding": {
        "fr": "ne répond pas",
        "de": "antwortet nicht",
        "it": "non risponde",
        "es": "no responde",
        "ja": "応答なし",
    },

    # ---- server status line -----------------------------------------------------------
    "status unreadable": {
        "fr": "état illisible",
        "de": "Status unlesbar",
        "it": "stato illeggibile",
        "es": "estado ilegible",
        "ja": "状態を読み取れません",
    },
    "1 hunter": {
        "fr": "1 chasseur",
        "de": "1 Jäger",
        "it": "1 cacciatore",
        "es": "1 cazador",
        "ja": "1人",
    },
    "{n} hunters": {
        "fr": "{n} chasseurs",
        "de": "{n} Jäger",
        "it": "{n} cacciatori",
        "es": "{n} cazadores",
        "ja": "{n}人",
    },
    "1 room": {
        "fr": "1 salle",
        "de": "1 Raum",
        "it": "1 stanza",
        "es": "1 sala",
        "ja": "1部屋",
    },
    "{n} rooms": {
        "fr": "{n} salles",
        "de": "{n} Räume",
        "it": "{n} stanze",
        "es": "{n} salas",
        "ja": "{n}部屋",
    },
    "{hunters} online · {rooms}": {
        "fr": "{hunters} en ligne · {rooms}",
        "de": "{hunters} online · {rooms}",
        "it": "{hunters} online · {rooms}",
        "es": "{hunters} en línea · {rooms}",
        "ja": "オンライン {hunters}・{rooms}",
    },

    # ---- event quests -------------------------------------------------------------------
    "[Events] Couldn't get the event quest list ({err}); using the saved copy.": {
        "fr": "[Events] Impossible d'obtenir la liste des quêtes d'événement ({err}) ; utilisation de la copie enregistrée.",
        "de": "[Events] Event-Quest-Liste nicht abrufbar ({err}); die gespeicherte Kopie wird verwendet.",
        "it": "[Events] Impossibile ottenere l'elenco delle missioni evento ({err}); uso la copia salvata.",
        "es": "[Events] No se pudo obtener la lista de misiones de evento ({err}); se usa la copia guardada.",
        "ja": "[Events] イベントクエストのリストを取得できません（{err}）。保存済みのコピーを使います。",
    },
    "[Events] Couldn't download {file} ({err}).": {
        "fr": "[Events] Impossible de télécharger {file} ({err}).",
        "de": "[Events] {file} konnte nicht heruntergeladen werden ({err}).",
        "it": "[Events] Impossibile scaricare {file} ({err}).",
        "es": "[Events] No se pudo descargar {file} ({err}).",
        "ja": "[Events] {file} をダウンロードできません（{err}）。",
    },
    "[Events] Skipped {err}.": {
        "fr": "[Events] Ignoré : {err}.",
        "de": "[Events] Übersprungen: {err}.",
        "it": "[Events] Saltato: {err}.",
        "es": "[Events] Omitido: {err}.",
        "ja": "[Events] スキップ：{err}。",
    },
    "[Events] Event quests for the Japanese game: {n} ready.": {
        "fr": "[Events] Quêtes d'événement pour le jeu japonais : {n} prêtes.",
        "de": "[Events] Event-Quests für das japanische Spiel: {n} bereit.",
        "it": "[Events] Missioni evento per il gioco giapponese: {n} pronte.",
        "es": "[Events] Misiones de evento para el juego japonés: {n} listas.",
        "ja": "[Events] 日本版ゲーム用のイベントクエスト：{n} 件を準備しました。",
    },
    "[Events] Couldn't write the event quests for the Japanese game ({err}).": {
        "fr": "[Events] Impossible d'écrire les quêtes d'événement pour le jeu japonais ({err}).",
        "de": "[Events] Die Event-Quests für das japanische Spiel konnten nicht geschrieben werden ({err}).",
        "it": "[Events] Impossibile scrivere le missioni evento per il gioco giapponese ({err}).",
        "es": "[Events] No se pudieron escribir las misiones de evento para el juego japonés ({err}).",
        "ja": "[Events] 日本版ゲーム用のイベントクエストを書き込めませんでした（{err}）。",
    },
    "{name}: checksum doesn't match the list": {
        "fr": "{name} : la somme de contrôle ne correspond pas à la liste",
        "de": "{name}: Prüfsumme stimmt nicht mit der Liste überein",
        "it": "{name}: il checksum non corrisponde all'elenco",
        "es": "{name}: la suma de verificación no coincide con la lista",
        "ja": "{name}：チェックサムがリストと一致しません",
    },
    "{name}: not a quest file": {
        "fr": "{name} : n'est pas un fichier de quête",
        "de": "{name}: keine Quest-Datei",
        "it": "{name}: non è un file missione",
        "es": "{name}: no es un archivo de misión",
        "ja": "{name}：クエストファイルではありません",
    },
    "{name}: quest number {no} is outside {range}": {
        "fr": "{name} : le numéro de quête {no} est hors de {range}",
        "de": "{name}: Questnummer {no} liegt außerhalb von {range}",
        "it": "{name}: il numero di missione {no} è fuori da {range}",
        "es": "{name}: el número de misión {no} está fuera de {range}",
        "ja": "{name}：クエスト番号 {no} が範囲外です（{range}）",
    },
    "{name}: too big for a quest slot": {
        "fr": "{name} : trop gros pour un emplacement de quête",
        "de": "{name}: zu groß für einen Quest-Platz",
        "it": "{name}: troppo grande per uno slot missione",
        "es": "{name}: demasiado grande para un espacio de misión",
        "ja": "{name}：クエスト枠に入りきりません",
    },
    "[Events] Cemu is open; close it to update the event quests.": {
        "fr": "[Events] Cemu est ouvert ; fermez-le pour mettre à jour les quêtes d'événement.",
        "de": "[Events] Cemu ist geöffnet; schließe es, um die Event-Quests zu aktualisieren.",
        "it": "[Events] Cemu è aperto; chiudilo per aggiornare le missioni evento.",
        "es": "[Events] Cemu está abierto; ciérralo para actualizar las misiones de evento.",
        "ja": "[Events] Cemuが開いています。イベントクエストを更新するには閉じてください。",
    },
    "[Events] Couldn't find your US/EU game's files, so Capcom's event quests weren't added this time.": {
        "fr": "[Events] Fichiers de votre jeu US/EU introuvables : les quêtes d'événement de Capcom n'ont pas été ajoutées cette fois.",
        "de": "[Events] Die Dateien deines US/EU-Spiels wurden nicht gefunden, daher wurden die Event-Quests von Capcom diesmal nicht hinzugefügt.",
        "it": "[Events] File del tuo gioco US/EU non trovati: le missioni evento di Capcom non sono state aggiunte questa volta.",
        "es": "[Events] No se encontraron los archivos de tu juego US/EU, así que esta vez no se añadieron las misiones de evento de Capcom.",
        "ja": "[Events] 北米版/欧州版ゲームのファイルが見つからないため、今回はカプコンのイベントクエストを追加しませんでした。",
    },
    "[Events] Couldn't update the event quests in {key} ({err}).": {
        "fr": "[Events] Impossible de mettre à jour les quêtes d'événement dans {key} ({err}).",
        "de": "[Events] Event-Quests in {key} konnten nicht aktualisiert werden ({err}).",
        "it": "[Events] Impossibile aggiornare le missioni evento in {key} ({err}).",
        "es": "[Events] No se pudieron actualizar las misiones de evento en {key} ({err}).",
        "ja": "[Events] {key} のイベントクエストを更新できません（{err}）。",
    },
    "[Events] Note: {note}.": {
        "fr": "[Events] Remarque : {note}.",
        "de": "[Events] Hinweis: {note}.",
        "it": "[Events] Nota: {note}.",
        "es": "[Events] Nota: {note}.",
        "ja": "[Events] 注意：{note}。",
    },
    "{name} is a renamed copy of {other}, so the game skips it; the launcher puts no quests there": {
        "fr": "{name} est une copie renommée de {other}, donc le jeu l'ignore ; le lanceur n'y met "
              "aucune quête",
        "de": "{name} ist eine umbenannte Kopie von {other}, daher überspringt das Spiel sie; der "
              "Launcher legt dort keine Quests ab",
        "it": "{name} è una copia rinominata di {other}, quindi il gioco la salta; il launcher non vi "
              "mette missioni",
        "es": "{name} es una copia renombrada de {other}, así que el juego la omite; el lanzador no pone "
              "misiones ahí",
        "ja": "{name} は {other} の名前を変えたコピーなので、ゲームは読み込みません。ランチャーはここに"
              "クエストを入れません",
    },
    "{name} looks damaged; left alone": {
        "fr": "{name} semble endommagé ; laissé tel quel",
        "de": "{name} scheint beschädigt; unverändert gelassen",
        "it": "{name} sembra danneggiato; lasciato invariato",
        "es": "{name} parece dañado; se deja como está",
        "ja": "{name} が壊れているようです。変更しません",
    },
    "quest {no} is already in your packs (not added by the launcher); left alone": {
        "fr": "la quête {no} est déjà dans vos packs (pas ajoutée par le lanceur) ; laissée telle quelle",
        "de": "Quest {no} ist bereits in deinen Paketen (nicht vom Launcher hinzugefügt); unverändert gelassen",
        "it": "la missione {no} è già nei tuoi pacchetti (non aggiunta dal launcher); lasciata invariata",
        "es": "la misión {no} ya está en tus paquetes (no la añadió el lanzador); se deja como está",
        "ja": "クエスト {no} はすでにパックにあります（ランチャーが追加したものではありません）。変更しません",
    },
    "no free event quest slot for quest {no}": {
        "fr": "aucun emplacement de quête d'événement libre pour la quête {no}",
        "de": "kein freier Event-Quest-Platz für Quest {no}",
        "it": "nessuno slot missione evento libero per la missione {no}",
        "es": "no hay espacio libre de misión de evento para la misión {no}",
        "ja": "クエスト {no} を入れるイベントクエストの空き枠がありません",
    },
    "[Events] Event quests in save {save}: {added} added, {updated} updated, {removed} removed "
    "({n} installed).": {
        "fr": "[Events] Quêtes d'événement dans la sauvegarde {save} : {added} ajoutée(s), "
              "{updated} mise(s) à jour, {removed} retirée(s) ({n} installée(s)).",
        "de": "[Events] Event-Quests im Spielstand {save}: {added} hinzugefügt, {updated} aktualisiert, "
              "{removed} entfernt ({n} installiert).",
        "it": "[Events] Missioni evento nel salvataggio {save}: {added} aggiunte, {updated} aggiornate, "
              "{removed} rimosse ({n} installate).",
        "es": "[Events] Misiones de evento en la partida {save}: {added} añadidas, {updated} actualizadas, "
              "{removed} eliminadas ({n} instaladas).",
        "ja": "[Events] セーブ {save} のイベントクエスト：追加 {added}、更新 {updated}、削除 {removed}"
              "（インストール済み {n}）。",
    },

    # ---- starting the game ----------------------------------------------------------------
    "[MH3U Online] No MH3U game found in this bundle yet.\n"
    "  Cemu will still open, but its game list stays empty until you add\n"
    "  YOUR own legal MH3U dump. Two ways:\n"
    "    1) copy your dump's code/content/meta folders into:\n"
    "         {gamedir}\n"
    "    2) or in Cemu: Options > General Settings > Game Paths > add its folder": {
        "fr": "[MH3U Online] Aucun jeu MH3U trouvé dans ce pack pour l'instant.\n"
              "  Cemu s'ouvrira quand même, mais sa liste de jeux restera vide tant que vous\n"
              "  n'aurez pas ajouté VOTRE propre copie légale de MH3U. Deux façons :\n"
              "    1) copiez les dossiers code/content/meta de votre copie dans :\n"
              "         {gamedir}\n"
              "    2) ou dans Cemu : Options > General Settings > Game Paths > ajoutez son dossier",
        "de": "[MH3U Online] In diesem Paket wurde noch kein MH3U-Spiel gefunden.\n"
              "  Cemu öffnet sich trotzdem, aber die Spieleliste bleibt leer, bis du\n"
              "  DEINEN eigenen legalen MH3U-Dump hinzufügst. Zwei Wege:\n"
              "    1) kopiere die Ordner code/content/meta deines Dumps nach:\n"
              "         {gamedir}\n"
              "    2) oder in Cemu: Options > General Settings > Game Paths > seinen Ordner hinzufügen",
        "it": "[MH3U Online] Nessun gioco MH3U trovato in questo pacchetto.\n"
              "  Cemu si aprirà comunque, ma l'elenco dei giochi resterà vuoto finché non\n"
              "  aggiungi il TUO dump legale di MH3U. Due modi:\n"
              "    1) copia le cartelle code/content/meta del tuo dump in:\n"
              "         {gamedir}\n"
              "    2) oppure in Cemu: Options > General Settings > Game Paths > aggiungi la sua cartella",
        "es": "[MH3U Online] Todavía no hay ningún juego MH3U en este paquete.\n"
              "  Cemu se abrirá igualmente, pero su lista de juegos estará vacía hasta que\n"
              "  añadas TU propia copia legal de MH3U. Dos formas:\n"
              "    1) copia las carpetas code/content/meta de tu copia en:\n"
              "         {gamedir}\n"
              "    2) o en Cemu: Options > General Settings > Game Paths > añade su carpeta",
        "ja": "[MH3U Online] このパックにはまだMH3Uのゲームがありません。\n"
              "  Cemuは起動しますが、あなた自身が正規に吸い出したMH3Uを追加するまで\n"
              "  ゲームリストは空のままです。方法は2つ：\n"
              "    1) 吸い出したデータの code/content/meta フォルダーを次の場所にコピー：\n"
              "         {gamedir}\n"
              "    2) またはCemuの Options > General Settings > Game Paths でそのフォルダーを追加",
    },
    "[MH3U Online] Your Cemu account has no online identity yet — setting one up...": {
        "fr": "[MH3U Online] Votre compte Cemu n'a pas encore d'identité en ligne — création en cours...",
        "de": "[MH3U Online] Dein Cemu-Konto hat noch keine Online-Identität – sie wird eingerichtet ...",
        "it": "[MH3U Online] Il tuo account Cemu non ha ancora un'identità online: la sto creando...",
        "es": "[MH3U Online] Tu cuenta de Cemu aún no tiene identidad en línea; configurándola...",
        "ja": "[MH3U Online] Cemuのアカウントにオンライン用のIDがまだありません。設定しています...",
    },
    "[MH3U Online] First run — creating your unique online identity...": {
        "fr": "[MH3U Online] Premier lancement — création de votre identité en ligne unique...",
        "de": "[MH3U Online] Erster Start – deine eindeutige Online-Identität wird erstellt ...",
        "it": "[MH3U Online] Primo avvio: creo la tua identità online unica...",
        "es": "[MH3U Online] Primer inicio: creando tu identidad en línea única...",
        "ja": "[MH3U Online] 初回起動：あなた専用のオンラインIDを作成しています...",
    },
    "[MH3U Online] Identity ready (NEX PID {pid}).": {
        "fr": "[MH3U Online] Identité prête (NEX PID {pid}).",
        "de": "[MH3U Online] Identität bereit (NEX PID {pid}).",
        "it": "[MH3U Online] Identità pronta (NEX PID {pid}).",
        "es": "[MH3U Online] Identidad lista (NEX PID {pid}).",
        "ja": "[MH3U Online] IDの準備ができました（NEX PID {pid}）。",
    },
    "[MH3U Online] Turned on the graphic pack {pack}.": {
        "fr": "[MH3U Online] Pack graphique {pack} activé.",
        "de": "[MH3U Online] Grafikpaket {pack} eingeschaltet.",
        "it": "[MH3U Online] Pacchetto grafico {pack} attivato.",
        "es": "[MH3U Online] Paquete gráfico {pack} activado.",
        "ja": "[MH3U Online] グラフィックパック {pack} を有効にしました。",
    },
    "[MH3U Online] Couldn't turn on the graphic packs ({err}).": {
        "fr": "[MH3U Online] Impossible d'activer les packs graphiques ({err}).",
        "de": "[MH3U Online] Die Grafikpakete konnten nicht eingeschaltet werden ({err}).",
        "it": "[MH3U Online] Impossibile attivare i pacchetti grafici ({err}).",
        "es": "[MH3U Online] No se pudieron activar los paquetes gráficos ({err}).",
        "ja": "[MH3U Online] グラフィックパックを有効にできませんでした（{err}）。",
    },
    "[MH3U Online] Added the quest names from your game to the event quest fix.": {
        "fr": "[MH3U Online] Noms de quêtes de votre jeu ajoutés au correctif des quêtes d'événement.",
        "de": "[MH3U Online] Die Questnamen aus deinem Spiel wurden zum Event-Quest-Fix hinzugefügt.",
        "it": "[MH3U Online] Nomi delle missioni del tuo gioco aggiunti alla correzione delle missioni evento.",
        "es": "[MH3U Online] Se añadieron los nombres de misión de tu juego al arreglo de misiones de evento.",
        "ja": "[MH3U Online] ゲーム内のクエスト名をイベントクエスト修正に追加しました。",
    },
    "[MH3U Online] Couldn't add quest names to the event quest fix ({err}).": {
        "fr": "[MH3U Online] Impossible d'ajouter les noms de quêtes au correctif des quêtes d'événement ({err}).",
        "de": "[MH3U Online] Die Questnamen konnten nicht zum Event-Quest-Fix hinzugefügt werden ({err}).",
        "it": "[MH3U Online] Impossibile aggiungere i nomi delle missioni alla correzione delle missioni evento ({err}).",
        "es": "[MH3U Online] No se pudieron añadir los nombres de misión al arreglo de misiones de evento ({err}).",
        "ja": "[MH3U Online] イベントクエスト修正にクエスト名を追加できませんでした（{err}）。",
    },
    "[MH3U Online] Saved host = {host}": {
        "fr": "[MH3U Online] Hôte enregistré = {host}",
        "de": "[MH3U Online] Gespeicherter Host = {host}",
        "it": "[MH3U Online] Host salvato = {host}",
        "es": "[MH3U Online] Anfitrión guardado = {host}",
        "ja": "[MH3U Online] 保存したホスト = {host}",
    },
    "[MH3U Online] WARNING: no host IP set — enter the host's IP and Save first.": {
        "fr": "[MH3U Online] ATTENTION : aucune IP d'hôte définie — saisissez l'IP de l'hôte et enregistrez d'abord.",
        "de": "[MH3U Online] WARNUNG: keine Host-IP gesetzt – gib zuerst die IP des Hosts ein und speichere.",
        "it": "[MH3U Online] ATTENZIONE: nessun IP host impostato; inserisci prima l'IP dell'host e salva.",
        "es": "[MH3U Online] AVISO: no hay IP de anfitrión; escribe primero la IP del anfitrión y guarda.",
        "ja": "[MH3U Online] 警告：ホストのIPが設定されていません。先にホストのIPを入力して保存してください。",
    },
    "[MH3U Online] (launch suppressed)": {
        "fr": "[MH3U Online] (lancement désactivé)",
        "de": "[MH3U Online] (Start unterdrückt)",
        "it": "[MH3U Online] (avvio disattivato)",
        "es": "[MH3U Online] (inicio desactivado)",
        "ja": "[MH3U Online] （起動は省略）",
    },
    "[MH3U Online] ERROR: {exe} not found next to the launcher.": {
        "fr": "[MH3U Online] ERREUR : {exe} introuvable à côté du lanceur.",
        "de": "[MH3U Online] FEHLER: {exe} nicht neben dem Launcher gefunden.",
        "it": "[MH3U Online] ERRORE: {exe} non trovato accanto al launcher.",
        "es": "[MH3U Online] ERROR: no se encontró {exe} junto al lanzador.",
        "ja": "[MH3U Online] エラー：ランチャーと同じ場所に {exe} がありません。",
    },
    "[MH3U Online] Host = {ip} — launching Cemu...": {
        "fr": "[MH3U Online] Hôte = {ip} — lancement de Cemu...",
        "de": "[MH3U Online] Host = {ip} – Cemu wird gestartet ...",
        "it": "[MH3U Online] Host = {ip}: avvio di Cemu...",
        "es": "[MH3U Online] Anfitrión = {ip}: iniciando Cemu...",
        "ja": "[MH3U Online] ホスト = {ip}：Cemuを起動しています...",
    },
    "[MH3U Online] ERROR launching Cemu: {err}": {
        "fr": "[MH3U Online] ERREUR au lancement de Cemu : {err}",
        "de": "[MH3U Online] FEHLER beim Starten von Cemu: {err}",
        "it": "[MH3U Online] ERRORE durante l'avvio di Cemu: {err}",
        "es": "[MH3U Online] ERROR al iniciar Cemu: {err}",
        "ja": "[MH3U Online] Cemuの起動エラー：{err}",
    },

    # ---- Host tab -------------------------------------------------------------------------
    "Host": {
        "fr": "Héberger",
        "de": "Hosten",
        "it": "Ospita",
        "es": "Alojar",
        "ja": "ホスト",
    },
    "server.exe is missing from this folder.": {
        "fr": "server.exe est absent de ce dossier.",
        "de": "server.exe fehlt in diesem Ordner.",
        "it": "server.exe manca in questa cartella.",
        "es": "Falta server.exe en esta carpeta.",
        "ja": "このフォルダーに server.exe がありません。",
    },
    "The all-in-one bundle ships server.exe next to this launcher.\nIf it's gone (antivirus "
    "quarantine or a partial unzip), re-download\nthe latest bundle from Releases and extract it fully.": {
        "fr": "Le pack complet fournit server.exe à côté de ce lanceur.\nS'il a disparu (quarantaine "
              "antivirus ou extraction partielle), retéléchargez\nle dernier pack depuis Releases et "
              "extrayez-le entièrement.",
        "de": "Das Komplettpaket enthält server.exe neben diesem Launcher.\nFehlt sie (Virenschutz-"
              "Quarantäne oder unvollständig entpackt), lade\ndas neueste Paket unter Releases erneut "
              "herunter und entpacke es vollständig.",
        "it": "Il pacchetto completo include server.exe accanto a questo launcher.\nSe manca (quarantena "
              "dell'antivirus o estrazione parziale), scarica di nuovo\nl'ultimo pacchetto da Releases "
              "ed estrailo completamente.",
        "es": "El paquete completo incluye server.exe junto a este lanzador.\nSi ha desaparecido "
              "(cuarentena del antivirus o descompresión parcial), vuelve a descargar\nel último "
              "paquete desde Releases y extráelo por completo.",
        "ja": "オールインワン版には、このランチャーと同じ場所に server.exe が入っています。\n"
              "ない場合（ウイルス対策による隔離や解凍の失敗）は、Releases から\n"
              "最新版をダウンロードし直して、すべて解凍してください。",
    },
    "Open Releases page": {
        "fr": "Ouvrir la page Releases",
        "de": "Releases-Seite öffnen",
        "it": "Apri la pagina Releases",
        "es": "Abrir la página de Releases",
        "ja": "Releases ページを開く",
    },
    "Which IP will friends connect to?": {
        "fr": "À quelle IP vos amis se connecteront-ils ?",
        "de": "Mit welcher IP verbinden sich deine Freunde?",
        "it": "A quale IP si collegheranno i tuoi amici?",
        "es": "¿A qué IP se conectarán tus amigos?",
        "ja": "フレンドが接続するIPはどれですか？",
    },
    "This PC only — 127.0.0.1": {
        "fr": "Ce PC uniquement — 127.0.0.1",
        "de": "Nur dieser PC – 127.0.0.1",
        "it": "Solo questo PC — 127.0.0.1",
        "es": "Solo este PC — 127.0.0.1",
        "ja": "このPCのみ — 127.0.0.1",
    },
    "or type any IP:": {
        "fr": "ou saisissez une IP :",
        "de": "oder gib eine IP ein:",
        "it": "oppure inserisci un IP:",
        "es": "o escribe cualquier IP:",
        "ja": "またはIPを入力：",
    },
    "Relay hunt traffic through this PC (experimental)": {
        "fr": "Relayer le trafic de chasse via ce PC (expérimental)",
        "de": "Jagd-Datenverkehr über diesen PC weiterleiten (experimentell)",
        "it": "Inoltra il traffico di caccia tramite questo PC (sperimentale)",
        "es": "Retransmitir el tráfico de caza a través de este PC (experimental)",
        "ja": "狩猟の通信をこのPC経由で中継する（試験的）",
    },
    "Friends won't need port forwarding, including on cellular / CGNAT,\nand players won't see each "
    "other's IP addresses. All hunt traffic\nuses your upload, and UDP 27100-27387 must be open too.": {
        "fr": "Vos amis n'auront pas besoin de redirection de ports, même en 4G / CGNAT,\net les joueurs "
              "ne verront pas les adresses IP des autres. Tout le trafic de chasse\nutilise votre débit "
              "montant, et les ports UDP 27100-27387 doivent aussi être ouverts.",
        "de": "Deine Freunde brauchen keine Portweiterleitung, auch nicht im Mobilfunk / CGNAT,\nund "
              "die Spieler sehen die IP-Adressen der anderen nicht. Der gesamte Jagd-Verkehr\nläuft "
              "über deinen Upload, und UDP 27100-27387 muss ebenfalls offen sein.",
        "it": "I tuoi amici non avranno bisogno del port forwarding, anche su rete mobile / CGNAT,\ne i "
              "giocatori non vedranno gli indirizzi IP degli altri. Tutto il traffico di caccia\nusa il "
              "tuo upload, e anche le porte UDP 27100-27387 devono essere aperte.",
        "es": "Tus amigos no necesitarán redirigir puertos, ni siquiera con datos móviles / CGNAT,\ny "
              "los jugadores no verán las IP de los demás. Todo el tráfico de caza\nusa tu subida, y "
              "también deben estar abiertos los puertos UDP 27100-27387.",
        "ja": "フレンドはポート開放が不要になり（モバイル回線やCGNATでも可）、\nプレイヤー同士の"
              "IPアドレスも見えなくなります。狩猟の通信はすべて\nあなたの上り回線を使い、"
              "UDP 27100-27387 の開放も必要です。",
    },
    "Start Server": {
        "fr": "Démarrer le serveur",
        "de": "Server starten",
        "it": "Avvia server",
        "es": "Iniciar servidor",
        "ja": "サーバー起動",
    },
    "Stop Server": {
        "fr": "Arrêter le serveur",
        "de": "Server stoppen",
        "it": "Arresta server",
        "es": "Detener servidor",
        "ja": "サーバー停止",
    },
    "Host + Play": {
        "fr": "Héberger + Jouer",
        "de": "Hosten + Spielen",
        "it": "Ospita + Gioca",
        "es": "Alojar + Jugar",
        "ja": "ホストしてプレイ",
    },
    "[Host] Server already running.": {
        "fr": "[Host] Le serveur tourne déjà.",
        "de": "[Host] Der Server läuft bereits.",
        "it": "[Host] Il server è già avviato.",
        "es": "[Host] El servidor ya está en marcha.",
        "ja": "[Host] サーバーはすでに起動しています。",
    },
    "[Host] ERROR: no server.exe or server.py found.": {
        "fr": "[Host] ERREUR : aucun server.exe ou server.py trouvé.",
        "de": "[Host] FEHLER: keine server.exe oder server.py gefunden.",
        "it": "[Host] ERRORE: nessun server.exe o server.py trovato.",
        "es": "[Host] ERROR: no se encontró server.exe ni server.py.",
        "ja": "[Host] エラー：server.exe も server.py も見つかりません。",
    },
    "Friends connect to:  {ip}": {
        "fr": "Vos amis se connectent à :  {ip}",
        "de": "Freunde verbinden sich mit:  {ip}",
        "it": "Gli amici si collegano a:  {ip}",
        "es": "Tus amigos se conectan a:  {ip}",
        "ja": "フレンドの接続先：  {ip}",
    },
    "[Host] Starting server ({kind}), advertising {ip} ...": {
        "fr": "[Host] Démarrage du serveur ({kind}), adresse annoncée {ip}...",
        "de": "[Host] Server wird gestartet ({kind}), angekündigte Adresse {ip} ...",
        "it": "[Host] Avvio del server ({kind}), indirizzo annunciato {ip} ...",
        "es": "[Host] Iniciando el servidor ({kind}), anunciando {ip} ...",
        "ja": "[Host] サーバーを起動中（{kind}）、公開するIP {ip} ...",
    },
    "[Host] Starting server ({kind}), advertising {ip}, relay ON ...": {
        "fr": "[Host] Démarrage du serveur ({kind}), adresse annoncée {ip}, relais ACTIVÉ...",
        "de": "[Host] Server wird gestartet ({kind}), angekündigte Adresse {ip}, Relay AN ...",
        "it": "[Host] Avvio del server ({kind}), indirizzo annunciato {ip}, relay ATTIVO ...",
        "es": "[Host] Iniciando el servidor ({kind}), anunciando {ip}, relé ACTIVADO ...",
        "ja": "[Host] サーバーを起動中（{kind}）、公開するIP {ip}、中継オン ...",
    },
    "[Host] ERROR starting server: {err}": {
        "fr": "[Host] ERREUR au démarrage du serveur : {err}",
        "de": "[Host] FEHLER beim Starten des Servers: {err}",
        "it": "[Host] ERRORE durante l'avvio del server: {err}",
        "es": "[Host] ERROR al iniciar el servidor: {err}",
        "ja": "[Host] サーバー起動エラー：{err}",
    },
    "[Host] Server stopped.": {
        "fr": "[Host] Serveur arrêté.",
        "de": "[Host] Server gestoppt.",
        "it": "[Host] Server arrestato.",
        "es": "[Host] Servidor detenido.",
        "ja": "[Host] サーバーを停止しました。",
    },
    "[Host] Stopping server ...": {
        "fr": "[Host] Arrêt du serveur...",
        "de": "[Host] Server wird gestoppt ...",
        "it": "[Host] Arresto del server ...",
        "es": "[Host] Deteniendo el servidor ...",
        "ja": "[Host] サーバーを停止中...",
    },
    "[Host] stop error: {err}": {
        "fr": "[Host] erreur d'arrêt : {err}",
        "de": "[Host] Fehler beim Stoppen: {err}",
        "it": "[Host] errore di arresto: {err}",
        "es": "[Host] error al detener: {err}",
        "ja": "[Host] 停止エラー：{err}",
    },

    # ---- updates --------------------------------------------------------------------------
    "Close Cemu, Cha-Cha and the server before updating.": {
        "fr": "Fermez Cemu, Cha-Cha et le serveur avant la mise à jour.",
        "de": "Schließe Cemu, Cha-Cha und den Server vor dem Update.",
        "it": "Chiudi Cemu, Cha-Cha e il server prima di aggiornare.",
        "es": "Cierra Cemu, Cha-Cha y el servidor antes de actualizar.",
        "ja": "アップデートの前にCemu、Cha-Chaとサーバーを閉じてください。",
    },
    "Updating": {
        "fr": "Mise à jour",
        "de": "Aktualisierung",
        "it": "Aggiornamento",
        "es": "Actualizando",
        "ja": "アップデート中",
    },
    "Downloading update {tag} …": {
        "fr": "Téléchargement de la mise à jour {tag}…",
        "de": "Update {tag} wird heruntergeladen …",
        "it": "Download dell'aggiornamento {tag} …",
        "es": "Descargando la actualización {tag} …",
        "ja": "アップデート {tag} をダウンロード中…",
    },
    "Update ready — the launcher will restart.": {
        "fr": "Mise à jour prête — le lanceur va redémarrer.",
        "de": "Update bereit – der Launcher startet neu.",
        "it": "Aggiornamento pronto: il launcher verrà riavviato.",
        "es": "Actualización lista: el lanzador se reiniciará.",
        "ja": "アップデートの準備ができました。ランチャーを再起動します。",
    },
    "Updated to {tag}.": {
        "fr": "Mis à jour vers {tag}.",
        "de": "Auf {tag} aktualisiert.",
        "it": "Aggiornato a {tag}.",
        "es": "Actualizado a {tag}.",
        "ja": "{tag} にアップデートしました。",
    },
    "up to date": {
        "fr": "à jour",
        "de": "aktuell",
        "it": "aggiornato",
        "es": "actualizado",
        "ja": "最新です",
    },
    "Update failed: {err}": {
        "fr": "Échec de la mise à jour : {err}",
        "de": "Update fehlgeschlagen: {err}",
        "it": "Aggiornamento non riuscito: {err}",
        "es": "La actualización falló: {err}",
        "ja": "アップデートに失敗しました：{err}",
    },
    "update check failed — offline?": {
        "fr": "échec de la recherche de mises à jour — hors ligne ?",
        "de": "Update-Prüfung fehlgeschlagen – offline?",
        "it": "controllo aggiornamenti non riuscito: offline?",
        "es": "no se pudo buscar actualizaciones: ¿sin conexión?",
        "ja": "アップデートを確認できません（オフライン？）",
    },
    "Update {tag} available": {
        "fr": "Mise à jour {tag} disponible",
        "de": "Update {tag} verfügbar",
        "it": "Aggiornamento {tag} disponibile",
        "es": "Actualización {tag} disponible",
        "ja": "アップデート {tag} があります",
    },
    "latest is {tag}": {
        "fr": "dernière version : {tag}",
        "de": "neueste Version: {tag}",
        "it": "ultima versione: {tag}",
        "es": "la última es {tag}",
        "ja": "最新は {tag}",
    },
    "  skip (in use): {m}": {
        "fr": "  ignoré (en cours d'utilisation) : {m}",
        "de": "  übersprungen (in Verwendung): {m}",
        "it": "  saltato (in uso): {m}",
        "es": "  omitido (en uso): {m}",
        "ja": "  スキップ（使用中）：{m}",
    },
    "Copy my logs": {
        "fr": "Copier mes journaux",
        "de": "Meine Logs kopieren",
        "it": "Copia i miei log",
        "es": "Copiar mis registros",
        "ja": "ログをコピー",
    },
    "[Logs] Copied. Paste them in Discord when you ask for help (IP addresses and your Windows "
    "user name are hidden). Also saved as {path}.": {
        "fr": "[Journaux] Copiés. Collez-les sur Discord quand vous demandez de l'aide (les "
              "adresses IP et votre nom d'utilisateur Windows sont masqués). Aussi enregistrés "
              "dans {path}.",
        "de": "[Logs] Kopiert. Füge sie in Discord ein, wenn du um Hilfe bittest (IP-Adressen und "
              "dein Windows-Benutzername sind ausgeblendet). Auch gespeichert als {path}.",
        "it": "[Log] Copiati. Incollali su Discord quando chiedi aiuto (gli indirizzi IP e il tuo "
              "nome utente di Windows sono nascosti). Salvati anche in {path}.",
        "es": "[Registros] Copiados. Pégalos en Discord cuando pidas ayuda (las direcciones IP y tu "
              "nombre de usuario de Windows están ocultos). También se guardaron en {path}.",
        "ja": "[ログ] コピーしました。助けを求めるときにDiscordに貼り付けてください（IPアドレスと"
              "Windowsのユーザー名は隠してあります）。{path} にも保存しました。",
    },
    "[Logs] Copied. Paste them in Discord when you ask for help (IP addresses and your Windows "
    "user name are hidden).": {
        "fr": "[Journaux] Copiés. Collez-les sur Discord quand vous demandez de l'aide (les "
              "adresses IP et votre nom d'utilisateur Windows sont masqués).",
        "de": "[Logs] Kopiert. Füge sie in Discord ein, wenn du um Hilfe bittest (IP-Adressen und "
              "dein Windows-Benutzername sind ausgeblendet).",
        "it": "[Log] Copiati. Incollali su Discord quando chiedi aiuto (gli indirizzi IP e il tuo "
              "nome utente di Windows sono nascosti).",
        "es": "[Registros] Copiados. Pégalos en Discord cuando pidas ayuda (las direcciones IP y tu "
              "nombre de usuario de Windows están ocultos).",
        "ja": "[ログ] コピーしました。助けを求めるときにDiscordに貼り付けてください（IPアドレスと"
              "Windowsのユーザー名は隠してあります）。",
    },
    "[Logs] Couldn't use the clipboard. Saved them as {path}: attach that file in Discord.": {
        "fr": "[Journaux] Impossible d'utiliser le presse-papiers. Enregistrés dans {path} : "
              "joignez ce fichier sur Discord.",
        "de": "[Logs] Die Zwischenablage ging nicht. Gespeichert als {path}: hänge diese Datei in "
              "Discord an.",
        "it": "[Log] Impossibile usare gli appunti. Salvati in {path}: allega quel file su Discord.",
        "es": "[Registros] No se pudo usar el portapapeles. Se guardaron en {path}: adjunta ese "
              "archivo en Discord.",
        "ja": "[ログ] クリップボードを使えませんでした。{path} に保存したので、そのファイルを"
              "Discordに添付してください。",
    },
    "[Logs] Couldn't copy or save them.": {
        "fr": "[Journaux] Impossible de les copier ou de les enregistrer.",
        "de": "[Logs] Sie konnten weder kopiert noch gespeichert werden.",
        "it": "[Log] Impossibile copiarli o salvarli.",
        "es": "[Registros] No se pudieron copiar ni guardar.",
        "ja": "[ログ] コピーも保存もできませんでした。",
    },
    "[Logs] Couldn't collect them ({err}).": {
        "fr": "[Journaux] Impossible de les rassembler ({err}).",
        "de": "[Logs] Sie konnten nicht gesammelt werden ({err}).",
        "it": "[Log] Impossibile raccoglierli ({err}).",
        "es": "[Registros] No se pudieron reunir ({err}).",
        "ja": "[ログ] 集められませんでした（{err}）。",
    },
    "  kept your Cemu settings ({m})": {
        "fr": "  vos réglages Cemu sont conservés ({m})",
        "de": "  deine Cemu-Einstellungen bleiben erhalten ({m})",
        "it": "  le tue impostazioni di Cemu sono state mantenute ({m})",
        "es": "  se conservan tus ajustes de Cemu ({m})",
        "ja": "  Cemuの設定はそのまま残しました（{m}）",
    },
    # ---- Cha-Cha (the native PC version) -------------------------------------------
    "Play with:": {
        "fr": "Jouer avec :",
        "de": "Spielen mit:",
        "it": "Gioca con:",
        "es": "Jugar con:",
        "ja": "使うもの：",
    },
    "Cha-Cha (native PC version, US or EU game)": {
        "fr": "Cha-Cha (version PC native, jeu US ou EU)",
        "de": "Cha-Cha (native PC-Version, US- oder EU-Spiel)",
        "it": "Cha-Cha (versione PC nativa, gioco USA o EU)",
        "es": "Cha-Cha (versión nativa de PC, juego de EE. UU. o europeo)",
        "ja": "Cha-Cha（PCネイティブ版、北米版または欧州版のゲーム）",
    },
    "Cha-Cha (native PC version, Japanese game)": {
        "fr": "Cha-Cha (version PC native, jeu japonais)",
        "de": "Cha-Cha (native PC-Version, japanisches Spiel)",
        "it": "Cha-Cha (versione PC nativa, gioco giapponese)",
        "es": "Cha-Cha (versión nativa de PC, juego japonés)",
        "ja": "Cha-Cha（PCネイティブ版、日本版のゲーム）",
    },
    "[Cha-Cha] Found your Japanese game but not its v96 update. Install the update in Cemu, or put the game and update folders (or a .wua) in the {folder} folder.": {
        "fr": "[Cha-Cha] Votre jeu japonais a été trouvé, mais pas sa mise à jour v96. Installez la mise à jour dans Cemu, ou placez les dossiers du jeu et de la mise à jour (ou un .wua) dans le dossier {folder}.",
        "de": "[Cha-Cha] Dein japanisches Spiel wurde gefunden, aber nicht sein Update v96. Installiere das Update in Cemu oder lege die Spiel- und Update-Ordner (oder eine .wua) in den Ordner {folder}.",
        "it": "[Cha-Cha] Ho trovato il tuo gioco giapponese ma non il suo aggiornamento v96. Installa l'aggiornamento in Cemu, oppure metti le cartelle del gioco e dell'aggiornamento (o un .wua) nella cartella {folder}.",
        "es": "[Cha-Cha] Se encontró tu juego japonés, pero no su actualización v96. Instala la actualización en Cemu, o pon las carpetas del juego y de la actualización (o un .wua) en la carpeta {folder}.",
        "ja": "[Cha-Cha] 日本版のゲームは見つかりましたが、v96アップデートが見つかりません。Cemuでアップデートをインストールするか、ゲームとアップデートのフォルダ（または.wua）を{folder}フォルダに入れてください。",
    },
    "[Cha-Cha] Your Japanese game's update is version {v}; Cha-Cha JP needs v96.": {
        "fr": "[Cha-Cha] La mise à jour de votre jeu japonais est la version {v} ; Cha-Cha JP a besoin de la v96.",
        "de": "[Cha-Cha] Das Update deines japanischen Spiels ist Version {v}; Cha-Cha JP braucht v96.",
        "it": "[Cha-Cha] L'aggiornamento del tuo gioco giapponese è la versione {v}; Cha-Cha JP richiede la v96.",
        "es": "[Cha-Cha] La actualización de tu juego japonés es la versión {v}; Cha-Cha JP necesita la v96.",
        "ja": "[Cha-Cha] 日本版ゲームのアップデートはバージョン{v}です。Cha-Cha JPにはv96が必要です。",
    },
    "[Cha-Cha] Cha-Cha JP plays the Japanese game (3G HD Ver., with update v96). Put your dump (a .wua, or the game and update folders) in the {folder} folder.": {
        "fr": "[Cha-Cha] Cha-Cha JP lance le jeu japonais (3G HD Ver., avec la mise à jour v96). Placez votre dump (un .wua, ou les dossiers du jeu et de la mise à jour) dans le dossier {folder}.",
        "de": "[Cha-Cha] Cha-Cha JP spielt das japanische Spiel (3G HD Ver., mit Update v96). Lege deinen Dump (eine .wua oder die Spiel- und Update-Ordner) in den Ordner {folder}.",
        "it": "[Cha-Cha] Cha-Cha JP avvia il gioco giapponese (3G HD Ver., con l'aggiornamento v96). Metti il tuo dump (un .wua, o le cartelle del gioco e dell'aggiornamento) nella cartella {folder}.",
        "es": "[Cha-Cha] Cha-Cha JP ejecuta el juego japonés (3G HD Ver., con la actualización v96). Pon tu dump (un .wua, o las carpetas del juego y de la actualización) en la carpeta {folder}.",
        "ja": "[Cha-Cha] Cha-Cha JPで遊べるのは日本版のゲーム（モンスターハンター3(トライ)G HD Ver.、v96アップデート付き）です。ダンプ（.wua、またはゲームとアップデートのフォルダ）を{folder}フォルダに入れてください。",
    },
    "[Cha-Cha] The current release doesn't include Cha-Cha JP yet.": {
        "fr": "[Cha-Cha] La version actuelle n'inclut pas encore Cha-Cha JP.",
        "de": "[Cha-Cha] Das aktuelle Release enthält Cha-Cha JP noch nicht.",
        "it": "[Cha-Cha] La versione attuale non include ancora Cha-Cha JP.",
        "es": "[Cha-Cha] La versión actual todavía no incluye Cha-Cha JP.",
        "ja": "[Cha-Cha] 現在のリリースにはまだCha-Cha JPが含まれていません。",
    },
    "A new Cha-Cha build is available": {
        "fr": "Une nouvelle version de Cha-Cha est disponible",
        "de": "Eine neue Cha-Cha-Version ist verfügbar",
        "it": "È disponibile una nuova versione di Cha-Cha",
        "es": "Hay una nueva versión de Cha-Cha disponible",
        "ja": "Cha-Chaの新しいビルドがあります",
    },
    "Cha-Cha is up to date now.": {
        "fr": "Cha-Cha est maintenant à jour.",
        "de": "Cha-Cha ist jetzt auf dem neuesten Stand.",
        "it": "Ora Cha-Cha è aggiornato.",
        "es": "Cha-Cha ya está actualizado.",
        "ja": "Cha-Chaを最新にしました。",
    },
    "[Events] No save yet. Keep this window open until the game's title screen: the event quests are added when the game makes its save.": {
        "fr": "[Events] Pas encore de sauvegarde. Gardez cette fenêtre ouverte jusqu'à l'écran-titre du jeu : les quêtes d'événement seront ajoutées quand le jeu créera sa sauvegarde.",
        "de": "[Events] Noch kein Spielstand. Lass dieses Fenster bis zum Titelbildschirm des Spiels offen: Die Event-Quests werden hinzugefügt, sobald das Spiel seinen Spielstand anlegt.",
        "it": "[Events] Nessun salvataggio per ora. Tieni aperta questa finestra fino alla schermata del titolo del gioco: le missioni evento vengono aggiunte quando il gioco crea il salvataggio.",
        "es": "[Events] Todavía no hay partida guardada. Deja esta ventana abierta hasta la pantalla de título del juego: las misiones de evento se añaden cuando el juego crea su partida.",
        "ja": "[Events] セーブデータがまだありません。ゲームのタイトル画面が出るまで、このウィンドウを開いたままにしてください。ゲームがセーブデータを作成すると、イベントクエストが追加されます。",
    },
    "[Events] Cha-Cha is open; close it to update its event quests.": {
        "fr": "[Events] Cha-Cha est ouvert ; fermez-le pour mettre à jour ses quêtes d'événement.",
        "de": "[Events] Cha-Cha ist geöffnet; schließe es, um seine Event-Quests zu aktualisieren.",
        "it": "[Events] Cha-Cha è aperto; chiudilo per aggiornare le sue missioni evento.",
        "es": "[Events] Cha-Cha está abierto; ciérralo para actualizar sus misiones de evento.",
        "ja": "[Events] Cha-Chaが開いています。イベントクエストを更新するには閉じてください。",
    },
    "[Cha-Cha] Cha-Cha isn't installed yet.": {
        "fr": "[Cha-Cha] Cha-Cha n'est pas encore installé.",
        "de": "[Cha-Cha] Cha-Cha ist noch nicht installiert.",
        "it": "[Cha-Cha] Cha-Cha non è ancora installato.",
        "es": "[Cha-Cha] Cha-Cha aún no está instalado.",
        "ja": "[Cha-Cha] Cha-Chaはまだインストールされていません。",
    },
    "[Cha-Cha] Cha-Cha is already open.": {
        "fr": "[Cha-Cha] Cha-Cha est déjà ouvert.",
        "de": "[Cha-Cha] Cha-Cha ist bereits geöffnet.",
        "it": "[Cha-Cha] Cha-Cha è già aperto.",
        "es": "[Cha-Cha] Cha-Cha ya está abierto.",
        "ja": "[Cha-Cha] Cha-Chaはすでに開いています。",
    },
    "[Cha-Cha] Starting Cha-Cha...": {
        "fr": "[Cha-Cha] Lancement de Cha-Cha...",
        "de": "[Cha-Cha] Cha-Cha wird gestartet...",
        "it": "[Cha-Cha] Avvio di Cha-Cha...",
        "es": "[Cha-Cha] Iniciando Cha-Cha...",
        "ja": "[Cha-Cha] Cha-Chaを起動しています...",
    },
    "[Cha-Cha] ERROR starting Cha-Cha: {err}": {
        "fr": "[Cha-Cha] ERREUR au lancement de Cha-Cha : {err}",
        "de": "[Cha-Cha] FEHLER beim Starten von Cha-Cha: {err}",
        "it": "[Cha-Cha] ERRORE all'avvio di Cha-Cha: {err}",
        "es": "[Cha-Cha] ERROR al iniciar Cha-Cha: {err}",
        "ja": "[Cha-Cha] エラー：Cha-Chaを起動できませんでした：{err}",
    },
    "[Cha-Cha] Using your game from Cemu: {path}": {
        "fr": "[Cha-Cha] Utilisation de votre jeu de Cemu : {path}",
        "de": "[Cha-Cha] Dein Spiel aus Cemu wird verwendet: {path}",
        "it": "[Cha-Cha] Uso il tuo gioco di Cemu: {path}",
        "es": "[Cha-Cha] Se usa tu juego de Cemu: {path}",
        "ja": "[Cha-Cha] Cemuのゲームを使います：{path}",
    },
    "[Cha-Cha] Found your game but not its v32 update. Install the update in Cemu, or put the game and update folders (or a .wua) in the {folder} folder.": {
        "fr": "[Cha-Cha] Votre jeu a été trouvé, mais pas sa mise à jour v32. Installez la mise à jour dans Cemu, ou placez les dossiers du jeu et de la mise à jour (ou un .wua) dans le dossier {folder}.",
        "de": "[Cha-Cha] Dein Spiel wurde gefunden, aber nicht sein Update v32. Installiere das Update in Cemu oder lege die Spiel- und Update-Ordner (oder eine .wua) in den Ordner {folder}.",
        "it": "[Cha-Cha] Ho trovato il tuo gioco ma non il suo aggiornamento v32. Installa l'aggiornamento in Cemu, oppure metti le cartelle del gioco e dell'aggiornamento (o un .wua) nella cartella {folder}.",
        "es": "[Cha-Cha] Se encontró tu juego, pero no su actualización v32. Instala la actualización en Cemu, o pon las carpetas del juego y de la actualización (o un .wua) en la carpeta {folder}.",
        "ja": "[Cha-Cha] ゲームは見つかりましたが、v32アップデートが見つかりません。Cemuでアップデートをインストールするか、ゲームとアップデートのフォルダ（または.wua）を{folder}フォルダに入れてください。",
    },
    "[Cha-Cha] Your game's update is version {v}; Cha-Cha needs v32.": {
        "fr": "[Cha-Cha] La mise à jour de votre jeu est la version {v} ; Cha-Cha a besoin de la v32.",
        "de": "[Cha-Cha] Das Update deines Spiels ist Version {v}; Cha-Cha braucht v32.",
        "it": "[Cha-Cha] L'aggiornamento del tuo gioco è la versione {v}; Cha-Cha richiede la v32.",
        "es": "[Cha-Cha] La actualización de tu juego es la versión {v}; Cha-Cha necesita la v32.",
        "ja": "[Cha-Cha] ゲームのアップデートはバージョン{v}です。Cha-Chaにはv32が必要です。",
    },
    "[Cha-Cha] Cha-Cha plays the US or European game (with update v32). Put your dump (a .wua, or the game and update folders) in the {folder} folder.": {
        "fr": "[Cha-Cha] Cha-Cha lance le jeu US ou européen (avec la mise à jour v32). Placez votre dump (un .wua, ou les dossiers du jeu et de la mise à jour) dans le dossier {folder}.",
        "de": "[Cha-Cha] Cha-Cha spielt das US- oder das europäische Spiel (mit Update v32). Lege deinen Dump (eine .wua oder die Spiel- und Update-Ordner) in den Ordner {folder}.",
        "it": "[Cha-Cha] Cha-Cha avvia il gioco USA o europeo (con l'aggiornamento v32). Metti il tuo dump (un .wua, o le cartelle del gioco e dell'aggiornamento) nella cartella {folder}.",
        "es": "[Cha-Cha] Cha-Cha ejecuta el juego de EE. UU. o el europeo (con la actualización v32). Pon tu dump (un .wua, o las carpetas del juego y de la actualización) en la carpeta {folder}.",
        "ja": "[Cha-Cha] Cha-Chaで遊べるのは北米版または欧州版のゲーム（v32アップデート付き）です。ダンプ（.wua、またはゲームとアップデートのフォルダ）を{folder}フォルダに入れてください。",
    },
    "[Cha-Cha] Copied your Cemu save to Cha-Cha. From now on they are separate: progress in one doesn't show in the other.": {
        "fr": "[Cha-Cha] Votre sauvegarde Cemu a été copiée dans Cha-Cha. Elles sont désormais séparées : la progression dans l'une n'apparaît pas dans l'autre.",
        "de": "[Cha-Cha] Dein Cemu-Spielstand wurde nach Cha-Cha kopiert. Ab jetzt sind sie getrennt: Fortschritt im einen erscheint nicht im anderen.",
        "it": "[Cha-Cha] Il tuo salvataggio di Cemu è stato copiato in Cha-Cha. Da ora sono separati: i progressi in uno non compaiono nell'altro.",
        "es": "[Cha-Cha] Se copió tu partida de Cemu a Cha-Cha. A partir de ahora están separadas: el progreso en una no aparece en la otra.",
        "ja": "[Cha-Cha] CemuのセーブデータをCha-Chaにコピーしました。これからは別々です：片方の進行はもう片方に反映されません。",
    },
    "[Cha-Cha] To carry progress over later: close Cemu and Cha-Cha, back up the folder you copy to, then copy all the save files (the ones with no extension) between {cemu} and {chacha}.": {
        "fr": "[Cha-Cha] Pour reporter votre progression plus tard : fermez Cemu et Cha-Cha, sauvegardez le dossier de destination, puis copiez tous les fichiers de sauvegarde (ceux sans extension) entre {cemu} et {chacha}.",
        "de": "[Cha-Cha] Um Fortschritt später zu übertragen: Schließe Cemu und Cha-Cha, sichere den Zielordner und kopiere dann alle Spielstanddateien (die ohne Dateiendung) zwischen {cemu} und {chacha}.",
        "it": "[Cha-Cha] Per trasferire i progressi in seguito: chiudi Cemu e Cha-Cha, fai una copia della cartella di destinazione, poi copia tutti i file di salvataggio (quelli senza estensione) tra {cemu} e {chacha}.",
        "es": "[Cha-Cha] Para llevar tu progreso más adelante: cierra Cemu y Cha-Cha, haz una copia de la carpeta de destino y luego copia todos los archivos de guardado (los que no tienen extensión) entre {cemu} y {chacha}.",
        "ja": "[Cha-Cha] あとで進行を移すには：CemuとCha-Chaを閉じ、コピー先のフォルダをバックアップしてから、セーブファイル（拡張子のないもの）をすべて{cemu}と{chacha}の間でコピーしてください。",
    },
    "[Cha-Cha] Couldn't copy your Cemu save ({err}).": {
        "fr": "[Cha-Cha] Impossible de copier votre sauvegarde Cemu ({err}).",
        "de": "[Cha-Cha] Dein Cemu-Spielstand konnte nicht kopiert werden ({err}).",
        "it": "[Cha-Cha] Impossibile copiare il tuo salvataggio di Cemu ({err}).",
        "es": "[Cha-Cha] No se pudo copiar tu partida de Cemu ({err}).",
        "ja": "[Cha-Cha] Cemuのセーブデータをコピーできませんでした（{err}）。",
    },
    "[Cha-Cha] Couldn't reach GitHub to download Cha-Cha ({err}).": {
        "fr": "[Cha-Cha] Impossible de joindre GitHub pour télécharger Cha-Cha ({err}).",
        "de": "[Cha-Cha] GitHub war nicht erreichbar, um Cha-Cha herunterzuladen ({err}).",
        "it": "[Cha-Cha] Impossibile raggiungere GitHub per scaricare Cha-Cha ({err}).",
        "es": "[Cha-Cha] No se pudo conectar con GitHub para descargar Cha-Cha ({err}).",
        "ja": "[Cha-Cha] Cha-ChaをダウンロードするためのGitHubに接続できませんでした（{err}）。",
    },
    "[Cha-Cha] The current release doesn't include Cha-Cha yet.": {
        "fr": "[Cha-Cha] La version actuelle n'inclut pas encore Cha-Cha.",
        "de": "[Cha-Cha] Das aktuelle Release enthält Cha-Cha noch nicht.",
        "it": "[Cha-Cha] La versione attuale non include ancora Cha-Cha.",
        "es": "[Cha-Cha] La versión actual todavía no incluye Cha-Cha.",
        "ja": "[Cha-Cha] 現在のリリースにはまだCha-Chaが含まれていません。",
    },
    "[Cha-Cha] Downloading Cha-Cha (about 30 MB)...": {
        "fr": "[Cha-Cha] Téléchargement de Cha-Cha (environ 30 Mo)...",
        "de": "[Cha-Cha] Cha-Cha wird heruntergeladen (etwa 30 MB)...",
        "it": "[Cha-Cha] Download di Cha-Cha (circa 30 MB)...",
        "es": "[Cha-Cha] Descargando Cha-Cha (unos 30 MB)...",
        "ja": "[Cha-Cha] Cha-Chaをダウンロードしています（約30 MB）...",
    },
    "[Cha-Cha] Download failed ({err}).": {
        "fr": "[Cha-Cha] Échec du téléchargement ({err}).",
        "de": "[Cha-Cha] Download fehlgeschlagen ({err}).",
        "it": "[Cha-Cha] Download non riuscito ({err}).",
        "es": "[Cha-Cha] Falló la descarga ({err}).",
        "ja": "[Cha-Cha] ダウンロードに失敗しました（{err}）。",
    },
    "[Cha-Cha] Installed Cha-Cha ({n} files) in the {folder} folder. Its source code: {url}": {
        "fr": "[Cha-Cha] Cha-Cha installé ({n} fichiers) dans le dossier {folder}. Son code source : {url}",
        "de": "[Cha-Cha] Cha-Cha installiert ({n} Dateien) im Ordner {folder}. Sein Quellcode: {url}",
        "it": "[Cha-Cha] Cha-Cha installato ({n} file) nella cartella {folder}. Il suo codice sorgente: {url}",
        "es": "[Cha-Cha] Cha-Cha instalado ({n} archivos) en la carpeta {folder}. Su código fuente: {url}",
        "ja": "[Cha-Cha] Cha-Chaを{folder}フォルダにインストールしました（{n}ファイル）。ソースコード：{url}",
    },
    "[Cha-Cha] Updating Cha-Cha...": {
        "fr": "[Cha-Cha] Mise à jour de Cha-Cha...",
        "de": "[Cha-Cha] Cha-Cha wird aktualisiert...",
        "it": "[Cha-Cha] Aggiornamento di Cha-Cha...",
        "es": "[Cha-Cha] Actualizando Cha-Cha...",
        "ja": "[Cha-Cha] Cha-Chaを更新しています...",
    },
}
