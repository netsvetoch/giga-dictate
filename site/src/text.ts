export type Lang = "en" | "ru";

// `code`, **bold** and [^1] footnote marks are the only markup; see Rich in Page.tsx
const en = {
  switchTo: { lang: "ru", label: "Русский", path: "ru/" },
  title: "Say it. It’s typed.",
  intro:
    "Giga Dictate turns Russian speech into text on the COSMIC desktop for Linux. Press a shortcut, dictate, then press it again to paste at the cursor. GigaAM 4 recognizes speech locally on your CPU.",
  installCta: "Install Giga Dictate",
  privacyCta: "What leaves your computer",
  demo: {
    start: "Try the shortcut",
    stop: "Press again to stop",
    recording: "Recording",
    busy: "Recognizing…",
    ready: "Pasted at the cursor",
    empty: "No speech recognized",
    seconds: "s",
    pause: "Pause the waves",
    play: "Play the waves",
  },
  ways: {
    title: "Two ways to use it",
    lead: "Use the shortcut for quick dictation into any app. Run the local server when another program sends the audio.",
    columns: ["Keyboard shortcut", "Local server"],
    rows: [
      ["How it starts", "Your COSMIC shortcut runs `giga-dictate`", "A client calls `127.0.0.1:8765/v1`"],
      ["Where text goes", "Clipboard, then pasted at the cursor", "Back to the client"],
      ["Longest recording", "28 seconds", "5 minutes or 25 MiB"],
      ["History", "Not saved", "Last 10 texts in the panel"],
      ["Translation", "No", "Optional"],
    ],
  },
  server: {
    title: "A speech API on your own machine",
    lead: "Point a transcription client at the local address and choose the model `gigaam-v4`. Any program on your computer can use it without a key.",
    points: [
      ["In the panel", "The COSMIC applet lists recent transcripts. Click one to copy it. You can also stop the server there."],
      ["In settings", "Start the server at login and check its CPU and memory use.[^1]"],
    ],
    terminal: "Terminal: a request to the local server",
    recognizing: "Recognizing on this CPU",
    recognized: "Recognized",
    dials: ["CPU at idle¹", "For 10 s of speech¹", "Server memory¹"],
    locale: "en-US",
    second: "s",
    gigabyte: "GB",
    alt: "Local Server settings: the server is transcribing and starts at login. Its address is 127.0.0.1:8765.",
  },
  privacy: {
    title: "What leaves your computer",
    lead: "Scroll inward, from the internet to the text at your cursor.",
    scenesLabel: "Where your speech goes",
    scenes: [
      ["The internet", "Never gets your audio. Gets text only if you turn on translation in the local server."],
      ["Your computer", "Recording and recognition both happen here."],
      ["GigaAM 4", "Turns speech into text on your CPU."],
      ["Your text", "Pasted at the cursor."],
    ],
    points: [
      ["Audio: never", "Recording and recognition both happen locally."],
      [
        "Text: only if you turn on translation",
        "The server sends recognized text to your provider unless the request sets skip_translation=true. Pick from more than 300 presets, or use a model running on your own machine.",
      ],
      [
        "Downloads and updates",
        "The first start downloads the speech model. The Pop!_OS package also checks GitHub for updates once a day, and you can turn that off.",
      ],
    ],
    alt: "Translation settings with a local LMStudio provider and the note: Speech recognition runs locally. Only text is sent for translation.",
  },
  install: {
    title: "Install",
    lead: "The package is about 250\u00a0MB, and the first start downloads another 486\u00a0MB of model files. Allow several gigabytes of free space.",
    before: "Download the ",
    from: " from the ",
    release: "latest release",
    after: ", then run this in the download folder:",
    copyDeb: "Copy Pop!_OS commands",
    copyArch: "Copy Arch commands",
    copied: "Copied",
    failed: "Copy failed",
    nextTitle: "Then set it up in COSMIC",
    next: [
      "Add a custom keyboard shortcut that runs `giga-dictate`.",
      "Add the **GigaAM 4** applet to your panel for history and server controls.",
      "Open **GigaAM 4** from the launcher to change settings.",
    ],
  },
  footer: {
    notesTitle: "Notes",
    back: "Back to the text",
    notes: [
      "Measured on an Intel Core Ultra 5 225H while the server was running. Idle load is a share of one core. Stopping the server frees its memory. The shortcut works without the server and loads the model for each phrase, so 10 seconds of speech take about 3 seconds.",
    ],
    license: "Giga Dictate is open source under the MIT License. Libraries and model files keep their own terms.",
    source: "Source code",
    changelog: "Changelog",
    issues: "Report a problem",
  },
};

