#!/usr/bin/env python3
"""
System monitoring and alerting script for AI Service
"""
import asyncio
import sys
import os
import time
import json
from datetime import datetime, timedelta
import httpx

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.core.providers.provider_manager import provider_manager
from app.rag.vector_store import VectorStore


class SystemMonitor:
    """Monitor system health and performance"""

    def __init__(self, ai_service_url="http://localhost:8000"):
        self.ai_service_url = ai_service_url
        self.alerts = []
        self.last_check = None

    async def check_overall_health(self):
        """Comprehensive health check"""
        print(f"🔍 System Health Check - {datetime.utcnow().isoformat()}")
        print("=" * 60)

        results = {
            "timestamp": datetime.utcnow().isoformat(),
            "checks": {},
            "alerts": []
        }

        # Check AI Service
        ai_health = await self.check_ai_service()
        results["checks"]["ai_service"] = ai_health

        # Check providers
        provider_status = self.check_providers()
        results["checks"]["providers"] = provider_status

        # Check RAG system
        rag_status = await self.check_rag_system()
        results["checks"]["rag"] = rag_status

        # Generate alerts
        alerts = self.generate_alerts(results)
        results["alerts"] = alerts

        # Summary
        self.print_summary(results)

        self.last_check = results
        return results

    async def check_ai_service(self):
        """Check AI service health"""
        try:
            timeout = httpx.Timeout(5.0)
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.get(f"{self.ai_service_url}/health")
                response.raise_for_status()

                health_data = response.json()

                # Also check metrics endpoint
                metrics_response = await client.get(f"{self.ai_service_url}/metrics")
                metrics_available = metrics_response.status_code == 200

                return {
                    "status": "healthy",
                    "response_time": response.elapsed.total_seconds(),
                    "metrics_available": metrics_available
                }

        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    def check_providers(self):
        """Check AI provider availability"""
        available_providers = provider_manager.get_available_providers()

        return {
            "available_providers": available_providers,
            "count": len(available_providers),
            "status": "healthy" if available_providers else "warning"
        }

    async def check_rag_system(self):
        """Check RAG system status"""
        try:
            vector_store = VectorStore()
            stats = await vector_store.get_stats()

            return {
                "status": "healthy" if stats.get("available") else "unhealthy",
                "vector_count": stats.get("vector_count", 0),
                "collection": stats.get("collection_name", "unknown")
            }

        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }

    def generate_alerts(self, results):
        """Generate alerts based on check results"""
        alerts = []

        # AI Service alerts
        ai_check = results["checks"]["ai_service"]
        if ai_check["status"] != "healthy":
            alerts.append({
                "level": "CRITICAL",
                "component": "ai_service",
                "message": f"AI Service is {ai_check['status']}: {ai_check.get('error', 'Unknown error')}"
            })
        elif ai_check.get("response_time", 0) > 2.0:
            alerts.append({
                "level": "WARNING",
                "component": "ai_service",
                "message": f"AI Service slow response: {ai_check['response_time']:.2f}s"
            })

        # Provider alerts
        provider_check = results["checks"]["providers"]
        if provider_check["count"] == 0:
            alerts.append({
                "level": "CRITICAL",
                "component": "providers",
                "message": "No AI providers available"
            })
        elif provider_check["count"] < 2:
            alerts.append({
                "level": "WARNING",
                "component": "providers",
                "message": f"Only {provider_check['count']} provider(s) available - limited redundancy"
            })

        # RAG alerts
        rag_check = results["checks"]["rag"]
        if rag_check["status"] != "healthy":
            alerts.append({
                "level": "WARNING",
                "component": "rag",
                "message": f"RAG system unhealthy: {rag_check.get('error', 'Unknown error')}"
            })

        return alerts

    def print_summary(self, results):
        """Print formatted summary"""
        print("📊 Component Status:")
        for component, status in results["checks"].items():
            status_icon = "✅" if status.get("status") == "healthy" else "⚠️" if status.get("status") == "warning" else "❌"
            print(f"  {status_icon} {component}: {status.get('status', 'unknown')}")

        print(f"\n🚨 Alerts: {len(results['alerts'])}")
        for alert in results["alerts"]:
            print(f"  {alert['level']}: {alert['message']}")

        print(f"\n⏰ Next check in 60 seconds...")
        print("-" * 60)


async def continuous_monitoring(interval_seconds=60):
    """Run continuous monitoring"""
    monitor = SystemMonitor()

    print("🚀 Starting continuous monitoring (Ctrl+C to stop)")
    print(f"Check interval: {interval_seconds} seconds\n")

    try:
        while True:
            await monitor.check_overall_health()
            await asyncio.sleep(interval_seconds)
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped by user")


async def single_check():
    """Run single health check"""
    monitor = SystemMonitor()
    results = await monitor.check_overall_health()

    # Save results to file
    with open("health_check_results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print("💾 Results saved to health_check_results.json")

    return results


async def main():
    """Main function"""
    import argparse

    parser = argparse.ArgumentParser(description="AI Service System Monitor")
    parser.add_argument("--url", default="http://localhost:8000",
                       help="AI Service URL")
    parser.add_argument("--continuous", action="store_true",
                       help="Run continuous monitoring")
    parser.add_argument("--interval", type=int, default=60,
                       help="Check interval in seconds")

    args = parser.parse_args()

    monitor = SystemMonitor(args.url)

    if args.continuous:
        await continuous_monitoring(args.interval)
    else:
        await single_check()


if __name__ == "__main__":
    asyncio.run(main())
