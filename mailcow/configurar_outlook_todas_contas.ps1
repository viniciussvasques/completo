# Script PowerShell para configurar todas as contas de email no Outlook
# Execute: .\configurar_outlook_todas_contas.ps1
# Requer: Outlook instalado e aberto

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Configurar Todas as Contas no Outlook" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar se Outlook está instalado
$outlookPath = Get-ItemProperty -Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\OUTLOOK.EXE" -ErrorAction SilentlyContinue

if (-not $outlookPath) {
    Write-Host "❌ Outlook não está instalado!" -ForegroundColor Red
    Write-Host "   Instale o Microsoft Outlook primeiro." -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Outlook encontrado!" -ForegroundColor Green
Write-Host ""

# Configurações do servidor
$IMAPServer = "mail.innexar.app"
$IMAPPort = 993
$SMTPServer = "mail.innexar.app"
$SMTPPort = 587
$Password = "Dhv@787475"

# Contas INNEXAR.APP (Inglês)
$contasInnexar = @(
    @{Email="info@innexar.app"; Nome="Info Innexar"},
    @{Email="contact@innexar.app"; Nome="Contact Innexar"},
    @{Email="commercial@innexar.app"; Nome="Commercial Innexar"},
    @{Email="sales@innexar.app"; Nome="Sales Innexar"},
    @{Email="support@innexar.app"; Nome="Support Innexar"},
    @{Email="admin@innexar.app"; Nome="Admin Innexar"},
    @{Email="noreply@innexar.app"; Nome="No Reply Innexar"},
    @{Email="marketing@innexar.app"; Nome="Marketing Innexar"},
    @{Email="finance@innexar.app"; Nome="Finance Innexar"}
)

# Contas MECANICA365.COM (Português)
$contasMecanica = @(
    @{Email="info@mecanica365.com"; Nome="Info Mecânica 365"},
    @{Email="contato@mecanica365.com"; Nome="Contato Mecânica 365"},
    @{Email="comercial@mecanica365.com"; Nome="Comercial Mecânica 365"},
    @{Email="vendas@mecanica365.com"; Nome="Vendas Mecânica 365"},
    @{Email="suporte@mecanica365.com"; Nome="Suporte Mecânica 365"},
    @{Email="admin@mecanica365.com"; Nome="Admin Mecânica 365"},
    @{Email="noreply@mecanica365.com"; Nome="No Reply Mecânica 365"},
    @{Email="marketing@mecanica365.com"; Nome="Marketing Mecânica 365"},
    @{Email="financeiro@mecanica365.com"; Nome="Financeiro Mecânica 365"}
)

# Função para criar arquivo de configuração
function Criar-ArquivoConfiguracao {
    param(
        [string]$Email,
        [string]$DisplayName,
        [string]$Company
    )
    
    $arquivo = "outlook_config_$($Email.Replace('@', '_').Replace('.', '_')).txt"
    
    $conteudo = @"
═══════════════════════════════════════════════════════════════
  CONFIGURAÇÃO OUTLOOK: $Email
  Empresa: $Company
═══════════════════════════════════════════════════════════════

INFORMAÇÕES DA CONTA:
  Email: $Email
  Nome: $DisplayName
  Senha: $Password

SERVIDORES:
  IMAP: $IMAPServer:$IMAPPort (SSL/TLS)
  SMTP: $SMTPServer:$SMTPPort (STARTTLS)

PASSO A PASSO NO OUTLOOK:
1. Arquivo → Adicionar Conta
2. Digite: $Email
3. Digite senha: $Password
4. Clique em Conectar (AutoDiscover deve funcionar)
5. Se não funcionar, configure manualmente:
   - IMAP: $IMAPServer:$IMAPPort (SSL/TLS)
   - SMTP: $SMTPServer:$SMTPPort (STARTTLS)
   - Usuário: $Email
   - Senha: $Password

═══════════════════════════════════════════════════════════════
"@
    
    $conteudo | Out-File -FilePath $arquivo -Encoding UTF8
    return $arquivo
}

# Função para abrir Outlook com assistente de adicionar conta
function Abrir-AssistenteOutlook {
    param([string]$Email)
    
    Write-Host "   📧 Abrindo assistente para: $Email" -ForegroundColor Yellow
    
    try {
        # Tentar abrir Outlook com parâmetro de adicionar conta
        Start-Process "outlook.exe" -ArgumentList "/profile" -ErrorAction SilentlyContinue
        
        # Aguardar um pouco
        Start-Sleep -Seconds 2
        
        Write-Host "   ✅ Outlook aberto. Configure manualmente: $Email" -ForegroundColor Green
    } catch {
        Write-Host "   ⚠️  Abra o Outlook manualmente e adicione a conta: $Email" -ForegroundColor Yellow
    }
}

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host "  INNEXAR.APP (English) - 9 contas" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host ""

$arquivosInnexar = @()
foreach ($conta in $contasInnexar) {
    Write-Host "📧 Preparando: $($conta.Email)..." -ForegroundColor Cyan
    $arquivo = Criar-ArquivoConfiguracao -Email $conta.Email -DisplayName $conta.Nome -Company "Innexar"
    $arquivosInnexar += $arquivo
    Write-Host "   ✅ Arquivo criado: $arquivo" -ForegroundColor Green
}

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host "  MECANICA365.COM (Português) - 9 contas" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host ""

$arquivosMecanica = @()
foreach ($conta in $contasMecanica) {
    Write-Host "📧 Preparando: $($conta.Email)..." -ForegroundColor Cyan
    $arquivo = Criar-ArquivoConfiguracao -Email $conta.Email -DisplayName $conta.Nome -Company "Mecânica 365"
    $arquivosMecanica += $arquivo
    Write-Host "   ✅ Arquivo criado: $arquivo" -ForegroundColor Green
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ Arquivos de configuração criados!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Criar arquivo resumo
$resumo = @"
═══════════════════════════════════════════════════════════════
  RESUMO - CONFIGURAR TODAS AS CONTAS NO OUTLOOK
═══════════════════════════════════════════════════════════════

SENHA PARA TODAS AS CONTAS: $Password

SERVIDORES:
  IMAP: $IMAPServer:$IMAPPort (SSL/TLS)
  SMTP: $SMTPServer:$SMTPPort (STARTTLS)

═══════════════════════════════════════════════════════════════
  INNEXAR.APP (9 contas)
═══════════════════════════════════════════════════════════════
"@

foreach ($conta in $contasInnexar) {
    $resumo += "`n$($conta.Email)"
}

$resumo += @"

═══════════════════════════════════════════════════════════════
  MECANICA365.COM (9 contas)
═══════════════════════════════════════════════════════════════
"@

foreach ($conta in $contasMecanica) {
    $resumo += "`n$($conta.Email)"
}

$resumo += @"

═══════════════════════════════════════════════════════════════
  INSTRUÇÕES
═══════════════════════════════════════════════════════════════

1. Abra o Microsoft Outlook
2. Para cada conta:
   - Arquivo → Adicionar Conta
   - Digite o email
   - Digite a senha: $Password
   - Clique em Conectar (AutoDiscover deve funcionar)
3. Se AutoDiscover não funcionar, use os arquivos de
   configuração criados para cada conta

TEMPO ESTIMADO: ~30-40 minutos para todas as 18 contas

═══════════════════════════════════════════════════════════════
"@

$resumo | Out-File -FilePath "RESUMO_CONFIGURACAO_OUTLOOK.txt" -Encoding UTF8

Write-Host "📄 Arquivo resumo criado: RESUMO_CONFIGURACAO_OUTLOOK.txt" -ForegroundColor Cyan
Write-Host ""

# Perguntar se quer abrir Outlook
$abrir = Read-Host "Deseja abrir o Outlook agora? (S/N)"

if ($abrir -eq "S" -or $abrir -eq "s") {
    Write-Host ""
    Write-Host "🚀 Abrindo Outlook..." -ForegroundColor Yellow
    Start-Process "outlook.exe"
    Write-Host ""
    Write-Host "✅ Outlook aberto!" -ForegroundColor Green
    Write-Host "   Agora configure as contas usando:" -ForegroundColor Yellow
    Write-Host "   Arquivo → Adicionar Conta" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "   Use os arquivos de configuração criados como referência." -ForegroundColor Cyan
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ Processo concluído!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📋 Arquivos criados:" -ForegroundColor Cyan
Write-Host "   - RESUMO_CONFIGURACAO_OUTLOOK.txt" -ForegroundColor White
Write-Host "   - outlook_config_*.txt (18 arquivos, um para cada conta)" -ForegroundColor White
Write-Host ""
Write-Host "💡 Use estes arquivos como referência ao configurar cada conta." -ForegroundColor Yellow
Write-Host ""

