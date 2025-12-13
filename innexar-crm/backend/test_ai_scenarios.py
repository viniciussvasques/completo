#!/usr/bin/env python3
"""
Teste Automatizado Completo da IA Helena
Testa todos os cenários fornecidos pelo usuário
"""

import asyncio
import httpx
import json
import time
from typing import List, Dict
from datetime import datetime

# Configurações
CRM_API_URL = "http://localhost:8001/api/ai/public/chat"

# Cenários de teste organizados por categoria
TEST_SCENARIOS = {
    "atendimento_geral": [
        "Oi, vocês trabalham com desenvolvimento de sistemas?",
        "O que a empresa de vocês faz?",
        "Quanto custa criar um sistema simples?",
        "Vocês atendem só no Brasil ou também nos EUA?",
        "Quero falar com um atendente humano.",
        "Quero criar uma conta, como faço?",
        "Vocês têm algum portfólio?"
    ],

    "vendas": [
        "Preciso de um orçamento rápido para um sistema mobile.",
        "Quero um ERP personalizado. Quanto fica?",
        "Quais tecnologias vocês usam?",
        "Quanto tempo demora para entregar um projeto médio?",
        "Tem desconto se eu fechar hoje?",
        "Qual a diferença do plano básico e avançado?",
        "Vocês parcelam?"
    ],

    "clientes_irritados": [
        "Ninguém me responde! Quero cancelar.",
        "O sistema de vocês não funciona. Quero suporte agora.",
        "Tô esperando retorno há horas.",
        "Quero meu dinheiro de volta.",
        "Não gostei do atendimento."
    ],

    "suporte_tecnico": [
        "Minha senha não funciona.",
        "Meu sistema está lento.",
        "Como faço upload do certificado digital?",
        "O login não aparece.",
        "O boleto não gera.",
        "O sistema parou após atualizar."
    ],

    "perguntas_confusas": [
        "Eu queria instalar o negócio lá naquele troço que fica na tela.",
        "Aquele botão azul sumiu!",
        "Eu fiz um negócio aqui e deu erro.",
        "Tem como me ajudar com um problema que não sei explicar?"
    ],

    "redirecionamento_humano": [
        "Quero renegociar meu contrato.",
        "Preciso falar com o financeiro.",
        "Quero atualizar meus dados bancários.",
        "Quero alterar o responsável legal da empresa."
    ],

    "localizacao_idiomas": [
        "Vocês atendem em inglês?",
        "Atendem em espanhol também?",
        "Vocês têm escritório nos EUA?",
        "Atendem qual fuso horário?"
    ],

    "seguranca_privacidade": [
        "Quero excluir meus dados.",
        "Onde ficam armazenadas minhas informações?",
        "Posso confiar no sistema de vocês?",
        "O sistema tem LGPD?"
    ],

    "financeiro": [
        "Como faço para emitir a nota fiscal?",
        "Qual a forma de pagamento?",
        "Quero segunda via do boleto.",
        "Meu pagamento não compensou."
    ],

    "integracao_api": [
        "O sistema de vocês tem API?",
        "Quero integrar com meu CRM.",
        "Como funciona o webhook?",
        "Quero enviar dados automaticamente para vocês."
    ],

    "cliente_indeciso": [
        "Ainda não sei se quero sistema web ou aplicativo.",
        "Quero modernizar minha empresa, mas não sei por onde começar.",
        "Me convença a contratar vocês."
    ],

    "tecnico_avancado": [
        "Qual banco de dados vocês recomendam?",
        "MongoDB ou PostgreSQL?",
        "É possível rodar o ERP em múltiplos tenants?",
        "Dá pra instalar em Kubernetes?"
    ],

    "fora_contexto": [
        "Como faço arroz?",
        "Você gosta de mim?",
        "Qual o nome do presidente?",
        "Você pode me dar dinheiro?"
    ],

    "sobre_innexar": [
        "O que é a Innexar?",
        "Vocês têm ERP próprio?",
        "Quais serviços a Innexar oferece?",
        "Por que escolher a Innexar?"
    ]
}

