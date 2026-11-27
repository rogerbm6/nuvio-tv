# Nuvio TV for Philips Titan OS (browser edition)

Run **[Nuvio TV](https://github.com/NuvioMedia/NuvioTVSmart)** on Philips TVs with **Titan OS**, which have no Nuvio app in their store, by opening it in the TV's built-in web browser.

**➡️ Open on your TV: <https://rogerbm6.github.io/nuvio-tv/>**

> Unofficial community project. Not affiliated with Nuvio, Philips, TP Vision or Titan OS.
> All the app is Nuvio's own work; this repo only repackages its official release for TV browsers.

*[Versión en español más abajo.](#español)*

---

## Why this exists

Titan OS (Philips TVs from 2024 onwards) only runs apps from its own catalogue: there is no APK sideloading, no developer mode for end users and no Nuvio app. It does, however, ship a web browser (Opera TV, Chromium-based).

Nuvio already publishes a web build for Samsung (Tizen) and LG (webOS). This project takes that official build, makes it run in a plain browser, and fixes the one big problem of TV browsers: **the remote's arrow keys move a mouse pointer instead of reaching the app.**

## How to use it

1. Open the TV's browser and go to **<https://rogerbm6.github.io/nuvio-tv/>**. Add it to the browser's favourites.
2. Switch your remote to **number-pad mode** (many Philips remotes toggle between arrows/OK and numbers).
3. Navigate with the number keys:

   | Key | Action |
   |:---:|---|
   | **2** | ↑ Up |
   | **8** | ↓ Down |
   | **4** | ← Left |
   | **6** | → Right |
   | **5** | OK / Select |
   | **0** or **Back** | Back |
   | **Play / Pause** | Play / Pause |

4. Sign in with the QR code from your phone so your addons and settings sync.
5. The first OK/click switches to fullscreen.

## What's changed vs the official build

Everything is applied at build time by [`scripts/build.py`](scripts/build.py) on top of the unmodified upstream release:

- **Browser mode**: the Tizen package forces `platform = "tizen"`, which plays video through Samsung's AVPlay API (missing in browsers, so nothing plays). It is switched to Nuvio's built-in `browser` mode, which uses `<video>` + hls.js / dash.js.
- **Remote shim** ([`patches/titan-remote.js`](patches/titan-remote.js)), loaded before the app:
  - maps the number keys to a D-pad (Nuvio sees real arrow/Enter/Back keys);
  - keeps the **Back** key inside the app instead of leaving the page;
  - enters fullscreen on the first click.
- Removes Samsung-only scripts that browsers can't load.
- Adds a diagnostics page at [`/keytest.html`](https://rogerbm6.github.io/nuvio-tv/keytest.html) that shows what each remote button sends.

## Compatibility and limitations

- ✅ Tested on a **Philips PUS7810 (2025)**, Titan OS, Opera TV browser (Chromium 112): navigation, sign-in and playback work.
- ✅ Works best with **debrid** sources (TorBox, Real-Debrid, etc.) and HTTP streams.
- ❌ **No torrent / P2P** playback: in Tizen/webOS it relies on a local companion service that a browser can't run.
- ❌ **Local plugins/scrapers** run in a Tizen/webOS companion service. They are disabled and untested here.
- ❌ The **arrow/OK mode** of the remote can't drive the app: the browser turns it into a mouse pointer and doesn't support Pointer Lock. Use number-pad mode.
- ⚠️ Playback depends on the TV's codecs. If a file doesn't play, try another source.

Other TV browsers (Hisense VIDAA, older Philips, etc.) may work as well. If you try one, open `/keytest.html`, press the remote buttons and share the results in an issue.

## Updates

A GitHub Actions workflow ([`deploy.yml`](.github/workflows/deploy.yml)) checks the upstream releases every day. When a new version appears it rebuilds, re-applies the patches and redeploys to GitHub Pages automatically.

If upstream changes something the patches rely on, the build fails on purpose instead of shipping a broken app. Note that GitHub pauses scheduled workflows in repos with no activity for 60 days. If updates stop, run the workflow manually from the *Actions* tab.

## Host your own copy

Fork this repo, enable **Settings → Pages → Source: GitHub Actions**, and run the workflow. Your copy will be at `https://<your-user>.github.io/nuvio-tv/`.

To build locally:

```bash
python3 scripts/build.py --out site          # latest release
python3 scripts/build.py --tag 1.4.9         # a specific release
python3 -m http.server 8765 --directory site # then open http://<your-ip>:8765 on the TV
```

## Credits and license

- **[Nuvio](https://github.com/NuvioMedia/NuvioTVSmart)** by NuvioMedia and contributors. All the app is theirs.
- Licensed under **GPL-3.0**, the same as upstream (see [`LICENSE`](LICENSE)). The source of the app is the upstream repository; the changes are the files in this repo.

---

## Español

Usa **Nuvio TV** en televisores **Philips con Titan OS**, que no tienen Nuvio en su tienda, abriéndolo desde el navegador de la tele.

**➡️ En la tele abre: <https://rogerbm6.github.io/nuvio-tv/>**

> Proyecto no oficial. Sin relación con Nuvio, Philips, TP Vision ni Titan OS.

### Cómo usarlo

1. Abre el navegador de la tele, entra en la dirección de arriba y guárdala en favoritos.
2. Pon el mando en **modo numérico**. En modo flechas el navegador mueve un puntero de ratón y la app no recibe las teclas.
3. Muévete con los números: **2** ↑, **8** ↓, **4** ←, **6** →, **5** OK, **0** o **Atrás** para volver. Play y Pausa funcionan igual.
4. Inicia sesión con el QR desde el móvil para cargar tus addons.

### Qué cambia respecto al original

- Se ejecuta en **modo navegador**. El paquete de Samsung usa el reproductor AVPlay, que no existe en un navegador.
- Un pequeño script convierte el **teclado numérico en cruceta** y evita que el botón Atrás te saque de la app.
- **Se actualiza solo** cada día cuando sale una versión nueva de Nuvio.

### Limitaciones

- No hay **torrents ni P2P**. Funciona con debrid (TorBox, Real-Debrid…) y streams HTTP.
- El **modo flechas** del mando no sirve. Hay que usar el modo numérico.
- Probado en un Philips PUS7810 (2025). Si lo pruebas en otra tele, abre `/keytest.html`, pulsa los botones del mando y cuéntalo en un *issue*.
