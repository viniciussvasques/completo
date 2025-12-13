#!/usr/bin/env python3
"""
System diagnostics for AI Service
"""
import asyncio
import sys
import os
import json
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.core.providers.provider_manager import provider_manager
from app.rag.vector_store import VectorStore
from app.core.config import settings


class SystemDiagnostics:
    """Comprehensive system diagnostics"""

    def __init__(self):
        self.issues = []
        self.warnings = []
        self.info = []

    async def run_full_diagnostics(self):
        """Run complete system diagnostics"""
        print("🔧 AI Service - System Diagnostics")
        print("=" * 50)

        # Configuration checks
        await self.check_configuration()

        # Provider checks
        self.check_providers()

        # RAG system checks
        await self.check_rag_system()

        # File system checks
        self.check_file_system()

        # Print results
        self.print_results()

        return {
            "issues": self.issues,
            "warnings": self.warnings,
            "info": self.info
        }

    async def check_configuration(self):
        """Check configuration settings"""
        self.info.append("Checking configuration...")

        # Required settings
        required_env_vars = [
            'OPENAI_API_KEY', 'ANTHROPIC_API_KEY', 'GOOGLE_API_KEY'
        ]

        configured_providers = 0
        for var in required_env_vars:
            if os.getenv(var):
                configured_providers += 1
            else:
                self.warnings.append(f"Provider API key not set: {var}")

        if configured_providers == 0:
            self.issues.append("No AI provider API keys configured - service will not function")
        elif configured_providers == 1:
            self.warnings.append("Only one provider configured - no fallback available")

        # Qdrant settings
        if not os.getenv('QDRANT_URL'):
            self.warnings.append("QDRANT_URL not set, using default localhost:6333")

        # Service settings
        if settings.default_temperature >= settings.deterministic_temperature:
            self.warnings.append("Default temperature should be higher than deterministic temperature")

    def check_providers(self):
        """Check AI provider availability"""
        self.info.append("Checking AI providers...")

        available_providers = provider_manager.get_available_providers()

        if not available_providers:
            self.issues.append("No AI providers available - chat functionality will fail")
        else:
            self.info.append(f"Available providers: {', '.join(available_providers)}")

        # Test each provider (without making actual API calls)
        for provider_name in ['openai', 'anthropic', 'google', 'ollama']:
            provider = provider_manager.get_provider(provider_name)
            if provider:
                is_available = provider.is_available()
                status = "✅ Available" if is_available else "❌ Unavailable"
                self.info.append(f"  {provider_name}: {status}")
                if not is_available and provider_name != 'ollama':
                    self.warnings.append(f"Provider {provider_name} not available")

    async def check_rag_system(self):
        """Check RAG system health"""
        self.info.append("Checking RAG system...")

        try:
            vector_store = VectorStore()
            stats = await vector_store.get_stats()

            if stats.get('available'):
                self.info.append("✅ Vector store connected")
                self.info.append(f"   Collection: {stats.get('collection_name')}")
                self.info.append(f"   Vectors: {stats.get('vector_count', 0)}")

                # Check if there are any documents
                documents = await vector_store.list_documents(limit=1)
                if not documents:
                    self.warnings.append("No documents in RAG system - consider ingesting documentation")
            else:
                self.warnings.append("Vector store not available - RAG features disabled")

        except Exception as e:
            self.issues.append(f"RAG system error: {e}")

    def check_file_system(self):
        """Check file system and permissions"""
        self.info.append("Checking file system...")

        # Check required directories
        required_dirs = [
            Path("logs"),
            Path("temp_uploads"),
            Path("scripts"),
            Path("tests")
        ]

        for dir_path in required_dirs:
            if dir_path.exists():
                # Check if writable
                if os.access(dir_path, os.W_OK):
                    self.info.append(f"✅ {dir_path} exists and is writable")
                else:
                    self.issues.append(f"Directory {dir_path} exists but is not writable")
            else:
                self.warnings.append(f"Directory {dir_path} does not exist")

        # Check log files
        log_files = [
            Path("logs/ingestion_log.jsonl"),
            Path("logs/action_executor.log")
        ]

        for log_file in log_files:
            if log_file.exists():
                size = log_file.stat().st_size
                self.info.append(f"📄 {log_file} exists ({size} bytes)")
            else:
                self.info.append(f"📄 {log_file} does not exist (will be created when needed)")

    def print_results(self):
        """Print diagnostic results"""
        print(f"\n📊 Results Summary:")
        print(f"  Issues: {len(self.issues)}")
        print(f"  Warnings: {len(self.warnings)}")
        print(f"  Info: {len(self.info)}")

        if self.issues:
            print(f"\n❌ Critical Issues ({len(self.issues)}):")
            for issue in self.issues:
                print(f"  • {issue}")

        if self.warnings:
            print(f"\n⚠️  Warnings ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  • {warning}")

        if self.info:
            print(f"\nℹ️  Information ({len(self.info)}):")
            for info in self.info[:10]:  # Limit to first 10
                print(f"  • {info}")

            if len(self.info) > 10:
                print(f"  ... and {len(self.info) - 10} more items")

        # Overall assessment
        print(f"\n🏥 Overall Assessment:")
        if self.issues:
            print("  🔴 SYSTEM HAS CRITICAL ISSUES - Requires immediate attention")
        elif self.warnings:
            print("  🟡 SYSTEM HAS WARNINGS - Monitor closely")
        else:
            print("  🟢 SYSTEM APPEARS HEALTHY")


async def main():
    """Main diagnostics function"""
    diagnostics = SystemDiagnostics()
    results = await diagnostics.run_full_diagnostics()

    # Save detailed results
    output_file = Path("diagnostics_results.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\n💾 Detailed results saved to {output_file}")

    # Return exit code based on severity
    if results["issues"]:
        sys.exit(1)  # Critical issues
    elif results["warnings"]:
        sys.exit(2)  # Warnings only
    else:
        sys.exit(0)  # All good


if __name__ == "__main__":
    asyncio.run(main())
