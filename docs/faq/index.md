# Giga Dictate: Frequently asked questions

[en](https://netsvetoch.github.io/giga-dictate/faq/)

Russian voice typing on Linux with Giga Dictate: supported setups, offline use, privacy and file limits.

## Can I dictate in Russian offline on Linux?

Yes. Download the model once, then use the shortcut. For offline API use, leave translation disabled.

## How do I set up voice typing on Pop!_OS?

Install the amd64 .deb on Pop!_OS 26.04, start the user service and bind giga-dictate to a custom shortcut in COSMIC.

## Is there an Arch Linux package?

Yes. For Arch x86_64 with COSMIC, download the .pkg.tar.zst release and install it with pacman -U.

## Does it work on Ubuntu, GNOME or KDE?

The documented setups are COSMIC on Pop!_OS 26.04 amd64 and Arch Linux x86_64. Other setups are unconfirmed.

## Is this a Linux alternative to Wispr Flow?

Consider Giga Dictate for short Russian phrases pasted at the cursor on COSMIC. It records up to 28 seconds per phrase. No feature parity is assumed.

## What can I use instead of Windows voice typing on Linux?

For Russian on COSMIC, assign a shortcut to giga-dictate. Press once to start and again to paste after recognition. There is no documented Windows build.

## How do I run GigaAM locally?

Enable giga-dictate.service for your user. Once /health reports ready, send a file to the loopback API.

## Which speech model does it use?

Both paths load GigaAM 4 v4_rnnt and use its e2e text. The API calls it gigaam-v4.

## Do I need an NVIDIA GPU?

No. Both recognition paths use the CPU with four PyTorch threads.

## How much does first launch download?

About 486 MB of model files in addition to the package. Allow several GB of free disk space.

## Do I need an account or API key?

Local recognition and the local API require neither. A translation provider may need credentials.

## Can I dictate in English?

The documented input is Russian. Selecting English for translation changes the output language only.

## Where are the settings?

Open GigaAM 4 from the COSMIC launcher. For server controls and history, add its panel applet.

## Do I hold the shortcut down?

No. Press once to record and again to finish. Keep the cursor in the destination field.

## Can I dictate continuously?

No. The microphone command stops at 28 seconds. Wait for the result and start a new phrase.

## Will I see words as I speak?

The shortcut recognizes the recording after you stop. The API also returns a completed result.

## Does the shortcut need the server running?

No. With model files installed, the command loads its own copy for each phrase.

## What happens to my clipboard?

Successful dictation replaces its contents. Save the previous contents first if needed.

## Why did the text go to another window?

The command sends Ctrl+V to the focused application. Keep the intended window active until pasting finishes.

## Can I paste manually?

Yes. After the clipboard notification, use the target application's Paste command.

## Does my microphone audio go to the cloud?

No. The shortcut records and recognizes locally using a temporary WAV file.

## How can I translate Russian speech into English?

Configure a translation provider and model, choose English, enable automatic translation and submit a recording via the API. The shortcut does not translate.

## What does the translation provider receive?

The server sends recognized text for translation. A remote provider can therefore read the transcript. Audio stays local.

## Can I skip translation for one request?

Send the multipart field skip_translation=true. This leaves the server setting unchanged.

## Where are transcripts saved?

The server keeps up to ten results in a local history.json file. The shortcut uses the clipboard and bypasses that history.

## Can I transcribe a five-minute recording?

Yes, through the API if the file is at most 25 MiB. Split longer recordings before uploading them.

## Does the API accept WAV files?

Yes. Send a decodable WAV as the multipart file field. The server uses FFmpeg to convert audio to 16 kHz mono.

## Can I use an OpenAI-style transcription client?

If it supports a custom base URL and multipart transcription, try http://127.0.0.1:8765/v1 and gigaam-v4. Only the listed routes and fields are documented.

## Can I get timestamps or speaker labels?

No. The response contains just the text, either in JSON or as plain text.

## How do I know if the server is busy?

Request http://127.0.0.1:8765/health. The status field reads busy while a transcription holds the lock and ready otherwise.

## Sources · e1ef228 · 2026-12-28

[README.md](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/README.md) · [site/src/Page.tsx](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/site/src/Page.tsx) · [local_server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/local_server.py) · [packaging/giga-dictate.service](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/packaging/giga-dictate.service) · [dictate.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/dictate.py) · [packaging/giga-dictate](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/packaging/giga-dictate) · [server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/server.py) · [transcripts.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/transcripts.py) · [translation.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/translation.py) · [applet/src/bin/giga-settings.rs](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/applet/src/bin/giga-settings.rs)