const ru: typeof en = {
  switchTo: { lang: "en", label: "English", path: "" },
  title: "Сказано. Набрано.",
  intro:
    "Giga Dictate — голосовой ввод на русском языке для рабочего стола COSMIC в Linux. Нажмите сочетание клавиш, продиктуйте фразу и нажмите ещё раз, чтобы вставить текст в позицию курсора. GigaAM 4 распознаёт речь локально на вашем процессоре.",
  installCta: "Установить",
  privacyCta: "Что уходит с компьютера",
  demo: {
    start: "Попробовать",
    stop: "Остановить запись",
    recording: "Идёт запись",
    busy: "Распознаю…",
    ready: "Текст вставлен",
    empty: "Не удалось разобрать речь",
    seconds: "с",
    pause: "Остановить волны",
    play: "Запустить волны",
  },
  ways: {
    title: "Два способа диктовать",
    lead: "Сочетание клавиш подходит для быстрого ввода в любом приложении. Локальный сервер нужен, когда звук присылает другая программа.",
    columns: ["Сочетание клавиш", "Локальный сервер"],
    rows: [
      ["Как запустить", "Сочетание в COSMIC запускает `giga-dictate`", "Клиент обращается к `127.0.0.1:8765/v1`"],
      ["Куда попадает текст", "В буфер обмена, затем к курсору", "Обратно в клиент"],
      ["Длина записи", "До 28 секунд", "До 5 минут или 25 МиБ"],
      ["История", "Не сохраняется", "Последние 10 текстов на панели"],
      ["Перевод", "Нет", "По желанию"],
    ],
  },
  server: {
    title: "API распознавания на вашем компьютере",
    lead: "Укажите в клиенте локальный адрес и модель `gigaam-v4`. Любая программа на вашем компьютере может обращаться к серверу без ключа.",
    points: [
      ["На панели", "Апплет COSMIC показывает последние расшифровки. Нажмите на текст, чтобы скопировать его. Там же можно остановить сервер."],
      ["В настройках", "Включите запуск сервера при входе в систему и следите за нагрузкой на процессор и память.[^1][^2]"],
    ],
    terminal: "Терминал: запрос к локальному серверу",
    recognizing: "Распознаю на этом процессоре",
    recognized: "Распознано",
    dials: ["CPU в покое¹", "На 10 с речи¹", "Память сервера¹"],
    locale: "ru-RU",
    second: "с",
    gigabyte: "ГБ",
    alt: "Настройки Local Server: сервер распознаёт речь и запускается при входе. Его адрес 127.0.0.1:8765.",
  },
  privacy: {
    title: "Что уходит с компьютера",
    lead: "Прокрутите вглубь: от интернета до текста у курсора.",
    scenesLabel: "Путь вашей речи",
    scenes: [
      ["Интернет", "Никогда не получает звук. Получает текст, только если включить перевод в локальном сервере."],
      ["Ваш компьютер", "Здесь идут и запись, и распознавание."],
      ["GigaAM 4", "Превращает речь в текст на вашем процессоре."],
      ["Ваш текст", "Вставлен у курсора."],
    ],
    points: [
      ["Звук: никогда", "Запись и распознавание идут локально."],
      [
        "Текст: только если включить перевод",
        "Сервер отправляет текст выбранному провайдеру, если в запросе не указано skip_translation=true. В списке больше 300 готовых вариантов, а ещё можно подключить модель на своём компьютере.",
      ],
      [
        "Загрузки и обновления",
        "При первом запуске скачивается модель распознавания. Пакет для Pop!_OS также раз в день проверяет обновления на GitHub, и это можно отключить.",
      ],
    ],
    alt: "Настройки перевода с локальным провайдером LMStudio. Подпись сообщает, что речь распознаётся локально, а для перевода отправляется только текст.",
  },
  install: {
    title: "Установка",
    lead: "Пакет занимает около 250\u00a0МБ, и при первом запуске скачивается ещё 486\u00a0МБ файлов модели. Оставьте несколько гигабайт свободного места.",
    before: "Скачайте ",
    from: " со страницы ",
    release: "последнего выпуска",
    after: " и выполните в папке загрузки:",
    copyDeb: "Скопировать команды для Pop!_OS",
    copyArch: "Скопировать команды для Arch",
    copied: "Скопировано",
    failed: "Не удалось скопировать",
    nextTitle: "Затем настройте COSMIC",
    next: [
      "Добавьте своё сочетание клавиш для команды `giga-dictate`.",
      "Добавьте на панель апплет **GigaAM 4**, чтобы видеть историю и управлять сервером.",
      "Настройки открываются через **GigaAM 4** в меню приложений.",
    ],
  },
  footer: {
    notesTitle: "Примечания",
    back: "Вернуться к тексту",
    notes: [
      "Измерено на Intel Core Ultra 5 225H при работающем сервере. Нагрузка в покое указана как доля одного ядра. Если остановить сервер, память освободится. Сочетание клавиш работает без сервера и загружает модель для каждой фразы, поэтому 10 секунд речи распознаются примерно за 3 секунды.",
      "Интерфейс приложения на английском языке.",
    ],
    license: "Код Giga Dictate открыт по лицензии MIT. У библиотек и файлов модели свои условия.",
    source: "Исходный код",
    changelog: "История изменений",
    issues: "Сообщить о проблеме",
  },
};

export const text = { en, ru };
export type Text = typeof en;
