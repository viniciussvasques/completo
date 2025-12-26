-- Migration: Add api_configs table
-- Description: Tabela para armazenar configurações de APIs externas (OpenAI, Anthropic, Google, Groq)

CREATE TABLE IF NOT EXISTS api_configs (
    id SERIAL PRIMARY KEY,
    provider VARCHAR(50) NOT NULL,
    name VARCHAR(100) NOT NULL,
    api_key TEXT,
    base_url VARCHAR(500),
    model VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    priority INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Índices para performance
CREATE INDEX IF NOT EXISTS idx_api_configs_provider ON api_configs(provider);
CREATE INDEX IF NOT EXISTS idx_api_configs_active ON api_configs(is_active);

-- Trigger para updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_api_configs_updated_at
    BEFORE UPDATE ON api_configs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Inserir configurações padrão (desativadas)
INSERT INTO api_configs (provider, name, model, is_active, priority) VALUES
('openai', 'OpenAI GPT-4', 'gpt-4', false, 100),
('openai', 'OpenAI GPT-3.5', 'gpt-3.5-turbo', false, 90),
('anthropic', 'Anthropic Claude 3 Opus', 'claude-3-opus-20240229', false, 95),
('anthropic', 'Anthropic Claude 3 Haiku', 'claude-3-haiku-20240307', false, 85),
('google', 'Google Gemini 1.5 Pro', 'gemini-1.5-pro', false, 80),
('google', 'Google Gemini 1.5 Flash', 'gemini-1.5-flash', false, 75),
('groq', 'Groq Llama 3 70B', 'llama3-70b-8192', false, 70)
ON CONFLICT DO NOTHING;
