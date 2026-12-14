# ProtonDB Search for Ulauncher 6

[Español](#español) · [English](#english)

## Español

Busca juegos de Steam por nombre desde Ulauncher y abre sus fichas en ProtonDB. No necesitas una clave de API ni descargar todo el catálogo.

### Por qué existe este fork

La [extensión original de NoXPhasma](https://github.com/NoXPhasma/ulauncher-protondb-search) usaba `ISteamApps/GetAppList`, una ruta que [Valve marcó como obsoleta](https://partner.steamgames.com/doc/webapi/ISteamApps#GetAppList). Al buscar, descargaba todo el catálogo si faltaba la copia local o había caducado. Este fork usa la API 3.0 de Ulauncher y busca por título directamente en la tienda de Steam. Las calificaciones de ProtonDB son opcionales: si tardan o no están disponibles, igual puedes abrir los juegos de la lista.

### Instalación y uso

1. Usa **Ulauncher 6 (API de extensiones 3.0)**. Desactiva la extensión original para no duplicar las palabras clave.
2. En **Preferences → Extensions → Add extension**, pega `https://github.com/Serushyy/ulauncher-protondb-search`.
3. Escribe **`protondb Grand Theft Auto IV`** y elige un resultado. También puedes usar **`appid 12210`** para abrir GTA IV directamente sin buscar en Steam.

Necesitas conexión a internet para buscar. Si la búsqueda de Steam falla, puedes abrir la búsqueda de ProtonDB en tu navegador desde el resultado alternativo. Que no aparezca una calificación no significa que el juego sea incompatible. Los términos se envían a la tienda de Steam; la extensión consulta las calificaciones en ProtonDB usando los App IDs encontrados. No usa tu cuenta de Steam.

## English

Search for Steam games by name in Ulauncher and open their entries on ProtonDB. No API key and no full Steam catalog download.

### Why this fork exists

The [original extension by NoXPhasma](https://github.com/NoXPhasma/ulauncher-protondb-search) used the legacy Steam `ISteamApps/GetAppList` endpoint, which [Valve deprecated](https://partner.steamgames.com/doc/webapi/ISteamApps#GetAppList). It refreshed its full local catalog whenever a search found the cache missing or expired. This fork uses Ulauncher's extension API 3.0 and searches the Steam Store by title instead. ProtonDB ratings are optional: if ratings are slow or unavailable, game results still open normally.

### Install and use

1. Use **Ulauncher 6 (extension API 3.0)**. Disable the original extension first to avoid duplicate keywords.
2. Under **Preferences → Extensions → Add extension**, paste `https://github.com/Serushyy/ulauncher-protondb-search`.
3. Type **`protondb Grand Theft Auto IV`** and select a result. You can also use **`appid 12210`** to open GTA IV directly without searching Steam.

An internet connection is required for searches. If Steam search is unavailable, select the fallback to search on ProtonDB in your browser. A missing rating is not a compatibility verdict. Search terms go to the Steam Store; the extension sends matching App IDs to ProtonDB to look up ratings. It does not use your Steam account.

## License / Licencia

Based on the original extension by [NoXPhasma](https://github.com/NoXPhasma). The original [GPL-3.0 license](LICENSE) is preserved. Unofficial; not affiliated with Steam, ProtonDB, or Ulauncher.
