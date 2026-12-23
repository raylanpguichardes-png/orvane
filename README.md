# Orvane

Aventura narrativa em 3D com cara de anime pintado. Você acorda no corpo de Davor, um caçador de outro mundo: entende a língua, sabe surfar na areia, mas não lembra de nada.

![Zuri: “Finalmente acordou, hein?”](docs/capturas/unreal-acordou.webp)

| | |
|---|---|
| **Jogar no navegador** | https://orvane-navegador.vercel.app |
| **Ver a versão da Unreal** | https://orvane-unreal.vercel.app |
| **Dossiê em PDF** (com spoilers) | [docs/Orvane.pdf](docs/Orvane.pdf) |

## As duas versões

**Navegador.** A demo completa: despertar, prancha, exploração, emboscada, Timo, teleférico e Cimalta à vista. Funciona no computador e no celular.

**Unreal Engine 5.9.** Refeita com contorno a tinta, balões de fala e luta hack and slash com tecla de reação. Vai do despertar até Timo. Roda no Windows, dentro do editor; ainda não há instalador. A Unreal não roda em navegador, por isso o site mostra o jogo em imagens.

| Cerco | Reação |
|---|---|
| ![](docs/capturas/unreal-cerco.webp) | ![](docs/capturas/unreal-reacao.webp) |

## Pastas

- `navegador/`: a demo jogável. Para rodar no seu computador, entre na pasta e use `python -m http.server`.
- `unreal-site/`: a página da versão Unreal.
- `unreal-projeto/`: modelos 3D (GLB), sons, configuração e os scripts em Python que montam o jogo no editor. Os arquivos `.uasset` prontos ainda não estão aqui, então abrir só esta pasta na Unreal **não** abre o jogo pronto.
- `docs/`: dossiê e capturas.

A fonte Comic Relief é usada sob a licença OFL, incluída em `unreal-projeto/Origem/ui`.

Um projeto de Raylan.
