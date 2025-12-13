#!/usr/bin/env python3
"""
Examples of using the AI Service
Run with: python examples.py
"""

import asyncio
import os
from app.core.providers.provider_manager import provider_manager
from app.core.actions import extract_actions_from_text
from app.core.rag.rag_service import rag_service


async def example_action_parsing():
    """Example of deterministic action parsing"""
    print("=== Action Parsing Example ===")

    # Sample response with actions
    response_text = """
    Claro! Vou criar um lead para João Silva e também uma proposta para o projeto.

    <ACTION type="create_lead">
    {
        "name": "João Silva",
        "email": "joao.silva@email.com",
        "phone": "(11) 99999-9999",
        "company": "Empresa XYZ",
        "message": "Interessado em desenvolvimento web"
    }
    </ACTION>

    <ACTION type="create_quote">
    {
        "session_id": "session_123",
        "project_description": "Sistema de gestão empresarial",
        "budget_range": "50k-100k",
        "timeline": "3 meses"
    }
    </ACTION>
    """

    actions = extract_actions_from_text(response_text)
    print(f"Found {len(actions)} actions:")
    for i, action in enumerate(actions, 1):
        print(f"{i}. {action['type']}: {action.get('name', action.get('project_description', 'N/A'))}")

    print()


async def example_provider_manager():
    """Example of provider manager usage"""
    print("=== Provider Manager Example ===")

    available_providers = provider_manager.get_available_providers()
    print(f"Available providers: {available_providers}")

    if available_providers:
        # Test with deterministic temperature (force_low_temp=True equivalent)
        try:
            response = await provider_manager.generate(
                prompt="Say hello in a deterministic way",
                temperature=0.0,  # Deterministic
                max_tokens=50
            )
            print(f"Response: {response.text}")
            print(f"Model: {response.model_used}")
            if response.latency:
                print(".2f")
        except Exception as e:
            print(f"Error: {e}")
    else:
        print("No providers available (missing API keys)")

    print()


async def example_rag_search():
    """Example of RAG search"""
    print("=== RAG Search Example ===")

    if rag_service.is_available():
        # Add a sample document
        rag_service.add_document(
            content="Innexar oferece desenvolvimento de sistemas web, mobile e consultoria técnica.",
            metadata={"source": "company_info", "category": "services"}
        )

        # Search
        results = await rag_service.search("quais serviços vocês oferecem?", limit=2)
        print(f"Found {len(results['documents'])} relevant documents")

        for doc in results['documents']:
            print(f"Score: {doc['score']:.3f}")
            print(f"Content: {doc['content'][:100]}...")
    else:
        print("RAG not available (Qdrant not running or embeddings not loaded)")

    print()


async def main():
    """Run all examples"""
    print("AI Service Examples")
    print("=" * 50)

    await example_action_parsing()
    await example_provider_manager()
    await example_rag_search()

    print("Examples completed!")


if __name__ == "__main__":
    asyncio.run(main())
