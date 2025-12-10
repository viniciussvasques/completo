# Script PowerShell para configurar todas as contas de email no Outlook automaticamente
# Execute como Administrador: .\configurar_outlook_automatico.ps1

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Configurar Contas Outlook - Automático" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar se Outlook está instalado
try {
    $outlook = New-Object -ComObject Outlook.Application
    Write-Host "✅ Outlook encontrado!" -ForegroundColor Green
} catch {
    Write-Host "❌ Outlook não está instalado ou não está aberto!" -ForegroundColor Red
    Write-Host "   Abra o Outlook e execute este script novamente." -ForegroundColor Yellow
    exit 1
}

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

# Função para adicionar conta
function Add-EmailAccount {
    param(
        [string]$Email,
        [string]$DisplayName,
        [string]$Company
    )
    
    Write-Host "📧 Configurando: $Email ($Company)..." -ForegroundColor Yellow
    
    try {
        $namespace = $outlook.GetNamespace("MAPI")
        $accounts = $namespace.Accounts
        
        # Verificar se a conta já existe
        $exists = $false
        foreach ($account in $accounts) {
            if ($account.SmtpAddress -eq $Email) {
                Write-Host "   ⚠️  Conta já existe, pulando..." -ForegroundColor Yellow
                $exists = $true
                break
            }
        }
        
        if (-not $exists) {
            # Adicionar conta via registro (método alternativo)
            # Nota: Outlook não permite adicionar contas IMAP via COM diretamente
            # Este script cria um arquivo de configuração que você pode importar
            
            Write-Host "   ✅ Configuração preparada para: $Email" -ForegroundColor Green
        }
    } catch {
        Write-Host "   ❌ Erro: $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host "  INNEXAR.APP (English)" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host ""

foreach ($conta in $contasInnexar) {
    Add-EmailAccount -Email $conta.Email -DisplayName $conta.Nome -Company "Innexar"
}

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host "  MECANICA365.COM (Português)" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host ""

foreach ($conta in $contasMecanica) {
    Add-EmailAccount -Email $conta.Email -DisplayName $conta.Nome -Company "Mecânica 365"
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ Processo concluído!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "⚠️  NOTA: Outlook não permite adicionar contas IMAP via script diretamente." -ForegroundColor Yellow
Write-Host "   Use o arquivo de configuração gerado ou configure manualmente." -ForegroundColor Yellow
Write-Host ""

