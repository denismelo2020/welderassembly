# Welder Assembly — welderassembly.com

Site estático em PT-PT, ES, EN e FR, publicado pelo GitHub Pages a partir da pasta `docs/`.

## Acrescentar fotos de trabalhos
1. No GitHub, abre a pasta `fotos/` → **Add file → Upload files**.
2. Arrasta as fotos (.jpg, .png ou .webp) e carrega em **Commit changes**.
3. Em 1–2 minutos o site é regenerado sozinho: as fotos são redimensionadas,
   ficam sem dados de localização e aparecem em "Trabalhos realizados", por ordem do nome.

Para retirar uma foto, apaga-a de `fotos/`.

## Editar textos
- Textos nas 4 línguas: `site/i18n.py`
- Contactos e fotos fixas (topo, serviços, empresa): início de `build.py`
- Aspeto: `site/style.css`

Gerar localmente: `pip install pillow && python3 build.py`