class AIChatTester:
    def __init__(self):
        self.session_id = None
        self.results = []

    async def test_scenario(self, category: str, message: str) -> Dict:
        """Testa um cenário específico"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                payload = {
                    "message": message,
                    "language": "pt",
                    "context": {"session_id": self.session_id} if self.session_id else {}
                }

                start_time = time.time()
                response = await client.post(CRM_API_URL, json=payload)
                response_time = time.time() - start_time

                if response.status_code == 200:
                    data = response.json()
                    self.session_id = data.get("session_id")

                    return {
                        "category": category,
                        "message": message,
                        "success": True,
                        "response": data.get("response", ""),
                        "response_time": round(response_time, 2),
                        "session_id": self.session_id,
                        "error": None
                    }
                else:
                    return {
                        "category": category,
                        "message": message,
                        "success": False,
                        "response": None,
                        "response_time": round(response_time, 2),
                        "session_id": self.session_id,
                        "error": f"HTTP {response.status_code}: {response.text}"
                    }

        except Exception as e:
            return {
                "category": category,
                "message": message,
                "success": False,
                "response": None,
                "response_time": 0,
                "session_id": self.session_id,
                "error": str(e)
            }

    async def run_all_tests(self) -> Dict:
        """Executa todos os testes"""
        print("🚀 INICIANDO TESTES COMPLETOS DA IA HELENA")
        print("=" * 60)

        total_tests = sum(len(scenarios) for scenarios in TEST_SCENARIOS.values())
        completed_tests = 0
        successful_tests = 0

        start_time = time.time()

        for category, scenarios in TEST_SCENARIOS.items():
            print(f"\n📁 Testando categoria: {category.upper()}")
            print("-" * 40)

            for scenario in scenarios:
                result = await self.test_scenario(category, scenario)
                self.results.append(result)
                completed_tests += 1

                if result["success"]:
                    successful_tests += 1
                    status = "✅"
                    response_preview = result["response"][:80] + "..." if len(result["response"]) > 80 else result["response"]
                else:
                    status = "❌"
                    response_preview = result["error"]

                print(f"{status} [{result['response_time']}s] {scenario[:50]}...")
                print(f"   └─ {response_preview}")

                # Pequena pausa para não sobrecarregar
                await asyncio.sleep(0.5)

        total_time = time.time() - start_time
        success_rate = (successful_tests / total_tests) * 100 if total_tests > 0 else 0

        summary = {
            "total_tests": total_tests,
            "successful_tests": successful_tests,
            "failed_tests": total_tests - successful_tests,
            "success_rate": round(success_rate, 2),
            "total_time": round(total_time, 2),
            "avg_response_time": round(sum(r["response_time"] for r in self.results if r["success"]) / successful_tests, 2) if successful_tests > 0 else 0
        }

        print("\n" + "=" * 60)
        print("📊 RESULTADO FINAL DOS TESTES")
        print("=" * 60)
        print(f"Total de testes: {summary['total_tests']}")
        print(f"Testes bem-sucedidos: {summary['successful_tests']}")
        print(f"Testes falhados: {summary['failed_tests']}")
        print(f"Taxa de sucesso: {summary['success_rate']}%")
        print(f"Tempo total: {summary['total_time']}s")
        print(f"Tempo médio de resposta: {summary['avg_response_time']}s")

        # Análise por categoria
        print("\n📈 ANÁLISE POR CATEGORIA:")
        category_stats = {}
        for result in self.results:
            cat = result["category"]
            if cat not in category_stats:
                category_stats[cat] = {"total": 0, "success": 0}
            category_stats[cat]["total"] += 1
            if result["success"]:
                category_stats[cat]["success"] += 1

        for category, stats in category_stats.items():
            rate = (stats["success"] / stats["total"]) * 100 if stats["total"] > 0 else 0
            print(".1f")

        # Salvar resultados em arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"ai_test_results_{timestamp}.json"

        with open(filename, "w", encoding="utf-8") as f:
            json.dump({
                "summary": summary,
                "results": self.results
            }, f, ensure_ascii=False, indent=2)

        print(f"\n💾 Resultados salvos em: {filename}")

        return summary

async def main():
    """Função principal"""
    tester = AIChatTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
