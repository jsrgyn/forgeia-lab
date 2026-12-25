# Acoplamento a pessoa, fábrica e ambiente

Gerado por `python3 -B tests/inventario119.py acoplamento`. Conta linhas em `apps`. A classe vem de regras no próprio script; `homônimo` é o mesmo nome com outro sentido.

| Dependência | Linhas | semente de exemplo | regra de negócio | valor padrão | configuração de partida | homônimo | Arquivos de teste |
|---|---|---|---|---|---|---|---|
| fábrica fixa | 55 | 21 | 17 | 17 | 0 | 0 | 149 |
| pessoa fixa | 223 | 19 | 56 | 148 | 0 | 0 | 221 |
| ROLES | 83 | 0 | 80 | 0 | 0 | 3 | 3 |
| profiles | 54 | 0 | 19 | 0 | 0 | 35 | 4 |
| ambiente | 161 | 0 | 113 | 0 | 48 | 0 | 24 |

## Por arquivo

Cada número é uma linha. Letras: S semente, R regra, P padrão, C configuração, H homônimo.

| Arquivo | fábrica fixa | pessoa fixa | ROLES | profiles | ambiente |
|---|---|---|---|---|---|
| `apps/api/a2a111.py` | — | — | 158R 218R 223R 224R 260R | — | 29R 68R 217R |
| `apps/api/access.py` | 145R | 145R | 6R 24R 60R 99R | 5R 88R | 9C 157C 158C |
| `apps/api/adapters46.py` | — | — | 113R 147R | — | 7C 106R |
| `apps/api/admin.py` | — | — | 8R 45R | — | — |
| `apps/api/agents.py` | — | 6R 7R 8R 9R 10R | — | — | — |
| `apps/api/api59.py` | — | — | — | — | 23C 71R 258R 293R 324R 540R 697R 717R |
| `apps/api/area_kit.py` | — | 40P 43P 50P 51P | 59R | — | 34R |
| `apps/api/assistant43.py` | — | — | — | — | 13R |
| `apps/api/audio65.py` | — | — | — | — | 34R 35R |
| `apps/api/aval105.py` | — | — | — | — | 104R |
| `apps/api/backfill.py` | 24S 34S | 24S 34S | — | — | — |
| `apps/api/backlog.py` | 12R 13R | 12R 13R | 11R 15R 85R 206R | 8R 16R | — |
| `apps/api/bi113.py` | — | — | 168R 244R | — | 180R |
| `apps/api/bi52.py` | — | — | 84R 113R | — | 12C 111R |
| `apps/api/bindings82.py` | — | — | 195R | — | 172R 187R |
| `apps/api/bridge60.py` | 32R | — | — | — | — |
| `apps/api/cat115.py` | — | — | 32R 144R 168R 275R | 196H | — |
| `apps/api/catalog.py` | 14R | 14R | — | 14R 57R 69R 190R | 16C 17C 19C 20C 47C 49C |
| `apps/api/central60.py` | — | — | — | — | 9C 54R 59R |
| `apps/api/ceo77.py` | — | 48R 52R 62R | — | — | — |
| `apps/api/chat110.py` | — | — | 10R 18R 46R 165R | — | — |
| `apps/api/ci93.py` | — | — | — | — | 209R 238R |
| `apps/api/code_agent.py` | 11R | 24R | — | — | — |
| `apps/api/comp106.py` | — | — | — | — | 16R |
| `apps/api/connectors.py` | — | — | — | — | 13R 136C |
| `apps/api/databases48.py` | — | — | — | — | 11C 133R |
| `apps/api/db.py` | — | — | — | — | 8C |
| `apps/api/delegation.py` | — | — | — | 99H 100H | — |
| `apps/api/dep100.py` | — | — | — | — | 15R 40R 53R 109R 180R |
| `apps/api/design49.py` | — | — | 200R | 205H | 10C 198R |
| `apps/api/design69.py` | 39P | 1P 20P 22P 450P 454P 456R 457P 578P 579P | 600R 613R 671R 684R | — | 558R 565R |
| `apps/api/designer.py` | — | — | 12H 54H 55R 87R 148H | — | — |
| `apps/api/devkit68.py` | — | 106P 108P 227P 228P | 258R 288R 297R | — | 209R 214R 301C |
| `apps/api/documents66.py` | — | — | — | — | 60R 63R |
| `apps/api/env95.py` | — | — | 31R | — | 23R 46R |
| `apps/api/environment32.py` | — | — | — | — | 4C 8C 11C 13C |
| `apps/api/evo.py` | — | — | 22R | — | 8C 199R |
| `apps/api/finance74.py` | — | 66R | — | — | — |
| `apps/api/fixtures.py` | 5S 9S 10S 19S | 6S 9S 15S 21S 23S 24S 25S 26S 27S 28S 29S 30S | — | — | — |
| `apps/api/gateway61.py` | — | — | — | 62H 73H 75H | 10C 88R 91R |
| `apps/api/glpi101.py` | — | — | 88R | — | 9R 53R 62R 227R 239R 331R |
| `apps/api/google83.py` | — | — | — | — | 84R 94R 219R 243R 248R |
| `apps/api/gov116.py` | — | — | 27R 43R 56R 71R 109R | — | 11R |
| `apps/api/iac99.py` | 93R | 93R | — | — | — |
| `apps/api/image63.py` | 20R | — | — | — | 51R 55R |
| `apps/api/inbox42.py` | 14R | 14R | — | — | 13C 38R |
| `apps/api/interop78.py` | — | — | — | — | 64R 74C 99R 107R 118R |
| `apps/api/jobs.py` | — | 84R | — | — | — |
| `apps/api/kit69/temas.json` | 54S | — | — | — | — |
| `apps/api/kit70/oferta.json` | 3S | — | — | — | — |
| `apps/api/kit70/praticas_proibidas.json` | — | 5P | — | — | — |
| `apps/api/kit70/problemas_plantados.json` | 3S | — | — | — | — |
| `apps/api/kit71/emails.json` | 2S 18S | — | — | — | — |
| `apps/api/kit71/estrategia.json` | 11S 35S | — | — | — | — |
| `apps/api/kit71/guia_marca.json` | 5S 13S | 15P | — | — | — |
| `apps/api/kits57.py` | — | 24P 25R | 64R | — | 16C 59R 203R |
| `apps/api/legal76.py` | — | 62R 72R 77R 83R | — | — | — |
| `apps/api/library.py` | 50R | — | 134R | — | — |
| `apps/api/library83.py` | — | — | — | — | 128R |
| `apps/api/mail44.py` | — | — | — | — | 13C 16R 82R |
| `apps/api/marketing70.py` | 4P 40P 304P 371P 372P 435P 448P 455P 462P 701P | 1P 27P 29P 728P 732P 734R 735P 860P 861P | 878R 935R 947R | — | 839R 847R |
| `apps/api/mem107.py` | — | — | 45R 161R | — | 46R |
| `apps/api/memories.py` | — | — | — | 68H | — |
| `apps/api/metr113.py` | — | 103P | — | — | — |
| `apps/api/migrations/versions/catalog.py` | 32S | 32S | — | — | 32C |
| `apps/api/migrations/versions/queue_members.py` | 17S 18S 19S 20S | 17S 18S 19S 20S | — | — | 14C |
| `apps/api/migrations/versions/selection.py` | 18S | — | — | — | 16C |
| `apps/api/model_profiles.py` | — | — | — | 79H | — |
| `apps/api/notify45.py` | — | — | 60R | — | 11C 46R 111R |
| `apps/api/obs103.py` | — | — | 150R 285R | — | 101R 162R 173R 239R |
| `apps/api/office.py` | — | — | — | — | 26R |
| `apps/api/offline37.py` | 11R | — | — | — | 26C |
| `apps/api/operations33.py` | — | — | — | — | 11C 30R |
| `apps/api/ops75.py` | — | 18P 37P 45R 58R 69R 70R 80R 82R 91R | — | — | — |
| `apps/api/orch58.py` | — | — | 62R | — | 20C 58R 111R 156R 259R 274R 323R |
| `apps/api/personas/113.txt` | — | 1P 2P 3P 4P 5P 6P | — | — | — |
| `apps/api/personas/88.txt` | — | 2P 3P 4P 5P 6P 7P 8P 9P 10P 11P 12P 13P +8 | — | — | — |
| `apps/api/personas/89.txt` | — | 1P 2P 3P 4P 5P 6P 7P 8P 9P 10P 11P 12P +2 | — | — | — |
| `apps/api/personas/90.txt` | — | 1P 2P 3P 4P 5P 6P 7P 8P 9P 10P 11P 12P +6 | — | — | — |
| `apps/api/personas/91.txt` | — | 1P 2P 3P 4P 5P 6P 7P 8P 9P 10P 11P 12P +19 | — | — | — |
| `apps/api/personas/92.txt` | — | 1P 2P 3P 4P 5P 6P 7P 8P 9P 10P 11P | — | — | — |
| `apps/api/personas88.py` | — | 47R | 46R | — | 11R |
| `apps/api/portable.py` | — | — | 59R | 62H 63H 68H 77H 119H | 195C 213C |
| `apps/api/profiles83.py` | — | 70R 166P 255P 258R 316P | 132R | 173H 186H 195H 197H 429H 449H 470H 472H | 12C 423R |
| `apps/api/promotion.py` | 60R | — | — | — | 60R |
| `apps/api/providers.py` | 25R | — | — | — | — |
| `apps/api/qa50.py` | — | — | 162R | — | 10C 160R |
| `apps/api/rag81.py` | — | — | — | — | 211R |
| `apps/api/roster.py` | 53P | 53P | 95R | — | — |
| `apps/api/routing.py` | — | — | — | 28H 49H 94H 97H 105H 144H 151H | — |
| `apps/api/runtimes53.py` | — | — | 22R | — | 8C 20R |
| `apps/api/sales72.py` | — | 55R 66R 72R 73R 74R | — | — | — |
| `apps/api/sec97.py` | — | — | — | — | 8R |
| `apps/api/service40.py` | — | 141R | 43R | — | 18C 40R 72R |
| `apps/api/skills.py` | — | — | 134R | — | — |
| `apps/api/skills68.py` | — | — | — | — | 123R |
| `apps/api/social71.py` | 1P | 1P 26P 28P 362P 366P 368P 369P 696P 697P 877R | 705R 855R 867R 873R 890R 901R | — | 674R 683R |
| `apps/api/software.py` | 20R | 11R 12R 13R 14R | — | — | — |
| `apps/api/sql85.py` | — | — | — | 21H 175H 296H 307H | — |
| `apps/api/support51.py` | — | — | 113R | — | 14C 204R 224R 253R |
| `apps/api/support89.py` | — | — | 29R 34R | — | 21R |
| `apps/api/tech67.py` | 27P 28P | — | — | — | 196R 201R |
| `apps/api/text62.py` | — | — | — | — | 50R 53R |
| `apps/api/transfer86.py` | — | — | — | 75H | — |
| `apps/api/units.py` | 14P | — | 14R 25R | — | — |
| `apps/api/video64.py` | — | — | — | 55H | 55R 56R |
| `apps/api/webhooks41.py` | — | — | 140R | — | 11C 83R 102R |
| `apps/web/Admin.jsx` | — | 195P | — | — | 150R |
| `apps/web/Catalog.jsx` | 78R 85R | 58R 78R | — | 75R | — |
| `apps/web/Design.jsx` | — | — | — | 72R | — |
| `apps/web/DesignKit.jsx` | — | 83P 85R 86R | — | — | — |
| `apps/web/Interop.jsx` | — | — | — | — | 16R 27R |
| `apps/web/Jobs.jsx` | — | 55R | — | — | — |
| `apps/web/MarketingKit.jsx` | — | 81P 83R 84R | — | — | — |
| `apps/web/Memories.jsx` | — | — | — | 15R | — |
| `apps/web/Models.jsx` | — | — | — | 8R | — |
| `apps/web/OpsKit.jsx` | — | 5R | — | — | — |
| `apps/web/Profiles.jsx` | — | 36P 87R | — | 46R 87R 94R 97R 98R | — |
| `apps/web/Routing.jsx` | — | — | — | 4R | — |
| `apps/web/SocialKit.jsx` | 120P | 120P 122R 123R | — | — | — |
| `apps/web/Technical.jsx` | 3R | — | — | — | — |
| `apps/web/Video.jsx` | — | — | — | 28R | — |
| `apps/web/server.js` | — | — | — | — | 4C 5R 75C |
| `apps/worker/main.py` | — | — | — | — | 23C 66C 87C |
