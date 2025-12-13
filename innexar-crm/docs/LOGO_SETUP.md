# Configuração do Logo INNEXAR

## Arquivos do Logo

O logo da INNEXAR foi configurado nos seguintes locais:

### CRM (`innexar-crm/frontend/public/`)
- **Arquivo:** `logo-innexar.png`
- **Tamanho original:** 2816 x 1536 pixels
- **Tamanho do arquivo:** ~1.1MB
- **Uso:** Logo principal do CRM

### Site (`site-innexar/public/`)
- **Arquivo:** `logo-innexar.png`
- **Tamanho original:** 2816 x 1536 pixels
- **Tamanho do arquivo:** ~1.1MB
- **Uso:** Logo principal do site

## Componentes Atualizados

### CRM - Componente Logo (`frontend/src/components/Logo.tsx`)
O componente foi atualizado para usar a imagem PNG ao invés do SVG anterior.

**Variantes disponíveis:**
- `full`: Logo completo (altura padrão: 80px)
- `compact`: Logo compacto para header (altura: 56px)
- `icon`: Ícone apenas (60x60px)

**Uso:**
```tsx
import Logo from '@/components/Logo'

// Logo completo
<Logo variant="full" />

// Logo compacto
<Logo variant="compact" />

// Ícone
<Logo variant="icon" />
```

### Site - Header (`site-innexar/src/components/Header.tsx`)
Atualizado para usar `/logo-innexar.png` com dimensões de 200x60px.

### Site - Footer (`site-innexar/src/components/Footer.tsx`)
Atualizado para usar `/logo-innexar.png` com dimensões de 160x48px e filtro invert para fundo escuro.

## Otimizações Futuras

Para melhorar o desempenho, recomenda-se criar versões otimizadas:

1. **Favicon:** 32x32px e 64x64px
2. **Logo compacto:** 200px de largura (altura proporcional)
3. **Logo médio:** 400px de largura
4. **Logo grande:** 800px de largura

### Script de Otimização

Um script Python (`process_logo.py`) foi criado em `/projetos/` para processar o logo, mas requer a biblioteca Pillow:

```bash
pip install Pillow
python3 process_logo.py
```

## Notas

- A imagem original está em `/projetos/Remove background project.png`
- O logo mantém transparência (formato PNG com canal alpha)
- O logo segue as diretrizes do Brand Book da INNEXAR (ver `BRAND_BOOK.md`)

## Atualização

Para atualizar o logo no futuro:

1. Substitua `/projetos/Remove background project.png` pela nova versão
2. Execute:
   ```bash
   cp "Remove background project.png" innexar-crm/frontend/public/logo-innexar.png
   cp "Remove background project.png" site-innexar/public/logo-innexar.png
   ```
3. Ou use o script `process_logo.py` para gerar versões otimizadas automaticamente

